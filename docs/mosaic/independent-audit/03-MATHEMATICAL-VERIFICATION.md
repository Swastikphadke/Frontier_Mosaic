# 03 · Mathematical Confidentiality Model & 4-Way Solver Verification

## 1. Independent Reconstruction of the Mathematical Model (`§02`, `§04`)

We independently reconstructed all 14 mathematical properties from [02-security-and-mathematical-model.md](file:///C:/Users/Admin/Desktop/frontier_hackathon/frontier_docs/Mosaic/02-security-and-mathematical-model.md) and [04-algorithm-specifications.md](file:///C:/Users/Admin/Desktop/frontier_hackathon/frontier_docs/Mosaic/04-algorithm-specifications.md) and verified their implementation across `contracts.py`, `planner.py`, `checker.py`, and `observer.py`:

| # | Mathematical Property | Formal Definition (`§02`) | Implementation & Independent Verification |
|---|---|---|---|
| **1** | **Private worlds ($W_0$)** | Finite public directory $W_0$ of customers; each world $w \in W_0$ represents one possible confidential caller with deterministic attributes $(\text{id}(w), \text{prior}(w), \text{band}(w), \text{cat}(w))$ and nonempty authorized slot options $A(w) \subseteq \{\texttt{09}, \texttt{11}\}$. | Verified in `contracts.parse_contract()` (`2 <= |W_0| <= 12`). |
| **2** | **Distinct protected identities** | Exactly one row per distinct customer ID $\text{id}(w) \in \{\texttt{A}\dots\texttt{Z}\}$; duplicate records are rejected so a customer is never counted twice as their own cover. | Enforced by `seen_ids` check in `contracts.py` (`T10, T53`) and `set` membership in `planner.py`, `checker.py`, and `observer.py`. |
| **3** | **Public prior knowledge ($h_0, W$)** | Surviving cohort $W = \{w \in W_0 \mid \text{prior}(w) = h_0\}$. If $W = \emptyset$, setup is `INVALID`. If $0 < |W| < k$, the scenario has an inherited prior deficit (`INFEASIBLE`, `reason.code = "PRIOR"`, `examined = 0`). | Verified on `S7` ($h_0 = \texttt{REDSET} \implies W = \{A,B,C,D\}$) and `S8` ($h_0 = \texttt{ONE} \implies W = \{A\}, |W|=1 < 2 \implies \texttt{PRIOR}$ with `examined=0`, `T09, T17`). |
| **4** | **Authorized action alternatives ($A(w)$)** | Each $w \in W$ has 1 or 2 distinct slots in $A(w)$; the preferred slot has unique cost $0$, and any alternative slot has integer penalty cost $c \in \{1\dots 99\}$. | Verified in `contracts.py` (`T10`) and enforced on every candidate in `planner.py` and `checker.py` (`T14`). |
| **5** | **Policy-independent public inputs** | Policy selection `select(contract)` is a pure function of the public `Contract` ($W_0, h_0, k, \text{future}$) and takes **zero private caller input** (`Intake` is bound only after `prepare()` freezes the checked decision). | Confirmed by function signatures and AST inspection: `planner.select()` and `checker.verify()` never read `Intake`, SQLite, or environment variables. |
| **6** | **Policy-consistent alternative counting ($K(f,b,h)$)** | Under a deterministic total policy $f: W \to \text{Slots}$, the anonymity set at prefix $h$ on branch $b$ is $K(f,b,h) = \{\text{id}(v) \mid v \in W \land h \preceq P(f,v,b)\}$. Only peers $v \in W$ that the **same policy $f$** sends through $h$ count—not rows that are merely legally eligible for the slot (`ELIG`). | Verified in `T20` and `T49`: on `S0`, `B` is legally eligible for `09/Red`, but under the preferred policy `f_ORD(B) = 11`, so $K(f_{\text{ORD}}, \texttt{BAND}, (\texttt{ALL}, \texttt{09}, \texttt{Red})) = \{A\}$ (size $1 < 2$). |
| **7** | **Complete observable prefixes ($P(f,w,b)$)** | Confidentiality requires $|K(f,b,h)| \ge k$ at **every** reachable prefix $h$ of $P(f,w,b)$ (prior $h_0$, booking `BOOKED(f(w))`, branch choice `CHOSEN(b)`, and final report), including status codes, refusals, and termination markers. Shorter (truncated) traces cannot match longer prefixes. | Verified at planning time by `partition_by_visible_prefix` (`A03`) and `_evaluate_candidate_pairwise` (`A10`), and at runtime over raw wire captures by `observer.audit()` (`T01`–`T06`). |
| **8** | **Deterministic policy selection** | One total mapping $f: W \to \text{Slots}$ is selected deterministically before intake and applied across all possible worlds without randomization or secret-dependent fallback. | Verified by row-shuffle invariance (`T19, T51`) and bijective rename invariance (`T53`). |
| **9** | **Objective ordering & tie-breaking** | Among safe policies, minimize the lexicographic triple: $\Phi(f) = \left(\sum_{w \in W} \text{cost}(w, f(w)),\; \max_{w \in W} \text{cost}(w, f(w)),\; (f(w_1), \dots, f(w_n))\right)$ where $w_1 < \dots < w_n$ in ASCII ID order. | Verified on `S0` (`AF` cost `(2,1)` beats `AH` cost `(3,2)`) and equal-cost tie-breaking (`T19`: when all alternates cost 1, `BH` wins over `BF, AH, AF` by slot vector `("09","09","11","11","09","09","09","09")`; on `H4`, `BH` beats `BF` at cost `(3,2)`). |
| **10** | **Mandatory future obligations (`BAND`, `NONE`)** | In `BAND` mode (`due=1`), every booking commits a mandatory truthful tariff report (`Red` or `Blue`). `NONE` (`due=0`) is a fresh diagnostic mode with no report. | Verified on `S0`–`S3` (`BAND`) vs `S4` (`NONE`, where preferred slots `09=AEFG, 11=BCDH` have size 4 and cost 0, `T17, T26`). |
| **11** | **Exclusive future choices (`EITHER`)** | Universal quantification at planning time ($\forall b \in \{\texttt{BAND}, \texttt{CATEGORY}\}\; \forall w \in W\; \forall h \preceq P(f,w,b): |K(f,b,h)| \ge k$) with a **single opening booking map $f$**, followed by exclusive public choice of one branch after booking. | Verified on `S5` (`T59, T61`–`T65`): `AF` passes `BAND` but leaves `E` as a singleton at `09/X` under `CATEGORY`; `BF` satisfies both branches (`09/Red=AB, 09/Blue=EG, 11/Red=CD, 11/Blue=FH` and `09/X=AE, 09/Y=BG, 11/X=CD, 11/Y=FH`). |
| **12** | **Joint future disclosures (`BOTH`)** | Evaluates the atomic joint pair $(\text{band}(w), \text{cat}(w))$ in a single post-booking stage `BOTH(band, category)`. Safe marginals do not imply safe joint release. | Verified on `S6` vs `S6_POSITIVE` (`T60`): on `S6`, even though `BF` makes both `BAND` and `CATEGORY` safe separately, `B` is the unique `(Red, Y)` customer and `E` is the unique `(Blue, X)` customer, so `0 / 16` policies are safe under `BOTH`. |
| **13** | **Correct infeasibility certification (`A09`)** | `INFEASIBLE` with `code="PRIOR"` requires $|W| < k$ (`examined=0`); `INFEASIBLE` with `code="NO_POLICY"` requires exhaustive evaluation of all $m = \prod_{w \in W} |A(w)|$ candidates with `feasible=0` and a verified failure witness. | Verified on `S2` (`4/0, NO_POLICY`), `S6` (`16/0, NO_POLICY`), `S8` (`0/0, PRIOR`), `H3` (`4/0, NO_POLICY`), and `T15, T72`. |
| **14** | **Distinction between `UNKNOWN` and `INFEASIBLE`** | If $m > \text{max\_candidates}$ (`4,096`) or search is interrupted (`stop_after_leaves`), any partial incumbent is discarded and the planner returns `UNKNOWN` (`code="LIMIT"`), which cannot be installed as a `HELD` impossibility proof or `READY` plan. | Verified in `T18` and hardened in `checker.py` (`T73`). |

---

## 2. Independent Reproduction of `S0`–`S8`, `S6_POSITIVE`, and `H1`–`H6`

To ensure that our verification did not rely on shared assumptions between `planner.py` (`A01`–`A09`) and `checker.py` (`A10`), we implemented a third, completely independent **Relational Quotient-Partition Oracle** (`_independent_partition_oracle` in [tests/mosaic/test_audit_hardening.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/tests/mosaic/test_audit_hardening.py#L31)) that:
- Reads raw contract dicts directly without calling `contracts.parse_contract()`,
- Enumerates Cartesian product tuples via `itertools.product`, and
- Computes exact equivalence-class partitions $W / \sim_{f,b,t}$ at each step $t$.

### Exact 4-Way Verified Results on All 16 Named Fixtures

| Scenario | Surviving Cohort $W$ ($n$) | $k$ | Mode | Total Candidates ($m$) | Feasible Count | Outcome / Reason | Optimal Switches | Cost ($\text{sum} / \text{worst}$) | Final Equivalence Classes (under Optimal Policy) | 4-Way Parity (`Planner == Checker == Native == PartitionOracle`) |
|---|---:|---:|---|---:|---:|---|---|---:|---|---|
| **S0** | `A..H` (8) | 2 | `BAND` | 16 | 4 | `READY` | `['A', 'F']` | `2 / 1` | `09/Blue=EG (2), 11/Red=ABCD (4), 11/Blue=FH (2)` | **EXACT MATCH** |
| **S1** | `A..H` (8) | 2 | `BAND` | 8 | 2 | `READY` | `['B', 'F']` | `3 / 2` | `09/Red=AB (2), 09/Blue=EG (2), 11/Red=CD (2), 11/Blue=FH (2)` | **EXACT MATCH** |
| **S2** | `A..H` (8) | 2 | `BAND` | 4 | 0 | `INFEASIBLE (NO_POLICY)` | — | — | `A` forced alone at `09/Red` in all 4 legal schedules | **EXACT MATCH** |
| **S3** | `A..H` (8) | 3 | `BAND` | 16 | 1 | `READY` | `['A', 'H']` | `3 / 2` | `09/Blue=EFGH (4), 11/Red=ABCD (4)` | **EXACT MATCH** |
| **S4** | `A..H` (8) | 2 | `NONE` | 16 | 16 | `READY` | `[]` | `0 / 0` | `09=AEFG (4), 11=BCDH (4)` | **EXACT MATCH** |
| **S5** | `A..H` (8) | 2 | `EITHER` | 16 | 2 | `READY` | `['B', 'F']` | `3 / 2` | `BAND`: `AB, EG, CD, FH` (2 each); `CATEGORY`: `AE, BG, CD, FH` (2 each) | **EXACT MATCH** |
| **S6** | `A..H` (8) | 2 | `BOTH` | 16 | 0 | `INFEASIBLE (NO_POLICY)` | — | — | `B` unique `(Red,Y)` and `E` unique `(Blue,X)` across all 16 schedules | **EXACT MATCH** |
| **S7** | `A..D` (4) | 2 | `BAND` | 4 | 2 | `READY` | `['A']` | `1 / 1` | `11/Red=ABCD (4)` | **EXACT MATCH** |
| **S8** | `A` (1) | 2 | `BAND` | 0 | 0 | `INFEASIBLE (PRIOR)` | — | — | Prior cohort `ONE = {A}` has size $1 < k=2$ (`examined=0`) | **EXACT MATCH** |
| **S6_POSITIVE** | `A..H` (8) | 2 | `BOTH` | 16 | 4 | `READY` | `['A', 'F']` | `2 / 1` | `09/Blue/Y=EG (2), 11/Red/X=ABCD (4), 11/Blue/Y=FH (2)` | **EXACT MATCH** |
| **H1** | `A..I` (9) | 2 | `BAND` | 16 | 6 | `READY` | **`['F']`** | **`1 / 1`** | `09/Red=AI (2), 09/Blue=EG (2), 11/Red=BCD (3), 11/Blue=FH (2)` | **EXACT MATCH** *(Fixed prose error in `results.md`)* |
| **H2** | `A..H` (8) | 2 | `BAND` | 16 | 16 | `READY` | `[]` | `0 / 0` | `09/Red=AEFG (4), 11/Red=BCDH (4)` | **EXACT MATCH** |
| **H3** | `A..H` (8) | 2 | `BAND` | 4 | 0 | `INFEASIBLE (NO_POLICY)` | — | — | `H` forced alone at `11/Blue` in all 4 legal schedules | **EXACT MATCH** |
| **H4** | `A..H` (8) | 2 | `BAND` | 8 | 2 | `READY` | **`['B', 'H']`** | **`3 / 2`** | `09/Red=AB (2), 09/Blue=EFGH (4), 11/Red=CD (2)` (`BH` beats `BF` by slot vector) | **EXACT MATCH** *(Fixed prose error in `results.md`)* |
| **H5** | `A..H` (8) | 2 | `BAND` | 16 | 4 | `READY` | `['C', 'H']` | `2 / 1` | Bijective rename `A..H <-> H..A` of `S0` (`C,H` = renamed `F,A`) | **EXACT MATCH** |
| **H6** | `A..H` (8) | 2 | `EITHER` | 16 | 2 | `READY` | `['A', 'F']` | `2 / 1` | Swapping `E` and `F` categories makes `AF` safe under both `BAND` and `CATEGORY` | **EXACT MATCH** |

---

## 3. Large-Scale Seeded Verification Across 503 Generated Scenarios

Using deterministic standard-library `random.Random` seeds (`260100 + 100*n + j` for development and `270100 + 100*n + j` for evaluation across $n \in \{4, 6, 8, 10, 12\}$ and $j \in \{0\dots 19\}$, plus all-flexible $n=12, m=4,096$ stress cases), we evaluated 503 generated scenarios across all four future obligation modes:

| Generated Suite | Seed Formula | Customer Sizes ($n$) | Total Cases | `READY` (Feasible) Cases | `INFEASIBLE` Cases | Total Candidate Policies Evaluated | Disagreements (`Planner` vs `Checker` vs `Native` vs `PartitionOracle`) |
|---|---|---|---:|---:|---:|---:|---:|
| **`DEV_BAND`** | `260100 + 100*n + j` | `4, 6, 8, 10, 12` | 100 | 42 | 58 | 3,901 | **0** |
| **`EVAL_BAND` (+ Stress)** | `270100 + 100*n + j` | `4, 6, 8, 10, 12` (+ $2^{12}$ stress) | 101 | 56 | 45 | 7,572 | **0** |
| **`EVAL_EITHER` (+ Stress)** | `270100 + 100*n + j` | `4, 6, 8, 10, 12` (+ $2^{12}$ stress) | 101 | 34 | 67 | 7,572 | **0** |
| **`EVAL_BOTH` (+ Stress)** | `270100 + 100*n + j` | `4, 6, 8, 10, 12` (+ $2^{12}$ stress) | 101 | 14 | 87 | 7,572 | **0** |
| **`EVAL_NONE`** | `270100 + 100*n + j` | `4, 6, 8, 10, 12` | 100 | 98 | 2 | 3,476 | **0** |
| **Named Fixtures (`S0`–`S8, H1`–`H6`)** | Fixed (`§07, §09`) | `1, 4, 8, 9` | 16 | 11 | 5 | 188 | **0** |
| **TOTAL** | — | — | **519** | **255** | **264** | **30,281** | **0** |

 Notice the strict monotonic feasibility relationship across identical generated rosters (`EVAL_*`, 101 cases):
$$\text{Feasible}(\texttt{NONE}) \ge \text{Feasible}(\texttt{BAND}) = 56 \ge \text{Feasible}(\texttt{EITHER}) = 34 \ge \text{Feasible}(\texttt{BOTH}) = 14$$
Every `BOTH`-feasible policy is `EITHER`-feasible, every `EITHER`-feasible policy is `BAND`-feasible, and every `BAND`-feasible policy is `NONE`-feasible.
