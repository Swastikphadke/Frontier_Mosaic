# 06 · GitRekt integration map

Evidence base is the supplied GitRekt-main.zip export, archive comment `68bac9ce1085c663c906ab9ae202feea59d32e55`. Inspected snapshot at `/workspace/scratch/GitRekt-main` has no Git metadata. Paths in this map are relative to a future verified GitRekt root. This package is separate at `/workspace/docs/mosaic`. No second checkout, branch implementation or merge established. Check the actual target again at kickoff. Prefer existing equivalent code only after contract and evidence comparison. Never infer a working tree revision from the archive comment alone.

## Existing assets, inspection keys for the backlog

All entries below exist in the supplied snapshot. These are source observations unless explicitly attributed to earlier tests. **Preserve all listed files by default.** No direct dependency on a generic enforcement stack is required.

| Key and exact path | Observed implementation | Future disposition, change and integration risk |
|---|---|---|
| R1 `pyproject.toml`, `requirements-lock.txt` | setuptools includes toolshield* and evaluation*, Python ≥3.11, mcp==1.30.0, Pydantic, dev pytest and pytest-asyncio | Reuse package discovery, pinned SDK, test tooling and existing isolated install process. Source-tree replay reads fixtures by explicit path. Add nested JSON package data only if promising installed fixture replay. Verify actual installed versions. |
| R2 `toolshield/gateway/server.py`, `toolshield/gateway/registry.py` | Gateway.call_tool(name,arguments,*,context), _call_tool, _guarded, _hold, _settle_cancelled. ToolRegistry.register, require, exposed_tools | Reuse catalog and recheck ideas. A typed stdio adapter is smaller. No gateway edit or dependency. A correlation ID or registry admission cannot authorize a durable stage. Generic errors could add observations. |
| R3 `toolshield/sentinel/server.py` | Sentinel._current_session and _invoke mediate sessions and dispatch | Reference client separation only. Avoid HTTP lifecycle and extra metadata. Do not assume compatibility from a pin. |
| R4 `toolshield/containment/mission.py` | Mission.digest, MissionLock.issue and verify bind restricted operations and scope | Copy the principle of immutable scope into host binding. Existing operation vocabulary is not a booking authority. Avoid widening grants or adding admin scope. |
| R5 `toolshield/approvals/store.py` | ApprovalStore.consume(identity,digest), decide and verify_audit implement exact approval patterns | Inspect atomic consume, use stage key in Mosaic transaction. Separate approval consumption could succeed while settlement fails. No second store. |
| R6 `toolshield/containment/broker.py` | ExecutionBroker.open, request, _op_read, _op_write, _op_publish, _op_network. Brokered paths, local outbox and simulated network | Adopt sole-writer pattern only. File publication cannot atomically settle a charge and job. No external delivery claim. |
| R7 `toolshield/containment/ledger.py` | TruthLedger.append, verify, verify_receipt | Optional post-commit export later. Prefer direct receipts and independent captures. A chain can preserve an incorrect claim and expose private values. |
| R8 `toolshield/actions/engine.py` | ActionEngine.evaluate evaluates proposed actions | Per-operation baseline concept. No modification. It has no counterfactual completion contract. Use identical typed permissions in all arms. |
| R9 `toolshield/horney/experiment.py`, `toolshield/sentinel/live.py` | _summary_ok, compare and _outcome illustrate synthetic comparisons | Reuse design of isolated paired runs, rebuild independent observer. Existing success summaries cannot establish visible prefix equality. |
| R10 `toolshield/cli.py`, `README.md` | main entry and project usage | Use a direct module entry to limit ambient configuration. Update README only in future release. No new console entry required. |

[Earlier repository evidence](../frontier-security-2027-plan.md) reports a 104-byte synthetic canary outcome on one gateway route versus zero on a brokered route. That result is route-specific. It establishes neither absence of reads nor Mosaic behavior. An earlier MCP 1.29 environment failed on an HTTP max_sessions mismatch. The export pins 1.30.0. Test stdio independently. [Earlier integration notes](../frontier-security-winning-strategy.md) remain historical.

## Proposed tree only

```text
toolshield/mosaic/                     M
  __init__.py  __main__.py  contracts.py  planner.py  checker.py
  store.py  service.py  host.py  stdio.py  inspect.py
evaluation/mosaic/                     E
  __init__.py  manifest.py  observer.py  truth.py  run.py
  controls.py  native.py  compare.py  generate.py  benchmark.py
  fixtures/                            F
    directory.json  expected.json  cases.json  heldout.json
tests/mosaic/                          T
  test_observer.py  test_truth.py  test_contracts.py  test_checker.py
  test_planner.py  test_service.py  test_history.py  test_stdio.py
  test_faults.py  test_controls.py  test_properties.py  test_choice.py
  test_evaluation.py  test_release.py
demo/mosaic/                           D
  replay.py  storyboard.md  captions.vtt
docs/mosaic/                           P
  00 through 19 as supplied, later operator-guide.md and results.md
README.md                              release instructions and attribution
```

Backlog paths M/foo, E/foo, T/foo and D/replay mean the corresponding .py. F names mean .json. P names mean .md. Create packages only when their first file is needed. Keep per-run evidence, private stores, WAL files, diagnostics and recordings out of source. Publish only reviewed synthetic evidence with an explicit release inventory. Preserve prior reports verbatim. Existing code, earlier measured findings, and proposed modules have distinct provenance. See [§13](13-competition-execution-plan.md) for competition eligibility.
