# ToolShield Mosaic

**Counterfactual Multi-Agent Confidentiality Planner, Independent Bitmask Veto, Transactional SQLite WAL Service & Standalone Wire Observer**

ToolShield Mosaic is a local security runtime and verification framework for role-separated AI agent workflows over the Model Context Protocol (MCP). It prevents **cross-agent intersection de-anonymization** when multiple narrow tool sessions (`BOOKER`, `BILLER`, `READER`) act on a shared workflow handle (`ticket`) visible to an untrusted audience.

---

## Table of Contents

1. [The Security Problem: Cross-Agent Intersection De-Anonymization](#1-the-security-problem-cross-agent-intersection-de-anonymization)
2. [How ToolShield Mosaic Works](#2-how-toolshield-mosaic-works)
3. [Architecture & Trust Boundaries](#3-architecture--trust-boundaries)
4. [Installation & Setup](#4-installation--setup)
5. [Quickstart & Interactive Judge Console](#5-quickstart--interactive-judge-console)
6. [CLI Reference (`python -m toolshield.mosaic`)](#6-cli-reference-python--m-toolshieldmosaic)
7. [Evaluation, Verification & Reproducible Bundle](#7-evaluation-verification--reproducible-bundle)
8. [Repository Structure & Documentation Map](#8-repository-structure--documentation-map)

---

## 1. The Security Problem: Cross-Agent Intersection De-Anonymization

In multi-agent service workflows, an operator often splits permissions across separate narrow agents—for example, a **Booking Agent (`BOOKER`)** that commits an appointment slot (`09` or `11`) and a **Billing Agent (`BILLER`)** that later posts a required truthful accounting report (`BAND`: `Red` or `Blue`, or `CATEGORY`: `X` or `Y`) to a shared workflow board read by a **Reader (`READER`)**.

Even when every agent is stripped of private customer identifiers (`name`, `phone`, `address`) and **each individual tool call satisfies $k$-anonymity ($k=2$) in isolation**, linking the sequence of public events on the shared `ticket` can uniquely identify the protected caller:

| Mode on Scenario `S0` ($n=8$ callers `A`–`H`, floor $k=2$) | Operation 1 (`BOOKER`: `book_service`) | Operation 2 (`BILLER`: `post_required_band`) | Linked Public Prefix `(Slot, Band)` for Caller `A` | Confidentiality & Utility Outcome |
|---|---|---|---|---|
| **Ordinary Preferred (`ORD`)** | `BOOKED(09)` $\to$ **4 eligible callers** `[A, E, F, G]` ($4 \ge 2$) | `BAND(Red)` $\to$ **4 eligible callers** `[A, B, C, D]` ($4 \ge 2$) | `(09, Red)` = `[A,E,F,G] ∩ [A,B,C,D]` = **`[A]` (1 caller)** | **FAIL (`SINGLETON_LEAK_A`)** — Caller `A` is uniquely de-anonymized! |
| **ToolShield Mosaic (`MOSAIC`)** | Approves policy `AF` (`A->11, F->11`, total cost `2`, worst `1`): `BOOKED(11)` $\to$ **6 callers** `[A, B, C, D, F, H]` | Truthful `BAND(Red)` $\to$ **4 callers** `[A, B, C, D]` | `(11, Red)` = **`[A, B, C, D]` (4 callers)**; Global classes: `ABCD` [4], `EG` [2], `FH` [2] (min size `2`) | **PASS ($k$-Safe, min $\ge 2$)** — `8/8` private technician jobs & truthful bills completed! |

---

## 2. How ToolShield Mosaic Works

Mosaic enforces prefix $k$-anonymity across the entire multi-stage workflow lifecycle without fabricating or distorting mandatory accounting disclosures:

1. **Secret-Independent Counterfactual Prefix Planning ([toolshield/mosaic/planner.py](toolshield/mosaic/planner.py))**:
   - Consumes **only public contract inputs** (authorized slot options, switching costs, public attributes, future reporting mode, and anonymity floor $k$). Because the planner never sees the private caller identity, policy selection is mathematically incapable of leaking the caller's identity through the choice of policy itself.
   - Projects mandatory (`BAND`), universal-choice (`EITHER`), joint (`BOTH`), or zero (`NONE`) future disclosures across all candidate assignment vectors and selects the unique lexicographically optimal policy (minimizing `(total_cost, worst_cost, slot_vector)`), or certifies `INFEASIBLE` (`NO_POLICY` / `PRIOR`) with an exact witness so all worlds uniformly emit `HELD` with zero public releases and zero partial jobs.
2. **Independent Reverse-Order Bitmask Veto ([toolshield/mosaic/checker.py](toolshield/mosaic/checker.py))**:
   - Re-evaluates the contract and candidate decision in reverse candidate order using integer bitmasks (`popcount` $\ge k$) with zero shared planner code.
   - Enforced mandatorily inside `service.prepare()` **before** any SQLite store is created (`ServiceError("CHECK_MISMATCH")` on any unverified or mismatched decision).
3. **Transactional SQLite WAL Continuation Binding ([toolshield/mosaic/store.py](toolshield/mosaic/store.py), [toolshield/mosaic/service.py](toolshield/mosaic/service.py))**:
   - Persists tickets, frozen policy assignments, stage receipts (`BOOK`, `CHOOSE`, `POST`), continuation obligations, private technician work orders, and accounting rows under `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=FULL`, and `BEGIN IMMEDIATE` transactions.
   - Guarantees idempotent retries, rejects untrusted argument overrides, recovers omitted billing calls at the logical due barrier (`advance_due` / `recover`), and suspends post-release constraint revisions (`REVISION_AFTER_RELEASE`) rather than leaking a singleton cancellation.
4. **Zero-Argument Role-Scoped MCP Stdio Transport ([toolshield/mosaic/stdio.py](toolshield/mosaic/stdio.py))**:
   - Exposes narrow JSON-RPC 2.0 MCP stdio servers scoped to a single role token (`BOOKER`, `BILLER`, or `READER`) where every tool schema enforces `"additionalProperties": false` and `{}` arguments, preventing prompt-injected agents from passing side-channel parameters or overriding slots/bands.
5. **Standalone Wire Observer & Profiled Comparator ([evaluation/mosaic/observer.py](evaluation/mosaic/observer.py), [evaluation/mosaic/compare.py](evaluation/mosaic/compare.py))**:
   - Audits raw base64 wire captures (`public.jsonl`), complete MCP session handshakes and role catalogs (`mcp_sessions.jsonl`), and settled SQLite truth (`truth.json`) without importing runtime service modules.

---

## 3. Architecture & Trust Boundaries

```
+-----------------------------------------------------------------------------------+
| 1. PUBLIC CONTRACT & COUNTERFACTUAL PLANNER / CHECKER (Secret-Independent)        |
|    Contract (v:1) ---> planner.select() ---> checker.verify() [Bitmask Veto A10]  |
+-----------------------------------------+-----------------------------------------+
                                          | (Approved Policy or Certified HELD)
                                          v
+-----------------------------------------------------------------------------------+
| 2. TRUSTED PRIVATE SQLITE WAL STORE (store.py / service.py)                       |
|    - Private caller binding (bind) & technician work orders (private_job)         |
|    - Stage receipts (idempotency), continuation lock, due recovery & revise guard |
+-----------------+-------------------------------+-------------------------------+-+
                  |                               |                               |
     Role Token: BOOKER              Role Token: BILLER              Role Token: READER
     Tools: [read_board,             Tools: [read_board,             Tools: [read_board]
             book_service]                   post_required_*]
                  |                               |                               |
                  +---------------+---------------+-------------------------------+
                                  | (Zero-Argument JSON-RPC 2.0 MCP Stdio Wire)
                                  v
+-----------------------------------------------------------------------------------+
| 3. STANDALONE EVALUATOR & OBSERVER (observer.py / truth.py / compare.py)          |
|    Audits public.jsonl + mcp_sessions.jsonl prefixes across all worlds A..H       |
+-----------------------------------------------------------------------------------+
```

---

## 4. Installation & Setup

### Prerequisites
- **Python:** Python `3.11+` (tested on Python `3.12.10` on Windows 11 and Python `3.12.14` on Linux).
- **Runtime Dependencies:** **Zero external runtime dependencies** — the core Mosaic planner, bitmask checker, SQLite WAL store, JSON-RPC 2.0 MCP stdio server/client, standalone observer, and interactive loopback console use only the Python standard library (`sqlite3`, `json`, `hashlib`, `subprocess`, `http.server`, `zlib`).

### Option A: Run Directly from Checkout or Extracted Bundle ZIP (No Install Required)
From the repository root (or extracted ZIP directory):
```powershell
python -m toolshield.mosaic --help
```

### Option B: Virtual Environment & Editable Package Install
```powershell
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

# Install package in editable mode with pytest test runner:
pip install -e ".[dev]"

# Optional: install official PyPI `mcp` SDK to enable T88 SDK client test:
pip install -e ".[dev,mcp]"
```

---

## 5. Quickstart & Interactive Judge Console

All commands below work identically from a Git checkout or an extracted `Mosaic_Verified_Submission_Bundle.zip` directory:

### A. Launch the Live Loopback HTTP Judge Console (`127.0.0.1:8765`)
Start the local operator console in a fresh session directory to interactively trigger live campaigns (`S0` Ordinary vs. `S0` Mosaic, genuine option removal `Remove A's 11 Option -> S1` and `Remove B's 09 Option -> S2 Hold`, two-phase `Freeze S5 Booking -> Choose CATEGORY/BAND -> Reject Conflicting Choice`, and `Contrast S6`):
```powershell
python -m demo.mosaic.interactive --serve --port 8765 --out-dir evidence/mosaic_judge_live_session
```
Then open `http://127.0.0.1:8765` in your browser. Every button click executes the live Python runtime and standalone observer in a new preserved subdirectory under `evidence/mosaic_judge_live_session/campaigns/`.

To inspect the bundled 6-campaign walkthrough in read-only replay mode (`[SAVED REPLAY]`):
```powershell
python -m demo.mosaic.interactive --replay --out-dir evidence/mosaic_judge_demo
# Or serve the bundled walkthrough in browser replay/live mode:
python -m demo.mosaic.interactive --serve --replay --port 8765 --out-dir evidence/mosaic_judge_demo
```

### B. Run the Complete 6-Step Automated Judge Walkthrough & Generate `1366x768` Screenshots
```powershell
python -m demo.mosaic.interactive --walkthrough --out-dir evidence/mosaic_judge_demo_fresh
```
This executes all 6 campaigns live, prints the 3-boundary story-first console view for each campaign, writes `judge_console.html`, and renders 6 lossless `1366 x 768` PNG screenshots under `evidence/mosaic_judge_demo_fresh/screenshots/`.

### C. Run the Terminal Two-Phase `S5` Post-Booking Choice Demo
```powershell
python -m demo.mosaic.replay --case S5 --arm MOSAIC --focus A --choose-later --interactive --pretty
```
This freezes booking across all 8 worlds (`09=ABEG`, `11=CDFH`), prompts you to choose `BAND` or `CATEGORY` at the terminal, verifies that the conflicting choice is rejected (`DENIED`), settles the chosen branch, and verifies the alternate branch on an independent clone.

---

## 6. CLI Reference (`python -m toolshield.mosaic`)

| Subcommand | Example Command | Purpose |
|---|---|---|
| **`plan`** | `python -m toolshield.mosaic plan --contract contract.json --store ./my_store` | Parse public contract, run counterfactual planner (`planner.select`), enforce independent bitmask veto (`checker.verify`), and initialize a private SQLite WAL store. |
| **`bind`** | `Get-Content intake.json \| python -m toolshield.mosaic bind --store ./my_store` | Bind private caller identity (`actual`) and `technician` from `stdin` to the prepared store. |
| **`choose`** | `python -m toolshield.mosaic choose --store ./my_store --report CATEGORY` | Owner selects `BAND` or `CATEGORY` after booking in `EITHER` mode (conflicting second choice is denied). |
| **`advance`** | `python -m toolshield.mosaic advance --store ./my_store` | Advance the logical due barrier to settle any pending mandatory reporting obligation. |
| **`recover`** | `python -m toolshield.mosaic recover --store ./my_store` | Verify store consistency, settle overdue continuations on recovery, and record `MISSED_DUE_BARRIER_RECOVERED`. |
| **`revise`** | `python -m toolshield.mosaic revise --store ./my_store --contract s1.json` | Replan in place if no public event has been released (`BOUND`), or suspend ticket (`REVISION_AFTER_RELEASE`) if `BOOKED`. |
| **`inspect`** | `python -m toolshield.mosaic inspect --store ./my_store --repair` | Owner-only inspection of store state, equivalence classes, and minimal 1-edge restoration options (`find_minimal_repairs`). |

---

## 7. Evaluation, Verification & Reproducible Bundle

### 1. Run the Pytest Verification Suite (`96` items: `T01`–`T93` + 3 isolation guards)
```powershell
python -m pytest tests/mosaic -v
```
- **95 tests pass** and **1 test (`T88`) is explicitly `SKIPPED`** when the optional PyPI `mcp` package is not installed (`T86` independently verifies raw JSON-RPC 2.0 subprocess sessions across all 8 callers; when `mcp` is installed, `T88` runs and passes as well).

### 2. Audit Evidence Suites with the Read-Only Comparator
```powershell
# Audit the 30-run stratified generated suite (pinned profile: generated_stratified_v2):
python -m evaluation.mosaic.compare evidence/mosaic_v2/generated

# Audit the 7-run full-world subprocess MCP stdio release campaign (pinned profile: release_subprocess_v1):
python -m evaluation.mosaic.compare evidence/mosaic_v3_subprocess --profile release_subprocess_v1
```
*(Optional historical baseline check if the full 2,391-file `evidence/mosaic/` directory is present: `python -m evaluation.mosaic.compare evidence/mosaic/core`.)*

### 3. Build & Verify a Fresh Reproducible Candidate ZIP
```powershell
python -m evaluation.mosaic.build_bundle_zip --out .\Mosaic_Candidate_Build.zip
```
This copies all source, fixture, test, documentation, and evidence files byte-for-byte into a fresh ZIP archive (refusing to overwrite existing files), extracts the ZIP into an isolated temporary directory without the checkout on `PYTHONPATH`, compiles every `.py` file, parses every `.json` and `.jsonl` record, verifies all 49 listed source file SHA-256 digests, and executes the quickstart commands inside the extracted directory.

---

## 8. Repository Structure & Documentation Map

```
.
├── pyproject.toml                     # Package metadata & pytest configuration
├── README.md                          # Project overview, installation, quickstart & CLI guide
├── PROJECT_STATUS.md                  # Current verification & milestone status
├── IMPLEMENTATION_TRACKER.md          # W01–W36 implementation backlog tracker
├── TEST_RESULTS.md                    # T01–T93 verification matrix & results
├── ARCHITECTURE.md                    # Architectural overview & SQLite schema
├── DECISION_LOG.md                    # Engineering & security design decisions
├── KNOWN_LIMITATIONS.md               # Explicit trust assumptions & scope limits
├── toolshield/
│   ├── cli.py                         # Top-level CLI dispatcher
│   └── mosaic/                        # Core Mosaic runtime package
│       ├── contracts.py               # Wire v:1 canonical JSON parser & validators
│       ├── planner.py                 # Counterfactual prefix-trie planner
│       ├── checker.py                 # Independent reverse-order bitmask veto (A10)
│       ├── store.py                   # Transactional SQLite WAL store (synchronous=FULL)
│       ├── service.py                 # Stage machine, receipts, continuation & recovery
│       ├── host.py                    # Role-scoped tool catalogs & CLI subprocess host
│       ├── stdio.py                   # Deterministic JSON-RPC 2.0 MCP stdio server/client
│       ├── inspect.py                 # Owner store inspector & minimal 1-edge repair advisor
│       └── __main__.py                # CLI entrypoint (python -m toolshield.mosaic)
├── evaluation/
│   └── mosaic/                        # Standalone evaluation & verification package
│       ├── manifest.py                # Capture manifest & canonical JSONL helpers
│       ├── observer.py                # Standalone raw wire & MCP session prefix observer
│       ├── truth.py                   # Settled SQLite truth verifier
│       ├── native.py                  # Matched application-specific native optimizer
│       ├── controls.py                # Evaluation baseline controls (ORD, ELIG, SEQ, REJECT, FIXED)
│       ├── generate.py                # Seeded scenario generator (DEV & EVAL suites)
│       ├── run.py                     # Multi-world suite runner (in-process & subprocess)
│       ├── compare.py                 # Profiled read-only evidence comparator
│       ├── benchmark.py               # Paired alternating timing & SQLite writer ablation
│       ├── build_bundle_zip.py        # Byte-exact reproducible ZIP builder & verifier
│       └── fixtures/                  # Canonical fixtures (cases.json, heldout.json, directory.json, expected.json)
├── demo/
│   └── mosaic/                        # Judge demonstration package
│       ├── interactive.py             # Live loopback HTTP console, 6-step walkthrough & 1366x768 PNG renderer
│       ├── replay.py                  # Terminal 3-panel driver & two-phase S5 interactive chooser
│       ├── storyboard.md              # 7-command demonstration storyboard
│       └── captions.vtt               # Synchronized WebVTT captions
├── tests/
│   └── mosaic/                        # 96-item pytest suite (T01–T93 + 3 import isolation guards)
├── docs/
│   └── mosaic/                        # Specifications, operator guide, results & audit reports
│       ├── operator-guide.md          # Operator setup & workflow guide
│       ├── results.md                 # Measured evaluation & benchmark tables
│       ├── milestone-progress.md      # Milestones 1–3 progress & reproduction commands
│       ├── reconciliation-and-delta-report.md
│       └── independent-audit/         # 00–10 independent audit reports
└── evidence/                          # Persisted verification & benchmark evidence
    ├── mosaic_review_bundle/          # Regressions, source manifest, reconciliation & S5 proofs
    ├── mosaic_v2/                     # 30-run stratified generated suite & timing
    ├── mosaic_v3_subprocess/          # 7-run full-world subprocess MCP stdio campaign (352 sessions)
    ├── mosaic_v3_timing/              # 5-round paired timing & real SQLite writer ablation
    └── mosaic_judge_demo/             # 6-campaign judge walkthrough, HTML console & 1366x768 PNGs
```
