# ToolShield Mosaic · Independent review of Inputs_to_be_given.zip

**Decision — keep Mosaic. Fix the evidence and approval paths before expanding the product or recording the film.** The planner and real MCP path survived independent tests. I could reproduce false approvals in the internal installation path and in the evidence comparator. These findings limit the claims that can safely be made about verification. They do not establish that a public MCP client can install a plan or alter a database.

## Scope and provenance

Archive SHA-256 `3e0eb92b71c940f8087c758fa1a53e9f204dd65418ae7811d02fc1339dab2ecc`. I restored the flattened upload directories in a temporary workspace, ignored compiled caches and kept the archive and original planning files unchanged. The upload contains the implementation subset, fixtures, tests, evidence and seven project memory files. It omits the 11 independent-audit reports, complete Git history, top-level CLI integration and release documentation. The review is scoped to what was supplied. I did not change the product, access the Windows checkout or run a paid model.

## What survived a direct check

| Check | Observation | Scope |
|---|---|---|
| pytest 9.2.0, Linux, Python 3.12.14 | 83 passed, T70 failed, 227.40 s | Uploaded subset lacks docs/mosaic/00-START-HERE.md and 18-development-status.md. Adding the two original planning copies in a second scratch tree made T70 alone pass. This does not certify the Windows release. |
| Independent optimization | 519 inputs, 30,281 candidate assignments examined, zero observed discrepancies | Compared a fresh counting implementation with planner, native and uploaded test oracle, and required checker approval. Exact feasibility, objective and assignments checked. This is a bounded mathematical result. |
| MCP Python SDK 1.29.0 | 56 isolated caller trials × 3 fresh stdio subprocess sessions = 168 sessions | Tested initialization, tool listing and calls through separate BOOKER, BILLER and READER clients. Compared responses and SQLite jobs/charges. S5 choice was a trusted service call after booking. These are observations of decoded replies, not exhaustive raw-channel coverage or a live LLM test. |
| Supplied evidence | 122 case/arm/branch runs, 823 caller records | Independently decoded saved messages, checked input digests, roster, final board against history, appointment, technician, charge, held-state emptiness and reported minimum group sizes. Includes controls, repeats and intentional failures. Does not prove that every saved message traversed an OS pipe. |

### Fresh MCP results

Letters are possible caller identities sharing the same observed client results. Each run has one actual caller and a fresh store. These are synthetic local effects.

| Campaign | Observed classes | Result |
|---|---|---|
| S0 required band | ABCD / EG / FH | 8 complete |
| S1 A loses 11 | AB / CD / EG / FH | 8 complete |
| S2 B also loses 09 | ABCDEFGH | 8 held, no jobs or charges |
| S5 choose BAND | AB / CD / EG / FH | 8 complete, conflicting choices denied |
| S5 choose CATEGORY | AE / BG / CD / FH | 8 complete, conflicting choices denied |
| S6 joint reporting | ABCDEFGH | 8 held, no jobs or charges |
| S6 aligned joint positive | ABCD / EG / FH | 8 complete |

The S5/S6 contrast is the strongest film moment. The same booking rule supports either truthful report individually. Requiring both would identify someone, so the service holds before booking. Keep role-bound public observations separate from the evaluator's private roster joins.

### Reconciliation of saved results

| Campaign | Runs | All caller records | Mosaic complete | Mosaic held |
|---|---:|---:|---:|---:|
| Pilot | 15 | 120 | 16 | 8 |
| Core | 49 | 315 | 36 | 9 |
| Choice | 14 | 112 | 24 | 8 |
| Held-out | 24 | 196 | 49 | 8 |
| Generated | 20 | 80 | 20 | 20 |

These counts agree with the inspected traces. No original trace discrepancy of the three types tested below surfaced in the checks. The full 519-case solver comparison is distinct from operational coverage. In evaluation/mosaic/run.py the generated suite executes only the first ten four-person BAND cases. The seven arms are present in core only. In the saved core, S7 ORD and ELIG isolate A alone. ELIG holds on S3. The audit summary counts 11 ready / 5 infeasible named cases, while recomputation gives 12 / 4. T74 itself loops over only the 16 named cases. My separate parity run extended it to the full declared distribution.

## What must change

### 1 · Correct false acceptance of evidence

I tested three independent mutations on disposable copies of the 49-run core. Each started from the same evidence. The unmodified data passed. The current implementation also returned PASS for each of these.

| Alteration | Actual result | What should detect it |
|---|---|---|
| Remove the complete S0 MOSAIC run and its summary row | PASS, 48 checked | External expected inventory independent of submitted rows |
| Add one private job to the S2 A hold snapshot | PASS, 49 checked | Require a valid held snapshot even when completed=false |
| Exchange whole public traces A↔E and B↔G in S0 MOSAIC while keeping private outcomes fixed | PASS, 49 checked | Match each observed stage and board to that same world's plan, truthful outcome and private history |

See evaluation/mosaic/compare.py, particularly the loop over suite_summary, use of absolute evidence_dir, and the held branch checking only completion. The observer checks internal board consistency, and truth.py checks private history, but the paths are not joined tightly enough. A missing whole trial can disappear from the denominator. The same weakness can make a stale or incorrectly copied evidence package appear valid. Use an independently frozen test manifest and require exact member sets as well as sizes.

### 2 · Bind the trusted approval to the installed decision

At toolshield/mosaic/service.py lines 233–267, prepare computes a fresh verification only if check is absent. In a temporary store, the preferred S0 control decision received FAIL from the checker but was installed as READY when paired with the genuine PASS for a different schedule. The normal CLI plan path invokes the checker. This is an internal integration hazard, not a demonstrated public tool authorization failure. Controls in evaluation/mosaic/run.py explicitly supply artificial approval to the same service. Reverify the exact decision within production prepare and move control seeding into a separate evaluation-only path.

The private_job reader also accepts an omitted binding and checks only some identity fields when supplied. Keep privileged host inspection distinct from a technician read and require complete authorized binding at the latter. Host and OS isolation remain explicit assumptions.

### 3 · Protect evidence directories

**Use a new, nonexistent output path on every run until corrected.** evaluation/mosaic/run.py lines 49–50, 248–249 and 332–333 and benchmark.py lines 42–43 recursively remove existing targets. Reject collisions and preserve old results. I did not test deletion on user data.

### 4 · Distinguish recorded transport, benchmark and film

- run.py defaults to in-process framing and line 268 restricts subprocess mode to the first world. Some suites omit the flag entirely. T55 uses in-process framing. The runner records a constant zero exit status for stdio and reconstructs owner selection frames. Its records omit parts of MCP setup. Record actual lifecycle and outputs for all clients in the release evidence mode. My SDK check confirms that the real client path is viable.
- evaluation/mosaic/benchmark.py lines 80–167 times store operations for A and replays synthesized observer traces. The total sums component durations, excluding cold MCP launch. Timeout is fixed false and error considers the checker verdict only. The supplied five-round median S0 totals are 133.888 ms for Mosaic and 127.340 ms for Native. These are component aggregates, not measured live MCP latency. The native selector is faster on both reported workloads. Make no speed advantage claim.
- Both NATIVE and MOSAIC use the same verifier and writer in controls.py and run.py. That is a fair selector comparison. It cannot establish that only Mosaic enforces the promise. Show what the common writer adds in a separate paired experiment, while keeping native parity visible.
- demo/mosaic/replay.py lines 48–68, 98–112 and 293–320 preselect the branch and pause before execution. The focus panel reads private truth history and infers status. Build a genuine post-booking selection and render the captured reader reply. Avoid mixing a live run with counterfactual replay.
- T40 raises a local exception after commit, T68 exercises an in-process CLI, and T70 checks a file list and two credential prefixes. Those are useful partial checks. They do not demonstrate actual process death, fresh checkout installation or a complete release audit. NEXT_STEPS.md still says 36/36 and 73 tests, contrary to PROJECT_STATUS.md. Do not certify 34/36 from this snapshot. Reopen the affected evidence gates, including W09, W14, W20, W24, W25, W33 and W34. W35 and W36 remain open.

## Recommended sequence

1. Reproduce the four false approvals and fix output-directory safety. Add regression checks and preserve initial failures.
2. Rerun the saved campaigns using the corrected comparator. Independently capture real MCP operations, verify both S5 branches and the S6 positive and negative, and retain measured outcomes.
3. Build a single judge-operated demonstration with a live branch choice, adjacent baseline, and expandable raw evidence. Delay a second domain until that demonstration holds up.
4. Confirm competition eligibility and permitted reuse with the organizer before treating a pre-event GitRekt extension as submit-ready. Changing packaging alone does not resolve provenance.

See [next Antigravity prompt](ANTIGRAVITY-NEXT.md) and [reproduction notes](REPRODUCE.md).
