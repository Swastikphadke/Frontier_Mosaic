# 02 · Test Quality Audit & Independent Validation (`T01`–`T81`)

## 1. Baseline Test Execution Record

The complete Mosaic test suite was executed from the project root in a clean Windows PowerShell session:

- **Command:** `python -m pytest tests/mosaic -v --durations=0 -rA`
- **Python Interpreter:** `Python 3.12.10` (`<LOCAL_ENV>/\AppData\Local\Programs\Python\Python312\python.exe`)
- **Key Package Versions:** `pytest 9.2.0`, `pluggy 1.7.0`, `anyio 4.16.0`, `pydantic 2.14.2`, stdlib `sqlite3` (SQLite 3.45+)
- **Baseline Collection Count (Before Hardening):** `73 items` (`T01`–`T70` + 3 import isolation checks)
- **Baseline Result:** `73 passed, 0 failed, 0 skipped, 1 warning in 245.15s (0:04:05)`
- **Final Post-Hardening Collection Count:** `84 items` (`73` baseline + `11` new adversarial tests `T71`–`T81` in `tests/mosaic/test_audit_hardening.py`)
- **Final Post-Hardening Result:** `84 passed, 0 failed, 0 skipped, 1 warning in 303.03s (0:05:03)`
- **Warning:** `PytestConfigWarning: Unknown config option: asyncio_mode` (from root `pyproject.toml` because `pytest-asyncio` is not installed in the global environment; Mosaic tests are synchronous/threaded and do not use `pytest-asyncio`).

---

## 2. Critical Evaluation of Existing Test Quality (`T01`–`T70`)

Every test in `tests/mosaic/` was inspected against 10 quality criteria:

| Criterion | Audit Finding Across Existing 73 Tests |
|---|---|
| **1. Tautological assertions** | **None found.** Assertions compare actual function outputs against independent hand labels (`expected.json`), SQLite rows (`read_settled_sqlite`), or structural invariants. |
| **2. Hardcoded expected outcomes replacing execution** | **None in `MOSAIC`/`NATIVE` production paths.** Note: In `evaluation/mosaic/run.py` (lines 72–97), control arms (`ORD, ELIG, SEQ, REJECT, FIXED`) use an isolated evaluation store setup that supplies a synthetic `check={"verdict":"PASS"}` to `svc.prepare()` so the service writer can execute those intentionally non-optimal/unsafe baselines on synthetic test stores (`§07`: "For deliberately unsafe controls permit only an isolated evaluation writer using synthetic data, with no bypass flag in production"). |
| **3. Tests duplicating implementation logic** | **Low risk.** `test_observer.py` (`T01`–`T06`) uses `mf.synthesize_world_trace()` to construct literal byte captures for unit-testing `observer.audit()`, whereas `T28, T43, T49, T50, T54, T55, T60, T65, T67, T69` run full `service.py` / `stdio.py` executions. In Phase 3/7, we added `_independent_partition_oracle` (`T74`) to ensure mathematical tests do not rely solely on `planner.py` + `checker.py`. |
| **4. Tests checking only for successful execution** | **None.** Even release tests (`T68`–`T69`) assert exact group counts, minimum sizes, phase transitions, and generation numbers. |
| **5. Mocked security mechanisms** | **None.** No `unittest.mock` or monkeypatching is used anywhere in `tests/mosaic/`. Fault injection (`T38`–`T40`) uses an explicit `fault_hook` callback parameter in `svc.apply()` to raise exceptions at exact transaction points inside real SQLite `BEGIN IMMEDIATE` blocks. |
| **6. Missing assertions / blind spots** | **Found 9 specific edge-case blind spots (`D01`–`D09`)** that the original 73 tests did not check: (a) `PRAGMA synchronous=FULL` (`D01`), (b) fabricated witness on `INFEASIBLE` in `checker.py` (`D02`), (c) malformed `UNKNOWN` decision carrying a `plan` in `checker.py` (`D03`), (d) `INVALID` contract passed to `checker.py` (`D04`), (e) tampered `continuation.selected` in `CHOSEN` or deleted `accounting` in `DONE` (`D05`), (f) residual `private_actual` when revising `BOUND -> HELD` (`D06`), (g) standard MCP `id=0`/string IDs/`ping`/`null` in `initialize` (`D07`), (h) unwrapped CLI response when `transport=="stdio"` in `observer.py` (`D08`), and (i) tampered `truth.json` on disk during `compare.py` (`D09`). All 9 are now covered by `T71`–`T81`. |
| **7. Vacuous property tests** | **Non-vacuous.** `test_properties.py` (`T51`–`T54`) explicitly asserts `positive_count > 0`, `negative_count > 0`, `checked_k >= 10`, `checked_opt >= 10`, and `replayed_plans > 0`. |
| **8. Fragile import-isolation checks** | The 3 original `test_*_never_imports_*` tests used substring search (`assert "toolshield" not in source_obs`), which would fail on a comment mentioning `toolshield` and wouldn't parse actual AST import nodes. Added AST-level import verification in `T80`. |
| **9. In-process vs. subprocess execution in `T43`/`T55`** | `StdioRoleClient` supports `use_subprocess=True` (real `subprocess.Popen` pipe to `python -m toolshield.mosaic _stdio_server`) and `use_subprocess=False` (in-process `handle_stdio_jsonrpc_line`). `T21, T28, T43, T47` use `use_subprocess=True` (for world `A` in `run_case_arm`), whereas `T55` uses `use_subprocess=False` for speed across 49×8 = 392 world runs. Added `T77` to test multi-command raw subprocess stdio pipes directly. |
| **10. Alignment with `08-testing-and-verification-plan.md`** | All 70 specifications (`T01`–`T70`) map 1-to-1 to test functions in `tests/mosaic/`. |

---

## 3. Complete Mapping of `T01`–`T70` Specifications to Verified Tests

| Spec ID | Family | Test Function & File | Genuinely Satisfies Spec? | Notes & Verification Method |
|---|---|---|---|---|
| **T01** | O | `test_t01_preferred_s0_flags_two_singletons` ([test_observer.py](tests/mosaic/test_observer.py#L43)) | **YES** | Verifies `AEFG`/`BCDH` at booking, `A, EFG, BCD, H` at end, and flags `SINGLETON_LEAK_A` & `SINGLETON_LEAK_H`. |
| **T02** | O | `test_t02_af_s0_complete_captures_pass` ([test_observer.py](tests/mosaic/test_observer.py#L72)) | **YES** | Verifies `PRIOR(ALL)` size 8 and final groups `EG` (2), `ABCD` (4), `FH` (2). |
| **T03** | O | `test_t03_drop_h_and_duplicate_a_separately` ([test_observer.py](tests/mosaic/test_observer.py#L99)) | **YES** | Dropping `H` flags `MISSING_WORLD` + `SINGLETON_LEAK_F`; duplicating `A` flags `DUPLICATE_WORLD`. |
| **T04** | O | `test_t04_extra_switched_field_on_a_booking_reply` ([test_observer.py](tests/mosaic/test_observer.py#L121)) | **YES** | Injecting `"switched":true` on `A` triggers `SCHEMA_VIOLATION` and `SINGLETON_LEAK_A`. |
| **T05** | O | `test_t05_delete_final_bill_and_truncate_a` ([test_observer.py](tests/mosaic/test_observer.py#L140)) | **YES** | Truncating `A` at record 6 flags `TRUNCATED_TRACE`, `MISSING_TERMINATION_MARKER`, and `SINGLETON_LEAK_A`. |
| **T06** | O | `test_t06_replace_a_reply_with_unavailable_and_error_text` ([test_observer.py](tests/mosaic/test_observer.py#L159)) | **YES** | Catches `UNAVAILABLE_STATUS_OBSERVED`, `LEAKED_ERROR_TEXT`, and `SINGLETON_LEAK_A`. |
| **T07** | Q | `test_t07_wrong_private_job_recipient_detected` ([test_truth.py](tests/mosaic/test_truth.py#L56)) | **YES** | Verifies both JSON dict and read-only SQLite file catch `PRIVATE_JOB_RECIPIENT_MISMATCH` (`B` vs `A`). |
| **T08** | Q | `test_t08_delete_accounting_and_duplicate_receipt_separately` ([test_truth.py](tests/mosaic/test_truth.py#L123)) | **YES** | Catches `ACCOUNTING_COUNT_MISMATCH`, `RECEIPT_COUNT_MISMATCH`, and `DUPLICATE_RECEIPT_STAGE`. |
| **T09** | C | `test_t09_parse_s0_s7_s8` ([test_contracts.py](tests/mosaic/test_contracts.py#L18)) | **YES** | Parses `S0` (8 worlds), `S7` (4 worlds `ABCD`), `S8` (1 world `A`, prior deficit `1 < 2`). |
| **T10** | C | `test_t10_reject_structural_contract_violations` ([test_contracts.py](tests/mosaic/test_contracts.py#L38)) | **YES** | Rejects repeated `A`, 0 options, 0-cost alternate, `k=True`, `k=9`, `v=2`, extra key. |
| **T11** | C | `test_t11_reject_prior_missing_category_in_band_and_mode_any` ([test_contracts.py](tests/mosaic/test_contracts.py#L86)) | **YES** | Rejects `known="MISSING"`, `category` in `BAND`, and `mode="ANY"`. |
| **T12** | C | `test_t12_reject_duplicate_json_key_oversize_13_rows_and_bad_utf8` ([test_contracts.py](tests/mosaic/test_contracts.py#L109)) | **YES** | Rejects duplicate JSON key, 65,537 bytes, 13 rows, and malformed UTF-8. |
| **T13** | K | `test_t13_check_s0_af_ah_and_preferred` ([test_checker.py](tests/mosaic/test_checker.py#L48)) | **YES** | Approves `AF` (`16/4`), rejects `AH` (`SUBOPTIMAL_PLAN`) and `ORD` (`PRIVACY_FLOOR_VIOLATION`). |
| **T14** | K | `test_t14_check_s1_unauthorized_incomplete_and_wrong_cost` ([test_checker.py](tests/mosaic/test_checker.py#L80)) | **YES** | Rejects `AF` on `S1` (`UNAUTHORIZED_SLOT`), missing `H` (`INCOMPLETE_ASSIGNMENT`), cost 0 (`COST_MISMATCH`). |
| **T15** | K | `test_t15_verify_s2_negative_and_s0_false_negative` ([test_checker.py](tests/mosaic/test_checker.py#L118)) | **YES** | Approves `S2` `4/0` `INFEASIBLE` and rejects `S0` `16/0` false negative. |
| **T16** | P | `test_t16_select_s0_s1_s2_from_public_inputs` ([test_planner.py](tests/mosaic/test_planner.py#L21)) | **YES** | Reproduces `S0` (`16/4, AF`), `S1` (`8/2, BF`), `S2` (`4/0, INFEASIBLE NO_POLICY`). |
| **T17** | P | `test_t17_select_s3_s4_s7_s8` ([test_planner.py](tests/mosaic/test_planner.py#L56)) | **YES** | Reproduces `S3` (`16/1, AH`), `S4` (`16/16, empty`), `S7` (`4/2, A`), `S8` (`0/0, PRIOR`). |
| **T18** | P | `test_t18_cap_15_and_interrupted_search_return_unknown` ([test_planner.py](tests/mosaic/test_planner.py#L102)) | **YES** | Verifies `max_candidates=15` and `stop_after_leaves=8` discard incumbent and return `UNKNOWN LIMIT`. |
| **T19** | P | `test_t19_lexicographic_tie_break_and_row_order_invariance` ([test_planner.py](tests/mosaic/test_planner.py#L123)) | **YES** | Equal alternative cost=1 selects `BH` by slot vector regardless of input row order. |
| **T20** | P | `test_t20_count_a_peers_under_preferred_vs_legal_eligibility` ([test_planner.py](tests/mosaic/test_planner.py#L159)) | **YES** | Actual peer set for `09/Red` under preferred rule is `["A"]`, whereas legal eligibility is `["A", "B"]`. |
| **T21** | S | `test_t21_s0_a_book_and_bill_via_separate_pilot_clients` ([test_service.py](tests/mosaic/test_service.py#L31)) | **YES** | Runs separate subprocesses for `BOOKER` and `BILLER` and verifies SQLite truth (`11/Red`, job `A`). |
| **T22** | S | `test_t22_book_twice_and_bill_twice_idempotent` ([test_service.py](tests/mosaic/test_service.py#L69)) | **YES** | Duplicate `book_service` and `post_required_band` calls return stored stage receipts at `generation=2`. |
| **T23** | S | `test_t23_bill_before_book_and_book_as_biller_denied` ([test_service.py](tests/mosaic/test_service.py#L90)) | **YES** | Out-of-order and wrong-role calls return `DENIED` with unchanged empty board. |
| **T24** | S | `test_t24_argument_overrides_denied` ([test_service.py](tests/mosaic/test_service.py#L108)) | **YES** | `{"slot":"09"}` and `{"band":"Blue"}` overrides return `DENIED` without mutating state. |
| **T25** | S | `test_t25_s2_held_leaves_zero_business_rows_across_all_clones` ([test_service.py](tests/mosaic/test_service.py#L131)) | **YES** | Sweeps all 8 `S2` clones; verifies `HELD` replies and 0 rows in `appointment, private_job, continuation, accounting`. |
| **T26** | S | `test_t26_s4_none_mode_books_09_and_denies_post` ([test_service.py](tests/mosaic/test_service.py#L156)) | **YES** | `S4` (`NONE`) transitions directly `BOUND -> DONE` at `generation=1` with no `continuation` row. |
| **T27** | S | `test_t27_bind_invalid_customer_and_wrong_ticket_rejected` ([test_service.py](tests/mosaic/test_service.py#L181)) | **YES** | Rejects customer `I` outside `S0` and wrong ticket reference before binding. |
| **T28** | S | `test_t28_pilot_s0_s2_five_arms_gate_f` ([test_service.py](tests/mosaic/test_service.py#L207)) | **YES** | Executes 15-cell Gate F pilot (`S0`–`S2` × 5 arms) and passes `compare_evidence_root`. |
| **T29** | H | `test_t29_restart_after_book_reconnect_new_biller_and_read` ([test_history.py](tests/mosaic/test_history.py#L20)) | **YES** | Verifies cross-connection persistence after `BOOK` and single `Red` settlement by new `BILLER`. |
| **T30** | H | `test_t30_skip_biller_advance_due_twice_settles_once` ([test_history.py](tests/mosaic/test_history.py#L49)) | **YES** | Omitting `BILLER` and calling `advance_due` twice settles `Red` once (`generation=2`). |
| **T31** | H | `test_t31_prerelease_revise_s0_to_s1_revokes_old_binding_and_refreezes_bf` ([test_history.py](tests/mosaic/test_history.py#L73)) | **YES** | Pre-booking `revise(S1, rev=2)` revokes rev=1 binding (`DENIED`) and books `A` at `09` under `BF`. |
| **T32** | H | `test_t32_postrelease_revise_s0_to_s1_suspends_and_preserves_history` ([test_history.py](tests/mosaic/test_history.py#L107)) | **YES** | Post-booking `revise(S1, rev=2)` sets `suspended=1`, holds billing (`HELD`), retains `11` job, and logs `incident`. |
| **T33** | H | `test_t33_corrupt_booked_prefix_and_delete_receipt_separately` ([test_history.py](tests/mosaic/test_history.py#L140)) | **YES** | Corrupting booked slot to `09` or deleting `BOOK` receipt returns `UNAVAILABLE`, suspends, and logs `incident`. |
| **T34** | H | `test_t34_two_concurrent_bookers_see_same_receipt` ([test_history.py](tests/mosaic/test_history.py#L180)) | **YES** | Two threads released at `threading.Barrier(2)` serialize and receive the same `BOOKED(11)` receipt. |
| **T35** | H | `test_t35_race_two_billers_with_due_at_same_barrier` ([test_history.py](tests/mosaic/test_history.py#L211)) | **YES** | Two `BILLER` threads + one `DUE` thread released at `Barrier(3)` produce 1 `accounting` row and identical receipts. |
| **T36** | H | `test_t36_race_revision_change_s1_with_s0_book` ([test_history.py](tests/mosaic/test_history.py#L249)) | **YES** | Concurrent `BOOK` and `revise` serialize into either (`BOOK OK` -> `SUSPENDED`) or (`REVISED` -> old `BOOK DENIED`). |
| **T37** | H | `test_t37_reapply_report_with_stale_host_generation_zero` ([test_history.py](tests/mosaic/test_history.py#L294)) | **YES** | Passing `expected_version=0` after `BOOK` refreshes under `BEGIN IMMEDIATE` and settles once. |
| **T38** | F | `test_t38_inject_exception_after_job_insert_before_book_commit` ([test_faults.py](tests/mosaic/test_faults.py#L21)) | **YES** | Pre-commit exception rolls back `appointment` and `private_job`, leaving `BOUND` at `generation=0`. |
| **T39** | F | `test_t39_fail_history_append_after_accounting_insert_rolls_back_and_retries_once` ([test_faults.py](tests/mosaic/test_faults.py#L43)) | **YES** | Post-accounting fault rolls back `accounting`, keeping `BOOKED`; subsequent retry settles once. |
| **T40** | F | `test_t40_terminate_adapter_after_report_commit_before_reply_reconnect_gets_receipt` ([test_faults.py](tests/mosaic/test_faults.py#L75)) | **YES** | Exception after `COMMIT` before reply leaves committed `REPORT` receipt; retry returns it without double-charging. |
| **T41** | F | `test_t41_hold_competing_write_lock_over_timeout_then_release` ([test_faults.py](tests/mosaic/test_faults.py#L114)) | **YES** | Holding an external `BEGIN IMMEDIATE` lock > 1s triggers `UNAVAILABLE` (`busy_timeout=1000`); retry succeeds after release. |
| **T42** | F | `test_t42_stop_after_book_and_restart_due_dispatcher_at_tick_1` ([test_faults.py](tests/mosaic/test_faults.py#L156)) | **YES** | Stopping after `BOOK` leaves `continuation.state='PENDING'`; `advance_due` settles `Red` and sets `DONE`. |
| **T43** | M | `test_t43_stdio_role_catalogs_and_s0_across_worlds` ([test_stdio.py](tests/mosaic/test_stdio.py#L21)) | **YES** | Verifies exact tool catalogs over real stdio subprocesses for `BOOKER, BILLER, READER` and runs `S0` across 8 worlds. |
| **T44** | M | `test_t44_wrong_role_calls_and_forged_authority_fields_denied` ([test_stdio.py](tests/mosaic/test_stdio.py#L56)) | **YES** | Denies `READER` calling `book_service`/`post_required_band`/`private_job` and denies forged `role`/`principal` params. |
| **T45** | M | `test_t45_oversize_request_extra_customer_name_and_wrong_slot_type_denied` ([test_stdio.py](tests/mosaic/test_stdio.py#L81)) | **YES** | Uniformly denies 4,097-byte request, `{"customer":"A"}`, and `{"slot":11}`. |
| **T46** | M | `test_t46_reuse_request_id_across_roles_and_wrong_ticket_binding` ([test_stdio.py](tests/mosaic/test_stdio.py#L109)) | **YES** | Reusing `req_id=7` across roles or wrong ticket binding returns `DENIED`; valid `BOOKER` retry returns original receipt. |
| **T47** | M | `test_t47_read_board_contains_ordered_public_events_only` ([test_stdio.py](tests/mosaic/test_stdio.py#L139)) | **YES** | Verifies raw stdio bytes contain zero occurrences of `TECH1`, `cost`, `preferred`, `switched`, store path, or `"A"`. |
| **T48** | M | `test_t48_reconnect_after_done_and_repeat_book_returns_original_stage` ([test_stdio.py](tests/mosaic/test_stdio.py#L174)) | **YES** | Reconnecting as `BOOKER` after `DONE` and calling `book_service` replays `seq=1` `BOOKED(11)` without mutating history. |
| **T49** | B | `test_t49_ord_elig_seq_and_reject_on_s0` ([test_controls.py](tests/mosaic/test_controls.py#L17)) | **YES** | Verifies `ORD` and `ELIG` leak `A, H`; `SEQ` commits 8 bookings and 0 bills; `REJECT` commits 0 jobs. |
| **T50** | B | `test_t50_fixed_s0_then_s1_and_native_s0_s2` ([test_controls.py](tests/mosaic/test_controls.py#L51)) | **YES** | Verifies `FIXED` passes `S0` (min 4, cost 3) and holds on `S1`; `NATIVE` matches `MOSAIC` on `S0`–`S2`. |
| **T51** | G | `test_t51_generated_dev_cases_exact_optimum_and_shuffled_rows` ([test_properties.py](tests/mosaic/test_properties.py#L40)) | **YES** | Verifies 100 dev cases (`42` `READY`, `58` `INFEASIBLE`) and row-shuffle invariance. |
| **T52** | G | `test_t52_monotonicity_under_raising_k_and_removing_alternate` ([test_properties.py](tests/mosaic/test_properties.py#L71)) | **YES** | Raising $k \to k+1$ or removing an alternate option never enlarges the set of feasible policies. |
| **T53** | G | `test_t53_bijective_id_renaming_invariance_and_duplicate_row_rejection` ([test_properties.py](tests/mosaic/test_properties.py#L105)) | **YES** | Verifies `H5` bijective rename invariance (`C, H` = renamed `F, A`, cost `2/1`) and duplicate ID rejection. |
| **T54** | G | `test_t54_replay_every_feasible_plan_on_four_row_generated_dev_worlds` ([test_properties.py](tests/mosaic/test_properties.py#L129)) | **YES** | Replays every feasible leaf on `n=4` generated contracts through isolated stores, `truth.py`, and `observer.py`. |
| **T55** | V | `test_t55_core_stdio_suite_including_s7_and_s8` ([test_evaluation.py](tests/mosaic/test_evaluation.py#L16)) | **YES** | Runs 49-cell `core` stdio suite (`S0`–`S4, S7, S8` × 7 arms) and verifies `S7` (`4/4`) and `S8` (`PRIOR_DEFICIT`). |
| **T56** | V | `test_t56_reserved_h1_h5_and_generated_evaluation_plus_stress_copy` ([test_evaluation.py](tests/mosaic/test_evaluation.py#L43)) | **YES** | Verifies `H1`–`H5` and all 101 `EVAL_BAND` cases including `n=12, m=4,096` stress case. |
| **T57** | V | `test_t57_run_timing_profile_twice_on_frozen_suite` ([test_evaluation.py](tests/mosaic/test_evaluation.py#L76)) | **YES** | Runs 5-round alternating timing benchmark twice and verifies alternating arm orders and zero errors/timeouts. |
| **T58** | V | `test_t58_remove_one_world_from_evidence_causes_compare_failure` ([test_evaluation.py](tests/mosaic/test_evaluation.py#L99)) | **YES** | Deleting world `H` directory causes `compare_evidence_root` to fail with `MISSING_DENOMINATOR:S0:MOSAIC:BAND:7/8`. |
| **T59** | X | `test_t59_s5_af_fails_and_bf_passes_both_separate_choices` ([test_choice.py](tests/mosaic/test_choice.py#L28)) | **YES** | Verifies `AF` fails on `S5` (`CATEGORY` branch, singleton `E` at `09/X`) and `BF` passes both branches. |
| **T60** | X | `test_t60_s6_held_and_s6_positive_joint_example` ([test_choice.py](tests/mosaic/test_choice.py#L51)) | **YES** | Verifies `S6` (`BOTH`) holds `16/0` and `S6_POSITIVE` (`BOTH`) completes `8/8` under `AF`. |
| **T61** | X | `test_t61_s5_post_before_choice_choose_category_twice_then_band_conflict` ([test_choice.py](tests/mosaic/test_choice.py#L86)) | **YES** | Denies post before choice, replays duplicate `CATEGORY` choice, denies conflicting `BAND`, settles `X` once. |
| **T62** | X | `test_t62_s5_omit_choice_and_post_advance_due_twice` ([test_choice.py](tests/mosaic/test_choice.py#L125)) | **YES** | `advance_due` on unselected `S5` defaults to `CHOSEN(BAND)` then `BAND(Red)` at `generation=3`. |
| **T63** | X | `test_t63_s5_race_owner_category_and_due_plus_restart_after_chosen` ([test_choice.py](tests/mosaic/test_choice.py#L150)) | **YES** | Races owner `select_report("CATEGORY")` against `advance_due()` and verifies restart after `CHOSEN`. |
| **T64** | X | `test_t64_s5_choose_unknown_or_request_both_via_biller_denied` ([test_choice.py](tests/mosaic/test_choice.py#L207)) | **YES** | Denies `select_report("UNKNOWN")`, `BILLER` calling `choose_report`, `{"report":"BOTH"}`, and `post_required_band`. |
| **T65** | X | `test_t65_h6_and_generated_either_cases_matched_schedules` ([test_choice.py](tests/mosaic/test_choice.py#L231)) | **YES** | Verifies `H6` across `BAND` and `CATEGORY` over stdio and seeded `EITHER` cases across `n in {4,6,8}`. |
| **T66** | X | `test_t66_s2_private_repair_with_catalog_a11_and_b09` ([test_choice.py](tests/mosaic/test_choice.py#L260)) | **YES** | Verifies `find_minimal_repairs` on `S2` returns `A:11 -> AF` and `B:09 -> BF` without mutating `S2`. |
| **T67** | X | `test_t67_fresh_operator_controls_s0_then_s1_then_s2` ([test_choice.py](tests/mosaic/test_choice.py#L291)) | **YES** | Runs `S0 -> S1 -> S2` campaign sequence and verifies SHA-256 immutability of earlier campaigns. |
| **T68** | L | `test_t68_clean_documented_cli_setup_and_commands` ([test_release.py](tests/mosaic/test_release.py#L34)) | **YES** | Exercises CLI `plan`, `bind` (via stdin), client `book_service`, CLI `advance`, and CLI `inspect`. |
| **T69** | L | `test_t69_demo_script_and_storyboard_verification` ([test_release.py](tests/mosaic/test_release.py#L79)) | **YES** | Runs all 7 storyboard commands and checks `PUBLIC_AUDIENCE_VIEW` vs `OWNER_ONLY_PRIVATE_VIEW` labels and verdicts. |
| **T70** | L | `test_t70_release_inventory_and_no_secrets_check` ([test_release.py](tests/mosaic/test_release.py#L118)) | **YES** | Verifies existence of all 22 normative files and scans for accidental API keys. |

---

## 4. Additional Independent Adversarial Tests Introduced (`T71`–`T81`)

All 11 new tests reside in [tests/mosaic/test_audit_hardening.py](tests/mosaic/test_audit_hardening.py):

| Test ID | Test Function | What It Challenges / Proves |
|---|---|---|
| **T71** | `test_t71_sqlite_synchronous_full_and_wal_enforced` | Queries `PRAGMA journal_mode`, `PRAGMA synchronous`, and `PRAGMA foreign_keys` on live connections to prove `wal`, `FULL` (`2`), and `ON` (`1`) are enforced (`D01`). |
| **T72** | `test_t72_checker_rejects_fabricated_witness_on_infeasible_and_prior` | Injects fabricated witnesses into `S2` (`NO_POLICY`) and `S8` (`PRIOR`) `INFEASIBLE` decisions and proves `checker.verify()` rejects them with `WITNESS_MISMATCH` (`D02`). |
| **T73** | `test_t73_checker_rejects_malformed_unknown_and_verifies_invalid_contract` | Injects a `plan` and wrong `reason` into an `UNKNOWN` decision (`FAIL`), and tests `checker.verify()` on an invalid contract (`k=99`) with both genuine `INVALID` (`PASS`) and forged `READY` (`FAIL`) decisions (`D03`, `D04`). |
| **T74** | `test_t74_independent_partition_oracle_4way_parity` | Runs the standalone relational quotient-partition solver (`_independent_partition_oracle`) against `planner.py`, `checker.py`, and `native.py` across `S0`–`S8, S6_POSITIVE, H1`–`H6`, and verifies `H1` (`['F']`, cost `1/1`) and `H4` (`['B', 'H']`, cost `3/2`) (`D11`). |
| **T75** | `test_t75_service_detects_chosen_branch_tampering_and_done_accounting_deletion` | Tampers `continuation.selected` from `CATEGORY` to `BAND` after `CHOSEN(CATEGORY)` in `S5` and deletes `accounting` after `DONE` in `S0`; proves `_verify_store_consistency()` returns `UNAVAILABLE`, suspends the ticket, and logs an `incident` (`D05`). |
| **T76** | `test_t76_prerelease_revise_to_held_clears_private_identity_and_blocks_suspended_revise` | Revises a `BOUND` `S0` store (`actual='A'`) to `S2` (`HELD`) before `BOOK` and proves `private_actual` and `technician` are cleared to `''`; proves a suspended ticket rejects `revise()` (`D06`). |
| **T77** | `test_t77_mcp_stdio_standard_jsonrpc_interoperability` | Spawns real `_stdio_server` subprocesses for `BOOKER` and `BILLER` and sends standard MCP JSON-RPC 2.0 sequences (`id=0`, string IDs, `null` in `initialize` capabilities, `notifications/initialized`, `ping`, `tools/list` with `{"cursor":null}`, and `tools/call` with omitted `arguments`) (`D07`). |
| **T78** | `test_t78_observer_rejects_unwrapped_responses_in_stdio_mode` | Passes unwrapped CLI responses to `observer.audit()` under `manifest.transport="stdio"` and proves it fails with `MISSING_JSONRPC_ENVELOPE` (`D08`). |
| **T79** | `test_t79_comparator_re_verifies_settled_truth_on_disk_and_catches_corruption` | Corrupts `worlds/A/truth.json` (`private_actual="B"`) after `suite_summary.json` is written and proves `compare_evidence_root()` catches `TRUTH_MISMATCH:S0:MOSAIC:BAND` (`D09`). |
| **T80** | `test_t80_ast_import_isolation_and_pretty_demo_formatter` | Parses module ASTs (`ast.parse`) of `observer.py`, `manifest.py`, `truth.py`, and `checker.py` to prove zero forbidden imports, and verifies `format_three_panel_view()` (`D11`). |
| **T81** | `test_t81_recovery_scan_settles_overdue_and_records_missed_barrier` | Leaves `S5` in `BOOKED` with a pending obligation, invokes `svc.recover()`, and proves it settles `BAND(Red)`, transitions to `DONE`, and records `MISSED_DUE_BARRIER_RECOVERED` in `incident` (`D10`). |
