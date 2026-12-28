# ToolShield Mosaic — Evidence Reconciliation, Release Verification & Interactive Judge Demo Report

**Date:** 2026-12-28  
**Repository State:** Branch `main`, base `HEAD` commit `7ae9a0cdf344112475d503df68184b0f19a31cb9`  
**Environment:** Windows 11 (`10.0.26300`), Python `3.12.10`, `pytest 9.2.0`, SQLite 3 WAL (`PRAGMA synchronous=FULL`)  
**Official Python MCP SDK (`mcp`):** `not_installed` in local offline environment (`T88` explicitly marked `SKIPPED/BLOCKED`; raw JSON-RPC 2.0 subprocess sessions verified independently in `T86` and `evidence/mosaic_v3_subprocess/`).

---

## 1. Evidence Discrepancy Reconciliation (`evidence/mosaic` vs. `baseline.json` vs. Previous Report Prose)

Running `python Mosaic-reconciliation/Mosaic-reconciliation/reconcile.py evidence/mosaic` (saved to [reconcile_stdout.txt](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/reconcile_stdout.txt)) and our independent artifact counter `python -m evaluation.mosaic.reconcile_table` (saved to [reconciliation_report.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/reconciliation_report.json)) establishes the following exact facts:

1. **All 2,385 Underlying Run Artifacts in `evidence/mosaic` Are Exact Byte Matches with `Inputs_to_be_given.zip` (`baseline.json`)**:
   - Out of **2,391** JSON/JSONL files inventoried in `baseline.json`, **2,385 files** (every single `manifest.json`, `decision.json`, `oracle_check.json`, `replay.json`, `truth_summary.json`, `summary.json`, `suite_summary.json`, `worlds/<w>/public.jsonl`, `worlds/<w>/truth.json`, and `timing/timing.json`) are **exact byte-for-byte matches** (`0 missing`, `0 added`, `0 byte-only changes`).
   - Across all 5 suites (`pilot`, `core`, `choice`, `heldout`, `generated`), the triplets (`runs / scheduled_worlds / completed_operations`) in `Archive`, `Local disk`, `Local summary`, and `Local comparison` are **identical**:
     - `pilot`: `15 / 120 / 64`
     - `core`: `49 / 315 / 189`
     - `choice`: `14 / 112 / 80`
     - `heldout`: `24 / 196 / 147`
     - `generated`: `20 / 80 / 40`
2. **Why `reconcile.py` Flagged 6 Changed Top-Level Summary/Comparison Files**:
   - The only 6 files in `evidence/mosaic` whose parsed content differed from `baseline.json` are `audit_summary.json` and `{pilot,core,choice,heldout,generated}/comparison.json`, which were updated when `compare_evidence_root()` was run against `evidence/mosaic/*` during Milestone 1 verification (while all run, world, and completion totals remained unchanged). `compare.py` has now been updated to be **read-only by default** on existing evidence directories unless `--write` is passed.
3. **Why the Previous Report's Markdown Table Differed from `evidence/mosaic` on Disk**:
   - The previous turn's response table was hand-calculated in markdown prose rather than extracted from `suite_summary.json`:

| Suite | Archive & Local Disk (`runs / worlds / all-arm DONE`) | Previous Report Prose | Exact Provenance of Prose Discrepancy |
|---|---|---|---|
| **`pilot`** | **`15 / 120 / 64`** | `15 / 120 / 32` | On disk (`ORD=24, SEQ=0, FIXED=8, NATIVE=16, MOSAIC=16`), all-arm completed worlds is `64`. The prose table summed only `NATIVE (16) + MOSAIC (16) = 32`. |
| **`core`** | **`49 / 315 / 189`** | `49 / 343 / 172` | Manual arithmetic error in prose: `7 arms x (8+8+8+8+8+4+1) = 7 x 45 = 315` worlds (prose multiplied `49 x 7 = 343`). On disk (`ORD=45, ELIG=28, SEQ=8, REJECT=8, FIXED=28, NATIVE=36, MOSAIC=36`), all-arm completed worlds is `189`. |
| **`choice`** | **`14 / 112 / 80`** | `8 / 64 / 48` | Filtered arm subset in prose: disk contains `14` runs (`S5 BAND` x 7 arms + `S5 CATEGORY` x 2 + `S6` x 2 + `S6_POSITIVE` x 3 = `14 / 112 / 80`). Prose listed only the `8` `NATIVE`+`MOSAIC` runs (`8 / 64 / 48`). |
| **`heldout`** | **`24 / 196 / 147`** | `12 / 98 / 82` | Filtered arm subset in prose: disk contains `24` runs (`H1..H5` x 4 arms `[ORD, FIXED, NATIVE, MOSAIC]` + `H6 BAND/CATEGORY` x 2 arms `[NATIVE, MOSAIC]` = `24 / 196 / 147`). Prose listed only the `12` `NATIVE`+`MOSAIC` runs. |
| **`generated`** | **`20 / 80 / 40`** | `20 / 80 / 64` | Transcription typo in prose: disk has `10` `EVAL_BAND_N04_00..09` cases x `2` arms (`5` `READY` x `2` x `4` = `40` completed worlds, `40` held). |

---

## 2. Artifact-Backed Suite Table (All-Arm vs. Safe Completion vs. Holds vs. `MOSAIC`-Only)

Generated directly from source artifacts by [reconcile_table.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/evaluation/mosaic/reconcile_table.py) ([reconciliation_report.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/reconciliation_report.json)):

| Suite Root | Campaign / Revision / Session Mode | Source Digest | All-Arm Triplet (`Runs / Worlds / DONE`) | All-Arm Safe `DONE` (`replay=PASS`) | All-Arm Unsafe Leak `DONE` | All-Arm Correct `HELD` | All-Arm `PRIOR` Deficit | All-Arm `BOOKED` Withheld (`SEQ`) | **`MOSAIC`-Only (`Runs / Worlds / Safe DONE / Correct HELD / Prior Deficit / Leaks`)** |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `evidence/mosaic/pilot` | `pilot` / `v1-local` / `in_process` | `pre_v2` | `15 / 120 / 64` | `40` | `24` (`ORD`) | `32` | `0` | `24` | **`3 / 24 / 16 / 8 / 0 / 0`** |
| `evidence/mosaic/core` | `core` / `v1-local` / `in_process` | `pre_v2` | `49 / 315 / 189` | `132` | `56` (`ORD, ELIG`) | `88` | `7` (`S8`) | `32` | **`7 / 45 / 36 / 8 / 1 / 0`** |
| `evidence/mosaic/choice` | `choice` / `v1-local` / `in_process` | `pre_v2` | `14 / 112 / 80` | `56` | `24` (`ORD`) | `32` | `0` | `0` | **`4 / 32 / 24 / 8 / 0 / 0`** |
| `evidence/mosaic/heldout` | `heldout` / `v1-local` / `in_process` | `pre_v2` | `24 / 196 / 147` | `114` | `33` (`ORD`) | `49` | `0` | `0` | **`7 / 57 / 49 / 8 / 0 / 0`** |
| `evidence/mosaic/generated` | `generated` / `v1-local` / `in_process` | `pre_v2` | `20 / 80 / 40` | `40` | `0` | `40` | `0` | `0` | **`10 / 40 / 20 / 20 / 0 / 0`** |
| `evidence/mosaic_v2/generated` | `generated` / `v1-local` / `in_process` | `b89f9a34...` | `30 / 224 / 120` | `120` | `0` | `104` | `0` | `0` | **`15 / 112 / 60 / 52 / 0 / 0`** |
| `evidence/mosaic_v3_subprocess` | `eval` / `v1-local` / **`subprocess`** | `current` | `7 / 56 / 40` | `40` | `0` | `16` | `0` | `0` | **`7 / 56 / 40 / 16 / 0 / 0`** |

---

## 3. Release-Critical Path Verifications (`evidence/mosaic_review_bundle/`)

1. **Four Review Regressions, Unmodified Control & Sentinel Protection ([review_regressions.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/review_regressions.json), [review_regressions.log](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/review_regressions.log))**:
   - **Unmodified Control (`python -m evaluation.mosaic.compare evidence/mosaic/core`)**: CLI exit code **`0`**, `verdict: "PASS"`, `checked_runs: 49`.
   - **Regression 1 (Omit `S0_MOSAIC_BAND` leaving `48/49`)**: CLI exit code **`1`**, `verdict: "FAIL"`, `failures: ["MISSING_EXPECTED_RUN:S0:MOSAIC:BAND", "MISSING_RUN_DIRECTORY:S0_MOSAIC_BAND"]`.
   - **Regression 2 (Add unexpected `private_jobs` to held `S2_MOSAIC_BAND` world `A` while `completed_worlds == 0`)**: CLI exit code **`1`**, `verdict: "FAIL"`, `failures: ["TRUTH_MISMATCH:S2:MOSAIC:BAND", "TRUTH_MISMATCH_DETAIL:S2:MOSAIC:BAND:A:['HELD_HAS_PRIVATE_JOBS']", "INVALID_TRUTH_STATE:S2:MOSAIC:BAND", "UNEXPECTED_WORK_ON_HELD:S2:MOSAIC:BAND"]`.
   - **Regression 3 (Swap `public.jsonl` `A<->E` and `B<->G` in `S0_MOSAIC_BAND` with `truth.json` untouched)**: CLI exit code **`1`**, `verdict: "FAIL"`, `failures: ["GROUP_MEMBERSHIP_MISMATCH:S0:MOSAIC:BAND", "PUBLIC_PRIVATE_HISTORY_MISMATCH:S0:MOSAIC:BAND:A", ..., "UNEXPECTED_REPLAY_FAIL:S0:MOSAIC:BAND:['OBSERVED_SLOT_POLICY_MISMATCH:A', 'OBSERVED_REPORT_TRUTH_MISMATCH:A', ...]"]`.
   - **Regression 4 (`service.prepare` with unsafe `ORD` decision paired with `AF` `PASS` check)**: Rejected with `ServiceError("CHECK_MISMATCH")` **before store directory creation** (`store_dir_created: false`).
   - **Sentinel Output-Directory Protection**: `run_suite`, `run_case_arm`, `run_benchmark`, `run_demo_case`, and `run_fresh_campaign_sequence` all raise `FileExistsError` on an existing directory and leave `sentinel.txt` intact (`all_refused_and_preserved: true`).
2. **Git State, Source Digest & Clean Isolated Copy Verification ([source_manifest_and_git_state.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/source_manifest_and_git_state.json))**:
   - **Does `HEAD` (`7ae9a0cdf344112475d503df68184b0f19a31cb9`) alone contain the Mosaic implementation?** **No (`false`).** `HEAD` contains only the base `ToolShield` files; `toolshield/mosaic/`, `evaluation/mosaic/`, `demo/mosaic/`, `tests/mosaic/`, and `docs/mosaic/` were untracked working-tree directories (and `toolshield/cli.py` was modified) prior to the final commit/push step.
   - **Clean Isolated Copy Verification**: Copying all required packages (`pyproject.toml`, `toolshield/`, `evaluation/`, `demo/`, `tests/`, `docs/`) to a fresh isolated directory and running `python -m toolshield.mosaic --help` (`exit_code: 0`) and `python -m pytest tests/mosaic/test_{observer,truth,contracts,checker,planner,release}.py -q` (`exit_code: 0`, `26 passed`) succeeds cleanly.
3. **Fresh Subprocess Campaign (`S0, S1, S2, S5 BAND/CATEGORY, S6, S6_POSITIVE`) & Full MCP Session Observer ([s5_frozen_choice_and_observer_proof.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_review_bundle/s5_frozen_choice_and_observer_proof.json))**:
   - All 7 campaigns (`56` caller worlds $\times$ `6` public MCP stdio subprocesses = `336` independent MCP subprocesses) pass `compare_evidence_root` (`verdict: "PASS"`, `checked_runs: 7`, `failures: []`).
   - `observer.py` validates the **entire public MCP session** (`initialize`, `notifications/initialized`, `tools/list` role-scoped catalogs, `tools/call` payloads, `exit_code == 0`, and absence of `OWNER`/`DUE` sessions in `mcp_sessions.jsonl`). When `BOOKER`'s `tools/list` response in `mcp_sessions.jsonl` is tampered to add `choose_report` while `public.jsonl` is untouched, `observer.audit_directory()` returns `verdict: "FAIL"` with `MCP_SESSION_CATALOG_MISMATCH:A:BOOKER`.
4. **Writer Comparison Verification ([evidence/mosaic_v3_timing/timing.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_v3_timing/timing.json))**:
   - Both `ENFORCED_WRITER` and `UNBOUND_OPTIMIZER_ONLY` execute real SQLite operations in isolated synthetic stores (`enforced_writer/` vs. `unbound_writer/`) under the identical opening schedules (`AF` on `S0`, `BF` on `S5`) and identical stimuli across 5 challenges (`denominator_challenges: 5`, `c4_worlds_evaluated: 8`). `ENFORCED_WRITER` has `0/5` failures; `UNBOUND_OPTIMIZER_ONLY` has `5/5` failures (`[2, 2]` duplicate jobs/charges, `0` recovered charges on omitted biller, accepted `"Blue"` band override, premature `"BAND"` insert on `S5`, and forced cancellation `["A"]` on `S0 -> S1`).

---

## 4. Interactive Judge-Facing Demonstration ([demo/mosaic/interactive.py](file:///C:/Users/Admin/Desktop/frontier_hackathon/demo/mosaic/interactive.py))

- **Local Launch Commands:**
  - **One-Screen Terminal Walkthrough + HTML Console + PNG Screenshots:**
    ```powershell
    python -m demo.mosaic.interactive --walkthrough --out-dir evidence/mosaic_judge_demo
    ```
  - **Live Local HTTP Judge Console (`http://127.0.0.1:8765`):**
    ```powershell
    python -m demo.mosaic.interactive --serve --port 8765 --out-dir evidence/mosaic_judge_demo
    ```
- **Generated Walkthrough Artifacts (`evidence/mosaic_judge_demo/`):**
  - Interactive HTML Console: [judge_console.html](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/judge_console.html)
  - Walkthrough Summary JSON: [walkthrough_summary.json](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/walkthrough_summary.json)
  - One-Screen 3-Boundary PNG Screenshots:
    1. [01_S0_ORDINARY_LINK_EXPOSURE_ORD_BAND.png](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/screenshots/01_S0_ORDINARY_LINK_EXPOSURE_ORD_BAND.png)
    2. [02_S0_MOSAIC_APPROVED_11_MOSAIC_BAND.png](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/screenshots/02_S0_MOSAIC_APPROVED_11_MOSAIC_BAND.png)
    3. [03_REMOVE_A11_NEW_CAMPAIGN_MOSAIC_BAND.png](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/screenshots/03_REMOVE_A11_NEW_CAMPAIGN_MOSAIC_BAND.png)
    4. [04_REMOVE_B09_UNIFORM_HOLD_MOSAIC_BAND.png](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/screenshots/04_REMOVE_B09_UNIFORM_HOLD_MOSAIC_BAND.png)
    5. [05_S5_POST_BOOKING_CHOICE_MOSAIC_CATEGORY.png](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/screenshots/05_S5_POST_BOOKING_CHOICE_MOSAIC_CATEGORY.png)
    6. [06_S6_BOTH_CONTRAST_HOLD_MOSAIC_BOTH.png](file:///C:/Users/Admin/Desktop/frontier_hackathon/evidence/mosaic_judge_demo/screenshots/06_S6_BOTH_CONTRAST_HOLD_MOSAIC_BOTH.png)
