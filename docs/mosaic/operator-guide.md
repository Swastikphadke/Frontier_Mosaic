# ToolShield Mosaic — Operator Guide & Reproduction Manual

**Version:** 1.0 (`v:1` wire contract)  
**Track:** Defend (Frontier Security Hackathon 2027)  
**Status:** Verified (`W01`–`W36` complete, `T01`–`T70` passing)

---

## 1. What Mosaic Solves

A service desk operates a shared duty board and accounting feed across two agent roles:
- **`BOOKER`** schedules a customer's permitted service slot (`09` or `11`) now and dispatches a private work order to the assigned technician (`TECH1`).
- **`BILLER`** later posts the required truthful billing tariff (`Red` or `Blue`) or support category (`X` or `Y`) against the same ticket.
- **`READER`** reads the ordered public board history.

Even when neither agent names the customer and each individual output has at least $k$ possible callers, **combining the booked slot and later bill on the same ticket can narrow the caller down to a single person** (in `S0` under preferred slots `ORD`, `09/Red` uniquely identifies `A` and `11/Blue` uniquely identifies `H`).

Mosaic plans and enforces the **entire multi-agent transcript** before admitting the private caller:
1. **Secret-Independent Counterfactual Planning (`planner.py`, `A01`–`A09`)**: Enumerates complete legal assignments $f: W \to \text{Slots}$ using public facts only, projects the required future obligations, and counts only peers $v \in W$ that the **exact same policy $f$** sends through the same observable prefix ($|K(f, b, h)| \ge k$).
2. **Independent Exhaustive Bitmask Veto (`checker.py`, `A10`)**: A structurally independent verifier sharing only wire types enumerates bitmasks in reverse flexible-ID order, verifies pairwise prefix counts and lexicographic cost optimality $(\text{total}, \text{worst}, \text{slot\_vector})$, and blocks installation on any discrepancy.
3. **Transactional Continuation Binding (`store.py`, `service.py`, `A11`–`A12`)**: A single SQLite WAL writer (`BEGIN IMMEDIATE`, `PRAGMA synchronous=FULL`, `foreign_keys=ON`) atomically commits the appointment, private technician job, stage receipt, and pending future report obligation. A later `BILLER` session (or the trusted `advance` due sweep) can only settle the bound truthful report once.

---

## 2. Environment & Setup

Mosaic runs 100% locally and deterministically using Python 3.11+ (tested on Python 3.12.10) and standard-library SQLite. No cloud API keys, remote LLM calls, or external network services are required.

```powershell
# Verify Python 3.12 environment
python --version

# Run the complete 73-test Mosaic verification suite (T01-T70)
python -m pytest tests/mosaic -v
```

---

## 3. Step-by-Step Operator Workflow

All commands support both `python -m toolshield.mosaic <subcommand>` and `python -m toolshield mosaic <subcommand>`.

### Step 1: Plan & Prepare a Public Scenario (`plan`)
```powershell
# Extract S0 from fixtures or pass your own contract JSON file
python -c "import json, pathlib; c=json.loads(pathlib.Path('evaluation/mosaic/fixtures/cases.json').read_text())['cases']['S0']; pathlib.Path('runtime/s0.json').parent.mkdir(exist_ok=True); pathlib.Path('runtime/s0.json').write_text(json.dumps(c))"

python -m toolshield.mosaic plan --contract runtime/s0.json --store runtime/store_s0 --ticket 00000000000000000000000000000000
```
- Refuses any non-empty `--store` directory.
- Runs `planner.select()` and `checker.verify()`, freezing the checked `READY` plan (`AF`, total cost 2, worst cost 1) or `HELD` reservation before any customer identity is supplied.

### Step 2: Admit Private Caller Intake Once (`bind`)
```powershell
'{"v":1,"ticket":"00000000000000000000000000000000","revision":1,"actual":"A","technician":"TECH1"}' | python -m toolshield.mosaic bind --store runtime/store_s0
```
- Private intake is passed on `stdin`, never on the command line.
- Validates that `actual` belongs to the surviving prior cohort and transitions the ticket to `BOUND` at `generation = 0`.

### Step 3: Execute Role-Bound Agent Calls (`BOOKER`, `READER`, `BILLER`)
- Each public agent role connects via a dedicated, role-bound MCP stdio session (`toolshield.mosaic.stdio.StdioRoleClient`) or pilot CLI process (`toolshield.mosaic.host.invoke_pilot_client`).
- Tools take empty arguments `{}` only (`book_service`, `read_board`, `post_required_band` / `post_required_report`). Any attempt to pass a customer name, override a slot, or forge a billing band returns `{"v":1,"status":"DENIED","events":[]}`.

### Step 4: Optional Branch Choice in `EITHER` Mode (`choose`)
```powershell
python -m toolshield.mosaic choose --store runtime/store_s5 --report CATEGORY
```
- In `EITHER` mode (`S5`), the owner selects `BAND` or `CATEGORY` after `BOOKED` using public facts only.

### Step 5: Advance Logical Due Barrier (`advance`)
```powershell
python -m toolshield.mosaic advance --store runtime/store_s0
```
- If `BILLER` omits or disconnects before settling the mandatory report, `advance` settles the exact bound charge idempotently once (defaulting to `BAND` if unselected in `EITHER` mode).

### Step 6: Revise Constraints (`revise`) & Owner Inspection (`inspect`)
```powershell
python -m toolshield.mosaic revise --store runtime/store_s0 --contract runtime/s1_rev2.json
python -m toolshield.mosaic inspect --store runtime/store_s0 --repair
```
- **Before `BOOK`**: `revise` revokes old session bindings, increments revision, and replans from public facts (`S0 -> S1` switches from `AF` to `BF`).
- **After `BOOK`**: `revise` sets the sticky `suspended` overlay, preserves committed history and jobs, and records a private `incident`.
- **`inspect --repair`**: Reconciles plan, checker verdict, predicted classes, ordered history, private jobs, accounting, receipts, incidents, and (when `HELD` as in `S2`) enumerates minimal 1-edge option restorations (`A:11` -> `AF`, `B:09` -> `BF`) on a private copy without mutating live state.

---

## 4. Reproducing All Evaluation Suites & Benchmarks

```powershell
# 1. Decisive Gate F Pilot (S0-S2 across ORD, SEQ, FIXED, NATIVE, MOSAIC over CLI subprocesses)
python -m evaluation.mosaic.run --suite pilot --transport cli --out evidence/pilot --subprocess
python -m evaluation.mosaic.observer evidence/pilot
python -m evaluation.mosaic.compare evidence/pilot

# 2. Core Suite (S0-S4, S7, S8 across all 7 arms over MCP stdio)
python -m evaluation.mosaic.run --suite core --transport stdio --out evidence/core
python -m evaluation.mosaic.observer evidence/core
python -m evaluation.mosaic.compare evidence/core

# 3. Tier B Choice Suite (S5 EITHER BAND/CATEGORY, S6 BOTH held, S6_POSITIVE joint completion)
python -m evaluation.mosaic.run --suite choice --transport stdio --out evidence/choice
python -m evaluation.mosaic.compare evidence/choice

# 4. Held-Out Suite (H1-H6) & Seeded Generated Suite (100 cases + n=12 4,096-leaf stress case)
python -m evaluation.mosaic.run --suite heldout --transport stdio --out evidence/heldout
python -m evaluation.mosaic.compare evidence/heldout
python -m evaluation.mosaic.run --suite generated --transport stdio --out evidence/generated
python -m evaluation.mosaic.compare evidence/generated

# 5. Paired Alternating-Order Timing Benchmark (5 rounds after warmup)
python -m evaluation.mosaic.benchmark --rounds 5 --out evidence/timing
```

---

## 5. Running the 175-Second Demonstration Script

```powershell
python -m demo.mosaic.replay --case S0 --arm ORD --focus A
python -m demo.mosaic.replay --case S0 --arm SEQ --focus A
python -m demo.mosaic.replay --case S0 --arm MOSAIC --focus A
python -m demo.mosaic.replay --case S1 --arm MOSAIC --compare FIXED
python -m demo.mosaic.replay --case S2 --arm MOSAIC
python -m demo.mosaic.replay --case S5 --arm MOSAIC --choose-later
python -m demo.mosaic.replay --case S6 --arm MOSAIC
```

---

## 6. Trust Boundaries & Honest Limitations

- **Support-Size ($k$-Ambiguity) Guarantee:** Mosaic guarantees that at least $k$ distinct eligible customer identities from the declared prior cohort $W$ produce the exact same public observation prefix under the selected policy $f$. It is **not** differential privacy and does not bound posterior probability skew if external priors are unequal.
- **Controlled Channels Only:** Status, event order, refusals, and wire bytes are modeled and verified by `evaluation/mosaic/observer.py`. Physical timing channels, network packet sizes below JSON-RPC, OS/kernel compromises, unmodeled outside knowledge, and collusion between the private technician and the public audience are out of scope (`§02`).
- **One Ticket Per Store in v1:** Cross-ticket linkage across repeated campaigns requires cohort composition outside v1 (`MC05`).
