# 00 · Executive Summary — Independent Audit, Verification & Hardening of ToolShield Mosaic

**Audit Date:** 2026-12-28 (Updated after External Review Targeted Engineering Pass, `Mosaic-review/`)  
**Project:** ToolShield Mosaic (`toolshield/mosaic/`, `evaluation/mosaic/`, `tests/mosaic/`, `demo/mosaic/`)  
**Track:** Defend — Frontier Security Hackathon  
**Environment:** Windows 11 (`10.0.26300`), Python `3.12.10`, `pytest 9.2.0`, SQLite 3 WAL (`PRAGMA synchronous=FULL`)

---

## 1. Audit Mandate and Targeted Engineering Pass

Following the initial 8-phase audit (`D01`–`D11`, `T71`–`T81`), an external technical review (`Mosaic-review/REVIEW.md`, `REPRODUCE.md`, `ANTIGRAVITY-NEXT.md`) contributed executable reproduction checks (`Mosaic-review/checks/mosaic_checks.py`) against the previously uploaded snapshot. We reproduced every external review finding in fresh local synthetic stores (`scratch/before_mosaic_checks.log`) while preserving all original `evidence/mosaic/*` roots untouched, and completed all 4 targeted engineering milestones (`D12`–`D17`, `T82`–`T87`):

1. **Milestone 1 — Stop the False Passes & Protect Output Paths (`D12`, `D16`, `T82`, `T84`)**:
   - Reproduced and eliminated all 3 comparator false passes on temporary synthetic copies of `evidence/mosaic/core`:
     1. Omitting `S0 MOSAIC BAND` (`48/49` runs) -> now fails with `MISSING_EXPECTED_RUN:S0:MOSAIC:BAND` and `MISSING_RUN_DIRECTORY:S0_MOSAIC_BAND`.
     2. Adding an unexpected `private_jobs` entry to held `S2 MOSAIC BAND` world `A` while leaving `completed_worlds == 0` -> now fails with `TRUTH_INVALID_ON_DISK:S2:MOSAIC:A:HELD_HAS_PRIVATE_JOBS`.
     3. Exchanging `public.jsonl` files `A<->E` and `B<->G` in `S0 MOSAIC BAND` while leaving `truth.json` untouched -> now fails with `REPLAY_VERDICT_MISMATCH:S0:MOSAIC:FAIL!=PASS` (`WORLD_SLOT_MISMATCH_EXPECTED_POLICY`, `WORLD_BAND_MISMATCH_CONTRACT`) and `PUBLIC_TRUTH_JOIN_FAIL:S0:MOSAIC:A:PUBLIC_BAND_MISMATCH_TRUTH_BAND:Blue!=Red`.
   - `compare.py` now uses an independent cell-partition + `checker.verify` oracle (never `planner.select`), resolves paths strictly under the selected evidence root, recomputes input digests, and joins each world's `public.jsonl` to its customer row, frozen assignment, stage, board, and `truth.json`.
   - `run.py`, `benchmark.py`, and `replay.py` now refuse existing output directories (`FileExistsError`) without deleting content (`T84`).
2. **Milestone 2 — Enforce Approval at Install (`D13`, `T83`)**:
   - Reproduced and fixed the internal contract bypass in `service.prepare()`: it now always computes `checker.verify(contract, decision)` on the exact canonical contract and decision, treating any caller-supplied `check` as diagnostic only and raising `ServiceError("CHECK_MISMATCH")` before store creation when they disagree.
   - Separated intentionally unsafe evaluation controls (`ORD, ELIG, SEQ, REJECT, FIXED`) into `evaluation/mosaic/controls.py:prepare_evaluation_control_store()`.
   - Enforced full `TECH` binding and assignment verification in `service.private_job()`.
3. **Milestone 3 — Make the Demonstration Observable (`D14`, `D15`, `T85`, `T86`)**:
   - Removed the `idx == 0` first-caller subprocess shortcut in `run.py` so `--subprocess` executes all worlds in independent MCP stdio subprocesses and logs full JSON-RPC session frames (`initialize`, `notifications/initialized`, `tools/list`, `tools/call`, and exit code) to `worlds/<wid>/mcp_sessions.jsonl` while keeping `OWNER` and `DUE` on the trusted service channel.
   - Updated `demo/mosaic/replay.py` so `S5` (`--choose-later`) freezes and shows the booking (`09=ABEG, 11=CDFH`) before branch choice, rejects a conflicting choice (`DENIED`), decodes `public_audience_view` strictly from captured `public.jsonl` replies, and reports live `observed_classes`.
4. **Milestone 4 — Make Claims Repeatable (`D17`, `T74`, `T87`)**:
   - Expanded `T74` to execute all **519 scenarios** (`30,281` examined candidate mappings; reconciling **12 feasible and 4 infeasible** named cases across the 16 named fixtures).
   - Executed a stratified 30-run generated operational suite (`evidence/mosaic_v2/generated/comparison.json`) across $n \in \{4,6,8,10,12\}$, outcomes (`READY`/`INFEASIBLE`), and modes (`BAND`, `EITHER`, `BOTH`, `NONE`), plus `EVAL_BAND_STRESS_N12`.
   - Rebuilt `benchmark.py` (`evidence/mosaic_v2/timing/timing.json`) to time actual complete multi-world store work + observer replay, keep synthetic observer timing separate (`synthetic_observer_microbench_us`), report `raw_native_selection_only`, list `shared_protections`, and measure `writer_contribution_experiment` (`ENFORCED_WRITER` vs. `UNBOUND_OPTIMIZER_ONLY`).

---

## 2. Headline Audit Summary

| Audit Metric | Previous Agent Claim | After Initial Audit (`2026-12-27`) | Final State After External Review Pass (`2026-12-28`) |
|---|---|---|---|
| **Backlog Tasks (`W01`–`W36`)** | 36 / 36 `VERIFIED` | 34 / 36 `VERIFIED COMPLETE`, 2 `PARTIALLY IMPLEMENTED` | **34 / 36 `VERIFIED COMPLETE`** (`W01`–`W34`), **2 / 36 `PARTIALLY IMPLEMENTED / OPEN`** (`W35` video unrecorded; `W36` external submission blocked on user authorization) |
| **Pytest Suite (`tests/mosaic/`)** | 73 / 73 passing | 84 / 84 passing (`T01`–`T81`) | **90 / 90 passing (`T01`–`T87` + 3 isolation guards, `0` failed, `0` skipped)** |
| **Executable Solver Parity (`T74`)** | 16 named cases in `T74` | 16 named cases in `T74` (519 via ad-hoc script; `11/5` miscount in `audit_summary.json`) | **All 519 scenarios (`30,281` candidates) executed inside `T74` with `0` disagreements**; 16 named cases reconciled (`12` `READY`, `4` `INFEASIBLE`) |
| **External Review Reproduction (`mosaic_checks.py`)** | — | 3 false passes on corrupted `core` copies + `service.prepare` accepted `ORD` paired with `AF` check | **All 3 corrupted copies return `FAIL` (nonzero exit) and `service.prepare` raises `ServiceError("CHECK_MISMATCH")`**; untouched `evidence/mosaic/*` and `evidence/mosaic_v2/*` return `PASS` |
| **Defects Discovered & Fixed** | 0 reported | 11 (`D01`–`D11`) | **17 (`D01`–`D17`: 9 P0, 6 P1, 2 P2) fixed and verified with regression tests `T71`–`T87`** |
