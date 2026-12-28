# 04 · Security Enforcement & Persistence Verification

## 1. Operational Publication Boundary Analysis

Mosaic's security claim is that an untrusted public agent crew (`BOOKER`, `BILLER`, `READER`) interacting with a service ticket through role-bound tool channels cannot cause the published transcript to narrow the confidential caller below $k$ possible identities from the declared prior cohort $W$, while the real local appointment, private technician work order, and truthful accounting settlement still complete.

We audited every mechanism along the operational publication boundary:

| Mechanism | Implementation Location | Verified Security Property | Adversarial Verification Test |
|---|---|---|---|
| **1. Pre-Intake Public Planning & Veto** | `service.prepare()` ([service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L222)) | Calls `planner.select()` and `checker.verify()` before any customer identity (`Intake`) exists in the store. Refuses installation (`CHECKER_VETO` / `UNINSTALLABLE_DECISION`) unless `check["verdict"] == "PASS"` and `decision["outcome"] in {"READY", "INFEASIBLE"}`. | `T13`–`T15, T18, T72, T73` |
| **2. Private Intake Isolation** | `service.bind()` ([service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L298)) | Accepts `Intake` only on a `READY` ticket at `generation == 0` (via `stdin` in CLI, never argv or MCP tool calls). Rejects `HELD` scenarios, unknown customer IDs outside $W$, and mismatched ticket/revision references. | `T25, T27, T68` |
| **3. Host Role Binding & Zero-Argument Rule** | `service.apply()` ([service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L430)), `stdio.py` ([stdio.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/stdio.py#L84)) | Validates role (`BOOKER`, `BILLER`, `READER`), ticket reference, audience, revision, principal, tool name, and exact empty arguments `{}` (`MAX_TOOL_REQUEST_BYTES = 4096`) **before** taking a database lock or reading ticket state. Any attempt by an agent to pass a slot override (`{"slot":"09"}`), band override (`{"band":"Blue"}`), customer name (`{"customer":"A"}`), or forged role returns uniform `{"v":1,"status":"DENIED","events":[]}`. | `T23, T24, T44`–`T46` |
| **4. Atomic Booking, Work Order & Continuation** | `service.apply()` (`book_service`, [service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L549)) | Inside one `BEGIN IMMEDIATE` transaction, derives `slot = plan_map[actual]` from the frozen plan and inserts `appointment`, `private_job` (for `TECH1`), `continuation` (`state='PENDING'`), `history` (`seq=1`), and `receipt` (`stage='BOOK'`). Pre-commit failure rolls back all 5 tables. | `T21, T38` |
| **5. Bound Truthful Billing & Due Recovery** | `_settle_report_in_tx()`, `advance_due()`, `recover()` ([service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L343)) | `BILLER` supplies `{}` only; the service reads the truthful `band`/`category` from the frozen contract and `private_actual`. If `BILLER` never calls back, `advance_due()` or `recover()` settles the exact bound obligation idempotently once (defaulting to `BAND` if unselected in `EITHER` mode). | `T21, T30, T35, T39, T40, T42, T62, T81` |
| **6. Full-Stage Store Integrity Verification (`A11`)** | `_verify_store_consistency()` ([service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L78)) | Before every `apply()`, `select_report()`, `advance_due()`, or `recover()`, verifies that `history`, `receipt`, `appointment`, `private_job`, `continuation` (including `selected` vs `CHOSEN` event), and `accounting` (including true customer attributes vs `REPORT` event) agree with `ticket.generation` and the frozen plan. Any drift sets `suspended=1`, logs a private `incident`, and returns `UNAVAILABLE`. | `T33, T75` |
| **7. Pre-Release Replanning vs. Post-Release Suspension** | `service.revise()` ([service.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/service.py#L871)) | Before `BOOK` (`generation == 0` and `not suspended`), `revise` replans at `revision + 1`, retires old bindings (`STALE`/`DENIED`), and clears `private_actual` if transitioning to `HELD`/`READY`. After `BOOK` (`generation >= 1`), `revise` refuses to rewrite history, sets sticky `suspended=1`, blocks new stages with `HELD`, and records `MATERIAL_FACT_CHANGE_AFTER_RELEASE` in `incident`. | `T31, T32, T36, T76` |
| **8. SQLite WAL & Crash Durability** | `MosaicStore` ([store.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/toolshield/mosaic/store.py#L156)) | Uses `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=FULL`, `PRAGMA foreign_keys=ON`, `PRAGMA busy_timeout=1000`, and explicit `BEGIN IMMEDIATE ... COMMIT / ROLLBACK`. | `T34`–`T41, T71` |
| **9. Zero Private Metadata in Public Outputs** | `stdio.py`, `host.py`, `observer.py` | Public responses contain only `{"v":1,"status":"...","events":[...]}` where events have only `{v, ticket, seq, kind, slot|report|band|category}`. No timestamps, costs, customer IDs, technician labels, witness sets, or stack traces ever cross into stdout. | `T04, T06, T47` |

---

## 2. Classification of Security Properties by Enforcement Layer

Per Phase 4 requirements, we explicitly distinguish between what is enforced by Mosaic code vs. OS isolation, host configuration, or evaluation harnesses:

### A. Security Genuinely Enforced by Mosaic Product Code (`toolshield/mosaic/`)
- **Counterfactual $k$-ambiguity of public transcripts ($|K(f,b,h)| \ge k$)**: Enforced by `planner.py` + `checker.py` + `service.py` across all reachable prefixes under the declared contract.
- **Zero-argument tool confinement**: Untrusted LLM agents cannot inject arbitrary arguments, override slots/bands, or query other customers via MCP tool calls (`stdio.py`, `service.py`).
- **Cross-session transactional continuation**: A billing session cannot reset history, double-charge, or invent a tariff; omitting the billing call is recoverable via `advance_due()` / `recover()`.
- **Fail-closed tamper and revision handling**: Corrupted SQLite stage rows or post-booking constraint changes immediately suspend further mutations (`UNAVAILABLE` / `HELD`) without leaking private error details.

### B. Security Supplied by Operating-System Isolation (Required in Production Deployment)
- **Private SQLite directory protection (`U04`)**: In local tests, the MCP server (`_stdio_server`) and client (`StdioRoleClient`) run under the same Windows user account (`Admin`), with `StdioRoleClient` stripping private environment variables (`clean_env`). If an untrusted agent is additionally granted an unrestricted local bash/PowerShell tool running as the same OS user, it could read `mosaic.sqlite3` directly from disk unless the host places the agent in a separate OS user account, container, or sandbox without filesystem access to `--store`.

### C. Security Assumed from Trusted Host Configuration (`§02`, `§15`)
- **Honest public directory ($W_0$) and prior ($h_0$) (`U01`)**: Mosaic verifies that $\ge k$ rows in $W$ share each prefix, assuming all rows in $W$ represent genuinely possible callers and the observer has no unmodeled outside side information beyond $h_0$.
- **Secret-unaware public agent prompts**: The host must not paste the customer's private identity or conversation into the public `BOOKER` or `BILLER` system prompt (since a secret-aware agent could signal the identity by choosing *not* to call `book_service`).
- **Non-collusion of the private technician (`TECH1`)**: `TECH1` receives `private_job` (which necessarily contains the real customer ID and slot) and must not pool that record with the public audience $U$.
- **Supervisor execution of logical due barrier (`D09`)**: `advance` / `recover` is triggered by the host supervisor or operator at the logical barrier; Mosaic does not run an unattended background cron daemon.

### D. Aspects Simulated by the Local Evaluation Environment
- **Control-arm bypass in `evaluation/mosaic/run.py` (`ORD, ELIG, SEQ, REJECT, FIXED`)**: To measure what happens when non-Mosaic baselines execute on `S0`–`S8`, `evaluation/mosaic/run.py` installs their non-optimal or unsafe plans into isolated synthetic test stores using a synthetic `check={"verdict":"PASS"}` dict. Production `toolshield.mosaic plan` (`service.prepare` with `check=None`) always invokes `checker.verify()` and cannot be bypassed via CLI or MCP flags.
