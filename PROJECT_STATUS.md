# Project Status — Frontier Hackathon (ToolShield Mosaic)

**Last Updated:** 2026-12-28  
**Current Phase:** Targeted Engineering Pass (Milestones 1–4 from `Mosaic-review/`) Complete  
**Selected Product:** **ToolShield Mosaic** (`Verdict B — Proceed with Refined Mosaic`)  
**Verification Status:** **91 / 92 tests passing + 1 explicitly skipped (`T01`–`T70` + `T71`–`T89` independent audit, external-review & interactive judge walkthrough tests + 3 structural isolation guards; `T88` explicitly `SKIPPED` when optional `mcp` PyPI SDK is not installed) in `tests/mosaic/`**  
**Backlog Status:** **34 / 36 `VERIFIED COMPLETE` (`W01`–`W34`), plus Interactive Judge Demonstration (`demo/mosaic/interactive.py`) verified (`T89`); 2 / 36 `PARTIALLY IMPLEMENTED / OPEN` (`W35` video unrecorded, `W36` external submission pending)**

---

## Completed Work Summary

1. **Phase 1–4 Independent Reconstruction & Decision Gate ([VALIDATION_REPORT.md](VALIDATION_REPORT.md))**:
   - Audited all 38 files in `frontier_docs/` and `frontier_docs/Mosaic/` plus the `GitRekt` (`ToolShield 0.4.0`) repository.
   - Reached **Verdict B (Proceed with Refined Mosaic)**, incorporating Tier B (`MB01`–`MB05`) and deterministic JSON-RPC 2.0 MCP stdio framing.
2. **Phase 5–7 Full Implementation (`W01`–`W36`)**:
   - **Standalone Evaluation & Audit (`evaluation/mosaic/`)**: `manifest.py`, `observer.py`, `truth.py`, `native.py`, `controls.py`, `generate.py`, `run.py`, `compare.py`, `benchmark.py`, and fixtures `expected.json`, `directory.json`, `cases.json`, `heldout.json`.
   - **Core Runtime & Service (`toolshield/mosaic/`)**: `contracts.py`, `planner.py`, `checker.py`, `store.py`, `service.py`, `host.py`, `stdio.py`, `inspect.py`, `__main__.py`, plus `toolshield/cli.py` integration. (One authoritative copy per responsibility; no duplicated evaluation modules under `toolshield/mosaic/`.)
   - **Demonstration Package (`demo/mosaic/`)**: `replay.py`, `storyboard.md`, `captions.vtt`.
3. **External Review Targeted Engineering Pass (Milestones 1–4, `Mosaic-review/`)**:
   - **Milestone 1 (Stop False Passes & Protect Output Paths)**: Fixed `compare.py` (`D12`) so it defines expected suite rosters independently of `suite_summary.json`, resolves paths strictly under the selected evidence root, recomputes digests, uses an independent cell-partition + `checker.verify` oracle (never `planner.select`), validates held-state truth (`completed_worlds == 0` no longer excuses spurious `private_jobs`), and cross-joins every `public.jsonl` transcript to its customer row, frozen assignment, board, and `truth.json` (catching the `A<->E, B<->G` trace swap). Added overwrite refusal (`FileExistsError`) to `run.py`, `benchmark.py`, and `replay.py` (`T82`, `T84`).
   - **Milestone 2 (Enforce Approval at Install)**: Fixed `service.prepare()` (`D13`) to always execute `checker.verify(contract, decision)` on the exact canonical contract and decision, treating any caller-supplied `check` as diagnostic only and raising `ServiceError("CHECK_MISMATCH")` before store creation if they disagree. Separated intentionally unsafe baseline seeding (`ORD, ELIG, SEQ, REJECT, FIXED`) into `evaluation/mosaic/controls.py:prepare_evaluation_control_store()`. Enforced full `TECH` binding and assignment verification in `service.private_job()` (`T83`).
   - **Milestone 3 (Observable Demonstration & True Subprocess Capture)**: Removed the `idx == 0` first-caller shortcut in `run.py` (`D14`) so `--subprocess` executes every caller world in genuine independent MCP stdio subprocesses and logs full JSON-RPC session frames (`initialize`, `notifications/initialized`, `tools/list`, `tools/call`, and exit status) to `worlds/<wid>/mcp_sessions.jsonl` while keeping `OWNER` and `DUE` on the trusted service channel. Updated `demo/mosaic/replay.py` (`D15`) so `S5` (`--choose-later`) freezes booking before branch choice, rejects the conflicting choice (`DENIED`), decodes `public_audience_view` strictly from captured `public.jsonl` replies, and reports live `observed_classes` (`T85`, `T86`).
   - **Milestone 4 (Repeatable Claims & Rebuilt Benchmark)**: Promoted `T74` to execute all **519 scenarios** (`30,281` candidate mappings; reconciling **12 feasible and 4 infeasible** named cases across the 16 named fixtures). Expanded `generated` operational suite sampling (`evidence/mosaic_v2/generated`, 30 runs across $n \in \{4,6,8,10,12\}$, outcomes, and modes). Rebuilt `benchmark.py` (`evidence/mosaic_v2/timing/timing.json`) to time actual complete work + observer replay across all worlds, separate synthetic observer microbenchmarks, report `raw_native_selection_only`, list `shared_protections`, and measure the isolated operational contribution of the transactional writer (`writer_contribution_experiment`, `T87`).
