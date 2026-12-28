# Next Steps — ToolShield Mosaic

**34 of 36** implementation tasks (`W01`–`W34`) are **`VERIFIED COMPLETE`**, and all **90 verification tests (`T01`–`T70` + `T71`–`T87` + 3 isolation guards)** pass. Tasks **`W35` (live video recording)** and **`W36` (external release & submission)** remain **open (`PARTIALLY IMPLEMENTED`)**; `T68` and `T70` verify local CLI operation and file hygiene only and do not by themselves establish clean installation, external eligibility, or final submission readiness.

## Open Tasks & Optional Operator Actions (Requires Explicit User Authorization)

Per the autonomy and competition execution rules (`docs/mosaic/13-competition-execution-plan.md`):
1. **Clean Checkout & Optional MCP SDK Verification**:
   - In an environment with network/package access permitted, optionally install the official `mcp` Python SDK (`mcp==1.29.0`) in a fresh virtual environment to run `T86` against `mcp.client.stdio` in addition to the local zero-dependency JSON-RPC 2.0 stdio client.
2. **Live Video Recording (`W35` — Open)**:
   - Execute the 7 commands in `demo/mosaic/storyboard.md` (`python -m demo.mosaic.replay ... --out-dir <fresh_dir>`) to record the ≤ 175-second screen capture synchronized with `demo/mosaic/captions.vtt`.
3. **Final Release & Submission (`W36` — Open / Blocked on User Authorization)**:
   - Package the verified repository, evidence roots (`evidence/mosaic/` and `evidence/mosaic_v2/`), and recorded demonstration video for hackathon submission once explicitly authorized by the user.
4. **Future Post-Competition Extensions (`MC01`–`MC07` in `docs/mosaic/01-product-specification.md`)**:
   - Multi-audience coalition projections (`MC01`), remaining-world post-release replanning (`MC02`), and CP-SAT solver integration for $n > 12$ (`MC04`).
