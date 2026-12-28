# 18 · Development status

**Targeted Engineering Pass Update (2026-12-28):** Following the 8-phase independent implementation audit (`docs/mosaic/independent-audit/`) and the 4-milestone targeted engineering pass (`Mosaic-review/`), **34 of 36 tasks (`W01`–`W34`) are `VERIFIED COMPLETE`** and **2 tasks (`W35`, `W36`) remain open (`PARTIALLY IMPLEMENTED`)** (`W35` storyboard, captions, and 3-panel replay driver are verified, awaiting live video capture; `W36` local release audit is verified, awaiting clean external environment verification and user authorization for external submission). All 70 original verification specifications (`T01`–`T70`) plus 17 adversarial and external-review hardening tests (`T71`–`T87`) pass (**90 / 90 pytest items passing**).

| Area | Status |
|---|---|
| Research | Complete |
| Product discovery | Complete |
| Product selection | Complete (Verdict B: Proceed with Refined Mosaic) |
| Product specification | Complete |
| Architecture specification | Complete and verified |
| Implementation backlog | **34 / 36 `VERIFIED COMPLETE` (`W01`–`W34`); 2 / 36 `PARTIALLY IMPLEMENTED / OPEN` (`W35`, `W36`)** |
| Testing strategy | Complete (**`90 / 90` tests passed** in `tests/mosaic/`: `T01`–`T87` + 3 isolation guards) |
| Evaluation strategy | Complete (`pilot`, `core`, `choice`, `heldout`, `generated`, `timing` persisted in `evidence/mosaic/` and `evidence/mosaic_v2/`) |
| Demonstration strategy | Driver, `--pretty` 3-panel display, two-phase `S5` post-booking choice, storyboard, and WebVTT captions verified (`W35` video file unrecorded) |
| Implementation handover | Complete |
| Application development | **VERIFIED COMPLETE & HARDENED (`D01`–`D17` Fixed)** |
| Feasibility implementation | **VERIFIED COMPLETE (Gate F & Gate A Passed)** |

## Task ledger

| ID | Increment | Status | Evidence |
|---|---|---|---|
| W01 | Freeze hand-labelled public capture | VERIFIED | `evaluation/mosaic/{manifest,observer}.py`, `fixtures/expected.json`, `T01`–`T02` |
| W02 | Challenge observer completeness | VERIFIED | `evaluation/mosaic/observer.py`, `T03`–`T06`, `T82` |
| W03 | Read private truth separately | VERIFIED | `evaluation/mosaic/truth.py`, `T07`–`T08`, `T82` |
| W04 | Freeze public contract and cases | VERIFIED | `toolshield/mosaic/contracts.py`, `fixtures/{directory,cases}.json`, `T09`–`T12` |
| W05 | Build independent veto first | VERIFIED | `toolshield/mosaic/checker.py`, `T13`–`T15`, `T72`–`T73` |
| W06 | Project obligations and alternatives | VERIFIED | `toolshield/mosaic/planner.py`, `T17, T20` |
| W07 | Select and certify decisions | VERIFIED | `toolshield/mosaic/planner.py`, `T16`–`T19` |
| W08 | Create private transaction store | VERIFIED | `toolshield/mosaic/store.py`, `T21, T38, T71` |
| W09 | Install checked scenarios | VERIFIED | `toolshield/mosaic/{service,host}.py`, `T15, T25, T27, T83` |
| W10 | Commit booking and job | VERIFIED | `toolshield/mosaic/{service,store}.py`, `T21`–`T24, T26, T83` |
| W11 | Settle truthful bill | VERIFIED | `toolshield/mosaic/service.py`, `T21`–`T23, T30` |
| W12 | Drive isolated CLI clients | VERIFIED | `toolshield/mosaic/{host,__main__}.py`, `evaluation/mosaic/run.py`, `T21, T25, T28` |
| W13 | Create pilot controls | VERIFIED | `evaluation/mosaic/{controls,native}.py`, `T49`–`T50, T83` |
| W14 | Decide Gate F | VERIFIED | `evaluation/mosaic/{run,compare}.py`, `T28, T58, T82` (**Gate F PASSED**) |
| W15 | Validate persistent continuity | VERIFIED | `toolshield/mosaic/{store,service}.py`, `T29, T33, T37, T75` |
| W16 | Handle changing constraints | VERIFIED | `toolshield/mosaic/{host,service}.py`, `T31`–`T32, T36, T76` |
| W17 | Reconcile failures and due work | VERIFIED | `toolshield/mosaic/{service,host}.py`, `T30, T38`–`T42, T81` |
| W18 | Serialize competing operations | VERIFIED | `toolshield/mosaic/{store,service}.py`, `T22, T34`–`T37` |
| W19 | Expose narrow stdio roles | VERIFIED | `toolshield/mosaic/{stdio,host}.py`, `T43`–`T46, T77, T86` |
| W20 | Capture transport and restart | VERIFIED | `evaluation/mosaic/{manifest,run,observer}.py`, `T43`–`T48, T78, T85` |
| W21 | Finish fair controls | VERIFIED | `evaluation/mosaic/{controls,native,compare}.py`, `T49`–`T50, T82` |
| W22 | Challenge public model | VERIFIED | `evaluation/mosaic/generate.py`, `fixtures/heldout.json`, `T51`–`T54, T74` |
| W23 | Build operator review | VERIFIED | `toolshield/mosaic/{inspect,__main__}.py`, `T20, T25, T32, T47` |
| W24 | Run independent evaluation | VERIFIED | `evaluation/mosaic/{run,compare}.py`, `docs/mosaic/results.md`, `T55`–`T56, T58, T82` (**Gate A PASSED**) |
| W25 | Measure timing and setup | VERIFIED | `evaluation/mosaic/benchmark.py`, `docs/mosaic/results.md`, `T57, T87` |
| W26 | Extend future semantics | VERIFIED | `toolshield/mosaic/{contracts,planner,checker}.py`, `T59`–`T60` |
| W27 | Persist one chooser | VERIFIED | `toolshield/mosaic/{store,service,host,__main__}.py`, `T61`–`T64, T85` |
| W28 | Verify branch publication | VERIFIED | `toolshield/mosaic/stdio.py`, `evaluation/mosaic/{run,observer,compare}.py`, `T59`–`T64, T85` |
| W29 | Stress future branches | VERIFIED | `evaluation/mosaic/{generate,run}.py`, `T63, T65, T74` |
| W30 | Explain smallest repair | VERIFIED | `toolshield/mosaic/inspect.py`, `T66` |
| W31 | Add fresh-case controls | VERIFIED | `demo/mosaic/replay.py`, `T67` |
| W32 | Prepare operator documentation | VERIFIED | `docs/mosaic/operator-guide.md`, `T68, T70` |
| W33 | Stage evidence-backed film | VERIFIED COMPLETE | `demo/mosaic/{replay.py,storyboard.md}`, `T55, T69, T80, T85` |
| W34 | Freeze submission candidate | VERIFIED COMPLETE | `docs/mosaic/{results.md,operator-guide.md}`, `evidence/mosaic/`, `evidence/mosaic_v2/`, `T55`–`T58, T68, T71`–`T87` |
| W35 | Record and verify film | PARTIALLY IMPLEMENTED (OPEN) | `demo/mosaic/{captions.vtt,storyboard.md,replay.py}` verified (`T69, T80, T85`); live video `.mp4`/`.webm` unrecorded |
| W36 | Audit release and submission | PARTIALLY IMPLEMENTED (OPEN / BLOCKED) | Local audit verified (`T68`–`T70`, `docs/mosaic/independent-audit/`); external submission requires user authorization |

## Milestone Execution Log

| Date / W / T | State and changed paths | Command, revision and exit | Expected / observed counts, failures, skips | Independent check and evidence path | Decision, deviation and next action |
|---|---|---|---|---|---|
| 2026-12-27 · `W01`–`W07` · `T01`–`T20` | `VERIFIED` · `evaluation/mosaic/{manifest,observer,truth}.py`, `toolshield/mosaic/{contracts,checker,planner}.py`, `tests/mosaic/test_{observer,truth,contracts,checker,planner}.py` | `python -m pytest tests/mosaic/test_observer.py tests/mosaic/test_truth.py tests/mosaic/test_contracts.py tests/mosaic/test_checker.py tests/mosaic/test_planner.py -v` · exit 0 | 23 / 23 passed, 0 failed, 0 skipped | Standalone AST/import check + hand-labelled `expected.json` + bitmask veto `A10` | Milestones I & II verified; proceed to Milestone III. |
| 2026-12-27 · `W08`–`W36` (Initial Claim) · `T21`–`T70` | `CLAIMED VERIFIED` (by previous agent) · `toolshield/mosaic/{store,service,host,stdio,inspect,__main__}.py`, `evaluation/mosaic/{native,controls,generate,run,compare,benchmark}.py`, `demo/mosaic/{replay.py,storyboard.md,captions.vtt}` | `python -m pytest tests/mosaic -v` · exit 0 | 73 / 73 passed, 0 failed, 0 skipped | Gate F (`T28`), Gate A (`T55`–`T58`), Tier B (`T59`–`T67`), Release (`T68`–`T70`) | Previous agent claimed all `W01`–`W36` complete; independent audit initiated. |
| 2026-12-27 · Independent Audit & Hardening · `T71`–`T81` | `VERIFIED COMPLETE` (`W01`–`W34`), `PARTIALLY IMPLEMENTED` (`W35, W36`) · Fixed `D01`–`D11` across `store.py`, `checker.py`, `service.py`, `stdio.py`, `observer.py`, `compare.py`, `benchmark.py`, `replay.py`, `results.md`, plus `tests/mosaic/test_audit_hardening.py` and `docs/mosaic/independent-audit/00`–`10` | `python -m pytest tests/mosaic -v` · exit 0 | 84 / 84 passed, 0 failed, 0 skipped | 4-way solver verification across 519 scenarios (30,281 candidates, 0 disagreements) + persisted `evidence/mosaic/{pilot,core,choice,heldout,generated,timing,audit_summary.json}` | All 11 discovered defects (`D01`–`D11`) fixed and verified; `W35` and `W36` classified as `PARTIALLY IMPLEMENTED`. |
| 2026-12-28 · External Review Targeted Engineering Pass (Milestones 1–4) · `T74` (expanded), `T82`–`T87` | `VERIFIED COMPLETE` (`W01`–`W34`), `PARTIALLY IMPLEMENTED / OPEN` (`W35, W36`) · Fixed `D12`–`D17` across `service.py`, `stdio.py`, `controls.py`, `observer.py`, `compare.py`, `manifest.py`, `run.py`, `benchmark.py`, `replay.py`, and `tests/mosaic/test_audit_hardening.py` | `python -m pytest tests/mosaic -v` · exit 0 | 90 / 90 passed, 0 failed, 0 skipped | `Mosaic-review/checks/mosaic_checks.py` before/after logs + 519-scenario 4-way parity (`30,281` mappings; 12 feasible / 4 infeasible named cases) + `evidence/mosaic_v2/{generated,timing}` | All 4 review milestones verified; untouched `evidence/mosaic/*` preserved and passing; `W35` and `W36` remain open. |
