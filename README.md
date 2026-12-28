# ToolShield Mosaic

**Counterfactual Multi-Agent Confidentiality Planner, Independent Bitmask Veto, Transactional SQLite Service & Standalone Wire Observer**

ToolShield Mosaic prevents cross-agent intersection de-anonymization across role-separated AI tool sessions (`BOOKER`, `BILLER`, `READER`) sharing a correlation handle (`ticket`). Even when each individual tool call satisfies $k$-anonymity in isolation (e.g., 4 callers eligible for slot `09` and 4 callers in tariff band `Red`), linking the sequence of public board events across agents can collapse the intersection to a single caller (`(09, Red) -> {A}`).

Mosaic eliminates this vulnerability before any public event is released by:
1. **Secret-Independent Counterfactual Planning ([toolshield/mosaic/planner.py](file:///toolshield/mosaic/planner.py))**: Enumerates all authorized slot assignments from public contract inputs alone, projects mandatory (`BAND`), universal-choice (`EITHER`), joint (`BOTH`), or zero (`NONE`) future disclosures at every prefix depth, and selects the unique lexicographically optimal $k$-safe policy (`AF` on `S0`, `BF` on `S1` and `S5`, or certified `HELD` on `S2`, `S6`, `S8`).
2. **Independent Reverse-Order Bitmask Veto ([toolshield/mosaic/checker.py](file:///toolshield/mosaic/checker.py))**: Verifies candidate decisions and failure witnesses in reverse candidate order using integer bitmasks (`popcount` $\ge k$) with zero shared planner code, enforced mandatorily inside `service.prepare()` before store creation.
3. **Transactional SQLite WAL Enforcement ([toolshield/mosaic/store.py](file:///toolshield/mosaic/store.py), [toolshield/mosaic/service.py](file:///toolshield/mosaic/service.py))**: Persists stage receipts, continuation obligations, private technician work orders, and post-release revision suspension under `PRAGMA journal_mode=WAL` and `PRAGMA synchronous=FULL`.
4. **Role-Scoped Zero-Argument MCP Stdio Transport ([toolshield/mosaic/stdio.py](file:///toolshield/mosaic/stdio.py))**: Exposes narrow role-bound JSON-RPC 2.0 MCP tool catalogs (`BOOKER`, `BILLER`, `READER`) with full session frame capture (`mcp_sessions.jsonl`).
5. **Standalone Raw Wire Observer & Suite Comparator ([evaluation/mosaic/observer.py](file:///evaluation/mosaic/observer.py), [evaluation/mosaic/compare.py](file:///evaluation/mosaic/compare.py))**: Audits base64 wire captures, MCP session catalogs, and settled SQLite truth without importing runtime modules.

---

## Quickstart Commands

### 1. Run the Full Verification Suite (`92` pytest items: `T01`–`T89` + 3 isolation guards)
```powershell
python -m pytest tests/mosaic -v
```

### 2. Launch the Interactive Judge Walkthrough & One-Screen 3-Boundary Console
```powershell
# Run 6-step judge walkthrough, generate PNG screenshots & judge_console.html:
python -m demo.mosaic.interactive --walkthrough --out-dir evidence/mosaic_judge_demo_run

# Or serve the interactive single-screen HTTP judge console at http://127.0.0.1:8765:
python -m demo.mosaic.interactive --serve --port 8765 --out-dir evidence/mosaic_judge_demo
```

### 3. Audit Existing Evidence Roots (Read-Only Comparator)
```powershell
python -m evaluation.mosaic.compare evidence/mosaic/core
python -m evaluation.mosaic.compare evidence/mosaic_v2/generated
python -m evaluation.mosaic.compare evidence/mosaic_v3_subprocess
```

### 4. Reconcile Evidence Against External Baseline (`baseline.json`)
```powershell
python Mosaic-reconciliation/Mosaic-reconciliation/reconcile.py evidence/mosaic
python -m evaluation.mosaic.reconcile_table
```

---

## Key Documentation & Evidence Paths

- **Reconciliation & Delta Report:** [docs/mosaic/reconciliation-and-delta-report.md](file:///docs/mosaic/reconciliation-and-delta-report.md)
- **Measured Evaluation & Benchmark Results:** [docs/mosaic/results.md](file:///docs/mosaic/results.md)
- **Operator Guide:** [docs/mosaic/operator-guide.md](file:///docs/mosaic/operator-guide.md)
- **Independent Audit Reports (`00`–`10`):** [docs/mosaic/independent-audit/00-EXECUTIVE-SUMMARY.md](file:///docs/mosaic/independent-audit/00-EXECUTIVE-SUMMARY.md)
- **Review Verification Bundle:** `evidence/mosaic_review_bundle/`
- **Interactive Judge Demo & Screenshots:** `evidence/mosaic_judge_demo/`
- **Sanitized Submission Bundle:** `Mosaic_Verified_Submission_Bundle.zip`
