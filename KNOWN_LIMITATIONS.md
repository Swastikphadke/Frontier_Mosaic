# Known Limitations & Claim Boundaries — ToolShield Mosaic

This document records the explicit mathematical, architectural, and operational boundaries of **ToolShield Mosaic** (`v1`), consistent with `docs/mosaic/02-security-and-mathematical-model.md` and `docs/mosaic/15-decision-and-risk-register.md`.

## 1. Security & Mathematical Scope Limits

1. **Logical Support Size ($|K(f, b, h)| \ge k$), Not Differential Privacy:**
   - Mosaic enforces that every reachable public observation prefix $h$ under the chosen deterministic policy $f$ is consistent with at least $k$ distinct identities in the surviving prior cohort $W$.
   - It makes no probabilistic posterior claim under skewed prior distributions (e.g., if an external observer already believes Customer A is 99% likely to call, a 2-person anonymity set `{A, B}` does not equalize their posterior probabilities).
2. **Declared Public Prior & Honest Roster Requirement (`U01`):**
   - The guarantee is relative to the declared public directory $W_0$ and prior cohort label $h_0$. If an observer possesses unmodeled auxiliary knowledge outside $h_0$, or if artificial "decoy" rows that could never genuinely call are added to $W_0$, real-world ambiguity is weaker than the modeled count.
3. **Secret-Unaware Public Agents:**
   - Public agent sessions (`BOOKER`, `BILLER`, `READER`) must not receive the customer's private conversation or identity in their prompt. An agent that already knows the caller could signal it through whether or when it calls a tool. Private customer identity enters only through the trusted `bind` channel (`Intake`).
4. **No Collusion Between Private Technician and Public Audience:**
   - `BOOKER`, `BILLER`, and `READER` are modeled as a single maximally pooling audience $U$. The private technician (`TECH1`) receives the real work order (`private_job`) and must not pool information with $U$.
5. **Single-Ticket Campaign Model in v1 (`MC05`):**
   - Each private SQLite store manages one service ticket in one frozen scenario. Linkable cross-ticket histories across many sequential tickets from the same roster are excluded from v1.

## 2. Systems & Side-Channel Limits

1. **Application-Layer Transcripts vs. Physical Side Channels:**
   - The standalone observer (`evaluation/mosaic/observer.py`) verifies exact byte equality of JSON-RPC / CLI payloads, status codes, event sequences, and termination markers.
   - Sub-millisecond wall-clock timing variations, CPU cache side channels, and OS process scheduling jitter are outside the v1 guarantee.
2. **Same-User Host Trust Boundary (`U04`):**
   - The SQLite database (`mosaic.sqlite3`) and WAL files must reside in an operator-owned private directory inaccessible to untrusted agent shells. Without OS-level user/container separation, the boundary applies to untrusted tool requests over bound stdio/CLI channels, not an agent with unrestricted host filesystem access.
3. **Logical Due Barrier (`D09`, `U06`):**
   - The mandatory continuation obligation (`continuation` table) is settled either by the returning `BILLER` client or by the trusted `advance` due sweep (`advance_due`). There is no background wall-clock daemon in v1; the supervisor or operator invokes `advance` at the logical barrier or on recovery.
4. **Post-Release Fact Changes Cannot Undo Prior Disclosures (`D08`, `U06`):**
   - If public slot availability changes *before* `BOOK`, `revise` replans cleanly at `revision + 1` and revokes old session bindings.
   - If a material change occurs *after* `BOOK` has already published a slot, old observations cannot be erased. Mosaic sets the sticky `suspended` flag, blocks further mutations with `HELD`, preserves committed history, and records a private `incident` showing the exposed prefix length and pending obligation.

## 3. Domain Scale & Native Optimizer Parity (`U07`, `U08`)

1. **Bounded Enumeration Domain ($n \le 12, m \le 4,096$):**
   - `planner.py` (`A05`–`A08`) and `checker.py` (`A10`) use exact exhaustive enumeration capped at $2 \le n \le 12$ customers and $m \le 4,096$ candidate mappings (median selection + check latency is ~0.3 ms for $m=16$ and ~45 ms for $m=4,096$). Scenarios exceeding `MAX_CANDIDATE_MAPPINGS` return `UNKNOWN` (`LIMIT`) and refuse admission rather than guessing.
2. **Native Optimizer Parity (`NATIVE` Arm):**
   - On supported finite contracts, a bespoke application-specific optimizer (`evaluation/mosaic/native.py`) ties Mosaic on the selected optimal mapping and cost. Mosaic's added engineering value is the reusable separation between secret-independent public planning, an independent bitmask veto, role-bound MCP stdio enforcement across separate client sessions, durable due-settlement recovery, and raw byte-level prefix auditing.
