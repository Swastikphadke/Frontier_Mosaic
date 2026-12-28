# ToolShield Mosaic — Team Milestone Progress Notes

## Milestone 1 · Reproducible Distributed ZIP & Portable Quickstart

### What Works Now
- **Byte-Exact Archive Builder ([evaluation/mosaic/build_bundle_zip.py](evaluation/mosaic/build_bundle_zip.py))**:
  - Removed all regex text substitutions across code and serialized JSON. Source, fixtures, tests, docs, and evidence files are copied byte-for-byte.
  - Approved path fields (`evidence_dir`, `path`, `session_root`) in JSON metadata are normalized by parsing JSON, converting paths to portable relative POSIX strings, and re-serializing valid JSON before snapshotting.
  - Refuses to overwrite existing ZIP paths (`FileExistsError`).
  - Verified by `Mosaic-bundle-review/checks/check_zip.py` (`47/47` `.py` compile, `623/623` `.json` parse, `664/664` `.jsonl` parse, `49/49` listed source hashes match, `Errors {}`) and `T90` (`test_t90_reproducible_zip_builder_windows_path_and_quickstart_verification`).
- **Runnable Quickstart Outside Checkout ([README.md](README.md))**:
  - Replaced all `file:///` links with relative links.
  - All documented quickstart commands (`python -m toolshield.mosaic --help`, `python -m evaluation.mosaic.compare evidence/mosaic_v2/generated`, `python -m evaluation.mosaic.compare evidence/mosaic_v3_subprocess`, and `python -m demo.mosaic.interactive --replay --out-dir evidence/mosaic_judge_demo`) execute with exit code `0` inside a fresh extracted ZIP directory without the checkout on `sys.path`/`PYTHONPATH`.
- **Saved Replay Labeling ([demo/mosaic/interactive.py](demo/mosaic/interactive.py))**:
  - Precomputed browser results in `judge_console.html` are explicitly labeled `[SAVED REPLAY]` until Milestone 3 adds live loopback HTTP execution.

### Remaining Limitations (Addressed in Milestones 2 & 3)
- **Milestone 2 (Verifier Coverage)**: Ad-hoc suite comparison fallback in `compare.py` still derives roster from remaining disk directories unless bound to a versioned release profile; `observer.py` checks `mcp_sessions.jsonl` tool names and framing but does not yet include `serverInfo` version and full `tools/list` descriptors/schemas in the prefix comparison; `benchmark.py` writer totals (`0` and `5`) are not yet computed dynamically from per-challenge booleans.
- **Milestone 3 (Live Judge Console)**: Browser buttons in `judge_console.html` switch precomputed replay records rather than triggering live loopback campaign execution.

### Milestone 1 Reproduction Commands
```powershell
python -m evaluation.mosaic.build_bundle_zip --out .\Mosaic_Candidate_M1.zip
python -m pytest tests/mosaic/test_audit_hardening.py -v -k "test_t90"
```

---

## Milestone 2 · Strict Release Campaign Profile, Full MCP Session Prefix Comparison & Dynamic Writer Totals

### What Works Now
- **Trusted Versioned Release Profile ([evaluation/mosaic/compare.py](evaluation/mosaic/compare.py))**:
  - Added `release_subprocess_v1` profile requiring the exact 7-run roster (`S0`, `S1`, `S2` with `BAND`; `S5` with `BAND` and `CATEGORY`; `S6` and `S6_POSITIVE` with `BOTH`; all `MOSAIC`, worlds `A`–`H`, `transport="stdio"`, `session_mode="subprocess"`, and `352` subprocess session records across `56` caller trials).
  - Pinned the 15-case (`30`-run) stratified generated sample (`generated_stratified_v2`) and 10-case (`20`-run) legacy sample (`generated_legacy_v1`) deterministically from generator seeds without trusting `generated_manifest.json`.
  - Removing `S0_MOSAIC_BAND` from both disk and `suite_summary.json` (and lowering `total_runs` to `6`), or renaming `"suite"` in `suite_summary.json`, returns `verdict="FAIL"` and nonzero CLI exit code `1` (`T91`). Exploratory comparisons require `--exploratory` (`exploratory=True`).
- **Complete Public MCP Prefix Comparison ([evaluation/mosaic/observer.py](evaluation/mosaic/observer.py))**:
  - Includes all 7 MCP session frames (`initialize_request`, `initialize_response` with `protocolVersion`, `capabilities`, `serverInfo`, `initialized_notification`, `tools_list_request`, `tools_list_response` with complete tool descriptors and schemas, `tools_call_request`, `tools_call_response`, and `exit_code`) in the per-world prefix token `world_step_tokens[wid]`.
  - Zero normalization is applied to public MCP metadata. Changing only world `A`'s first `READER` `serverInfo.version` or only its `tools[0].description` (with otherwise valid metadata) distinguishes world `A` and fails with `verdict="FAIL"`, `minimum=1`, and `SINGLETON_LEAK_A` (`T91`).
- **Subprocess Forwarding & Session Counts ([evaluation/mosaic/run.py](evaluation/mosaic/run.py))**:
  - Forwarded `use_subprocess=use_subprocess` across both `heldout` loops (`H1`–`H5` and `H6`).
  - Verified session counts from retained `mcp_sessions.jsonl` logs: `352` `subprocess` sessions across `56` world logs in `evidence/mosaic_v3_subprocess` ($5 \times 8 \times 6 = 240$ plus $2 \times 8 \times 7 = 112$ for `S5`'s post-choice `READER`), `1,344` `in_process` sessions in `evidence/mosaic_v2/generated`, and `296` `in_process` sessions in `evidence/mosaic_judge_demo` (`T92`).
- **Dynamic Writer Failure Totals & Separate Round Wall Time ([evaluation/mosaic/benchmark.py](evaluation/mosaic/benchmark.py))**:
  - `compute_writer_failure_summary()` dynamically computes `denominator_challenges` (`5`) and `total_enforcement_failures` (`0` for `enforced_writer`, `5` for `unbound_optimizer_only`) from the per-challenge boolean outcomes (`challenge_failures`). Changing any single challenge outcome changes the computed total (`T92`).
  - Added `round_wall_us` (and `median_round_wall_us`) for each complete multi-world round alongside `total_us` (which sums caller `A` store timings with selection, check, and observer replay), retaining the 30-second budget and all samples (`T57`).

### Remaining Limitations (Addressed in Milestone 3)
- Browser buttons in `judge_console.html` currently display saved replay records rather than triggering live loopback campaign execution.

### Milestone 2 Reproduction Commands
```powershell
$env:PYTHONPATH = (Get-Location).Path
python Mosaic-bundle-review/checks/session_metadata.py
python Mosaic-bundle-review/checks/campaign_omission.py
python Mosaic-bundle-review/checks/count_sessions.py
python -m pytest tests/mosaic/test_audit_hardening.py -v -k "test_t91 or test_t92"
python -m pytest tests/mosaic/test_evaluation.py -v -k "test_t57"
```

