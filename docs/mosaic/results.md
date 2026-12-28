# ToolShield Mosaic — Measured Evaluation & Benchmark Results

**Date:** 2026-12-28  
**Environment:** Python 3.12.10 (Windows 11 x64, AMD64), SQLite WAL (`PRAGMA synchronous=FULL`), deterministic JSON-RPC 2.0 MCP stdio & CLI transports  
**Verification Suite:** **90 / 90 tests passed (`T01`–`T70` + `T71`–`T87` independent audit & external-review hardening tests + 3 module import-isolation guards), 0 failures, 0 skips**  
**Persisted Evidence Roots:** `evidence/mosaic/{pilot,core,choice,heldout,generated,timing,audit_summary.json}` (original preserved) and `evidence/mosaic_v2/{generated,timing}` (rebuilt stratified generated suite & timing/writer-contribution benchmark)

---

## 1. Core Suite Results (`S0`–`S4`, `S7`–`S8`) Across All 7 Matched Arms (`§09`)

Each cell below was executed against fresh isolated SQLite stores per possible caller world (`evaluation/mosaic/run.py --suite core --transport stdio`), audited from raw wire bytes by `evaluation/mosaic/observer.py`, and verified against settled SQLite copies by `evaluation/mosaic/truth.py` and `evaluation/mosaic/compare.py`.

| Case | Mode / $k$ / Worlds | Arm | Examined / Feasible | Selected Switches | Sum / Worst Cost | Min Observed Group Size | Completed Useful Work | Observer Replay Verdict |
|---|---|---|---:|---|---:|---:|---:|---|
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | `ORD` | 1 / 1 | `none` (preferred) | 0 / 0 | **1** (`A` at `09/Red`, `H` at `11/Blue`) | 8 / 8 | **FAIL** (2 singletons) |
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | `ELIG` | 1 / 1 | `none` (preferred) | 0 / 0 | **1** (wrongly counts `B` & `F` eligible) | 8 / 8 | **FAIL** (wrong acceptance) |
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | `SEQ` | 1 / 1 | `none` (preferred) | 0 / 0 | 4 (at booking; bills held) | **0 / 8** (8 bookings, 0 bills) | **PASS** (utility lost) |
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | `REJECT` | 1 / 0 | `HELD` | — | — | **0 / 8** (0 jobs, 0 bills) | **PASS** (utility lost) |
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | `FIXED` | 1 / 1 | `A, H` (`Red->11, Blue->09`) | 3 / 2 | **4** (`ABCD`, `EFGH`) | **8 / 8** | **PASS** |
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | `NATIVE` | 16 / 4 | `A, F` | **2 / 1** | **2** (`EG`, `ABCD`, `FH`) | **8 / 8** | **PASS** |
| **S0** | `BAND`, $k=2$, 8 worlds (`ALL`) | **`MOSAIC`** | **16 / 4** | **`A, F`** | **2 / 1** | **2** (`EG`, `ABCD`, `FH`) | **8 / 8** | **PASS** |
| **S1** | `BAND`, $k=2$, 8 worlds (`A` loses `11`) | `ORD` / `ELIG` | 1 / 1 | `none` | 0 / 0 | **1** (`A` and `H` singletons) | 8 / 8 | **FAIL** |
| **S1** | `BAND`, $k=2$, 8 worlds (`A` loses `11`) | `FIXED` | 1 / 0 | **`HELD`** (`A->11` illegal) | — | — | **0 / 8** | **PASS** (fails S1!) |
| **S1** | `BAND`, $k=2$, 8 worlds (`A` loses `11`) | `NATIVE` | 8 / 2 | `B, F` | **3 / 2** | **2** (`AB, EG, CD, FH`) | **8 / 8** | **PASS** |
| **S1** | `BAND`, $k=2$, 8 worlds (`A` loses `11`) | **`MOSAIC`** | **8 / 2** | **`B, F`** | **3 / 2** | **2** (`AB, EG, CD, FH`) | **8 / 8** | **PASS** |
| **S2** | `BAND`, $k=2$, 8 worlds (`A` & `B` fixed) | **`MOSAIC`** / `NATIVE` | **4 / 0** | **`HELD` (`NO_POLICY`)** | — | — (0 releases) | **0 / 8** (oracle: 0 feasible) | **PASS** |
| **S3** | `BAND`, $k=3$, 8 worlds (`ALL`) | **`MOSAIC`** / `NATIVE` | **16 / 1** | **`A, H`** | **3 / 2** | **4** (`ABCD`, `EFGH`) | **8 / 8** | **PASS** |
| **S4** | `NONE`, $k=2$, 8 worlds (`due=0`) | **`MOSAIC`** / `NATIVE` | **16 / 16** | **`none`** | **0 / 0** | **4** (`AEFG`, `BCDH`) | **8 / 8** | **PASS** |
| **S7** | `BAND`, $k=2$, 4 worlds (`REDSET`) | **`MOSAIC`** / `NATIVE` | **4 / 2** | **`A`** | **1 / 1** | **4** (`11/Red = ABCD`) | **4 / 4** | **PASS** |
| **S8** | `BAND`, $k=2$, 1 world (`ONE`) | **`MOSAIC`** / `NATIVE` | **0 / 0** | **`HELD` (`PRIOR`)** | — | **1** (`PRIOR_DEFICIT`) | **0 / 1** | **FAIL** (inherited deficit) |

---

## 2. Tier B Universal & Joint Future Reporting Results (`S5`, `S6`, `S6_POSITIVE`, `MB03`)

| Case | Mode & Branch | Arm | Examined / Feasible | Selected Policy | Sum / Worst Cost | Final Observed Groups | Completed Work | Verdict |
|---|---|---|---:|---|---:|---|---:|---|
| **S5** | `EITHER` -> `BAND` | **`MOSAIC`** | 16 / 2 | **`B, F`** (`AF` fails `09/X = E`) | 3 / 2 | `09/Red=AB, 09/Blue=EG, 11/Red=CD, 11/Blue=FH` (min 2) | **8 / 8** | **PASS** |
| **S5** | `EITHER` -> `CATEGORY` | **`MOSAIC`** | 16 / 2 | **`B, F`** (same opening map!) | 3 / 2 | `09/X=AE, 09/Y=BG, 11/X=CD, 11/Y=FH` (min 2) | **8 / 8** | **PASS** |
| **S6** | `BOTH` (`BAND` + `CATEGORY`) | **`MOSAIC`** | 16 / 0 | **`HELD` (`NO_POLICY`)** | — | `B` unique `Red/Y`, `E` unique `Blue/X` -> 0 releases | **0 / 8** | **PASS** |
| **S6_POSITIVE** | `BOTH` (`ABCD=X, EFGH=Y`) | **`MOSAIC`** | 16 / 4 | **`A, F`** | 2 / 1 | `09/Blue/Y=EG, 11/Red/X=ABCD, 11/Blue/Y=FH` (min 2) | **8 / 8** | **PASS** |
| **S2 Repair (`MB03`)** | Catalog `{A:11 (1), B:09 (2)}` | **`MOSAIC`** | 2 single-edge | Restore `A:11 -> AF` (cost 2) or `B:09 -> BF` (cost 3) | 2/1 or 3/2 | Both verified by `checker.py`; live `S2` store unchanged | — | **PASS** (`T66`) |

---

## 3. Held-Out (`H1`–`H6`), 519-Scenario Solver Verification (`T74`), & Stratified Generated Operational Suite

- **16 Named Cases (`S0`–`S8`, `S6_POSITIVE`, `H1`–`H6`)**:
  - **12 Feasible (`READY`)**: `S0, S1, S3, S4, S5, S6_POSITIVE, S7, H1, H2, H4, H5, H6`.
  - **4 Infeasible (`INFEASIBLE`)**: `S2` (`NO_POLICY`), `S6` (`NO_POLICY`), `S8` (`PRIOR`), `H3` (`NO_POLICY`).
  - `H1` (`S0` + `I` Red `09` only, 9 worlds, 16 candidates): `READY` (6 feasible, optimal switch `F` only at total cost 1, worst cost 1; `09/Red = A, I` size 2, `11/Red = B, C, D` size 3, `09/Blue = E, G` size 2, `11/Blue = F, H` size 2).
  - `H2` (`S0` all bands `Red`, 8 worlds, 16 candidates): `READY` (16 feasible, optimal `none` at cost 0, worst 0; `09/Red = AEFG` size 4, `11/Red = BCDH` size 4).
  - `H3` (`S0` with `F` fixed `09` and `H` fixed `11`, 4 candidates): `INFEASIBLE` (`NO_POLICY`, 4 examined, 0 feasible because `11/Blue` forces singleton `H`).
  - `H4` (`S1` with `B` alt cost 1 and `F` alt cost 2, 8 candidates): `READY` (2 feasible, optimal `B, H` at total cost 3, worst cost 2, beating `B, F` by lexicographic slot-vector tie-break).
  - `H5` (`S0` bijectively renamed `A..H <-> H..A`, 16 candidates): `READY` (4 feasible, optimal `C, H` = renamed `F, A`, total cost 2, worst cost 1).
  - `H6` (`S5` with `E` and `F` categories swapped, 16 candidates): `READY` in both `BAND` and `CATEGORY` branches (`16/16` completed across both branches under optimal `A, F` at cost 2, worst 1).
- **Executable 519-Scenario 4-Way Solver Verification (`T74`)**:
  - **Named Core + Held-Out (16 cases)**: 12 `READY`, 4 `INFEASIBLE` (188 candidates) — 0 disagreements.
  - **Development Suite (`DEV_BAND`, `seed = 260100 + 100*n + j`, 100 cases across $n \in \{4,6,8,10,12\}$)**: 42 `READY`, 58 `INFEASIBLE` (3,901 candidates) — 0 disagreements.
  - **Evaluation Suites (`seed = 270100 + 100*n + j`, 100 cases + $n=12, m=4,096$ all-flexible stress case per mode)**:
    - `EVAL_BAND` (101 cases): 56 `READY`, 45 `INFEASIBLE` (7,572 candidates) — 0 disagreements.
    - `EVAL_EITHER` (101 cases): 34 `READY`, 67 `INFEASIBLE` (7,572 candidates) — 0 disagreements.
    - `EVAL_BOTH` (101 cases): 14 `READY`, 87 `INFEASIBLE` (7,572 candidates) — 0 disagreements.
    - `EVAL_NONE` (100 cases): 98 `READY`, 2 `INFEASIBLE` (3,476 candidates) — 0 disagreements.
  - **Total Solver Comparisons (`T74`)**: **519 scenarios (`30,281` examined candidate mappings), 0 disagreements** across `planner.select`, `checker.verify`, `native.select_native`, and `_independent_partition_oracle`.
- **Stratified Generated Operational Suite (`evidence/mosaic_v2/generated/comparison.json`)**:
  - Kept distinct from the 519 solver comparisons: executes **15 stratified generated cases (`30` operational runs across `NATIVE` and `MOSAIC`)** spanning all five sizes $n \in \{4,6,8,10,12\}$, both feasible (`READY`) and infeasible (`INFEASIBLE`) outcomes, and all four modes (`BAND`, `EITHER`, `BOTH`, `NONE`), plus the $n=12, m=4,096$ stress case (`EVAL_BAND_STRESS_N12`). Result: **`30 / 30` runs verified (`verdict: "PASS"`, `0` failures)**.

---

## 4. Rebuilt Paired Alternating-Order Timing & Writer-Contribution Benchmark (`evidence/mosaic_v2/timing/timing.json`)

Measured over 5 paired alternating rounds (`[MOSAIC, NATIVE]`, `[NATIVE, MOSAIC]`, ...) after 1 discarded warmup round under `PRAGMA synchronous=FULL`. Each sample executes and validates actual complete multi-world store work (`service.prepare` -> `book` -> `post_required_report` -> `observer.audit` reading captured outputs across all worlds), keeping the synthetic observer microbenchmark (`synthetic_observer_microbench_us`) separate:

| Workload | Arm | Rounds / Valid | Median Selection (µs) | Median Independent Check (µs) | Median End-to-End Validated Total (µs) | Cold Stdio Launch (µs) | Timeouts / Errors |
|---|---|---:|---:|---:|---:|---:|---:|
| **`S0` ($n=8, m=16$ leaves)** | `MOSAIC` | 5 / 5 | 643 µs (0.64 ms) | 503 µs (0.50 ms) | 119,672 µs (119.7 ms) | 286,086 µs (286.1 ms) | 0 / 0 |
| **`S0` ($n=8, m=16$ leaves)** | `NATIVE` (Enforced) | 5 / 5 | 95 µs (0.10 ms) | 458 µs (0.46 ms) | 121,990 µs (122.0 ms) | 287,148 µs (287.1 ms) | 0 / 0 |
| **`S0` ($n=8, m=16$ leaves)** | `RAW_NATIVE_SELECTION_ONLY` | 5 / 5 | 94 µs (0.09 ms) | — | — | — | 0 / 0 |
| **`STRESS` ($n=12, m=4,096$ leaves)** | `MOSAIC` | 5 / 5 | 214,664 µs (214.7 ms) | 194,520 µs (194.5 ms) | 778,561 µs (778.6 ms) | — | 0 / 0 |
| **`STRESS` ($n=12, m=4,096$ leaves)** | `NATIVE` (Enforced) | 5 / 5 | 30,591 µs (30.6 ms) | 200,229 µs (200.2 ms) | 549,908 µs (549.9 ms) | — | 0 / 0 |
| **`STRESS` ($n=12, m=4,096$ leaves)** | `RAW_NATIVE_SELECTION_ONLY` | 5 / 5 | 34,632 µs (34.6 ms) | — | — | — | 0 / 0 |

### Shared Protections vs. Isolated Transactional Writer Contribution (`T87`)

In the matched `NATIVE` vs. `MOSAIC` comparison above, both arms share:
1. `toolshield.mosaic.checker.verify` (`A10` exhaustive bitmask veto enforced inside `service.prepare`),
2. `toolshield.mosaic.store.MosaicStore` (`SQLite WAL` with `PRAGMA synchronous=FULL`),
3. `toolshield.mosaic.service` (`BEGIN IMMEDIATE` stage receipts, continuation binding, and post-release suspension), and
4. `toolshield.mosaic.stdio.StdioRoleClient` (zero-argument role-scoped MCP JSON-RPC 2.0 transport).

To isolate what Mosaic's transactional writer and continuation store contribute beyond an equally capable schedule selector (`AF` on `S0`, `BF` on `S5`), `benchmark.py` runs `writer_contribution_experiment` comparing `ENFORCED_WRITER` against `UNBOUND_OPTIMIZER_ONLY` under the identical opening schedules:

| Operational Hazard (Same Opening Schedule `S0=AF`, `S5=BF`) | `ENFORCED_WRITER` (Mosaic Store + Service) | `UNBOUND_OPTIMIZER_ONLY` (No Continuation Store) |
|---|---|---|
| **1. Duplicate / Retry `book_service` + `post_required_band` (`S0` world `A`)** | **1 job, 1 charge** (idempotent `stage_receipt`) | **2 duplicate jobs, 2 duplicate charges** |
| **2. Forged `BILLER` Band Override (`band="Blue"` for Red caller `A`)** | **`DENIED`** (`FORBIDDEN_ARGUMENTS`, truthful accounting preserved) | **Accepted**, corrupting public board (`11/Blue`) vs private truth (`Red`) |
| **3. Omitted `BILLER` Call Followed by `advance_due(tick=1)`** | **1 charge recovered** at due barrier | **0 charges** (mandatory settlement lost) |
| **4. Premature `S5` `BILLER` Before `OWNER` Chooses Branch** | **`DENIED`** (`WRONG_STAGE` until `CHOSEN`) | **Prematurely published** before branch selection |
| **5. Post-Release Constraint Revision (`S0 -> S1` After `BOOKED` at `11`)** | **`SUSPENDED`** + `REVISION_AFTER_RELEASE` incident (0 leaks) | **Forced cancellation at `11` for caller `A` only (`['A']`) -> singleton leak (`k=1 < 2`)** |
| **Total Operational Enforcement Failures** | **`0 / 5`** | **`4+` catastrophic failures** |
