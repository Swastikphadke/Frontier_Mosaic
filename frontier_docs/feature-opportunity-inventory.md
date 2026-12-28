# ToolShield · Hackathon opportunity inventory

**Portfolio checkpoint · 26 December 2026** — Stable IDs across the five discovery reports. This inventory consolidates the [first investigation](../frontier-security-2027-plan.md), [winning strategy](../frontier-security-winning-strategy.md) and this independent iteration. A concept can consume several features. Related experiments and implementation details share a single feature ID, so the same idea is not counted twice.

[New concepts](new-product-concepts.md) · [Outcome Repair](verified-handoff-evolution.md) · [Shortlist](competitive-concept-comparison.md) · [Demonstrations](demo-opportunities.md)

## What GitRekt already supplies

Paths are from the supplied GitRekt archive. The prior investigations established this baseline. No new repository audit was conducted. Availability means an engineering asset, with no implication that all paths were exercised or are integrated.

| ID | Existing capability | Reuse and boundary |
|---|---|---|
| E01 | Skill assessment, action checks and hooks in `toolshield/actions/` and `hooks/` | Admission and pre-tool decisions. Host cooperation is necessary. |
| E02 | MCP registry, gateway checks, effective arguments, rechecks and unsettled-call quarantine in `toolshield/gateway/` | Reuse transport and request correlation. A canceled call may already have an effect. |
| E03 | MissionLock, scoped grants, classification and brokered effects in `toolshield/containment/` and `sentinel/broker_rpc.py` | Reuse authenticated scope and mediated requests. Existing file capabilities do not grant a mail or database write. |
| E04 | Exact approvals and single-use consumption in `toolshield/approvals/store.py` | Reuse patterns for binding and transactions. Separate approval storage is insufficient for atomic delivery. |
| E05 | ToolPassport assessments, projection, staged promotion and supervised cells in `toolshield/passport/` | Reuse projection and confinement machinery. A cached cell can retain the passport-wide grant set. |
| E06 | Worktree snapshots, patch validation and file acceptance in `toolshield/containment/effects.py` and `toolshield/team/` | Reuse bounded change and acceptance patterns. These do not evaluate business state. |
| E07 | TruthLedger in `toolshield/containment/ledger.py`, ProofGate review, artifact and egress paths in `proofgate/` | Reuse evidence structure and lifecycle ideas. An observed open is already an event. No new claim about chamber enforcement. |
| E08 | Synthetic paired fixtures and direct versus brokered harnesses in `toolshield/horney/`, `sentinel/` and `demo/` | Reuse experiment style. Earlier zero sink bytes did not establish an absence of reads. |

### Integration and foundation, excluded from innovation

| ID | Class | Action |
|---|---|---|
| I01 | Branch or worktree integration | No independently verified secondary branch, worktree or adjacent implementation was established in the supplied export. No named merge can be recommended from this evidence. |
| I02 | Existing paths to connect | For Recall combine E02 session identity, E03 scope and E04 consumption concepts at a new local inbox writer. Link E07 after settlement. Use E08 for comparison fixtures. |
| I03 | Existing paths to connect | For file, skill and patch products combine E01, E05 and E06 only as needed. Keep ProofGate optional. |
| B01 | Conditional compatibility fix | The earlier HTTP run used MCP 1.29.0 against a 1.30.0 project pin. Align the future build with the lock before claiming compatibility. Prefer actual stdio for this weekend. |
| B02 | Conditional reproducibility fix | If reusing the Sentinel comparison, propagate the same run home to the child and verify evidence paths. Keep canary setup and ground truth outside measured workers. |
| B03 | Claim prerequisite | Check that only the trusted writer can publish. A process with direct file or inbox access defeats mediation. Separate credentials and private records from the proposer. |

See [the original repository evidence](../frontier-security-2027-plan.md#2-repository-reality) and [the integration map](../frontier-security-winning-strategy.md#12-foundation-and-integration-prerequisites). Existing-project history and eligibility remain separate from the engineering inventory.

## Standalone product families

P01–P08 are new directions in this pass. P09–P13 preserve or evolve older proposals. Source, effort, limitations and demo value for each product are indexed by its feature rows below. “New” means proposed for this product. Several mechanisms have established research precedents.

| ID | User-facing product | Feature references | Disposition |
|---|---|---|---|
| P01 | Recall · withdraw a source and repair pending delivery | F01–F04, F21, F23 | Lead |
| P02 | Blind Batch · run private personalized work beyond model context | F05–F06, F23 | Finalist |
| P03 | Mosaic · answer a decision while protecting individuals across turns | F07–F08 | Alternative |
| P04 | Safe Passage · maintain a viable path during live operations | F09–F10 | Research finalist |
| P05 | Clean Repro · privately turn a failure into a public test | F11–F12 | Preserve |
| P06 | Lesson Lock · save behavior without inheriting text or authority | F13–F14 | Preserve |
| P07 | Shared Reserve · bounded autonomy across disconnected agents | F15, F25 | Preserve |
| P08 | Policy Interview · discover missing security intent through questions | F16, F27 | Supporting product |
| P09 | Verified Handoff → Outcome Repair · recover checked business results | F17–F23 | Finalist |
| P10 | Selective Patch Release · retain an authorized change from a mixed proposal | F28–F29 | Developer fallback |
| P11 | Private Tool Upgrade Tests · per-call isolation and reproducible drift | F30–F32 | Alternative supply-chain product |
| P12 | Skill installation quarantine · compare declared and observed persistent effects | F33, F14 | Alternative supply-chain product |
| P13 | Bounded store credit · issue only a justified credit against an owned ledger | F24, F21 | Historic application of a conserved budget. Start with a native endpoint. |

## Feature ledger

**Key.** S = hours for a constrained slice. M = a substantial weekend component. L = multi-component or research risk. H/M/L after the slash rates how clearly a live demonstration could show the value, independent of engineering effort. These are planning judgments. Dependencies are named directly or referenced by ID. Sources support precedents or scope, not claims of priority.

### Defining mechanisms and new workflows

| ID | User gain and advantage over the obvious alternative | Mechanism and dependency | Effort / demo · decisive limit | Source |
|---|---|---|---|---|
| F01 | Withdraw one source even after a job has left the queue. | Current-use check at the only publishing writer, E02–04, versioned source and lease. | M/H · ends at controlled commit. | [Deferred authority](https://arxiv.org/abs/2611.29004), [Celery](https://docs.celeryq.dev/en/stable/userguide/workers.html) |
| F02 | Save independently supported work instead of blanket cancellation. | Re-evaluate AND/OR support sets over trusted root facts. Collapse duplicate ancestry. | M/H · incomplete dependencies require a hold. | [Source loss](https://arxiv.org/abs/2612.28144), [ResidualAuth](https://arxiv.org/abs/2609.08062) |
| F03 | Preserve a report while removing an optional unauthorized appendix. | Fresh rendering from current allowed fields and an approved output schema, F01–02. | M/H · no free-text salvage or silent change to exact approvals. | [Information flow](https://arxiv.org/abs/2505.23643), [rollback](https://arxiv.org/abs/2608.10502) |
| F04 | Prevent a stale summary, replay or scheduled job from reviving withdrawn authority. | Rebuild action eligibility from authoritative sources, invalidate opaque derived context, bind generations and use F21. | M/H · no promise of model unlearning or global deletion. | [Execution state](https://arxiv.org/abs/2609.04875), [recovery](https://arxiv.org/abs/2612.31782) |
| F05 | Plan on schemas and execute privately without streaming sensitive rows to a model. | Opaque references and a closed local recipe interpreter with a constant public response, E03. | M/H · timing and external channels remain. | [RefCompiler](https://arxiv.org/abs/2612.18054), [MCP execution](https://www.anthropic.com/research/code-execution-with-mcp) |
| F06 | Deliver each output to its own authorized recipient, including opaque attachments. | Enforce owner equality on joins, approved destination projection, template-bound output, F05 or F03. | M/H · bad directory data defeats correctness. | [CaMeL](https://arxiv.org/abs/2503.18813), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/) |
| F07 | Stop two apparently harmless answers from disclosing a person’s status. | Shared audience ledger, finite possible worlds, preflight all answer buckets before release. | M/H · limited to declared knowledge and bounded domains. | [PrivGate](https://arxiv.org/abs/2612.23838), [aggregation](https://docs.aws.amazon.com/clean-rooms/latest/userguide/analysis-rules-aggregation.html) |
| F08 | Answer the operational decision after rejecting a raw query. | Search a small approved family of coarser outputs for the required decision under F07. Charge the decision itself. | M/H · no useful safe partition may exist. | [Data filtering](https://www.openpolicyagent.org/docs/filtering), [privacy comparison](https://docs.aws.amazon.com/clean-rooms/latest/userguide/differential-privacy.html) |
| F09 | Avoid a safe-looking next step that strands the job. | Backward reachability over bounded states, remaining budget, actions and uncertainty. | L/H · only modeled transitions. | [Shielding](https://arxiv.org/abs/1708.08611), [CaMeLoT](https://arxiv.org/abs/2609.18674) |
| F10 | Continue after observed readiness changes without assuming atomic publication. | Re-observe actual state, enforce every transition and offer viable next moves, F09. | L/H · no progress guarantee under repeated failures. | [Controllers](https://kubernetes.io/docs/concepts/architecture/controller/), [Kaer](https://arxiv.org/abs/2611.24839) |
| F11 | Give developers a shareable failing input without exporting the triggering record. | Local failure classifier, explicit declassification, public grammar, deterministic shrinking. | M/H · public failure class itself reveals information. | [Reducer](https://www.fuzzingbook.org/html/Reducer.html), [generators](https://hypothesis.readthedocs.io/en/latest/reference/api.html) |
| F12 | Check whether a fix transfers to the private incident without creating a feedback oracle. | Same frozen property on public and isolated private twins, E05–06 and F11. | M/H · same symptom may have another cause. | [Parameterized tests](https://docs.pytest.org/en/stable/how-to/parametrize.html), [isolation background](../frontier-security-2027-plan.md) |
| F13 | Save a reusable routine without persisting ambient instructions or one-off permission. | Constrained recipe extraction from trusted event schemas, typed parameters and new-session rebinding, E01–03. | M/H · extraction cannot infer arbitrary intent. | [Skills](https://agentskills.io/specification), [symbolic adaptation](https://arxiv.org/abs/2605.16309) |
| F14 | Retire harmful or superseded routines across sessions. | Compare matched tasks with and without a skill, invalidate derived recipes and require current authority. | L/M · residual copies elsewhere remain. | [Skill Lock-In](https://arxiv.org/abs/2612.38463), [OBLIVION](https://arxiv.org/abs/2608.08264) |
| F15 | Keep agents productive during disconnection without overspending a shared allowance. | Partition conserved serial rights among durable trusted workers, F24. | M/H · stranded capacity and rollback risks. | [Bounded counters](https://arxiv.org/abs/1503.09052) |
| F16 | Teach a policy through concrete disagreements rather than writing rules from scratch. | Bounded rule grammar, candidate elimination, active questions, explicit adoption. | M/H · missing vocabulary can create false confidence. | [SyGuS](https://sygus-org.github.io/), [OPA](https://www.openpolicyagent.org/docs/policy-testing) |
| F17 | See what users gain or lose, including indirect effects and missing removals. | Exact before/after relation and structural diff under a closed model, E03. | M/H · unknown policy paths invalidate the result. | [Original contract](../frontier-security-winning-strategy.md), [OpenFGA](https://openfga.dev/docs/modeling/testing) |
| F18 | Recover a complete authorized result from optional changes. | Compare full-first, unique subset and deterministic projection under F17. Enforce mandatory bundles. | M/H · dropping intentional work is forbidden. | [Finite analysis](../frontier-security-winning-strategy.md#9-evaluation-and-security-validation-strategy) |
| F19 | Allocate scarce resources without greedy dead ends. | Matching over trusted offers with a checkable shortage witness, F17. | M/H · cross-system reservations require stronger coordination. | [Allocation example](verified-handoff-evolution.md), [optimization](https://microsoft.github.io/z3guide/docs/optimization/intro/) |
| F20 | Let an external planner propose a solution that a small trusted writer can check. | Witness of chosen edges and supporting record IDs, verified against a fresh snapshot and obligations. | M/H · feasibility does not establish optimality. | [CapProof](https://arxiv.org/abs/2612.28569) |

### Strong supporting features and preserved alternatives

| ID | User gain and advantage | Mechanism and dependency | Effort / demo · decisive limit | Source |
|---|---|---|---|---|
| F21 | Settle once after a crash or lost reply. | Record business effect, ticket and receipt in one conditional local transaction. Reconcile by stable key and recheck identity. E04, E07. | M/H · no automatic exactly-once external delivery. | [SQLite](https://www.sqlite.org/lang_transaction.html), [queue semantics](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html) |
| F22 | Get an actionable, safe correction request. | Extract a small conflict or missing resource, return a typed diagnostic to the agent, retain sensitive witnesses for the operator. F17–20. | S/H · unknown is distinct from impossible. | [Kaer](https://arxiv.org/abs/2611.24839), [Outcome Repair](verified-handoff-evolution.md) |
| F23 | Verify results without trusting a success message. | Independent read clients, a clean twin without the withdrawn source, exact artifact comparison and revision-bound replay inventory. E07–08. | M/H · shared business assumptions remain. | [PROV](https://www.w3.org/TR/prov-dm/), [prior evidence plan](../frontier-security-winning-strategy.md) |
| F24 | Replace repeated approvals with a narrow, consumable operation budget. | Trusted issuer, business key, scoped limits and transactional consumption with F21. | M/M · identity and accounting must be complete. | [CapProof](https://arxiv.org/abs/2612.28569), [original budget idea](../frontier-security-winning-strategy.md) |
| F25 | Prevent cooperating agents from pooling authority beyond the parent task. | Common sink limit, delegated scope and lineage propagation, E03. | L/H · all channels must be mediated. | [ResidualAuth](https://arxiv.org/abs/2609.08062), [Fides](https://arxiv.org/abs/2505.23643) |
| F26 | Forecast which jobs a policy rollout will break. | Replay minimized decision records against two policy revisions without writes, count paired outcomes. F23. | M/M · histories miss future behavior. | [Policy comparison background](../frontier-security-winning-strategy.md#3-research-backed-competitive-landscape) |
| F27 | Suggest missing invariants from successful runs. | Mine candidate predicates and challenge with counterexamples before F16 approval. | M/M · observed behavior may include errors. | [Daikon](https://plse.cs.washington.edu/daikon/) |
| F28 | Review a stable patch and refuse promotion after the base changes. | Bind immutable diff and base to approval, release an artifact and reconcile conflicts. E04–06. | S/M · ordinary reviewed pull requests are strong alternatives. | [Original patch option](../frontier-security-2027-plan.md), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/) |
| F29 | Keep the useful field from a mixed manifest edit. | Reconstruct from a typed base with lock bundle and frozen offline checks, F28. | M/H · no general code safety claim. | [Structured patch design](../frontier-security-winning-strategy.md#5-three-competing-product-concepts) |
| F30 | Restrict an approved analyzer to the exact inputs of this invocation. | Trusted version selector, sealed projection before discovery, fresh offline worker, bounded reply after teardown. E02, E05. | M/H · narrow static mounts can suffice. | [Per-call design](../frontier-security-2027-plan.md#4-product-and-security-design), [sandbox research](https://arxiv.org/abs/2612.20339) |
| F31 | Find behavioral regressions under unchanged tool metadata. | Compare versions on twin workspaces differing in one forbidden input, observe accessible files independently and shrink a failing case. E08, F30. | M/H · finite trials miss dormant behavior. | [Upgrade tests](../frontier-security-winning-strategy.md#5-three-competing-product-concepts), [reduction](https://www.fuzzingbook.org/html/Reducer.html) |
| F32 | Invalidate only affected trust decisions after material drift. | Bind tool, relevant revisions, policy and data to a decision. Recheck at release. E02, E05, F01. | M/M · omitted dependencies or overbroad invalidation. | [Skyframe](https://bazel.build/reference/skyframe), [consumer validity](https://arxiv.org/abs/2611.29004) |
| F33 | Observe what a skill installer actually persists before admitting it. | Disposable chamber, declared versus observed state diff and hold on missing evidence. E01, E05, E07. | L/H · one run cannot establish future behavior. | [Original quarantine option](../frontier-security-2027-plan.md#3-candidate-comparison-and-research) |

### Ambitious research and post-event expansion

| ID | Opportunity and user gain | Mechanism and dependency | Effort / demo · decisive limit | Source |
|---|---|---|---|---|
| F34 | Show which source withdrawal would stop an unwanted class of pending effects with the least disruption. | Enumerate authorized withdrawal sets against F02, compare job losses and show alternatives privately. Advisory only. | L/H · evidence removal is rarely a legitimate substitute for explicit denial. | [Source repair](https://arxiv.org/abs/2610.17719), [optimization](https://microsoft.github.io/z3guide/docs/optimization/intro/) |
| F35 | Rebuild only dependent artifacts in a long agent workflow. | Recorded inputs, verified producers, clean context reconstruction and change pruning with F04. | L/M · opaque nondeterministic state may require full replay. | [Skyframe](https://bazel.build/reference/skyframe), [re-reading study](https://arxiv.org/abs/2610.03902), [DBSP](https://arxiv.org/abs/2203.16684) |
| F36 | Add a new contract type without writing another security engine. | Typed relation templates, domain-specific planners and common checker interface, F17–20. | L/H · a new authority still needs an adapter. | [Contract study](verified-handoff-evolution.md), [OPA](https://www.openpolicyagent.org/docs/filtering) |
| F37 | Know when an integration is safe for writes rather than preview. | Adapter conformance tests for coverage, revision, observation, atomic publication and recovery. F21–23. | L/M · tests alone cannot prove completeness. | [Consistency](https://authzed.com/docs/spicedb/concepts/consistency), [prior expansion plan](../frontier-security-winning-strategy.md) |
| F38 | Provide shareable audit records across deployment environments. | Bundle producer identity, policy, revisions, redacted witnesses and replay checker. E07, F23. | L/M · attestation cannot establish truthful inputs. | [PROV](https://www.w3.org/TR/prov-dm/), [attestation precedents](../frontier-security-winning-strategy.md#3-research-backed-competitive-landscape) |
| F39 | Handle recurring authorized work through versioned templates. | Trusted ticket feed, issuer scope, budgets, revocation and exceptions. F24, F32, F36. | L/M · broad standing grants concentrate risk. | [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [delegation](https://arxiv.org/abs/2609.08062) |
| F40 | Help disconnected agents share unused capacity again. | Freeze before transfer, deduplicated credit, reconnect reconciliation and recovery. F15, F21. | L/H · temporary loss of availability beats double spending. | [Coordination](https://arxiv.org/abs/1402.2237) |

**Portfolio rule.** For the lead entry, take F01–F04 with F21 and F23. Borrow the typed optional-content rule from F17. Defer automated graph maintenance, a generic contract language and multiple sinks. If the goal shifts to privacy-preserving analytics, start with F07–F08 as a separate product.
