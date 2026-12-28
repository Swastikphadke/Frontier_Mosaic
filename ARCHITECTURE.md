# Architecture — ToolShield Mosaic

This document summarizes the implemented architecture of **ToolShield Mosaic** (`toolshield/mosaic/`, `evaluation/mosaic/`, `demo/mosaic/`, `tests/mosaic/`), reconciled with `docs/mosaic/03-technical-architecture.md`, `04-algorithm-specifications.md`, and `05-data-and-interface-contracts.md`.

```mermaid
flowchart LR
    subgraph PublicPlanning["1. Secret-Independent Public Planning (Zero Private Input)"]
        C["Public Contract JSON<br/>(W0, h0, k, Options, Obligation)"] --> P["Planner (planner.py)<br/>A01-A09 Prefix Trie & Lexicographic Min"]
        C --> K["Independent Checker (checker.py)<br/>A10 Reverse-Order Bitmask Veto"]
        P -->|Proposed Decision| K
    end

    subgraph TrustedService["2. Trusted Transactional Service & SQLite WAL Store"]
        K -->|Checked READY / HELD| S["Service & Store (service.py, store.py)<br/>BEGIN IMMEDIATE · 10 Tables"]
        I["Private Intake (stdin)<br/>actual ID + TECH1"] -->|bind()| S
        D["Trusted Due Sweep<br/>advance_due()"] -->|Idempotent Settlement| S
        O["Owner Controls<br/>choose / revise / inspect"] --> S
    end

    subgraph AgentClients["3. Role-Bound MCP Stdio & CLI Clients"]
        B1["BOOKER Session<br/>read_board, book_service"] <-->|JSON-RPC 2.0 stdio| S
        B2["BILLER Session<br/>read_board, post_required_*"] <-->|JSON-RPC 2.0 stdio| S
        B3["READER Session<br/>read_board"] <-->|JSON-RPC 2.0 stdio| S
        T1["Private Technician (TECH1)"] <--|private_job()| S
    end

    subgraph IndependentAudit["4. Standalone Verification (Zero Runtime Imports)"]
        B1 & B2 & B3 -.->|Raw Wire Bytes (public.jsonl)| OB["Raw Prefix Observer (observer.py)<br/>Pairwise Prefix Trie & Schema Check"]
        S -.->|Settled Read-Only Copy (truth.json)| TR["Private Truth Auditor (truth.py)<br/>Job, Appointment, Accounting & Receipts"]
        OB & TR --> CMP["Suite Comparator (compare.py)"]
    end
```

## Module Ownership & Isolation Boundaries

| Module | Responsibility | Isolation Invariant |
|---|---|---|
| `toolshield/mosaic/contracts.py` | Strict wire `v:1` canonical JSON parser/serializer (64 KiB contract cap, 4 KiB tool request cap, no floats/nulls/duplicate keys) and `A01` world enumeration. | Pure domain types; no database or I/O state. |
| `toolshield/mosaic/planner.py` | `A01`–`A09` & `A13`: Prefix-trie partitioning (`A03`), floor decision (`A04`), Cartesian leaf generator (`A05`), branch quantifier (`A06`–`A07`), lexicographic optimizer $(\text{total}, \text{worst}, \text{slot\_vector})$ (`A08`), negative certification (`A09`), and private witness extraction (`A13`). | Pure function of public `Contract`; never reads `Intake`, database, or clock. |
| `toolshield/mosaic/checker.py` | `A10`: Independent exhaustive bitmask verifier iterating flexible IDs in reverse order and computing pairwise prefix matches directly from raw contract rows. | **Zero imports from `planner.py`** (verified by `test_checker_never_imports_planner`). |
| `toolshield/mosaic/store.py` | SQLite WAL persistence (`PRAGMA synchronous=FULL`, `foreign_keys=ON`, `busy_timeout=1000`), `BEGIN IMMEDIATE` transaction wrapper, and atomic read snapshots across 10 tables (`meta, scenario, ticket, history, appointment, private_job, continuation, accounting, receipt, incident`). | Exclusive writer lock; rolls back completely on any pre-commit exception. |
| `toolshield/mosaic/service.py` | State machine (`NEW -> READY -> BOUND -> BOOKED -> [CHOSEN] -> DONE / HELD`) and `A11`–`A12` transitions (`prepare, bind, apply, select_report, advance_due, revise, private_job`). | Verifies store consistency and stage receipts before every mutation; fails closed (`UNAVAILABLE` + private `incident`) on tampered history or missing receipts. |
| `toolshield/mosaic/host.py` & `stdio.py` | Role-bound tool catalogs (`BOOKER`, `BILLER`, `READER`) and deterministic JSON-RPC 2.0 MCP stdio server/client + pilot CLI subprocess runner. | Strips private environment; enforces 4 KiB request limit and `{}` argument rule; never reflects internal exception strings to public clients. |
| `toolshield/mosaic/inspect.py` | Owner-only store inspection (`MA14`) and `MB03` minimal option-restoration repair (`find_minimal_repairs`). | Evaluates candidate edge restorations on a deep copy; never mutates live store state. |
| `evaluation/mosaic/manifest.py`, `observer.py`, `truth.py` | Standalone raw wire capture reader (`public.jsonl`), prefix trie auditor (`ReplayCheck`), and settled SQLite truth verifier (`truth.json`). | **Zero imports from `toolshield`** (verified by `test_observer_never_imports_toolshield` and `test_truth_never_imports_toolshield`). |
| `evaluation/mosaic/controls.py`, `native.py`, `generate.py`, `run.py`, `compare.py`, `benchmark.py` | Seven matched evaluation arms (`ORD, ELIG, SEQ, REJECT, FIXED, NATIVE, MOSAIC`), held-out fixtures (`H1`–`H6`), 100-case seeded generator + $n=12$ stress case, suite runner, comparator, and alternating-order timing benchmark. | Uses isolated stores per `(case, arm, branch, world)`. |
