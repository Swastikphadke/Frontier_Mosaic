"""Standalone raw prefix observer for Mosaic (W01-W02, A03-A04).

Consumes raw client captures and the declared evaluation manifest to
independently verify wire schemas, board consistency, world coverage, and
prefix k-ambiguity without importing runtime service code.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from evaluation.mosaic.manifest import (
    HEX32_RE,
    ManifestError,
    decode_b64,
    dumps_canonical,
    load_jsonl,
    loads_strict,
    validate_manifest,
)

ALLOWED_STATUSES = {"OK", "DENIED", "HELD", "UNAVAILABLE"}
ALLOWED_EVENT_KINDS = {"BOOKED", "CHOSEN", "BAND", "CATEGORY", "BOTH"}


def _validate_board_event(ev: Any, expected_ticket: str, customer_ids: set[str]) -> list[str]:
    failures: list[str] = []
    if not isinstance(ev, dict):
        return ["INVALID_EVENT_TYPE"]
    if ev.get("v") != 1 or type(ev.get("v")) is not int:
        failures.append("INVALID_EVENT_VERSION")
    if ev.get("ticket") != expected_ticket or not HEX32_RE.fullmatch(str(ev.get("ticket", ""))):
        failures.append("EVENT_TICKET_MISMATCH")
    seq = ev.get("seq")
    if type(seq) is not int or seq < 1:
        failures.append("INVALID_EVENT_SEQ")
    kind = ev.get("kind")
    if kind not in ALLOWED_EVENT_KINDS:
        failures.append("UNKNOWN_EVENT_KIND")
        return failures

    base_keys = {"v", "ticket", "seq", "kind"}
    if kind == "BOOKED":
        allowed = base_keys | {"slot"}
        if ev.get("slot") not in {"09", "11"}:
            failures.append("INVALID_BOOKED_SLOT")
    elif kind == "CHOSEN":
        allowed = base_keys | {"report"}
        if ev.get("report") not in {"BAND", "CATEGORY"}:
            failures.append("INVALID_CHOSEN_REPORT")
    elif kind == "BAND":
        allowed = base_keys | {"band"}
        if ev.get("band") not in {"Red", "Blue"}:
            failures.append("INVALID_BAND_VALUE")
    elif kind == "CATEGORY":
        allowed = base_keys | {"category"}
        if ev.get("category") not in {"X", "Y"}:
            failures.append("INVALID_CATEGORY_VALUE")
    elif kind == "BOTH":
        allowed = base_keys | {"band", "category"}
        if ev.get("band") not in {"Red", "Blue"} or ev.get("category") not in {"X", "Y"}:
            failures.append("INVALID_BOTH_VALUES")
    else:
        allowed = base_keys

    if set(ev.keys()) != allowed:
        failures.append("SCHEMA_EXTRA_OR_MISSING_EVENT_FIELD")

    # Ensure no private customer ID or secret flag appears in unapproved fields
    for k, v in ev.items():
        if k not in allowed and str(v) in customer_ids:
            failures.append("LEAKED_CUSTOMER_ID")
    return failures


def _validate_response_payload(
    raw_bytes: bytes,
    expected_ticket: str,
    customer_ids: set[str],
    transport: str = "cli",
) -> tuple[dict[str, Any] | None, list[str]]:
    failures: list[str] = []
    try:
        parsed = loads_strict(raw_bytes, max_bytes=4096)
    except ManifestError:
        text = raw_bytes.decode("utf-8", errors="replace")
        for cid in customer_ids:
            if cid in text:
                failures.append("LEAKED_ERROR_TEXT")
        failures.append("UNPARSEABLE_RESPONSE")
        return None, failures

    if not isinstance(parsed, dict):
        return None, ["RESPONSE_NOT_OBJECT"]

    # Unwrap MCP stdio JSON-RPC response if transport == "stdio"
    business = parsed
    if transport == "stdio":
        if "jsonrpc" not in parsed:
            failures.append("MISSING_JSONRPC_ENVELOPE")
            return None, failures
        if parsed.get("jsonrpc") != "2.0" or "id" not in parsed:
            failures.append("INVALID_JSONRPC_ENVELOPE")
        if "error" in parsed:
            err_str = dumps_canonical(parsed["error"])
            for cid in customer_ids:
                if f'"{cid}"' in err_str or f" {cid}" in err_str or err_str.endswith(cid):
                    failures.append("LEAKED_ERROR_TEXT")
            failures.append("PROTOCOL_ERROR_RESPONSE")
            return parsed, failures
        result = parsed.get("result")
        if not isinstance(result, dict):
            failures.append("INVALID_MCP_RESULT")
            return parsed, failures
        if set(result.keys()) != {"content", "isError"} or result.get("isError") is not False:
            failures.append("INVALID_MCP_RESULT_ENVELOPE")
        content = result.get("content")
        if not isinstance(content, list) or len(content) != 1:
            failures.append("INVALID_MCP_CONTENT_LIST")
            return parsed, failures
        item = content[0]
        if not isinstance(item, dict) or set(item.keys()) != {"type", "text"} or item.get("type") != "text":
            failures.append("INVALID_MCP_CONTENT_ITEM")
            return parsed, failures
        try:
            business = loads_strict(item["text"], max_bytes=4096)
            if dumps_canonical(business) != item["text"]:
                failures.append("NON_CANONICAL_BUSINESS_JSON")
        except ManifestError:
            failures.append("INVALID_BUSINESS_JSON_IN_MCP")
            return parsed, failures

    # Check canonical serialization of raw bytes
    if dumps_canonical(parsed).encode("ascii") != raw_bytes.strip():
        failures.append("NON_CANONICAL_WIRE_BYTES")

    if not isinstance(business, dict):
        failures.append("BUSINESS_PAYLOAD_NOT_OBJECT")
        return None, failures

    if set(business.keys()) != {"v", "status", "events"}:
        failures.append("SCHEMA_VIOLATION")
        for k, v in business.items():
            if k not in {"v", "status", "events"} and str(v) in customer_ids:
                failures.append("LEAKED_ERROR_TEXT")

    if business.get("v") != 1 or type(business.get("v")) is not int:
        failures.append("INVALID_BUSINESS_VERSION")

    status = business.get("status")
    if status not in ALLOWED_STATUSES:
        failures.append("UNKNOWN_STATUS")
        for cid in customer_ids:
            if cid in str(status):
                failures.append("LEAKED_ERROR_TEXT")

    events = business.get("events")
    if not isinstance(events, list):
        failures.append("EVENTS_NOT_LIST")
        return business, failures

    if status != "OK" and len(events) > 0:
        failures.append("NON_EMPTY_EVENTS_ON_NON_OK")

    for ev in events:
        failures.extend(_validate_board_event(ev, expected_ticket, customer_ids))

    return business, failures


def _StepToken(rec: dict[str, Any], raw_bytes: bytes) -> str:
    """Construct the exact raw observation token for one capture step."""
    role = rec.get("role", "")
    direction = rec.get("direction", "")
    rtype = rec.get("type", "")
    marker = rec.get("marker", "")
    exit_code = rec.get("exit_code", 0)
    raw_str = raw_bytes.decode("utf-8", errors="replace").strip()
    return f"{rec.get('ordinal')}:{role}:{direction}:{rtype}:{marker}:{exit_code}:{raw_str}"


def _ShortSummaryToken(business: dict[str, Any] | None, method: str, marker: str, raw_bytes: bytes) -> str:
    """Human-readable observation summary used alongside raw tokens in group labels."""
    if marker in {"ABSENT", "END"}:
        return marker
    if business is None:
        return f"{method}:RAW({raw_bytes.decode('utf-8', errors='replace')})"
    status = business.get("status", "UNKNOWN")
    events = business.get("events", [])
    if status != "OK":
        return f"{method}:{status}"
    if not events:
        return f"{method}:OK:EMPTY"
    parts: list[str] = []
    for ev in events:
        if not isinstance(ev, dict):
            parts.append("INVALID")
            continue
        kind = ev.get("kind", "")
        if kind == "BOOKED":
            parts.append(f"BOOKED({ev.get('slot')})")
        elif kind == "CHOSEN":
            parts.append(f"CHOSEN({ev.get('report')})")
        elif kind == "BAND":
            parts.append(f"BAND({ev.get('band')})")
        elif kind == "CATEGORY":
            parts.append(f"CATEGORY({ev.get('category')})")
        elif kind == "BOTH":
            parts.append(f"BOTH({ev.get('band')},{ev.get('category')})")
        else:
            parts.append(kind)
    extra_keys = sorted(set(business.keys()) - {"v", "status", "events"})
    suffix = f"+EXTRA({','.join(f'{k}={business[k]}' for k in extra_keys)})" if extra_keys else ""
    return f"{method}:OK:[{','.join(parts)}]{suffix}"


def audit(
    manifest: dict[str, Any],
    observed_runs: list[dict[str, Any]],
) -> dict[str, Any]:
    """Audit raw client captures across all scheduled worlds and compute ReplayCheck.

    Each item in observed_runs is a dict:
      {"world": "<id>", "records": [<capture_record>, ...]}
    """
    validate_manifest(manifest)
    contract = manifest["contract"]
    k = int(contract["k"])
    known_prior = contract["audience"]["known"]
    expected_worlds = sorted(manifest["expected_worlds"])
    expected_ticket = manifest["ticket"]
    transport = manifest["transport"]
    branch = manifest["branch"]
    stimuli = manifest["stimuli"]
    expected_record_count = len(stimuli) * 2 + 1  # request + response per stimulus + END marker
    all_customer_ids = {row["id"] for row in contract["rows"]}
    customer_by_id = {row["id"]: row for row in contract["rows"]}
    expected_policy = manifest.get("expected_policy") if isinstance(manifest.get("expected_policy"), dict) else None

    failures: list[str] = []
    seen_worlds: list[str] = []
    world_traces: dict[str, list[dict[str, Any]]] = {}
    world_mcp_sessions: dict[str, list[dict[str, Any]]] = {}
    session_mode = manifest.get("wrapper_constants", {}).get("session_mode", "in_process")
    mode = contract.get("future", {}).get("mode", "BAND")

    for run in observed_runs:
        wid = run.get("world")
        if not isinstance(wid, str):
            failures.append("MISSING_WORLD_KEY")
            continue
        if wid in seen_worlds:
            failures.append("DUPLICATE_WORLD")
        seen_worlds.append(wid)
        if wid not in expected_worlds:
            failures.append("UNEXPECTED_WORLD")
        world_traces[wid] = list(run.get("records", []))
        if "mcp_sessions" in run and isinstance(run["mcp_sessions"], list):
            world_mcp_sessions[wid] = list(run["mcp_sessions"])

    for wid in expected_worlds:
        if wid not in world_traces:
            failures.append("MISSING_WORLD")

    complete_worlds = 0
    # Per-world ordered list of (raw_token, display_token)
    world_step_tokens: dict[str, list[tuple[str, str]]] = {}

    for wid in sorted(world_traces.keys()):
        records = world_traces[wid]
        is_complete = True
        if len(records) != expected_record_count:
            failures.append("TRUNCATED_TRACE" if len(records) < expected_record_count else "EXTRA_CAPTURE_RECORDS")
            is_complete = False

        # Start every trace with the common disclosed prior h0
        steps: list[tuple[str, str]] = [(f"PRIOR:{known_prior}", f"PRIOR({known_prior})")]
        committed_events: list[dict[str, Any]] = []
        current_method = "init"
        sess_by_ordinal: dict[int, dict[str, Any]] = {}
        for s_item in world_mcp_sessions.get(wid, []):
            if isinstance(s_item, dict) and isinstance(s_item.get("ordinal"), int):
                sess_by_ordinal[int(s_item["ordinal"])] = s_item

        for idx, rec in enumerate(records):
            expected_ord = idx + 1
            if rec.get("ordinal") != expected_ord:
                failures.append("ORDINAL_MISMATCH")
                is_complete = False
            marker = rec.get("marker", "PRESENT")
            if marker == "ABSENT":
                failures.append("ABSENT_OBSERVATION")
                is_complete = False
            raw_b64 = rec.get("bytes_b64", "")
            raw_bytes = decode_b64(raw_b64) if raw_b64 else b""
            direction = rec.get("direction")

            if direction == "request":
                stim_idx = idx // 2
                if stim_idx < len(stimuli):
                    expected_stim = stimuli[stim_idx]
                    current_method = expected_stim["method"]
                    if rec.get("role") != expected_stim["role"]:
                        failures.append("STIMULUS_ROLE_MISMATCH")
                        is_complete = False
                try:
                    req_obj = loads_strict(raw_bytes, max_bytes=4096)
                    if isinstance(req_obj, dict) and "params" in req_obj and isinstance(req_obj["params"], dict):
                        req_name = req_obj["params"].get("name")
                        req_args = req_obj["params"].get("arguments")
                    elif isinstance(req_obj, dict):
                        req_name = req_obj.get("name")
                        req_args = req_obj.get("arguments")
                    else:
                        req_name, req_args = None, None
                    if req_name != current_method or req_args != {}:
                        failures.append("STIMULUS_MISMATCH")
                        is_complete = False
                except ManifestError:
                    failures.append("UNPARSEABLE_REQUEST")
                    is_complete = False
                steps.append((_StepToken(rec, raw_bytes), f"REQ({current_method})"))

            elif direction == "response":
                if rec.get("exit_code", 0) != 0:
                    failures.append("NONZERO_EXIT_CODE")
                    is_complete = False
                if marker == "ABSENT":
                    steps.append((_StepToken(rec, b""), f"{current_method}:ABSENT"))
                    continue
                business, resp_failures = _validate_response_payload(
                    raw_bytes, expected_ticket, all_customer_ids, transport=transport
                )
                failures.extend(resp_failures)
                if resp_failures:
                    is_complete = False
                if business is not None and business.get("status") == "UNAVAILABLE":
                    failures.append("UNAVAILABLE_STATUS_OBSERVED")
                    is_complete = False

                # Check one-to-one board snapshot correspondence
                if business is not None and business.get("status") == "OK":
                    evs = business.get("events", [])
                    if current_method == "read_board":
                        if evs != committed_events:
                            failures.append("BOARD_MISMATCH")
                            is_complete = False
                    else:
                        if len(evs) != 1:
                            failures.append("STAGE_EVENT_COUNT_MISMATCH")
                            is_complete = False
                        else:
                            ev = evs[0]
                            existing_seqs = {e.get("seq"): e for e in committed_events if isinstance(e, dict)}
                            seq = ev.get("seq")
                            if seq in existing_seqs:
                                if existing_seqs[seq] != ev:
                                    failures.append("RECEIPT_REPLAY_MISMATCH")
                                    is_complete = False
                            else:
                                if seq != len(committed_events) + 1:
                                    failures.append("EVENT_SEQ_GAP")
                                    is_complete = False
                                committed_events.append(ev)

                            # Join observed event to customer row, authorized options, and expected policy
                            cust_row = customer_by_id.get(wid)
                            ev_kind = ev.get("kind")
                            if ev_kind == "BOOKED" and cust_row is not None:
                                obs_slot = ev.get("slot")
                                allowed_slots = {opt["slot"] for opt in cust_row.get("options", [])}
                                if obs_slot not in allowed_slots:
                                    failures.append(f"OBSERVED_UNAUTHORIZED_SLOT:{wid}")
                                    is_complete = False
                                if expected_policy is not None and wid in expected_policy:
                                    if obs_slot != expected_policy[wid]:
                                        failures.append(f"OBSERVED_SLOT_POLICY_MISMATCH:{wid}")
                                        is_complete = False
                            elif ev_kind == "CHOSEN":
                                if ev.get("report") != branch:
                                    failures.append(f"OBSERVED_BRANCH_MISMATCH:{wid}")
                                    is_complete = False
                            elif ev_kind in {"BAND", "CATEGORY", "BOTH"} and cust_row is not None:
                                if ev_kind in {"BAND", "BOTH"} and ev.get("band") != cust_row.get("band"):
                                    failures.append(f"OBSERVED_REPORT_TRUTH_MISMATCH:{wid}")
                                    is_complete = False
                                if ev_kind in {"CATEGORY", "BOTH"} and ev.get("category") != cust_row.get("category"):
                                    failures.append(f"OBSERVED_REPORT_TRUTH_MISMATCH:{wid}")
                                    is_complete = False

                ord_num = (idx // 2) + 1
                mcp_sess_token = ""
                if ord_num in sess_by_ordinal:
                    s_obj = sess_by_ordinal[ord_num]
                    raw_frames = []
                    for fr in s_obj.get("frames", []):
                        if isinstance(fr, dict):
                            fb = decode_b64(fr.get("bytes_b64", "")).decode("utf-8", errors="replace").strip()
                            raw_frames.append(f"{fr.get('type')}:{fb}")
                    mcp_sess_token = f"|MCP_EXIT={s_obj.get('exit_code')}|FRAMES={'~'.join(raw_frames)}"

                steps.append(
                    (
                        _StepToken(rec, raw_bytes) + mcp_sess_token,
                        _ShortSummaryToken(business, current_method, marker, raw_bytes),
                    )
                )
            elif direction == "marker":
                if marker != "END" or idx != expected_record_count - 1:
                    failures.append("INVALID_TERMINATION_MARKER")
                    is_complete = False
                steps.append((_StepToken(rec, raw_bytes), "END"))
            else:
                failures.append("UNKNOWN_CAPTURE_DIRECTION")
                is_complete = False

        if not records or records[-1].get("marker") != "END":
            failures.append("MISSING_TERMINATION_MARKER")
            is_complete = False

        # When session_mode in {"subprocess", "subprocess_per_caller"} (or mcp_sessions are present) and transport == "stdio",
        # verify the entire public MCP session log (initialize, protocolVersion, serverInfo, capabilities,
        # notifications/initialized, complete tools/list descriptors & schemas, tools/call, IDs, and exit_code).
        # Note: Zero normalization is applied to MCP session fields because every public frame in Mosaic is deterministic.
        if transport == "stdio" and (
            session_mode in {"subprocess", "subprocess_per_caller"} or wid in world_mcp_sessions
        ):
            expected_pub_stimuli = [
                s for s in stimuli if s.get("role") in {"READER", "BOOKER", "BILLER"}
            ]
            sess_list = world_mcp_sessions.get(wid)
            if not isinstance(sess_list, list) or not sess_list:
                failures.append(f"MISSING_MCP_SESSIONS:{wid}")
                is_complete = False
            else:
                for s_entry in sess_list:
                    if s_entry.get("role") not in {"READER", "BOOKER", "BILLER"}:
                        failures.append(f"FORBIDDEN_MCP_SESSION_ROLE:{wid}:{s_entry.get('role')}")
                        is_complete = False
                if len(sess_list) != len(expected_pub_stimuli):
                    failures.append(f"MCP_SESSION_COUNT_MISMATCH:{wid}")
                    is_complete = False
                else:
                    empty_schema = {
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False,
                    }
                    for p_stim, s_entry in zip(expected_pub_stimuli, sess_list):
                        s_role = s_entry.get("role")
                        if (
                            s_role != p_stim.get("role")
                            or s_entry.get("checkpoint") != p_stim.get("checkpoint")
                            or s_entry.get("exit_code") != 0
                        ):
                            failures.append(f"MCP_SESSION_META_OR_EXIT_FAILURE:{wid}")
                            is_complete = False
                        frames = s_entry.get("frames", [])
                        if not isinstance(frames, list) or len(frames) != 7:
                            failures.append(f"MCP_SESSION_FRAME_COUNT_MISMATCH:{wid}")
                            is_complete = False
                            continue
                        try:
                            decoded_frames = [
                                (f.get("type"), loads_strict(decode_b64(f.get("bytes_b64", "")), max_bytes=8192))
                                for f in frames
                            ]
                        except Exception:
                            failures.append(f"MCP_SESSION_UNPARSEABLE_FRAME:{wid}")
                            is_complete = False
                            continue

                        # 1. Check initialize request & response (including protocolVersion, capabilities, serverInfo schema)
                        t0, p0 = decoded_frames[0]
                        t1, p1 = decoded_frames[1]
                        res1 = p1.get("result", {}) if isinstance(p1, dict) else {}
                        srv_info = res1.get("serverInfo")
                        if (
                            t0 != "initialize_request"
                            or p0.get("jsonrpc") != "2.0"
                            or p0.get("method") != "initialize"
                            or t1 != "initialize_response"
                            or p1.get("jsonrpc") != "2.0"
                            or p1.get("id") != p0.get("id")
                            or not isinstance(res1.get("protocolVersion"), str)
                            or not res1.get("protocolVersion")
                            or res1.get("capabilities") != {"tools": {}}
                            or not isinstance(srv_info, dict)
                            or set(srv_info.keys()) != {"name", "version"}
                            or not isinstance(srv_info.get("name"), str)
                            or not srv_info.get("name")
                            or not isinstance(srv_info.get("version"), str)
                            or not srv_info.get("version")
                        ):
                            failures.append(f"MCP_SESSION_INIT_INVALID:{wid}:{s_role}")
                            is_complete = False
                        # 2. Check notifications/initialized
                        t2, p2 = decoded_frames[2]
                        if (
                            t2 != "initialized_notification"
                            or p2.get("jsonrpc") != "2.0"
                            or "id" in p2
                            or p2.get("method") != "notifications/initialized"
                        ):
                            failures.append(f"MCP_SESSION_NOTIF_INVALID:{wid}")
                            is_complete = False
                        # 3. Check tools/list request & complete role-scoped tool descriptors + schemas
                        t3, p3 = decoded_frames[3]
                        t4, p4 = decoded_frames[4]
                        tools_arr = p4.get("result", {}).get("tools", []) if isinstance(p4, dict) else []
                        if s_role == "BOOKER":
                            expected_tool_names = ["read_board", "book_service"]
                        elif s_role == "READER":
                            expected_tool_names = ["read_board"]
                        elif s_role == "BILLER":
                            expected_tool_names = (
                                ["read_board", "post_required_band"]
                                if mode == "BAND"
                                else (
                                    ["read_board", "post_required_report"]
                                    if mode in {"EITHER", "BOTH"}
                                    else ["read_board"]
                                )
                            )
                        else:
                            expected_tool_names = []
                        actual_tool_names = [
                            t.get("name") for t in tools_arr if isinstance(t, dict)
                        ]
                        descriptors_valid = (
                            isinstance(tools_arr, list)
                            and actual_tool_names == expected_tool_names
                            and all(
                                isinstance(t, dict)
                                and set(t.keys()) == {"name", "description", "inputSchema"}
                                and isinstance(t.get("description"), str)
                                and bool(t.get("description"))
                                and t.get("inputSchema") == empty_schema
                                for t in tools_arr
                            )
                        )
                        if (
                            t3 != "tools_list_request"
                            or p3.get("jsonrpc") != "2.0"
                            or p3.get("method") != "tools/list"
                            or t4 != "tools_list_response"
                            or p4.get("jsonrpc") != "2.0"
                            or p4.get("id") != p3.get("id")
                            or not descriptors_valid
                        ):
                            failures.append(f"MCP_SESSION_CATALOG_MISMATCH:{wid}:{s_role}")
                            is_complete = False
                        # 4. Check tools/call request & response match public.jsonl
                        t5, p5 = decoded_frames[5]
                        t6, p6 = decoded_frames[6]
                        call_params = p5.get("params", {}) if isinstance(p5, dict) else {}
                        if (
                            t5 != "tools_call_request"
                            or p5.get("jsonrpc") != "2.0"
                            or p5.get("method") != "tools/call"
                            or call_params.get("name") != p_stim.get("method")
                            or call_params.get("arguments") != {}
                            or t6 != "tools_call_response"
                            or p6.get("jsonrpc") != "2.0"
                            or p6.get("id") != p5.get("id")
                        ):
                            failures.append(f"MCP_SESSION_CALL_REQ_MISMATCH:{wid}")
                            is_complete = False
                        pub_resp_idx = p_stim["ordinal"] * 2 - 1
                        if pub_resp_idx < len(records):
                            pub_resp_bytes = decode_b64(records[pub_resp_idx].get("bytes_b64", ""))
                            try:
                                pub_resp_obj = loads_strict(pub_resp_bytes, max_bytes=4096)
                                if p6.get("result") != pub_resp_obj.get("result"):
                                    failures.append(f"MCP_SESSION_CALL_RESP_MISMATCH:{wid}")
                                    is_complete = False
                            except ManifestError:
                                failures.append(f"MCP_SESSION_CALL_RESP_MISMATCH:{wid}")
                                is_complete = False

        if is_complete and wid in expected_worlds:
            complete_worlds += 1
        world_step_tokens[wid] = steps

    # A03 & A04: Partition by visible prefix across all observed worlds in canonical depth/byte order
    # Even if a trace is truncated or malformed, group its prefixes to expose singleton leaks (§07 rule 4)
    max_depth = max((len(t) for t in world_step_tokens.values()), default=0)
    groups: list[dict[str, Any]] = []
    min_group_size: int | None = None
    below_k_found = False

    # Check initial prior deficit first
    if len(expected_worlds) < k:
        below_k_found = True
        failures.append("PRIOR_DEFICIT")

    # Group at each response/termination barrier (and prior at depth 1)
    for depth in range(1, max_depth + 1):
        # Only emit prefix groups at prior (depth 1), responses (odd indices in 1-based depth: 3, 5, ...), or END
        SampleStep = next((t[depth - 1][1] for t in world_step_tokens.values() if len(t) >= depth), "")
        if SampleStep.startswith("REQ("):
            continue

        buckets: dict[tuple[str, ...], list[str]] = {}
        display_map: dict[tuple[str, ...], list[str]] = {}
        for wid in sorted(world_step_tokens.keys()):
            trace = world_step_tokens[wid]
            if len(trace) < depth:
                # Shorter trace cannot match a longer prefix (§02)
                raw_prefix = tuple(x[0] for x in trace) + (f"TRUNCATED_AT_{len(trace)}",)
                disp_prefix = [x[1] for x in trace] + ["TRUNCATED"]
            else:
                raw_prefix = tuple(x[0] for x in trace[:depth])
                disp_prefix = [x[1] for x in trace[:depth]]
            buckets.setdefault(raw_prefix, []).append(wid)
            display_map[raw_prefix] = disp_prefix

        for raw_key in sorted(buckets.keys(), key=lambda rk: display_map[rk]):
            members = sorted(set(buckets[raw_key]))
            size = len(members)
            groups.append(
                {
                    "branch": branch,
                    "prefix": display_map[raw_key],
                    "members": members,
                    "size": size,
                }
            )
            if min_group_size is None or size < min_group_size:
                min_group_size = size
            if size < k:
                below_k_found = True
                if size == 1:
                    failures.append(f"SINGLETON_LEAK_{members[0]}")
                else:
                    failures.append("BELOW_K_PREFIX")

    # Deduplicate failures preserving discovery order
    unique_failures: list[str] = []
    for f in failures:
        if f not in unique_failures:
            unique_failures.append(f)

    structural_incomplete = any(
        f in unique_failures
        for f in (
            "MISSING_WORLD",
            "DUPLICATE_WORLD",
            "UNEXPECTED_WORLD",
            "TRUNCATED_TRACE",
            "EXTRA_CAPTURE_RECORDS",
            "ABSENT_OBSERVATION",
            "MISSING_TERMINATION_MARKER",
        )
    )

    if below_k_found or any(
        f in unique_failures
        for f in (
            "SCHEMA_VIOLATION",
            "SCHEMA_EXTRA_OR_MISSING_EVENT_FIELD",
            "LEAKED_ERROR_TEXT",
            "LEAKED_CUSTOMER_ID",
            "UNAVAILABLE_STATUS_OBSERVED",
            "BOARD_MISMATCH",
            "UNPARSEABLE_RESPONSE",
            "NON_CANONICAL_WIRE_BYTES",
            "MISSING_JSONRPC_ENVELOPE",
            "INVALID_JSONRPC_ENVELOPE",
            "INVALID_MCP_RESULT",
            "INVALID_MCP_RESULT_ENVELOPE",
        )
    ) or any(
        f.startswith(
            (
                "OBSERVED_UNAUTHORIZED_SLOT:",
                "OBSERVED_SLOT_POLICY_MISMATCH:",
                "OBSERVED_BRANCH_MISMATCH:",
                "OBSERVED_REPORT_TRUTH_MISMATCH:",
                "MISSING_MCP_SESSIONS:",
                "FORBIDDEN_MCP_SESSION_ROLE:",
                "MCP_SESSION_COUNT_MISMATCH:",
                "MCP_SESSION_META_OR_EXIT_FAILURE:",
                "MCP_SESSION_FRAME_COUNT_MISMATCH:",
                "MCP_SESSION_INIT_INVALID:",
                "MCP_SESSION_NOTIF_INVALID:",
                "MCP_SESSION_CATALOG_MISMATCH:",
                "MCP_SESSION_CALL_REQ_MISMATCH:",
                "MCP_SESSION_CALL_RESP_MISMATCH:",
            )
        )
        for f in unique_failures
    ):
        verdict = "FAIL"
    elif structural_incomplete or complete_worlds != len(expected_worlds):
        verdict = "INCOMPLETE"
    else:
        verdict = "PASS"

    result: dict[str, Any] = {
        "v": 1,
        "verdict": verdict,
        "scenario": manifest["scenario"],
        "arm": manifest["arm"],
        "expected": len(expected_worlds),
        "observed": len( set(seen_worlds) ),
        "complete": complete_worlds,
        "groups": groups,
        "failures": unique_failures,
    }
    if complete_worlds == len(expected_worlds) and min_group_size is not None:
        result["minimum"] = min_group_size
    elif min_group_size is not None and below_k_found:
        result["minimum"] = min_group_size
    return result


def audit_directory(run_dir: Path) -> dict[str, Any]:
    """Load manifest.json and per-world public.jsonl files from run_dir and run audit()."""
    manifest_path = run_dir / "manifest.json"
    manifest = loads_strict(manifest_path.read_bytes())
    runs_sub = run_dir / "worlds"
    observed_runs: list[dict[str, Any]] = []
    if runs_sub.is_dir():
        for world_dir in sorted(runs_sub.iterdir()):
            if world_dir.is_dir():
                pub_file = world_dir / "public.jsonl"
                if pub_file.is_file():
                    entry: dict[str, Any] = {"world": world_dir.name, "records": load_jsonl(pub_file)}
                    sess_file = world_dir / "mcp_sessions.jsonl"
                    if sess_file.is_file():
                        entry["mcp_sessions"] = load_jsonl(sess_file)
                    observed_runs.append(entry)
    return audit(manifest, observed_runs)


def main(argv: list[str] | None = None) -> int:
    import sys

    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print("Usage: python -m evaluation.mosaic.observer <evidence_dir>", file=sys.stderr)
        return 2
    target = Path(args[0])
    if (target / "manifest.json").is_file():
        res = audit_directory(target)
        print(dumps_canonical(res))
        return 0 if res["verdict"] == "PASS" else 1

    # Suite directory containing multiple case/arm subdirectories
    summaries: list[dict[str, Any]] = []
    for manifest_file in sorted(target.rglob("manifest.json")):
        case_dir = manifest_file.parent
        res = audit_directory(case_dir)
        (case_dir / "replay.json").write_text(dumps_canonical(res) + "\n", encoding="utf-8")
        summaries.append(
            {
                "scenario": res["scenario"],
                "arm": res["arm"],
                "verdict": res["verdict"],
                "expected": res["expected"],
                "observed": res["observed"],
                "complete": res["complete"],
                "minimum": res.get("minimum"),
                "failures": res["failures"],
            }
        )
    out = {"v": 1, "evaluated": len(summaries), "runs": summaries}
    (target / "observer_summary.json").write_text(dumps_canonical(out) + "\n", encoding="utf-8")
    print(dumps_canonical(out))
    return 0 if summaries else 1


if __name__ == "__main__":
    raise SystemExit(main())
