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
