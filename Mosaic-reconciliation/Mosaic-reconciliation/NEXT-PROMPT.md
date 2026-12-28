# Mosaic follow-up · Reconcile the report, then build the live judge demo

Continue work in the existing local Frontier Hackathon repository. Keep the current Mosaic architecture and prior corrections. Do not repeat product discovery or a full generic audit. Do not publish, push, submit, record the final film or use paid services.

## First, close the evidence discrepancy

Your last report says evidence/mosaic was preserved unchanged. The previous external upload Inputs_to_be_given.zip contains the following counts across every arm. Each triplet is runs / scheduled caller trials / completed work, including intentionally unsafe controls.

| Suite | Previous upload | Last report |
|---|---|---|
| pilot | 15 / 120 / 64 | 15 / 120 / 32 |
| core | 49 / 315 / 189 | 49 / 343 / 172 |
| choice | 14 / 112 / 80 | 8 / 64 / 48 |
| heldout | 24 / 196 / 147 | 12 / 98 / 82 |
| generated | 20 / 80 / 40 | 20 / 80 / 64 |

Run the attached read-only comparison from the project root with the actual path to the extracted kit, e.g. python Mosaic-reconciliation/reconcile.py evidence/mosaic. Keep baseline.json next to the script. Save its output outside the original evidence tree. The baseline indexes 2,391 JSON/JSONL files. A difference is a prompt to investigate provenance. Do not change any original evidence to make it match. If the kit is unavailable, independently count local files and reconcile all five suites using the table.

Identify the source of each reported figure. Distinguish changed bytes, changed content, different versions, filtered sets of arms, alternative definitions and transcription mistakes. Count actual directories, manifests, distinct case/arm/branch keys, per-world truth.json states and customer sets independently. Compare them with both summary files. For the original core roster, seven arms times (8+8+8+8+8+4+1) gives 315 trials. Distinguish completed work from safe completion, correct holds and inherited prior deficits. Report separate Mosaic-only results. Generate a reproducible table directly from source artifacts, tag each row with campaign and source revision, and correct the documentation. Never present an old in-process suite as a freshly captured process suite.

## Verify just the release-critical paths

- Preserve the original evidence. Work on disposable copies or new unique roots. Reproduce all four review regressions against the corrected code, including actual nonzero CLI exit codes for invalid evidence, rejection of mismatched approval before store creation and a successful unmodified control. Retain the sentinel output-directory test. Preserve the test logs inside a shareable review bundle rather than only in CLI scratch storage.
- Record git status, HEAD, and a digest of the actual tested source including uncommitted and untracked implementation files. Demonstrate setup from a fresh isolated copy with every required file present. State whether the Git commit alone contains the implementation. Do not commit or discard changes. Include the clean verification command, exit status, test counts and output. If it fails, fix packaging or clearly state the blocker.
- Run an actual official Python MCP SDK integration test on the revised version in an isolated environment if available. Record version and branch executed separately from raw JSON-RPC tests. If the SDK is missing, mark its test explicitly SKIPPED or BLOCKED, never silently count a fallback as SDK coverage. Keep the raw JSON-RPC test independent. A live model is unnecessary.
- Run S0, S1, S2, S5 for both branches, S6 and the aligned positive control using fresh subprocess sessions for all eligible callers. Verify catalogs, booking, post, reader snapshots, hidden job, charge and group membership. Demonstrate two distinct choices made after the same frozen booking rule on independent copies. Retain manifests, raw session captures, failures and exact counts. Keep trusted OWNER/DUE actions out of the audience channel. Verify the observer checks the entire public session, not just that an additional session log exists.
- Verify how the writer comparison works. Both arms must execute real operations with the same initial schedule and identical stimuli in isolated synthetic stores. Report the denominator and actual effects, including any simplified or simulated control. Do not claim superiority over an equally enforced native scheduler. Keep measured component time, subprocess wall time and synthetic microbenchmarks separate.

## Then continue into the judge-facing experience

If the original discrepancy is explained, the four regressions are closed and fresh operational evidence passes, proceed autonomously with one narrowly scoped local interactive demonstration. If an important gate fails, repair it and rerun before adding UI. Do not restart discovery. Keep an unavailable optional SDK clearly labelled when using raw protocol sessions.

Show the effect of two individually permitted operations. In ordinary mode, show the four possible callers for 09, the four for Red and the single remaining caller A when linked. In Mosaic mode show A's approved 11 slot, the truthful Red report, four possible callers and confirmed private job completion. Let the judge remove A's 11 option, then B's 09 option in new campaigns. Show the changed pairing, the uniform hold and the empty board. For S5 stop after booking, take an actual BAND or CATEGORY choice, reject a conflicting second choice and contrast it with S6. Preserve each previous run.

Use a trusted local operator display with clear audience, evaluator and private inspection boundaries. Keep private details out of all agent responses. Derive displayed statuses, classes, costs and counts from the actual runtime and independent checks. Never substitute a prerecorded outcome for a live failure. Label saved replays. Keep the interface readable on one screen. Test a complete judge walkthrough. Defer a second workflow, broad dashboard and final recording.

Deliver a concise delta report, local launch command, screenshots if available, and one sanitized ZIP containing updated source, tests, fixtures, setup metadata, reports and relevant synthetic evidence. Preserve relative paths. Exclude credentials, environment files, personal paths, private databases, caches and unrelated material. Do not send it anywhere externally.
