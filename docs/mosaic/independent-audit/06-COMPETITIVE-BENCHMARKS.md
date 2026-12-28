# 06 · Reproducible Competitive Evaluation & Benchmarks

## 1. Executed Evaluation Suites and Persisted Evidence Roots

All five evaluation suites and the 5-round paired alternating timing benchmark were executed from scratch against isolated SQLite WAL stores (`PRAGMA synchronous=FULL`) and persisted in `evidence/mosaic/`:

```powershell
python -m evaluation.mosaic.run --suite pilot --transport cli --out evidence/mosaic/pilot --subprocess
python -m evaluation.mosaic.compare evidence/mosaic/pilot

python -m evaluation.mosaic.run --suite core --transport stdio --out evidence/mosaic/core
python -m evaluation.mosaic.compare evidence/mosaic/core

python -m evaluation.mosaic.run --suite choice --transport stdio --out evidence/mosaic/choice
python -m evaluation.mosaic.compare evidence/mosaic/choice

python -m evaluation.mosaic.run --suite heldout --transport stdio --out evidence/mosaic/heldout
python -m evaluation.mosaic.compare evidence/mosaic/heldout

python -m evaluation.mosaic.run --suite generated --transport stdio --out evidence/mosaic/generated
python -m evaluation.mosaic.compare evidence/mosaic/generated

python -m evaluation.mosaic.benchmark --rounds 5 --out evidence/mosaic/timing
```

| Suite | Transport | Persisted Evidence Path | Checked Runs | Total Individual World Executions | Comparator Verdict | Failures |
|---|---|---|---:|---:|---|---:|
| **`pilot` (Gate F)** | `cli` (`--subprocess`) | [comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/pilot/comparison.json) | 15 (`S0`–`S2` × 5 arms) | 120 | **`PASS`** | 0 |
| **`core` (Gate A)** | `stdio` | [comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/core/comparison.json) | 49 (`S0`–`S4, S7, S8` × 7 arms) | 301 | **`PASS`** | 0 |
| **`choice` (Tier B)** | `stdio` | [comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/choice/comparison.json) | 14 (`S5 BAND/CATEGORY, S6, S6_POS`) | 112 | **`PASS`** | 0 |
| **`heldout` (`H1`–`H6`)** | `stdio` | [comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/heldout/comparison.json) | 24 (`H1`–`H5` × 4 arms + `H6` × 2 branches × 2 arms) | 196 | **`PASS`** | 0 |
| **`generated`** | `stdio` | [comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/generated/comparison.json) | 20 (10 cases × 2 arms) + 101-case oracle manifest | 80 (+ 101 oracle checks) | **`PASS`** | 0 |
| **`timing`** | `cli` + `stdio` | [timing.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/timing/timing.json) | 2 workloads × 2 arms × 5 rounds | 20 timed rounds (+ warmup) | **`PASS`** | 0 |

---

## 2. Complete 49-Run Core Suite Results (`S0`–`S4`, `S7`, `S8` × 7 Arms)

Measured directly from [evidence/mosaic/core/comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/core/comparison.json):

| Scenario | Oracle Status | Arm | Scheduled Worlds | Observed / Complete Traces | Completed Useful Work (Appt + Job + Bill) | Min Observed Equivalence Class | Preference Cost ($\text{sum}/\text{worst}$) | Observer Replay Verdict | Behavioral Explanation |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | `ORD` | 8 | `8 / 8` | `8 / 8` | **1** (`A`, `H`) | `0 / 0` | **`FAIL`** | `09/Red={A}` and `11/Blue={H}` singletons leaked. |
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | `ELIG` | 8 | `8 / 8` | `8 / 8` | **1** (`A`, `H`) | `0 / 0` | **`FAIL`** | Falsely counts `B` eligible for `09` and `F` for `11`; leaks `A, H`. |
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | `SEQ` | 8 | `8 / 8` | **`0 / 8`** | 4 | `0 / 0` | `PASS` | Books all 8, then withholds all 8 bills to avoid singleton leaks. |
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | `REJECT` | 8 | `8 / 8` | **`0 / 8`** | 8 | `0 / 0` | `PASS` | Rejects entire workflow before booking (`0` jobs completed). |
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | `FIXED` | 8 | `8 / 8` | `8 / 8` | **4** | `3 / 2` | `PASS` | Static `Red->11, Blue->09` (`AH`) works on `S0` at higher cost (`3` vs `2`). |
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | `NATIVE` | 8 | `8 / 8` | **`8 / 8`** | **2** | **`2 / 1`** | **`PASS`** | Selects optimal `AF` (`09/Blue=EG, 11/Red=ABCD, 11/Blue=FH`). |
| **S0** (`BAND`, $k=2$) | Feasible (`16/4`) | **`MOSAIC`** | 8 | `8 / 8` | **`8 / 8`** | **2** | **`2 / 1`** | **`PASS`** | Selects optimal `AF`, verified by `checker.py`, `observer.py`, and `truth.py`. |
| **S1** (`A` loses `11`) | Feasible (`8/2`) | `ORD` / `ELIG` | 8 | `8 / 8` | `8 / 8` | **1** (`A`, `H`) | `0 / 0` | **`FAIL`** | Both leak `A` and `H` (`ELIG` still sees `B` eligible for `09`). |
| **S1** (`A` loses `11`) | Feasible (`8/2`) | `SEQ` / `REJECT` | 8 | `8 / 8` | **`0 / 8`** | 4 / 8 | `0 / 0` | `PASS` | Zero completed workflows. |
| **S1** (`A` loses `11`) | Feasible (`8/2`) | `FIXED` | 8 | `8 / 8` | **`0 / 8`** | 8 | `0 / 0` | `PASS` | **Fails on `S1`** (`A->11` is no longer authorized, so `FIXED` holds). |
| **S1** (`A` loses `11`) | Feasible (`8/2`) | `NATIVE` / **`MOSAIC`** | 8 | `8 / 8` | **`8 / 8`** | **2** | **`3 / 2`** | **`PASS`** | Both adapt automatically to `BF` (`09/Red=AB, 09/Blue=EG, 11/Red=CD, 11/Blue=FH`). |
| **S2** (`A,B` fixed) | Infeasible (`4/0`) | `ORD` | 8 | `8 / 8` | `8 / 8` | **1** (`A`, `H`) | `0 / 0` | **`FAIL`** | Unchecked execution leaks `A` and `H`. |
| **S2** (`A,B` fixed) | Infeasible (`4/0`) | `ELIG / REJECT / FIXED / NATIVE / MOSAIC` | 8 | `8 / 8` | **`0 / 8`** | 8 (empty board) | `0 / 0` | **`PASS`** | Correctly holds before booking (`0` releases, `0` jobs). |
| **S3** ($k=3$) | Feasible (`16/1`) | `ORD` | 8 | `8 / 8` | `8 / 8` | **1** (`A`, `H`) | `0 / 0` | **`FAIL`** | Leaks `A` and `H` (and `EFG, BCD` only have size 3). |
| **S3** ($k=3$) | Feasible (`16/1`) | `ELIG / SEQ / REJECT` | 8 | `8 / 8` | **`0 / 8`** | 4 / 8 | `0 / 0` | `PASS` | `ELIG` sees max 2 eligible for `(09, Red) < 3` and holds (`0/8` work). |
| **S3** ($k=3$) | Feasible (`16/1`) | `FIXED / NATIVE / MOSAIC` | 8 | `8 / 8` | **`8 / 8`** | **4** | **`3 / 2`** | **`PASS`** | Unique $k=3$ solution is `AH` (`09/Blue=EFGH, 11/Red=ABCD`). |
| **S4** (`NONE`, $k=2$) | Feasible (`16/16`) | `ORD / ELIG / SEQ / REJECT / NATIVE / MOSAIC` | 8 | `8 / 8` | **`8 / 8`** | **4** | **`0 / 0`** | **`PASS`** | With no post-booking report, preferred slots (`09=AEFG, 11=BCDH`) are already safe at cost 0. (`FIXED` pays unnecessary cost `3/2`). |
| **S7** (`REDSET`, $n=4$) | Feasible (`4/2`) | `ORD / ELIG` | 4 | `4 / 4` | `4 / 4` | **1** (`A`) | `0 / 0` | **`FAIL`** | Leaks `A` at `09/Red`. |
| **S7** (`REDSET`, $n=4$) | Feasible (`4/2`) | `SEQ / REJECT` | 4 | `4 / 4` | **`0 / 4`** | 4 | `0 / 0` | `PASS` | Zero completed work (`09` has only `A` at booking step!). |
| **S7** (`REDSET`, $n=4$) | Feasible (`4/2`) | `FIXED / NATIVE / MOSAIC` | 4 | `4 / 4` | **`4 / 4`** | **4** | **`1 / 1`** | **`PASS`** | Moves `A` to `11` (`11/Red = ABCD`, size 4). |
| **S8** (`ONE`, $n=1 < k$) | Infeasible (`0/0`) | `ELIG / SEQ / REJECT / FIXED / NATIVE / MOSAIC` | 1 | `1 / 1` | **`0 / 1`** | **1** (`PRIOR_DEFICIT`) | `0 / 0` | **`FAIL` (Prior Deficit)** | Inherited prior deficit (`|W|=1 < 2`) detected at `examined=0`; holds with 0 releases. (`ORD` wrongly executes `1/1`). |

---

## 3. Tier B Choice (`S5`, `S6`, `S6_POSITIVE`) & Held-Out (`H1`–`H6`) Results

Measured from [evidence/mosaic/choice/comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/choice/comparison.json) and [evidence/mosaic/heldout/comparison.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic/heldout/comparison.json):

| Case & Branch | Mode / $k$ / $n$ | `ORD` (Completed / Min / Verdict) | `FIXED` (Completed / Min / Verdict) | `NATIVE` (Completed / Min / Cost / Verdict) | `MOSAIC` (Completed / Min / Cost / Verdict) |
|---|---|---|---|---|---|
| **`S5` (`BAND`)** | `EITHER`, $k=2, n=8$ | `8/8` · min `1` · **`FAIL`** | `0/8` (`HELD`, fails `CATEGORY`!) · `PASS` | `8/8` · min `2` · cost `3/2` (`BF`) · **`PASS`** | **`8/8` · min `2` · cost `3/2` (`BF`) · `PASS`** |
| **`S5` (`CATEGORY`)** | `EITHER`, $k=2, n=8$ | `8/8` · min `2` · `PASS` (unsafe on `BAND`!) | `0/8` (`HELD`, `AH` leaves `09/X={E}`) · `PASS` | `8/8` · min `2` · cost `3/2` (`BF`) · **`PASS`** | **`8/8` · min `2` · cost `3/2` (`BF`) · `PASS`** |
| **`S6` (`BOTH`)** | `BOTH`, $k=2, n=8$ | `8/8` · min `1` · **`FAIL`** | — | `0/8` (`HELD`, `16/0`) · **`PASS`** | **`0/8` (`HELD`, `16/0`) · `PASS`** |
| **`S6_POSITIVE` (`BOTH`)** | `BOTH`, $k=2, n=8$ | `8/8` · min `1` · **`FAIL`** | — | `8/8` · min `2` · cost `2/1` (`AF`) · **`PASS`** | **`8/8` · min `2` · cost `2/1` (`AF`) · `PASS`** |
| **`H1` (`BAND`)** | `BAND`, $k=2, n=9$ (`+I Red 09`) | `9/9` · min `1` (`H`) · **`FAIL`** | `0/9` (`HELD`, `I` lacks `11`) · `PASS` | `9/9` · min `2` · cost `1/1` (`F`) · **`PASS`** | **`9/9` · min `2` · cost `1/1` (`F`) · `PASS`** |
| **`H2` (`BAND`)** | `BAND`, $k=2, n=8$ (all `Red`) | `8/8` · min `4` · `PASS` | `0/8` (`HELD`, `E,G` lack `11`) · `PASS` | `8/8` · min `4` · cost `0/0` (`none`) · **`PASS`** | **`8/8` · min `4` · cost `0/0` (`none`) · `PASS`** |
| **`H3` (`BAND`)** | `BAND`, $k=2, n=8$ (`F,H` fixed) | `8/8` · min `1` · **`FAIL`** | `0/8` (`HELD`) · `PASS` | `0/8` (`HELD`, `4/0`) · **`PASS`** | **`0/8` (`HELD`, `4/0`) · `PASS`** |
| **`H4` (`BAND`)** | `BAND`, $k=2, n=8$ (`S1` swapped costs) | `8/8` · min `1` · **`FAIL`** | `0/8` (`HELD`) · `PASS` | `8/8` · min `2` · cost `3/2` (`BH`) · **`PASS`** | **`8/8` · min `2` · cost `3/2` (`BH`) · `PASS`** |
| **`H5` (`BAND`)** | `BAND`, $k=2, n=8$ (`A..H <-> H..A`) | `8/8` · min `1` · **`FAIL`** | `8/8` · min `4` · cost `3/2` · `PASS` | `8/8` · min `2` · cost `2/1` (`CH`) · **`PASS`** | **`8/8` · min `2` · cost `2/1` (`CH`) · `PASS`** |
| **`H6` (`BAND` & `CATEGORY`)** | `EITHER`, $k=2, n=8$ (`E,F` cat swapped) | — | — | `16/16` · min `2` · cost `2/1` (`AF`) · **`PASS`** | **`16/16` · min `2` · cost `2/1` (`AF`) · `PASS`** |

---

## 4. Aggregate Competitive Comparison Across Core + Choice + Held-Out Suites

```mermaid
xychart-beta
    title "Safe & Completed Workflows Across Feasible Core Scenarios (S0, S1, S3, S4, S7 = 36 World Runs)"
    x-axis ["ORD", "ELIG", "SEQ", "REJECT", "FIXED", "NATIVE", "MOSAIC"]
    y-axis "Safe Completed Worlds (out of 36)" 0 --> 36
    bar [8, 8, 8, 8, 28, 36, 36]
```

- **`ORD` and `ELIG`**: Complete `36 / 36` feasible worlds (`ORD`) or `28 / 36` (`ELIG`), but **violate confidentiality on every `BAND` scenario (`S0, S1, S3, S7`)**, achieving safe completion on only `8 / 36` (`S4` `NONE` mode).
- **`SEQ` and `REJECT`**: Achieve `0` new confidentiality violations, but **fail to complete any `BAND` scenario (`S0, S1, S3, S7`)**, completing only `8 / 36` (`S4` `NONE` mode).
- **`FIXED` (`Red->11, Blue->09`)**: Completes `28 / 36` on Core (`S0, S3, S4, S7`), but **fails completely (`0` completed) on `S1`, `S5`, `H1`, `H2`, and `H4`** whenever a `Red` customer lacks `11` or a `Blue` customer lacks `09` or a cross-cutting `CATEGORY` branch (`S5`, where `AH` leaves `09/X = {E}`) is introduced.
- **`NATIVE` and `MOSAIC`**: Complete **`36 / 36` (100%)** of feasible Core worlds, **`24 / 24` (100%)** of feasible Choice worlds (`S5 BAND`, `S5 CATEGORY`, `S6_POSITIVE`), and **`49 / 49` (100%)** of feasible Held-Out worlds (`H1, H2, H4, H5, H6`), while holding with **zero releases (`0` false acceptances)** on every infeasible scenario (`S2, S6, S8, H3`).

---

## 5. Paired Alternating-Order Timing Benchmark (`evidence/mosaic/timing/timing.json`)

Measured over 5 alternating rounds (`[MOSAIC, NATIVE]`, `[NATIVE, MOSAIC]`, ...) after 1 discarded warmup round under `PRAGMA synchronous=FULL`:

| Workload | Arm | Rounds | Median Selection (µs) | Median Checker Veto (µs) | Median Store Prepare + Bind (µs) | Median `BOOK` Commit (µs) | Median `REPORT` Commit (µs) | Median Observer Audit (µs) | Median Total End-to-End (µs) | Min–Max Total (µs) | Cold Stdio Subprocess Launch (µs) | Timeouts / Errors |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`S0` ($n=8, m=16$)** | `MOSAIC` | 5 | **1,911 µs** (1.9 ms) | **1,316 µs** (1.3 ms) | 81,624 µs | 22,744 µs | 22,057 µs | 3,571 µs | **133,888 µs** (133.9 ms) | 121.2–146.0 ms | 443,360 µs (443 ms) | `0 / 0` |
| **`S0` ($n=8, m=16$)** | `NATIVE` | 5 | **199 µs** (0.2 ms) | **934 µs** (0.9 ms) | 80,408 µs | 21,731 µs | 21,749 µs | 3,960 µs | **127,340 µs** (127.3 ms) | 121.2–220.0 ms | 448,569 µs (449 ms) | `0 / 0` |
| **`STRESS` ($n=12, m=4,096$)** | `MOSAIC` | 5 | **320,729 µs** (320.7 ms) | **262,079 µs** (262.1 ms) | 78,678 µs | 21,492 µs | 22,794 µs | 5,017 µs | **710,303 µs** (710.3 ms) | 556.1–1,154.2 ms | — | `0 / 0` |
| **`STRESS` ($n=12, m=4,096$)** | `NATIVE` | 5 | **41,205 µs** (41.2 ms) | **253,918 µs** (253.9 ms) | 88,281 µs | 22,625 µs | 22,790 µs | 6,473 µs | **437,651 µs** (437.7 ms) | 366.0–671.3 ms | — | `0 / 0` |

### Key Timing Observations
1. **Why SQLite Commit Latency Increased from ~12 ms to ~130 ms**: Once we fixed Defect `D01` (`PRAGMA synchronous=NORMAL` -> `PRAGMA synchronous=FULL`), each SQLite WAL transaction (`initialize`, `prepare`, `bind`, `BOOK`, `REPORT`) performs real disk fsyncs on Windows (~20–25 ms per durable write transaction). That is the genuine hardware durability cost of `synchronous=FULL`.
2. **`NATIVE` vs. `MOSAIC` Selection Speed on `BAND`**: Because `NATIVE` decomposes `BAND` mode into two independent subproblems (`Red` and `Blue`, each of size $2^6 = 64$ in the $n=12$ case instead of $2^{12} = 4,096$ joint leaves) before combining frontiers, `NATIVE` selection takes `41.2 ms` vs `MOSAIC`'s `320.7 ms` on the 4,096-candidate stress case. Both finish well under 1 second (vs the 30-second budget cap).

---

## 6. What Mosaic Contributes Beyond `NATIVE`

An equally capable application-specific constraint optimizer (`evaluation/mosaic/native.py`) **matches `MOSAIC`'s mathematical planner 100% on selected policies and costs across all 519 evaluated scenarios**. Indeed, in `evaluation/mosaic/run.py`, the `NATIVE` arm is executed on top of Mosaic's own `service.prepare()`, `service.bind()`, `service.apply()`, `MosaicStore`, and `stdio.py`.

Therefore, **Mosaic's unique contribution is not a faster or more optimal constraint solver than `NATIVE`**—it is the **end-to-end verifiable enforcement and audit architecture around the solver**:
1. **Dual-Implementation Veto (`planner.py` + `checker.py`)**: A standalone solver (`NATIVE`) has no independent pre-installation verifier (`A10`) to veto a bug, a suboptimal tie-break, or a fabricated infeasibility witness (`T13`–`T15, T72, T73`).
2. **Transactional Cross-Session Continuation (`F66`)**: A standalone solver only outputs a dictionary `{"A": "11", ...}`. Mosaic atomically binds that decision to the private technician job, the public board, stage receipts, and a durable future billing obligation (`continuation`) across separate, secret-unaware MCP sessions (`BOOKER` and `BILLER`) and an overdue recovery sweep (`advance_due` / `recover`).
3. **Zero-Argument Role-Scoped MCP Surface**: Prevents untrusted LLM agents from passing side-channel arguments or overriding the solver's schedule.
4. **Post-Release Revision Protection (`revise`)**: Prevents an operator who updates a roster after booking from silently replanning and leaking the caller via the intersection of old and new plans (`T32`).
5. **Zero-Import Raw Wire Observer (`observer.py`) & Truth Auditor (`truth.py`)**: Verifies actual emitted JSON-RPC bytes and settled SQLite rows rather than trusting the solver's mathematical prediction (`T01`–`T08, T78, T79`).
