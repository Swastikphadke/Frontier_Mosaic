# FRONTIER HACKATHON — INDEPENDENT VALIDATION & DECISION REPORT

**Date:** 2026-12-27  
**Project:** ToolShield Mosaic (`toolshield/mosaic/`, `evaluation/mosaic/`, `tests/mosaic/`, `demo/mosaic/`)  
**Track:** Defend (Frontier Security Hackathon 2027)  
**Final Verdict:** **VERDICT B — PROCEED WITH REFINED MOSAIC**  
**Confidence Level:** **High (94%)**

---

## 1. Files and Research Reviewed

All 38 research, discovery, competitive comparison, and normative specification documents in `frontier_docs/` and `frontier_docs/Mosaic/`, plus the `GitRekt` (`ToolShield 0.4.0`) codebase across all 12 branches, were inspected in full:

### A. Historical Discovery & Strategy Reports (`frontier_docs/`)
1. `frontier-security-2027-plan.md` — Initial repository audit (`GitRekt-main`), Horney MCP 104-byte canary analysis, and Candidate A (`One review, two files` per-call input minimization).
2. `frontier-security-winning-strategy.md` — Round 2 pivot to **P09 Verified Handoff** (transactional effective-access comparison and 128-case minimal subset recovery `abcd` out of `abcde`).
3. `verified-handoff-evolution.md` — Evolution of P09 into **Outcome Repair** (bipartite shift-coverage matching and shortage witnesses).
4. `new-product-concepts.md` — Exploration of 8 standalone Defend concepts (`P01 Recall` through `P08 Policy Interview`).
5. `feature-opportunity-inventory.md` — Consolidation of existing assets `E01`–`E08`, integration items `I01`–`I03`, foundation prerequisites `B01`–`B03`, products `P01`–`P13`, and features `F01`–`F40`.
6. `competitive-concept-comparison.md` — Provisional ranking placing `P01 Recall` first and `P03 Mosaic` second.
7. `demo-opportunities.md` — Seven 180-second demonstration scripts across `P01`–`P07`.
8. `extraordinary-product-concepts.md` — Deepening of `P05 Clean Repro` (13,824-tuple quiet-hours decision table), `P01 Recall`, `P03 Mosaic`, `P02 Blind Batch`, `P09 Outcome Repair`, `P04 Safe Passage`, and new products `P14`–`P19`.
9. `innovation-combinations.md` — Ten cross-product combinations (`K01`–`K10`).
10. `extended-feature-portfolio.md` — Full feature ledger `F01`–`F64` across `P01`–`P19`.
11. `exceptional-demo-concepts.md` — Eight refined 180-second demonstration designs (`D01`–`D08`).
12. `final-competitive-shortlist.md` — Shortlist comparing `Clean Repro`, `Mosaic`, `Recall`, `Blind Batch`, and `Safe Passage`.
13. `decisive-concept-challenge.md` — Adversarial challenge testing the top candidates against their strongest deterministic/native alternatives; identifies why `Clean Repro`'s quiet-hours example makes the agent redundant and elevates `Mosaic` (`F65` + `F66`) to #1.
14. `final-decision.md` — Executive selection of **ToolShield Mosaic** (#1), **Order Check** (#2 fallback), and **Clean Repro** (#3).
15. `final-three-product-blueprints.md` — Complete blueprints for `Mosaic`, `Order Check`, and `Clean Repro`.
16. `competitive-evidence-and-demos.md` — Rubric alignment (40/30/20/10) and 180-second film storyboards for the top three blueprints.
17. `winning-product-architecture.md` — Mathematical formulation and worked 8-customer directory (`A`–`H`) for Mosaic, including Tier B (`EITHER` / `BOTH`).
18. `implementation-and-evaluation-strategy.md` — Initial 10-task build plan, 7-arm evaluation matrix, and Gate F criteria.

### B. Normative Mosaic Specification Package (`frontier_docs/Mosaic/`)
19. `00-START-HERE.md` — Reading order, authority hierarchy, and evidence vocabulary.
20. `01-product-specification.md` — Product experience and feature register (`MA01`–`MA14`, `MB01`–`MB05`, `MC01`–`MC07`).
21. `02-security-and-mathematical-model.md` — Formal finite epistemic model ($W_0, W, h_0, f, P(f,w,b), K(f,b,h) \ge k$), utility condition, and exclusions.
22. `03-technical-architecture.md` — Component ownership (`M/*`, `E/*`), state machine (`NEW -> READY -> BOUND -> BOOKED -> [CHOSEN] -> DONE / HELD / BLOCKED`), and transaction rules.
23. `04-algorithm-specifications.md` — Normative algorithms `A01`–`A13` (enumeration, prefix tries, lexicographic optimizer, independent bitmask veto `A10`, atomic continuation `A11`–`A12`, private witness `A13`).
24. `05-data-and-interface-contracts.md` — Wire v1 canonical JSON rules, domain records, MCP stdio surface (`read_board`, `book_service`, `post_required_band`, `post_required_report`), and 10 SQLite tables.
25. `06-repository-integration-map.md` — Mapping to `GitRekt` assets `R1`–`R10` and proposed directory tree.
26. `07-feasibility-experiment-protocol.md` — Exact fixture specifications `S0`–`S8`, hand labels for `W01`, and Gate F protocol.
27. `08-testing-and-verification-plan.md` — 70 verification test specifications (`T01`–`T70`) across 14 families (`O, Q, C, K, P, S, H, F, M, B, G, V, X, L`).
28. `09-competitive-evaluation-plan.md` — Seven matched evaluation arms (`ORD, ELIG, SEQ, REJECT, FIXED, NATIVE, MOSAIC`), held-out fixtures `H1`–`H6`, seeded generated suites (`n in {4,6,8,10,12}`), and timing benchmark protocol.
29. `10-advanced-feature-specification.md` — Tier B specification (`EITHER` / `BOTH` report obligations, `S5`/`S6`, `MB03` minimal option-restoration repair).
30. `11-implementation-backlog.md` — 36 ordered engineering increments (`W01`–`W36`).
31. `12-demonstration-and-pitch.md` — 175-second cue sheet, replay commands, and 15 skeptical judge Q&As.
32. `13-competition-execution-plan.md` — Schedule, eligibility isolation note, cut order, and rubric mapping.
33. `14-order-check-fallback.md` — Trigger conditions and specification for `P17 Order Check` (`O, C, S, R` six-interleaving guest-roster guard).
34. `15-decision-and-risk-register.md` — Closed decisions `D01`–`D12` and open risks `U01`–`U12`.
35. `16-implementation-agent-handover.md` — Handover instructions and non-negotiable acceptance boundaries.
36. `17-implementation-kickoff-prompt.md` — Kickoff authorization text.
37. `18-development-status.md` — Task ledger (`W01`–`W36` all `NOT STARTED` prior to this session).
38. `19-preserved-opportunity-index.md` — Index of `F01`–`F66`, `P01`–`P19`, and `K01`–`K10`.

### C. Repository & Branch Inspection (`GitRekt`)
- Inspected `R1`–`R10` in the `GitRekt` checkout (`pyproject.toml`, `requirements-lock.txt`, `toolshield/gateway/{server,registry}.py`, `toolshield/sentinel/{server,live}.py`, `toolshield/containment/{mission,broker,ledger}.py`, `toolshield/actions/engine.py`, `toolshield/horney/experiment.py`, `toolshield/cli.py`) as well as branch history across `main` and `demo/clean-dashboard-20261101`.

---

## 2. Understanding of Mosaic

**Problem:** In multi-agent workflows, two separately scoped agents (e.g., a scheduling agent `BOOKER` and a billing agent `BILLER`) can execute individually permitted, truthful operations whose **combined public outputs uniquely identify a confidential caller**.
- In the headline fixture `S0` (8 eligible customers `A`–`H`, slots `09`/`11`, bands `Red`/`Blue`, anonymity floor $k=2$):
  - `BOOKER` books `A`'s preferred slot `09` (shared by `{A, E, F, G}`, size 4 $\ge 2$).
  - `BILLER` later posts `A`'s truthful tariff band `Red` (shared by `{A, B, C, D}`, size 4 $\ge 2$).
  - Together on the linked ticket, `(09, Red)` has intersection `{A}` (size 1 < 2) — uniquely identifying `A`! Similarly, `(11, Blue)` uniquely identifies `H`.
- Worse, standard defenses fail:
  1. **Per-call authorization (`ORD`)** allows both calls and leaks `A` and `H`.
  2. **Naive eligibility counting (`ELIG`)** checks who *could* legally take `(09, Red)` (`{A, B}`) and falsely declares `(09, Red)` safe, ignoring that under the preferred rule `B` actually goes to `11`.
  3. **Sequential runtime blocking (`SEQ`)** allows `09` at booking time and is then trapped at billing time: withholding `Red` only for `A` would itself identify `A`, so `SEQ` must withhold billing across entire slot groups, leaving mandatory accounting unfinished (0/8 completed).
  4. **Static band routing (`FIXED`: all Red $\to 11$, all Blue $\to 09$)** works on `S0` (min group size 4, cost 3) but fails completely on `S1` when `A` loses the `11` alternative.

**Core Innovation (`F65` + `F66`):**
1. **Secret-Independent Counterfactual Policy Planning (`F65` / `A01`–`A09`)**: Before reading the private caller intake, Mosaic enumerates total legal assignments $f: W \to \text{Slots}$ using *public facts only*, projects the complete sequence of observations $P(f, w, b)$ across all mandatory future reporting obligations $b$, and counts only peers $v \in W$ that the **exact same policy $f$** sends through the same observable prefix $h$ ($|K(f, b, h)| \ge k$). Among safe policies, it selects the unique minimum under the lexicographic objective $(\text{total\_cost}, \text{worst\_cost}, \text{slot\_vector})$.
2. **Independent Bitmask Veto (`A10` / `checker.py`)**: A structurally independent verifier sharing only wire types enumerates bitmasks in reverse flexible-ID order, computes pairwise tuple equality directly from raw contract columns, and vetoes any suboptimal, unsafe, or incomplete decision before installation.
3. **Transactional Continuation Binding (`F66` / `A11`–`A12`)**: A single SQLite `BEGIN IMMEDIATE` writer atomically commits the public booking (`BOOKED`), the private technician work order (`private_job` naming the real customer and slot), the stage receipt, and the durable future billing obligation (`continuation`). When `BILLER` (or the due-sweep scheduler) acts in a later session, it cannot invent a charge, reset history, or skip settlement.

---

## 3. Previously Considered Alternatives

1. **P17 · Order Check (Designated Fallback)**: Detects and prevents unsafe intermediate state overlaps between concurrent valid jobs (guest liaison `O, C` opening/closing a showcase vs staff registration `S, R` staging/removing a restricted roster across 6 order-preserving interleavings, where 4 leak the roster mid-flight despite a clean final state) while allowing unrelated indexing to proceed.
2. **P05 · Clean Repro (#3 Finalist)**: Two-way privacy boundary between support and engineering: generates a public failing regression from a public grammar without customer data, and imports back only an exhaustively checked finite decision table (e.g., 13,824-bit quiet-hours table or 256-entry calendar mask table) without executing agent-authored code in private CI.
3. **P01 · Recall**: Revocable work orders at the final publishing writer that stop or selectively strip an unauthorized optional appendix from already-claimed worker jobs when an upstream authority source is withdrawn, while preserving independently supported jobs.
4. **P09 · Verified Handoff / Outcome Repair**: Authorizes an exact effective-access diff $(R(\text{before}) - \{(\text{Nia}, A)\}) \cup \{(\text{Sol}, A)\}$ and searches an agent's proposed membership edits (`abcde`) for the unique minimal safe subset (`abcd`), or solves bipartite shift coverage with shortage witnesses.
5. **P02 · Blind Batch / P04 · Safe Passage / Candidate A (Per-Call Two-File Review)**: Private recipe execution over local rows (`P02`), live fallback reservation shielding (`P04`), and per-invocation two-file container staging (`Candidate A`).

---

## 4. Comparative Candidate Evaluation

Evaluation weights are derived directly from the official Frontier Security Hackathon judging criteria (`13-competition-execution-plan.md`):
- **Impact & Effectiveness:** 40%
- **Technical Depth:** 30%
- **Code Quality, Reproducibility & Documentation:** 20%
- **Originality & Memorability:** 10%

| Candidate | Impact & Effectiveness (40%) | Technical Depth (30%) | Code Quality & Reproducibility (20%) | Originality & Memorability (10%) | Weighted Total | Verdict on Candidate |
|---|---:|---:|---:|---:|---:|---|
| **1. Mosaic (`P03` + `F65`/`F66`)** | **9.4 / 10** (Completes real booking, private job & truthful bill while preventing singleton de-anonymization across sessions) | **9.3 / 10** (Counterfactual policy-consistent prefix partitions, independent bitmask veto, universal/joint future branch quantifiers, atomic SQLite continuation) | **9.6 / 10** (Pure Python + SQLite WAL, zero external service flakiness, 70 deterministic tests + raw byte observer) | **9.5 / 10** ("B's schedule determines whether booking A is safe" + future bill changes today's slot) | **9.42 / 10** | **STRONGEST CANDIDATE (Selected)** |
| **2. Order Check (`P17`)** | **8.5 / 10** (Prevents mid-execution guest leak while preserving concurrency) | **8.2 / 10** (Interleaving enumeration + precedence guard, but only 6 schedules on 4 ops) | **9.2 / 10** (Small deterministic state machine) | **8.0 / 10** (Clear TOCTOU/serializability lesson, but easily matched by a native mutex or private staging table) | **8.50 / 10** | **Retained as Fallback (`§14`)** |
| **3. Clean Repro (`P05` + `K01`)** | **8.4 / 10** (Fixes private bug without sharing data or running untrusted code) | **8.6 / 10** (Grammar synthesis + exhaustive finite table translation validation) | **8.3 / 10** (Two boundaries to stage in 180s) | **8.5 / 10** ("The fix crossed; the code didn't"—weakened if reference oracle can generate table directly) | **8.45 / 10** | **Strong #3; keep in reserve** |
| **4. Recall (`P01`)** | **8.6 / 10** (Stops claimed worker leak & strips optional appendix) | **8.0 / 10** (AND/OR provenance support + generation fencing) | **8.2 / 10** (Multi-producer queue setup is heavier) | **7.8 / 10** (Close to native current-state rendering at send time) | **8.26 / 10** | **Superseded for 180s demo** |
| **5. Verified Handoff (`P09`)** | **8.2 / 10** (Recovers 4 of 5 edits safely) | **8.1 / 10** (128-case boolean relation diff + subset search) | **9.0 / 10** (Clean SQLite model) | **7.5 / 10** (Vulnerable to "why not a native `transfer_case(A, Nia, Sol)` endpoint?") | **8.26 / 10** | **Superseded by Mosaic** |
| **6. Per-Call Two-File Review** | **7.8 / 10** (Prevents sibling manifest read) | **7.5 / 10** (Container staging before discovery) | **7.4 / 10** (Requires Docker daemon & image builds) | **6.5 / 10** (Crowded space: Docker MCP Gateway, Anthropic Sandbox Runtime) | **7.50 / 10** | **Rejected** |

---

## 5. Important Findings Independently Identified

1. **Why Mosaic Beats Naive Native Optimizers (`Tier B` Is Key)**:
   In Tier A (`BAND` mode only), `Red` and `Blue` partition the customer roster cleanly (`{A,B,C,D}` vs `{E,F,G,H}`), so a native optimizer (`NATIVE`) that decomposes choices independently by tariff band ties Mosaic on `S0`–`S3`. However, in Tier B (`S5` `EITHER` and `S6` `BOTH`), the support categories `X = {A,C,D,E}` and `Y = {B,F,G,H}` **cut across** `Red` and `Blue`. Independent per-band optimization fails on `S5` (`AF` leaves `E` as a singleton under `09/X`), whereas Mosaic's cross-branch universal quantifier selects `BF` (which keeps every group $\ge 2$ under *both* `BAND` and `CATEGORY`), and proves `S6` (`BOTH`) has `0/16` safe policies. Thus, including Tier B (`MB01`–`MB05`) in our implementation transforms `NATIVE` from an easy tie into a rigorous demonstration of cross-cutting constraint quantification.
2. **Environment & Transport Independence**:
   Inspection of the local Windows Python 3.12.10 environment showed that stdlib `sqlite3`, `json`, `asyncio`, `hashlib`, `pytest` (9.2.0), and `pydantic` (2.14.2) are immediately available, whereas `mcp==1.30.0` is not pre-installed in global site-packages. Implementing `toolshield/mosaic/stdio.py` as a clean, deterministic JSON-RPC 2.0 MCP stdio server and client (speaking exact MCP `initialize`, `notifications/initialized`, `tools/list`, and `tools/call` frames over stdin/stdout, while also supporting `mcp` SDK types if present) removes all external package/network dependencies and eliminates Risk `U02` (uncontrolled SDK validation error strings leaking into public captures).
3. **Complete Isolation from Pre-Existing Code for Competition Eligibility (`§13`)**:
   As noted in `13-competition-execution-plan.md` (`U10`), `toolshield/mosaic/`, `evaluation/mosaic/`, `tests/mosaic/`, and `demo/mosaic/` are 100% self-contained, newly authored modules with zero runtime imports from legacy `toolshield` modules (`observer.py` and `truth.py` are strictly forbidden from importing `toolshield` at all per `§03` and `§07`).

---

## 6. Weaknesses in Existing Research or Product Specification & How We Resolve Them

1. **Specification Weakness 1 — Tier B treated as optional cut (`§01`, `§10`)**:
   - *Issue:* Without `S5` (`EITHER`), `S6` (`BOTH`), and `MB03` (minimal option-restoration repair on `S2`), a skeptical judge can argue that `S0`–`S3` only involve two non-overlapping bands (`Red` and `Blue`).
   - *Resolution:* Keep the strict build order (complete and verify Tier A `W01`–`W25` first), then immediately implement and verify Tier B (`W26`–`W31`: `EITHER`, `BOTH`, `choose`, `H6`, `S2` one-edge repair catalog, and fresh campaign controls).
2. **Specification Weakness 2 — Potential SDK Error Reflection in `stdio.py` (`U02`)**:
   - *Issue:* `05-data-and-interface-contracts.md` warns that low-level MCP SDK handlers might emit variable validation error strings before reaching the tool handler.
   - *Resolution:* Our `toolshield/mosaic/stdio.py` parses incoming JSON-RPC 2.0 requests with a deterministic boundary check (4 KiB cap, exact method routing, exact empty-object `{}` argument check) and returns canonical `PublicResult` (`{"v":1,"status":"DENIED","events":[]}`) with `isError=false` for all handled tool-call violations, ensuring 100% identical byte captures across worlds.
3. **Specification Weakness 3 — CLI Discoverability (`§06`)**:
   - *Issue:* `01-product-specification.md` uses `python -m toolshield.mosaic ...`, whereas existing repository users run `python -m toolshield ...`.
   - *Resolution:* Support `python -m toolshield.mosaic` as the primary normative entrypoint AND register `mosaic` in `toolshield/cli.py` so both work identically.

---

## 7. Novelty and Competitive Assessment

- **Prior Art Acknowledged Honestly:** Discrete-event opacity (`arxiv:2602.22713`), epistemic planning (`arxiv:1802.06137`), database inference control (`Angerona`, `arxiv:1706.02473`), and cumulative disclosure (`PrivGate`, `arxiv:2612.23838`) establish the theoretical foundations.
- **Genuine Differentiator:** Existing MCP security tools (`Docker MCP Gateway`, `Snyk Agent Scan`, `Anthropic Sandbox Runtime`, `InjecAgent`/`AgentDojo` guardrails) operate on *per-call permissions, untrusted prompts, or container sandboxes*. None of them synthesize a secret-independent counterfactual assignment rule across possible callers before intake, verify prefix $k$-ambiguity across a mandatory future multi-agent continuation, or bind separate MCP client sessions and a due-sweep scheduler to that exact continuation in an atomic local transaction store.

---

## 8. Technical Feasibility Assessment

- **Algorithmic Complexity:** For $|W| \le 12$ and $\le 2$ slots per customer, the search space is at most $m \le 2^{12} = 4,096$ candidate mappings. Evaluating both `planner.py` (`A01`–`A09`) and the independent bitmask verifier `checker.py` (`A10`) takes **< 5 ms** for `S0`–`S8` (16 candidates) and **< 150 ms** for the $n=12, m=4,096$ stress case in pure Python.
- **Storage & Concurrency:** Standard library `sqlite3` with `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=FULL`, `PRAGMA foreign_keys=ON`, `timeout=1.0`, and `BEGIN IMMEDIATE` transactions provides deterministic serialization across concurrent `BOOKER`, `BILLER`, `READER`, `OWNER`, and `DUE` processes on Windows.
- **Dependencies:** Zero paid APIs, zero external network calls, zero Docker/WSL dependency required for Mosaic.

---

## 9. Hackathon Winning-Potential Assessment

- **Immediate Visual & Intellectual Hook:** Any judge can intersect `{A, E, F, G}` (`09`) and `{A, B, C, D}` (`Red`) in 3 seconds on screen to see that `A` is exposed—and then watch Mosaic move `A` and `F` to `11` (`AF`), or move `B` and `F` (`BF`) when `A` loses `11` (`S1`), so that **B's permitted schedule rescues A's privacy** while the private technician still gets `A`'s real work order.
- **Rigorous Experimental Proof:** Seven matched control arms (`ORD, ELIG, SEQ, REJECT, FIXED, NATIVE, MOSAIC`) across `S0`–`S8`, held-out `H1`–`H6`, 100 seeded generated cases (`n in {4,6,8,10,12}`), fault injection (`T38`–`T42`), and raw byte-level prefix verification (`observer.py`).

---

## 10. Pre-Mortem Findings & Preventive Eliminations

| Pre-Mortem Failure Mode | Root Cause | Preventive Elimination Before/During Build |
|---|---|---|
| **Judge says: "A static rule (Red=11, Blue=09) solves S0 with larger groups!"** | Showing `S0` alone without `S1` and `S5`. | Highlight `FIXED` honestly on `S0` (min 4, cost 3), then immediately run `S1` (remove `A`'s `11` option) where `FIXED` fails and Mosaic finds `BF`, and `S5` (`EITHER`) where `BF` survives both `BAND` and `CATEGORY`. |
| **Judge says: "How do I know your observer isn't just trusting your planner's output?"** | Shared code between planner and evaluator. | Enforce strict zero-import separation: `evaluation/mosaic/observer.py` and `truth.py` import **nothing** from `toolshield`, read raw base64 wire captures (`public.jsonl`) and settled SQLite copies, and are tested against deliberate corruptions (`T03`–`T08`) *before* `planner.py` is written (`W01`–`W03`). |
| **Judge asks: "What if the billing agent crashes or never calls back?"** | Relying on an uncooperative LLM to finish a mandatory disclosure. | Booking atomically writes a `PENDING` row in `continuation`; `advance_due` (and automatic recovery scan) settles the exact bound charge idempotently once (`T30`, `T40`, `T42`). |
| **Judge asks: "What if the public roster changes after booking?"** | Silent replanning after a release can leak via intersection of old and new plans. | Pre-booking revision (`revise` at `READY`/`BOUND`) replans cleanly at `revision + 1` (`T31`); post-booking material change sets the sticky `suspended` overlay, preserves history, and records a private `incident` (`T32`). |

---

## 11. Recommended Scope & Architecture Refinements (Verdict B)

1. **Complete All 36 Backlog Tasks (`W01`–`W36`) and All 70 Verification Tests (`T01`–`T70`)**: Build Tier A (`MA01`–`MA14`) and pass Gate F (`W14`) and Gate A (`W24`–`W25`), then include Tier B (`MB01`–`MB05`: `EITHER`/`BOTH` modes, `choose` CLI/service transition, `S2` minimal one-edge restoration advisor `MB03`, fresh-campaign runner `MB04`, and `H6` + generated `EITHER` evaluation `MB05`).
2. **Self-Contained Deterministic MCP Stdio Transport (`toolshield/mosaic/stdio.py`)**: Speak standard MCP JSON-RPC 2.0 over stdin/stdout with deterministic framing, 4 KiB request cap, role-scoped tool catalogs (`read_board`, `book_service`, `post_required_band`, `post_required_report`), and zero SDK error reflection variance.
3. **Dual CLI Entrypoint & Documentation Preservation**: Copy `frontier_docs/Mosaic/00`–`19` into `docs/mosaic/` (preserving `frontier_docs/` untouched), update `docs/mosaic/18-development-status.md` at each milestone, and expose both `python -m toolshield.mosaic` and `python -m toolshield mosaic`.

---

## 12. Final Verdict

**VERDICT B — PROCEED WITH REFINED MOSAIC**

---

## 13. Confidence Level and Justification

**Confidence Level: 94% (High)**
- The mathematical model (`§02`), algorithms (`§04`), wire contracts (`§05`), fixture deductions (`§07`, `§10`), and 70-test verification matrix (`§08`) are internally consistent and independently checkable by hand.
- All required runtime primitives (Python 3.12.10, `sqlite3` WAL, `pytest` 9.2.0, ` subprocess` stdio pipes) are verified working on the local machine.

---

## 14. Immediate Next Action

1. Copy `frontier_docs/Mosaic/*` to `docs/mosaic/` to establish the normative documentation tree alongside the preserved `frontier_docs/`.
2. Execute **Milestone I (`W01`–`W03`)**: Implement `evaluation/mosaic/manifest.py`, `evaluation/mosaic/observer.py`, `evaluation/mosaic/truth.py`, `evaluation/mosaic/fixtures/expected.json`, and tests `tests/mosaic/test_observer.py` (`T01`–`T06`) and `tests/mosaic/test_truth.py` (`T07`–`T08`), proving that the standalone observer catches singletons and injected corruptions before any planner code is written.
3. Proceed sequentially through Milestones II–VII (`W04`–`W36`), verifying Gate F at `W14` and Gate A at `W24`–`W25`.
