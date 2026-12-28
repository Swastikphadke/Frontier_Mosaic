# 08 · Remaining Risks, Architectural Boundaries & Unsupported Threats

After correcting all 11 implementation and verification defects (`D01`–`D11`), zero known code defects remain within Mosaic's v1 specification scope. However, as an honest security audit, we document every architectural boundary, operational dependency, and unsupported threat (`U01`–`U12` from [15-decision-and-risk-register.md](file:///C:/Users/Admin/Desktop/frontier_hackathon/frontier_docs/Mosaic/15-decision-and-risk-register.md)).

---

## 1. Fundamental Mathematical & Epistemic Limitations

1. **Unweighted Set-Support Size ($|K(f,b,h)| \ge k$), Not Probabilistic Anonymity or Differential Privacy**:
   - Mosaic guarantees that at least $k$ distinct customer identities in the surviving prior cohort $W$ produce the exact same public transcript prefix $h$ under the selected deterministic policy $f$.
   - **Unsupported Threat:** If an external adversary knows that Customer `A` calls 99% of the time and Customer `B` calls 1% of the time, an anonymity set `{A, B}` of size $k=2$ still leaves a 99% posterior probability on `A`. Mosaic does not inject randomized noise or enforce $\epsilon$-differential privacy (`§02`).
2. **Reliance on an Honest, Complete Public Directory ($W_0$) and Prior ($h_0$) (`U01`)**:
   - If the operator populates $W_0$ with "decoy" customers who are known externally to be on vacation or ineligible, or if the adversary possesses unmodeled auxiliary side information (e.g., knowing the caller lives in a specific zip code not modeled in `prior`), the real-world anonymity set can be smaller than the modeled $|K(f,b,h)|$.
3. **Single-Ticket Campaign Scope (`MC05`)**:
   - Each Mosaic SQLite store protects **one service ticket** under one frozen scenario. If the same customer calls repeatedly across multiple tickets and the public audience links those tickets by timing or pattern, cross-ticket intersection attacks are outside the v1 single-ticket model.
4. **Post-Release Constraint Changes Cannot Erase Past Disclosures (`U06`)**:
   - If public slot availability changes *after* `BOOK` has already published `BOOKED(11)` (`revise` in `BOOKED` phase, `T32`), Mosaic suspends further mutations (`suspended=1`, `HELD`) and logs a private `incident`. It cannot "un-publish" the already-observed `BOOKED(11)` event, and if the external observer learns the new availability constraints, they might combine that external knowledge with the exposed prefix.

---

## 2. Systems, Host & Side-Channel Limitations

1. **Same-User Local Filesystem Boundary (`U04`)**:
   - Mosaic mediates tool calls arriving over stdio (`_stdio_server`) or pilot CLI (`_client_call`). It assumes the private `--store` directory (`mosaic.sqlite3`, `-wal`, `-shm`) is protected by OS file permissions from untrusted agent processes.
   - **Unsupported Threat:** If an AI agent is given an unrestricted host shell tool (`bash` / `powershell`) running under the same OS user account (`Admin`) as the Mosaic store without container/sandbox filesystem isolation, the agent could bypass MCP entirely and run `sqlite3 mosaic.sqlite3 "SELECT private_actual FROM ticket;"`.
2. **Secret-Aware Public Agents (Covert Signaling)**:
   - Public agents (`BOOKER`, `BILLER`, `READER`) must never be given the private customer identity in their prompt or context.
   - **Unsupported Threat:** If `BOOKER` already knows the caller is `A`, `BOOKER` can signal `A`'s identity to `BILLER` or an external observer through *whether* or *when* it calls `book_service` or how many times it calls `read_board`.
3. **Physical and Timing Side Channels (`§02`)**:
   - `observer.py` verifies exact byte equality of JSON-RPC messages, status codes, event sequences, and process exit codes.
   - **Unsupported Threat:** Wall-clock request timing, CPU cache contention, and OS process scheduling jitter are not padded or equalized across worlds.
4. **Logical vs. Wall-Clock Due Dispatcher (`D09`, `U06`)**:
   - The `continuation` table guarantees that a pending billing obligation is durably recorded before `book_service` returns `OK`, and `advance` / `recover` settles it idempotently once. However, Mosaic v1 does not include a background OS service or timer daemon; the host supervisor must invoke `advance` or `recover` at the logical due barrier.
5. **Bounded Exhaustive Enumeration Scale ($n \le 12, m \le 4,096$) (`U07`)**:
   - `planner.py` (`A05`–`A08`) and `checker.py` (`A10`) enumerate all $m = \prod_{w \in W} |A(w)| \le 4,096$ candidate mappings exhaustively (~0.7s end-to-end at $m=4,096$). Rosters with $> 12$ customers or $> 4,096$ combinations are rejected with `INVALID` or `UNKNOWN (LIMIT)` until a CP-SAT / MILP backend (`MC04`) is integrated.

---

## 3. Competition & Submission Risks (`U10`, `U12`)

1. **Unrecorded Video Artifact (`W35`)**:
   - While `demo/mosaic/replay.py --pretty`, `storyboard.md`, and `captions.vtt` are complete and verified (`T69, T80`), a human operator still needs to record the ≤ 175-second video screen capture before final hackathon submission.
2. **Repository Eligibility & Clean Target Packaging (`U10`)**:
   - Mosaic resides inside the larger `frontier_hackathon` (`GitRekt` / `ToolShield 0.4.0`) workspace. Although `toolshield/mosaic/`, `evaluation/mosaic/`, `tests/mosaic/`, and `demo/mosaic/` have zero runtime imports from pre-existing `toolshield` modules, if competition rules require a standalone repository containing *only* newly authored hackathon code, those four directories (plus `docs/mosaic/` and `evidence/mosaic/`) should be exported to a clean standalone Git repository prior to submission.
