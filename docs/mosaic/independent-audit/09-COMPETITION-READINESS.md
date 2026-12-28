# 09 · Product and Competition Readiness Review (Skeptical Judge Evaluation)

We evaluate ToolShield Mosaic from the perspective of a skeptical, technically knowledgeable Frontier Security Hackathon judge across the 12 mandatory review questions.

---

## 1. What Functionality Genuinely Works Today?

1. **Exhaustive Counterfactual Policy Planning (`toolshield/mosaic/planner.py`)**: Pure public-input synthesis (`A01`–`A09`, `A13`) across `BAND`, `NONE`, `EITHER` (universal branch quantification), and `BOTH` (joint attribute quantification) with lexicographic cost minimization $(\text{total}, \text{worst}, \text{slot\_vector})$, negative certification (`PRIOR` vs `NO_POLICY` vs `LIMIT`), and private failure witness generation.
2. **Independent Bitmask Veto (`toolshield/mosaic/checker.py`)**: Zero-shared-helper bitmask enumeration (`A10`) in reverse flexible-ID order that independently validates candidate counts, optimality, branch coverage, and failure witnesses (`T13`–`T15, T72`–`T74`).
3. **Transactional SQLite WAL Enforcement (`toolshield/mosaic/store.py`, `service.py`)**: 10-table SQLite WAL store (`PRAGMA synchronous=FULL`) with atomic `BEGIN IMMEDIATE` transitions (`prepare, bind, apply, select_report, advance_due, recover, revise, private_job`), full-stage integrity verification (`_verify_store_consistency`), pre-release replanning, post-release suspension, and concurrent writer serialization (`T21`–`T42, T71, T75, T76, T81`).
4. **Standardized Role-Bound MCP Stdio Transport (`toolshield/mosaic/stdio.py`, `host.py`)**: Real OS subprocess MCP stdio servers (`_stdio_server`) and clients (`StdioRoleClient`) supporting `initialize` (with version negotiation and null-field tolerance), `notifications/initialized`, `ping`, `tools/list`, and zero-argument `tools/call` (`T43`–`T48, T77`).
5. **Owner Inspector & Minimal Option-Restoration Advisor (`toolshield/mosaic/inspect.py`)**: Reconciles store state and searches an approved option catalog on a deep copy to find minimal cardinality repairs (`A:11 -> AF` or `B:09 -> BF` on `S2`, `T66`).
6. **Standalone Raw Wire Observer & Truth Auditor (`evaluation/mosaic/observer.py`, `truth.py`, `compare.py`)**: Zero-import raw base64 prefix trie verifier and read-only SQLite truth auditor, backed by 5 persisted evaluation suites (`evidence/mosaic/`) and 84 passing pytest cases.

---

## 2. What Functionality Remains Simulated?

1. **No Live LLM Agent Loop in the Default Replay**: In `evaluation/mosaic/run.py` and `demo/mosaic/replay.py`, the public stimuli (`read_board`, `book_service`, `post_required_band`) are issued by deterministic test drivers (`StdioRoleClient` / `invoke_pilot_client`) following the fixed stimulus schedule in `manifest.py` rather than an live LLM reasoning loop. (Note: Because the MCP tools take zero arguments `{}` and expose only 1–2 tools per role, an LLM agent connected to `_stdio_server` has no degrees of freedom in tool arguments—only whether and when it calls the tool.)
2. **Synthetic Service Desk Domain**: The appointments, technician work orders (`private_job`), and accounting rows (`accounting`) are local SQLite tables rather than integrations with an external calendar API (e.g., Google Calendar) or payment processor (e.g., Stripe).
3. **Simulated Control-Arm Installation in `evaluation/mosaic/run.py`**: To run the unsafe/myopic baselines (`ORD, ELIG, SEQ, REJECT, FIXED`) through the same SQLite writer for comparison, `run.py` passes a synthetic `check={"verdict":"PASS"}` to `svc.prepare()` in isolated evaluation stores.

---

## 3. What Security Properties Are Actually Established?

- **Established by mathematical & empirical proof (within model assumptions)**:
  - For any supported contract ($2 \le n \le 12, m \le 4,096$), no policy is installed unless every reachable public prefix $h$ across all required future branches has at least $k$ distinct possible callers in $W$ under that policy.
  - Across separate MCP client sessions (`BOOKER`, `BILLER`, `READER`), public responses are byte-for-byte identical across all callers in the same equivalence class.
  - No public agent can override a slot, forge a billing band, inject a customer name, read `private_job`, or cause double settlement.
  - Database tampering or post-booking constraint changes fail closed (`UNAVAILABLE` / `HELD`) without leaking private state.

---

## 4. What Assumptions Remain Unverifiable by Software Alone?

- That the operator-supplied public roster $W_0$ and prior cohort $h_0$ accurately reflect the external adversary's prior beliefs (`U01`).
- That the external adversary does not have skewed prior probabilities or out-of-band side information (`§02`).
- That the private technician (`TECH1`) does not collude with the public scheduling/billing audience $U$.
- That the host environment prevents public agents from reading `mosaic.sqlite3` directly via an unrestricted local shell (`U04`).

---

## 5. What Would a Technically Knowledgeable Judge Challenge?

| Likely Judge Challenge | Honest, Evidence-Backed Response |
|---|---|
| **1. "Isn't an 8-customer, 2-slot (`09`/`11`), 2-band (`Red`/`Blue`) domain a toy puzzle?"** | **Yes, the schema is deliberately small and fixed so judges can verify the intersection math in their heads in 10 seconds.** However, the problem structure—multi-agent composition where individually k-anonymous tool outputs intersect to a singleton, and where eligibility $\ne$ policy-consistent cover—is fundamental, and we verify the solver across 519 scenarios up to $n=12, m=4,096$. |
| **2. "Why not just use a constraint solver (`NATIVE`)? Doesn't `NATIVE` get the exact same schedules?"** | **Yes—and we prove that explicitly (`0` disagreements across 519 scenarios).** A constraint solver only computes a mapping dictionary. Mosaic provides the **independent bitmask veto (`checker.py`)**, the **transactional SQLite continuation binding across separate MCP sessions (`F66`)**, the **zero-argument role-scoped MCP server (`stdio.py`)**, **post-release revision suspension (`revise`)**, and the **raw byte observer (`observer.py`)**. |
| **3. "Why do the MCP tools take empty `{}` arguments? How does a real AI agent use a zero-argument tool?"** | In a confidential ticket workflow, if the public agent knows who called or chooses the slot/tariff in tool arguments, the agent itself becomes a covert channel. By binding the ticket and role at the host boundary and exposing zero-argument tools (`book_service({})`, `post_required_band({})`), the agent orchestrates *when* to execute the workflow stage while Mosaic's trusted service projects the exact pre-planned slot and truthful tariff from private state. |
| **4. "What happens if Customer A calls at 9:02 AM and nobody else calls that day? Doesn't the real world only have one ticket?"** | That is why Mosaic's model (`§02`) is **counterfactual over one ticket**: the public observer sees *one* ticket (`000...000`) with `BOOKED(11)` and `BAND(Red)`, and asks *"Which of the 8 customers in our directory could have triggered this ticket?"* Because `A, B, C, D` would all produce `11/Red` under the public policy `AF`, the observer cannot tell which of `{A, B, C, D}` called. |

---

## 6. Answers to Questions 6–12

- **Q6. Is the eight-customer demonstration overly artificial?**
  - As a **pedagogical 3-minute hackathon demo**, `S0 -> S1 -> S2 -> S5 -> S6` on 8 customers (`A`–`H`) is actually a major strength: a judge can visually verify `{A,E,F,G} ∩ {A,B,C,D} = {A}` on screen in seconds. However, as a **product schema**, hardcoding `ALLOWED_SLOTS = ("09", "11")`, `ALLOWED_BANDS = ("Red", "Blue")`, and single-letter IDs `A`–`Z` in `contracts.py` feels artificial if presented as a general-purpose framework without acknowledging the v1 domain schema.
- **Q7. Does the product generalize beyond its original fixture?**
  - Within its v1 schema ($n \in [2, 12]$, 2 slots, 2 bands, 2 categories, arbitrary priors and penalty costs), it generalizes completely across all **503 generated scenarios** and **6 held-out fixtures (`H1`–`H6`)**. Generalizing beyond 2 slots/bands/categories to arbitrary user-defined attribute schemas requires relaxing the enum constants in `contracts.py`.
- **Q8. Does Mosaic provide meaningful value beyond a native constraint solver?**
  - **Yes, at the systems and verification layer** (independent bitmask veto, atomic multi-session continuation binding, role-scoped MCP server, post-release revision safety, and raw byte-level prefix observer). **No, at the pure mathematical optimization layer**, where `NATIVE` ties 100%.
- **Q9. Is the MCP integration suitable for actual AI agents?**
  - After our Phase 5/7 fixes (`D07` / `T77`), `toolshield/mosaic/stdio.py` is 100% interoperable with standard MCP JSON-RPC 2.0 clients (`initialize`, `notifications/initialized`, `ping`, `tools/list`, `tools/call`) and is ready for any local MCP host (Claude Desktop, Cursor, or Python `mcp` SDK client).
- **Q10. Which improvements would most increase winning potential?**
  1. **Record the 175-second video (`W35`)** using `python -m demo.mosaic.replay --pretty` so judges see the three-panel side-by-side comparison (`PUBLIC ROSTER` | `PUBLIC AUDIENCE BOARD` | `INDEPENDENT OBSERVER & OWNER PRIVATE VIEW`) live.
  2. **Generalize `contracts.py` attribute enums in v1.1** (allowing arbitrary slot labels `[0-9A-Z_]{1,16}` and arbitrary report attribute values instead of only `09/11`, `Red/Blue`, `X/Y`) so a second operational workflow (e.g., incident triage + severity disclosure, or medical clinic intake + insurance tier) runs on the exact same engine.
- **Q11. Which features should be removed or simplified?**
  - Nothing in the implemented `W01`–`W34` slice is dead weight; every module is small, clean (150–500 lines of pure Python), and directly tested. Avoid adding `MC01`–`MC07` (coalition projections, CP-SAT, cross-ticket linkage) before the competition deadline.
- **Q12. What should the next implementation phase prioritize?**
  - See [10-NEXT-DEVELOPMENT-PHASE.md](file:///C:/Users/Admin/Desktop/frontier_hackathon/docs/mosaic/independent-audit/10-NEXT-DEVELOPMENT-PHASE.md) for the prioritized action plan.
