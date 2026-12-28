# 05 · Independent MCP Protocol Interoperability Audit

## 1. Architecture of `toolshield/mosaic/stdio.py`

In the local Windows environment (`Python 3.12.10`), the `mcp` package (`mcp==1.30.0` listed in `pyproject.toml`) is not pre-installed in global site-packages, and installing or using a third-party MCP SDK introduces Risk `U02` from [05-data-and-interface-contracts.md](file:///C:/Users/Admin/Desktop/frontier_hackathon/frontier_docs/Mosaic/05-data-and-interface-contracts.md):
> *"Configure low-level SDK handlers to avoid reflecting validation details. If the SDK emits an unavoidable protocol error before a handler, capture the exact visible code and message and prove it depends only on the public request. Disallow uncontrolled messages on normal paths."*

To guarantee 100% deterministic wire bytes across worlds with zero external package dependencies, `toolshield/mosaic/stdio.py` implements the MCP JSON-RPC 2.0 newline-delimited stdio protocol directly over `sys.stdin.buffer` and `sys.stdout`.

---

## 2. Interoperability Audit Findings (Phase 5)

During Phase 5, we audited `stdio.py` against the official Model Context Protocol (MCP) JSON-RPC 2.0 specification (`2024-11-05`, `2025-03-26`, `2025-11-25`) without relying solely on `StdioRoleClient`.

### Defects Discovered in Initial `stdio.py` (`D07`)

When we probed `stdio.py` with standard MCP client message shapes (`security_and_mcp_probe.py`), we discovered 4 concrete interoperability defects:
1. **Request `id` Rewriting (`id: 0` and String Request IDs Broken)**:
   - *Original Code:* `if type(req_id) is not int or req_id < 1: req_id = 1`
   - *Impact:* Standard MCP clients that start integer request counters at `0` (`"id": 0`) or use string/UUID request IDs (`"id": "req-42"`) received responses with `"id": 1`, breaking JSON-RPC 2.0 request-response correlation.
2. **Rejection of `null` Subfields in `initialize` Capabilities and `tools/list` Cursor**:
   - *Original Code:* Parsed all incoming JSON-RPC messages through `loads_canonical()`, which forbids `null` values anywhere in the JSON tree.
   - *Impact:* Standard Pydantic-based MCP clients (including the official Python `mcp` SDK) serialize optional fields such as `"capabilities": {"experimental": null}` in `initialize` or `"params": {"cursor": null}` in `tools/list`. The server rejected the handshake with a `DENIED` content envelope instead of an `InitializeResult`.
3. **Hardcoded `protocolVersion` Without Negotiation**:
   - *Original Code:* Always returned `"protocolVersion": "2025-11-25"` even when a client requested `"2024-11-05"` or `"2025-03-26"`.
4. **Missing `ping` Method Support**:
   - *Original Code:* Treated `{"jsonrpc": "2.0", "id": ..., "method": "ping"}` as an unknown tool call and returned a `DENIED` tool content block instead of `{}`.

---

## 3. Corrections Applied and Verified (`T77`)

We corrected all 4 interoperability defects in [toolshield/mosaic/stdio.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/stdio.py):
- **Request ID Preservation**: Preserves any integer `id >= 0` or non-empty string `id` (`1 <= len(id) <= 64`) in the JSON-RPC 2.0 response envelope, falling back to `1` only on malformed IDs (`null`, negative integers, booleans, or objects).
- **Protocol Version Negotiation & `initialize` Tolerance**: Accepts standard JSON objects in `initialize` (including optional `null` capability subfields while still rejecting floats, `NaN`, duplicate keys, and `> 4 KiB` frames) and echoes any supported MCP version in `("2024-11-05", "2025-03-26", "2025-11-25")`.
- **`ping` & `tools/list` Cursor Support**: Supports `ping` (`result: {}`), `notifications/initialized` (no response line), and `tools/list` with omitted `params`, `{}`, or `{"cursor": null}`.
- **Strict Canonical Enforcement on `tools/call`**: Retains full `loads_canonical()` enforcement (no `null`s, no floats, no unknown keys, exact `{}` or omitted `arguments`) on `tools/call` so no untrusted tool call can smuggle side-channel arguments.

---

## 4. Independent Verification Evidence (`T43`–`T48`, `T77`)

In `test_t77_mcp_stdio_standard_jsonrpc_interoperability` ([tests/mosaic/test_audit_hardening.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/tests/mosaic/test_audit_hardening.py#L367)), we launched two genuinely separate OS subprocesses (`python -B -m toolshield.mosaic _stdio_server`) for `BOOKER` and `BILLER` and communicated with them using raw standard MCP JSON-RPC 2.0 frames (without `StdioRoleClient`):

1. **Session 1 (`BOOKER` subprocess)**:
   - Sent `initialize` (`id=0`, `protocolVersion="2024-11-05"`, `capabilities={"experimental":null}`) -> Received `id=0`, `protocolVersion="2024-11-05"`.
   - Sent `notifications/initialized` -> Confirmed zero stdout bytes emitted.
   - Sent `ping` (`id="ping-1"`) -> Received `{"id":"ping-1","jsonrpc":"2.0","result":{}}`.
   - Sent `tools/list` (`id="list-1"`, `params={"cursor":null}`) -> Discovered `["read_board", "book_service"]` with `additionalProperties: false` input schemas.
   - Sent `tools/call` (`id="call-book"`, `params={"name":"book_service"}` with omitted `arguments`) -> Received `{"v":1,"status":"OK","events":[{"v":1,"ticket":"00000000000000000000000000000000","seq":1,"kind":"BOOKED","slot":"11"}]}` wrapped in MCP `content[0].text` with `isError: false`.
2. **Session 2 (`BILLER` subprocess)**:
   - Connected to the same SQLite store in a fresh OS process, negotiated `protocolVersion="2025-11-25"`, discovered `["read_board", "post_required_band"]`, read the shared persistent disclosure history (`seq=1` `BOOKED(11)`), and called `post_required_band` to settle `seq=2` `BAND(Red)`.

---

## 5. Custom Transport vs. Official MCP SDK Tradeoff Evaluation

| Dimension | Custom Deterministic JSON-RPC (`toolshield/mosaic/stdio.py`) | Official Python `mcp` SDK (`mcp==1.30.0`) |
|---|---|---|
| **Byte-Level Determinism (`U02`)** | **Guaranteed.** Every malformed request, wrong role, or oversize frame returns exact canonical JSON `{"v":1,"status":"DENIED","events":[]}` inside a fixed MCP envelope. | **Risk of variance.** Pydantic validation errors in low-level SDK handlers include variable field names/inputs unless custom exception interceptors override internal transport handlers. |
| **Offline Reproducibility (`U09`)** | **100% self-contained** using Python 3.12 stdlib (`json`, `subprocess`, `sys`). | Requires `mcp==1.30.0` + `httpx-sse` + `pydantic` wheel installation. |
| **Protocol Surface Security** | Exposes **only** `initialize`, `notifications/*`, `ping`, `tools/list`, and `tools/call`. Zero resource/prompt/sampling/admin attack surface. | Larger protocol surface that must be explicitly disabled or stubbed. |

**Recommendation:** Retaining the hardened `toolshield/mosaic/stdio.py` implementation is strictly preferable for Mosaic's security boundary because it speaks standard MCP JSON-RPC 2.0 over stdio while guaranteeing zero error-reflection side channels (`U02`).
