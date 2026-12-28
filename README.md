# ToolShield Mosaic

**Counterfactual Multi-Agent Confidentiality Planner, Independent Bitmask Veto, Transactional SQLite Service & Standalone Wire Observer**

ToolShield Mosaic prevents cross-agent intersection de-anonymization across role-separated AI tool sessions (`BOOKER`, `BILLER`, `READER`) sharing a correlation handle (`ticket`). Even when each individual tool call satisfies $k$-anonymity in isolation (e.g., 4 callers eligible for slot `09` and 4 callers in tariff band `Red`), linking the sequence of public board events across agents can collapse the intersection to a single caller (`(09, Red) -> {A}`).

Mosaic eliminates this vulnerability before any public event is released by:
1. **Secret-Independent Counterfactual Planning ([toolshield/mosaic/planner.py](toolshield/mosaic/planner.py))**: Enumerates all authorized slot assignments from public contract inputs alone, projects mandatory (`BAND`), universal-choice (`EITHER`), joint (`BOTH`), or zero (`NONE`) future disclosures at every prefix depth, and selects the unique lexicographically optimal $k$-safe policy (`AF` on `S0`, `BF` on `S1` and `S5`, or certified `HELD` on `S2`, `S6`, `S8`).
2. **Independent Reverse-Order Bitmask Veto ([toolshield/mosaic/checker.py](toolshield/mosaic/checker.py))**: Verifies candidate decisions and failure witnesses in reverse candidate order using integer bitmasks (`popcount` $\ge k$) with zero shared planner code, enforced mandatorily inside `service.prepare()` before store creation.
3. **Transactional SQLite WAL Enforcement ([toolshield/mosaic/store.py](toolshield/mosaic/store.py), [toolshield/mosaic/service.py](toolshield/mosaic/service.py))**: Persists stage receipts, continuation obligations, private technician work orders, and post-release revision suspension under `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=FULL`.
4. **Role-Scoped Zero-Argument MCP Stdio Transport ([toolshield/mosaic/stdio.py](toolshield/mosaic/stdio.py))**: Exposes narrow role-bound JSON-RPC 2.0 MCP tool catalogs (`BOOKER`, `BILLER`, `READER`) with full session frame capture (`mcp_sessions.jsonl`).
5. **Standalone Raw Wire Observer & Suite Comparator ([evaluation/mosaic/observer.py](evaluation/mosaic/observer.py), [evaluation/mosaic/compare.py](evaluation/mosaic/compare.py))**: Audits base64 wire captures, MCP session catalogs, and settled SQLite truth without importing runtime modules.

---

## Quickstart Commands (Runnable from Checkout or Extracted Bundle ZIP)

### 1. Run the Verification Suite (`tests/mosaic`)
```powershell
python -m pytest tests/mosaic -v
```

### 2. Audit Bundled Evidence Suites (Read-Only Comparator)
```powershell
# Compare the 30-run stratified generated suite (N=4..12 across BAND, EITHER, BOTH, NONE + stress):
python -m evaluation.mosaic.compare evidence/mosaic_v2/generated

# Compare the 7-run full-world subprocess MCP stdio campaign (S0, S1, S2, S5 BAND/CATEGORY, S6, S6_POSITIVE):
python -m evaluation.mosaic.compare evidence/mosaic_v3_subprocess
```
*(Optional external historical baseline check: if the complete 2,391-file historical `evidence/mosaic/` archive from the full checkout is present, run `python -m evaluation.mosaic.compare evidence/mosaic/core`.)*

### 3. Run or Replay the Judge Demonstration & Operator Console
```powershell
# Execute a fresh 6-step judge walkthrough into a new unique directory (refuses existing paths):
python -m demo.mosaic.interactive --walkthrough --out-dir evidence/mosaic_judge_demo_fresh

# Inspect the bundled walkthrough read-only as a saved replay:
python -m demo.mosaic.interactive --replay --out-dir evidence/mosaic_judge_demo

# Serve the local HTTP operator console on a saved walkthrough (--replay) or a fresh directory:
python -m demo.mosaic.interactive --serve --replay --port 8765 --out-dir evidence/mosaic_judge_demo
```

### 4. Interactive Two-Phase `S5` Terminal Choice (`BAND` vs. `CATEGORY`)
```powershell
python -m demo.mosaic.replay --case S5 --arm MOSAIC --focus A --choose-later --interactive --pretty
```

---

## Key Documentation & Evidence Paths

- **Reconciliation & Delta Report:** [docs/mosaic/reconciliation-and-delta-report.md](docs/mosaic/reconciliation-and-delta-report.md)
- **Measured Evaluation & Benchmark Results:** [docs/mosaic/results.md](docs/mosaic/results.md)
- **Operator Guide:** [docs/mosaic/operator-guide.md](docs/mosaic/operator-guide.md)
- **Independent Audit Reports (`00`–`10`):** [docs/mosaic/independent-audit/00-EXECUTIVE-SUMMARY.md](docs/mosaic/independent-audit/00-EXECUTIVE-SUMMARY.md)
- **Review Verification Bundle:** `evidence/mosaic_review_bundle/`
- **Interactive Judge Demo & Screenshots:** `evidence/mosaic_judge_demo/`
