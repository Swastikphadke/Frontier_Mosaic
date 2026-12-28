# Reproduction notes

Use an isolated, disposable copy of the uploaded snapshot with its evidence. The review archive contains review checks and logs only. It does not redistribute the original repository. Restore the following directories relative to the scratch root. Ignore compiled caches. No changes to Mosaic source were necessary.

| ZIP folder | Scratch path |
|---|---|
| toolshield_mosaic | toolshield/mosaic |
| test_mosaic | tests/mosaic |
| evaluation_mosaic | evaluation/mosaic |
| demo_mosaic | demo/mosaic |
| evidence_mosaic | evidence/mosaic |

Use Python 3.12, pytest 9.2.0 and the official mcp 1.29.0 Python package. These versions describe this review. Copy the checks directory into the scratch root. Use a local trusted Python environment with the stated dependencies. Do not run Python with assertions disabled. The original suite may rewrite its generated held-out fixture, so run only on a scratch copy. No external service, model credentials or paid API is needed.

From the scratch root, PowerShell setup is as follows.

```powershell
$env:PYTHONPATH = (Get-Location).Path
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
```

On Linux use the following environment setup.

```sh
export PYTHONPATH="$PWD"
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
```

Then run each command separately.

```text
python -m pytest tests/mosaic -v --tb=short --durations=8
python checks/mosaic_parity.py
python checks/mosaic_trace.py
python checks/mosaic_sdk_check.py
python checks/mosaic_choices.py
python checks/mosaic_checks.py
```

The first command covered the full submitted suite. The supplied ZIP lacks two documents expected by T70. For the separate T70 check I copied the existing workspace planning versions of docs/mosaic/00-START-HERE.md and docs/mosaic/18-development-status.md into a second scratch copy and ran the following.

```text
python -m pytest tests/mosaic/test_release.py -k test_t70 -q
```

- mosaic_parity.py groups actual final projection cells independently on deterministic normal branches. This is sufficient for the pure fixed schedule because the last tuple refines earlier projections. It does not prove error, transport, side-channel or scheduler safety. It uses the submitted generator, fixture inputs and oracle as comparison points. It prints the disagreement count and asserts zero. Columns are label, case count, examined assignments and ready count.
- mosaic_trace.py checks supplied snapshots and captured application records. The printed fields are suite, runs, caller trials, Mosaic trials, completions and holds. Its reported group minimum is the smallest full trace partition. It cannot authenticate the origin of those files.
- mosaic_sdk_check.py and mosaic_choices.py require the original module entrypoint. They open three new local subprocess clients per caller, compare response groups and check SQLite outcomes. They report group names for comparison with REVIEW.md. They are protocol smoke checks, not a conformance suite.
- mosaic_checks.py is a diagnostic. It prints actual verdicts rather than treating the known false passes as desired outcomes. It rewrites evidence paths only in an isolated temporary copy. A corrected implementation must reject all three altered copies and the unrelated approval. A future API that removes the supplied check argument will require an updated regression test.

The logs directory contains the captured output of the review. The test suite ran under Linux, with pytest installed in a temporary dependency folder. The traces and original timings described in the report were supplied from Windows. Do not merge these environments in a performance comparison.
