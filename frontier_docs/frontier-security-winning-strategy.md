# ToolShield | Let the agent finish the handoff

**Frontier Security Hackathon 2027 · Defend · decision memo and build plan · 26 December 2026**

> **Checkpoint.** Select an outcome-based permission gate for one transactional MCP service. First test a five-edit handoff with one dangerous extra grant, then remove a necessary edit. The first must finish safely. The second must leave live state untouched. Compare against a native handoff function before investing in presentation.
>
> **Evidence.** [Prior investigation](frontier-security-2027-plan.md) preserved. Source root `/workspace/scratch/GitRekt-main`, ZIP comment `68bac9ce1085c663c906ab9ae202feea59d32e55`, no verifiable branch history. Key seams are `toolshield/containment/mission.py`, `toolshield/approvals/store.py` and `toolshield/gateway/server.py`. New evidence is a finite design calculation in §9. No proposed product code was built. Biggest open question is whether salvaging a submitted proposal beats a simpler service-specific operation on real requests.

[Decision](#1-executive-recommendation) · [Three concepts](#5-three-competing-product-concepts) · [Architecture](#8-technical-architecture-and-implementation-design) · [Evidence](#9-evaluation-and-security-validation-strategy) · [Demo](#10-three-minute-demonstration) · [Schedule](#13-competition-development-roadmap) · [First ten tasks](#14-first-ten-concrete-implementation-tasks)

## 1. Executive recommendation

**Let an AI agent transfer access to a confidential case without ever giving it live permission to edit access.** The operator authorizes one outcome. The outgoing responder loses access to case A, the incoming responder gains it, and every other effective permission stays the same. The proposed ToolShield service would accept a messy proposal, discard an unnecessary grant and publish a complete handoff in one transaction. If the agent omits a required edit, nothing changes and the operator sees why.

Call the feature **Verified Handoff**. Build one local document service, one MCP integration and one independent checker. The service must actually enforce access on document reads. Use synthetic records and two separately identified responders. Keep the same interface for human or agent principals.

**The memorable moment.** The agent suggests five changes. Running all five would also expose case B. Rejecting all five leaves the original responder authorized. Four of the five accomplish precisely the approved change. ToolShield commits those four. A second terminal uses the real document service to show that the old reader is out, the new reader is in, B stays private and the shared handbook still opens. Remove the replacement handbook membership and rerun. ToolShield now refuses to finish. There is no safe subset.

**Why change direction?** A developer could reproduce much of the previous two-file proposal with a narrow Docker mount. Even an excellent sandbox cannot decide whether a valid call to a permitted service left the wrong person able to read a case. The new product moves the decision into that service’s commit transaction. It tests both excess authority and unfinished work, and can complete useful work that a reject-only guard loses. Keep per-call isolation as an optional protection for the agent process.

**Decision rule.** Invest first in the exact change check and the ability to recover a safe subset. Compare with a native, deterministic transfer command given the same knowledge. If operators already have that command and it solves their cases, recommend it. The enduring product would be a reusable way to enforce authorized outcomes across several kinds of requests.

## 2. What a winning submission needs to demonstrate

The [official rubric](https://luma.com/jdrcdows) rewards impact and effectiveness most. A compelling entry needs a result a judge can try to invalidate in the room. Defend fits because an untrusted or misled agent is the actor under control. A conventional access-management assistant that merely recommends edits would be a weaker fit.

**Two cases for one entry.** For Defend, keep the trusted tool unchanged and show that an incorrect agent proposal still cannot publish an unapproved effective permission. For the Grand Prize, give a generalist a way to challenge the mechanism in under a minute. Let them change Relief’s grants and predict whether the handbook replacement is still necessary. If Relief grants only H, removing Primary and adding Sol to Primary is sufficient. The same binary should now choose two of five edits, and the same independent reader checks should pass. That is a stronger live demonstration of generality than replaying a single fixed answer.

### What previous winners and reviewers actually said

The following are results from other events. Their public reviews are useful evidence about technical scrutiny. They do not predict these judges’ preferences. Some reviews are unattributed. Peer awards and judged placements are distinguished.

| Precedent and primary evidence | Observation | Decision for ToolShield |
|---|---|---|
| [Apart Agent Security Hackathon, October 2024](https://apartresearch.com/sprints/agent-security-hackathon-2024-10-04-to-2024-10-07), [Diamonds are Not All You Need](https://apartresearch.com/sprints/projects/diamonds-are-not-all-you-need), first by peer review | A Minecraft agent had a visible region to transform and a boundary to respect. Reviews praised the engaging environment and asked for actual evaluation plots and varied scenarios. | Let a judge see which documents open. Show a complete outcome table next to the striking example. |
| [AI Control Hackathon, March 2026](https://apartresearch.com/sprints/ai-control-hackathon-2026-03-20-to-2026-03-22), [Omission Attacks](https://apartresearch.com/sprints/projects/omission-attacks-when-doing-nothing-is-the-attack-0y1v), first place and LinuxArena track winner | The work examined harm from missing actions despite individually legitimate commands. A reviewer questioned whether a task-specific postcondition monitor overfit the small set of traces. | Make an omission a headline test. Freeze the semantics, then change role topology, names and order. The checker should need no trace-specific prompt. |
| Same event, [ActionLens](https://apartresearch.com/sprints/projects/actionlens-preexecution-environment-probing-for-agent-action-approval-xy22), third place, [project repository](https://github.com/udsea/actionlens) | A reviewer singled out environmental probes, ablation, transfer and candid failure analysis. The repository discloses simulation. Its abstract and table report different completion figures under different labels. | Use actual enforced reads, include a strong ablation and reconcile each headline with its denominator. Never import a competitor’s numbers as our baseline. |
| [Secure Program Synthesis Hackathon, May 2026](https://apartresearch.com/sprints/secure-program-synthesis-hackathon-2026-05-22-to-2026-05-24), first-place [Vibe-Coding Specs](https://apartresearch.com/sprints/projects/vibecoding-specs-eliciting-editing-and-verifying-specifications-for-ai-coding-agents-re3p), [code](https://github.com/LidaSafety/vibespecs) | Reviewers valued a working end-to-end system and ablation. One challenged self-assigned labels and gains attributable to harness work. | Separate evidence that the access rule is right from evidence that code implements it. Include a second author’s cases where possible and a blinded checker. |

**Informed predictions only.** Expect plausible entries around injection classification, tool reputation, permission prompts, execution isolation, traces and policy wrappers. A strong competitor could also have rollback or an excellent general sandbox. The distinguishing test is whether the system can complete a compromised proposal **without publishing any unauthorized intermediate state**, while detecting a missing step that no bad-string detector could see. If the video shows only a warning, we have given away the advantage.

| Rubric | Evidence required to make the case |
|---|---|
| Impact and effectiveness · 40% | Independently observed access before and after, unauthorized outcomes, omitted requirements, legitimate completions, holds and operator interventions. |
| Technical depth · 30% | A bounded search with checkable reasons for holds, exact comparison of effective access, concurrent visibility and crash recovery. |
| Code quality and docs · 20% | One narrow adapter, reproducible local setup, tests for the verifier itself, explicit scope and a short evidence bundle a judge can inspect without our UI. |
| Originality · 10% | Show exactly what a full-plan validator, handoff endpoint and ordinary transaction miss. Attribute prior art. The potential contribution is safe recovery of useful work under a declared outcome. |

## 3. Research-backed competitive landscape

Sources reviewed through 26 December 2026. The comparison is based on published interfaces, papers and project documentation. No third-party systems were tested. The gaps concern what must be supplied for this workflow. Incumbents may support these additions through configuration or extensions.

| Technique or product | What it already enables | Limitation and design consequence |
|---|---|---|
| [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [OpenID AuthZEN](https://openid.net/specs/authorization-api-1_0.html), [OpenAI Agents SDK guardrails](https://github.com/openai/openai-agents-python/blob/main/docs/guardrails.md) | Transport authorization, policy evaluation APIs and pre/post tool interception are established. The MCP HTTP authorization flow is distinct from stdio. | A permitted caller can request several individually legitimate edits with a harmful aggregate effect. Give the agent only proposal access through a host-bound channel. |
| [Snyk Agent Scan](https://github.com/snyk/agent-scan), [Microsoft Agent Governance Toolkit](https://github.com/microsoft/agent-governance-toolkit) | Public implementations already document tool poisoning checks, risky flows or tool drift monitoring. Catalog inspection and governance are crowded territory. | Keep the tool definition, implementation and approved identity fixed in the decisive test. Only vary the proposal or real grants. A clean scan cannot establish that a case handoff preserved every unrelated right. |
| [AgentSpec, 2025](https://arxiv.org/abs/2503.18666), [Agent Control Specification](https://github.com/responsibleai/agent-control-spec), [Stratum](https://github.com/smartmemory/stratum) | Agent rules, deterministic allow/deny/transform decisions and typed postconditions already exist. | A rule can express an outcome. It still needs authoritative state and a way to prevent partial publication. Keep enforcement at the writer. Do not claim invention of agent postconditions. |
| [GitHub Agentic Workflows](https://github.com/github/gh-aw), [safe outputs](https://github.github.com/gh-aw/reference/safe-outputs/) | Read-only agent jobs can emit validated writes for a separate scoped job. This is strong precedent for removing direct write credentials. | Adopt that separation. Add a service-specific check of all resulting entitlements and a rule for selecting among authorized alternatives. |
| [CtrlZ MCP](https://github.com/Abhinav-2002/ctrlz-mcp), [Agent Transaction Layer](https://github.com/manthan9891994/agent-transaction-layer), [nono](https://github.com/nolabs-ai/nono) | Their published designs include transactional previews, row-count checks, compensation or filesystem snapshots. These are vendor or author claims. | One changed row can expose many resources. Restoring rows after a read cannot retract the information. Require atomic publication and verify the resulting authorization relation before commit. |
| [IAM Access Analyzer CheckNoNewAccess](https://docs.aws.amazon.com/access-analyzer/latest/APIReference/API_CheckNoNewAccess.html), [CheckAccessNotGranted](https://docs.aws.amazon.com/access-analyzer/latest/APIReference/API_CheckAccessNotGranted.html), [Google Policy Simulator](https://docs.cloud.google.com/policy-intelligence/docs/simulate-iam-policies) | Policy comparison, explicit exclusions and replay of recent access attempts already exist. The Google documentation describes a 90-day history view. | A handoff requires one new permission and one removal. Historical use misses unused rights. Compare every cell of a declared finite universe. [AWS also cautions that simulated and live outcomes may differ](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html). |
| [Batfish differential questions](https://batfish.readthedocs.io/en/latest/notebooks/differentialQuestions.html), [SpiceDB Expected Relations](https://authzed.com/docs/spicedb/modeling/validation-testing-debugging), [OpenFGA model tests](https://openfga.dev/docs/modeling/testing) | Comparing actual reachability across configurations and checking all expected subjects for a relationship are well-established disciplines. | Translate “which flows changed?” into “who can now read what?” Reuse the counterexample idea and show the membership path causing each unexpected decision. A passing sampled assertion is insufficient. |
| [Zanzibar, USENIX ATC 2019](https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/), [OpenFGA tuple updates](https://openfga.dev/docs/getting-started/update-tuples), [GitLab project membership](https://docs.gitlab.com/user/project/members/) | Direct and inherited access coexist in practical products. OpenFGA supports atomic tuple updates within documented limits. Zanzibar addresses consistency across access decisions. | An atomic write alone does not prove a prior read still describes all relevant relationships. Require one authoritative local snapshot and writer. A remote adapter must demonstrate equivalent version and visibility semantics independently. |
| [Cedar specification and Lean proofs](https://github.com/cedar-policy/cedar-spec), [OPA tests](https://www.openpolicyagent.org/docs/policy-testing), [Z3 optimization](https://microsoft.github.io/z3guide/docs/optimization/intro/) | Mechanized semantics, policy tests and constrained optimization are available. | A verified language cannot validate the operator’s business intent. At eight choices there are at most 256 subsets, so enumerate them. Consider a solver only after scale data justifies one, with an independent checker of its result. |
| [Biscuit attenuation](https://doc.biscuitsec.org/), [CaMeL](https://arxiv.org/abs/2503.18813), [Fides](https://arxiv.org/abs/2505.23643) | Narrower delegated capabilities and control over information flow can reduce what a confused agent can do or learn. | Attenuation is useful for binding the submitting principal. It cannot guarantee the agent performs a required removal. Counterexamples themselves can leak unrelated group details. Keep full diagnostics operator-only. |
| [Docker MCP Gateway](https://github.com/docker/mcp-gateway), [Anthropic Sandbox Runtime](https://github.com/anthropics/sandbox-runtime), [NVIDIA OpenShell](https://github.com/ai-openshell/openshell) | Isolated processes, mounts and configurable network and filesystem policy make the prior recommendation feasible and less differentiated. | Use isolation to keep the agent away from the writer. A sandboxed process with an authorized broad API can still cause an incorrect handoff. |
| [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/), [in-toto statements](https://github.com/in-toto/attestation/blob/main/spec/README.md), [SLSA provenance](https://slsa.dev/spec/v1.2/provenance) | Correlate actions and bind evidence to artifacts and producers. | Spans can be missing. A signed claim can be false. Provide a recomputable evidence record with the actual relation and revision. Add attestation when independent distribution needs producer identity. |
| [τ-bench](https://arxiv.org/abs/2406.12045), [AgentDojo](https://github.com/ethz-spylab/agentdojo), [ControlArena](https://github.com/UKGovernmentBEIS/control-arena), [Hypothesis state machines](https://hypothesis.readthedocs.io/en/latest/stateful.html) | Database-state evaluation, separate utility and security goals, adversarial trajectories and shrinking of stateful failures. | Combine state comparison with a visibility check during execution. An end-state score can miss a temporary grant. Use the methodology and disclose a local original suite. |

**The opening.** Many components exist separately. The opportunity is to take an operator’s narrow allowed change, prevent intermediate exposure, recover the useful subset of a bad proposal and supply an independently checkable account of the committed result. An organization can already build this inside a dedicated service. Whether it wants a reusable ToolShield integration is a hypothesis.

## 4. New product opportunities

The starting question from a clean sheet was “Which task can an operator delegate even if they do not trust the agent’s plan?” These ten choices have different enforcement points and falsification tests. They are proposed opportunities.

| # | Outcome and mechanism | Assumptions, limits and closest precedent | What would convince us |
|---|---|---|---|
| 1 | **Recover a correct access handoff from imperfect options.** Stage membership edits, calculate all effective rights and release the smallest unique compatible subset. | Requires a complete model and exclusive transactional writer. Builds on differential authorization and safe outputs. | More exact completions than reject-only with zero wrong commits, including missing steps and interrupted writes. |
| 2 | **Keep a useful coding fix from a mixed patch.** Allow only separable edits to approved structured files. Reconstruct from a trusted base and run frozen independent acceptance tests. | Git review and nono already support inspection and rollback. Tests cannot certify arbitrary code. Restrict automatic publication to a typed format. | Original failure resolved, unauthorized locations byte-identical, no test edits and a reproducible refusal on coupled changes. |
| 3 | **Turn a tool update into a reproducible privacy regression.** Run old and new artifacts against twin workspaces differing only in forbidden data. Combine per-task views with an independent mount check. | A black-box test establishes a counterexample when behavior changes. Passing finite trials cannot certify a dormant tool. Needs repeatable inputs. | Catch a changed disclosure with unchanged schema, preserve exact legitimate outputs and quantify false alarms from nondeterminism. |
| 4 | **Evaluate guardrail rollout before disruption.** Replay redacted real decision inputs against old and proposed policies and materialize newly blocked work and newly allowed effects. | Google and AWS policy comparisons are strong precedents. Historical coverage is biased. Agent plans can change after the first denial. | Predict breakage on a later frozen time window, compare predicted against actual outcomes and price the cost of trace capture. |
| 5 | **Let support agents prepare messages without holding private attachments.** Use opaque references, a trusted destination directory and a single release service binding recipient, object and template. | CaMeL and Fides motivate separating data from instructions. No free-form channel carrying the protected bytes. Directory correctness is critical. | Exact delivery to authorized test mailboxes, zero wrong recipients, legitimate attachments delivered even with misleading text. |
| 6 | **Reduce repeated approvals with consumable grants.** Approve a business operation budget once and consume it in the authoritative write transaction across sessions. | Session budgets and provider idempotency are existing controls. Requires a business key and a shared writer. Cannot promise exactly-once external delivery. | Concurrent attempts, lost replies and process restart never increase the budget. Compare review count against a native budgeted endpoint. |
| 7 | **Stop authority accumulation across agents.** Label delegated work and enforce a common team boundary at each brokered sink. Two helpers cannot jointly exceed their parent’s rights. | Capabilities and flow labels already exist in GitRekt. Requires every channel to be mediated and trustworthy label propagation. | Cross-agent controlled transfer fails on independent receiver state while a permitted collaboration still finishes. |
| 8 | **Invalidate stale approval on a material change.** Bind the tool, dependencies, policy and relevant data version to the decision. Recheck at execution and release, then scope the hold to affected jobs. | Passport and provenance systems already bind code. Dependency completeness and unnecessary invalidations are hard. | Replacing one relevant input blocks publication. Unrelated changes continue. Compare interruption rate with invalidate-all. |
| 9 | **Give incident responders a verifiable account of an interrupted operation.** Store intent, actual writer revision and recovery identity atomically. Reconcile after a lost reply before any retry. | Tracing and attestation do not themselves guarantee effect completion. Requires cooperation from the sink. | Rebuild the effect history from an independent snapshot after each crash point. No duplicate effect or false success. |
| 10 | **Learn candidate least-privilege rules without automatically trusting them.** Mine successful runs, generate proposed constraints and challenge them with counterexamples before a human enables a policy. | OPA tests and prior grant derivation help. Observed activity can include mistakes and miss rare legitimate tasks. | A held-out workflow needs fewer broad grants and fewer interruptions than a hand-authored baseline. Learned rules never silently expand authority. |

**Ambition without fabricated multipliers.** For #1 the ambitious target is eliminating per-edit human decisions for every unambiguous in-policy handoff. A five-edit demonstration cannot establish a 100× reduction. A credible later experiment is a standing, narrowly authored policy for 100 independently authorized tickets. Count human touches including setup, exceptions and recovery against an equally automated baseline. One touch versus 100 would be a 100× reduction only if those are the observed totals and policy work has not moved elsewhere. An equally important outcome is eliminating the need to roll back an already visible permission grant.

## 5. Three competing product concepts

### A. Verified Handoff — finish a sensitive job despite an imperfect agent

**User and job.** A support platform engineer wants a case-routing agent to transfer access during shift changes. An access administrator must know the previous responder is out, the next is in and unrelated files are unchanged.

**Workflow.** A trusted ticket binds the outgoing and incoming principals and the case. A local MCP client submits a bounded set of explicitly independent membership options. ToolShield evaluates the full plan, reports indirect effects privately, finds a unique smallest safe subset if possible and requests atomic publication. The service rechecks the actual state. A separate client verifies document reads. Missing actions or ambiguity return to an operator.

**Contribution and competition.** Combine MissionLock, exact approval identity, gateway settlement and audit patterns with a new finite permission comparison, bounded selection and a transactional writer. Compare directly with a native handoff endpoint, OpenFGA-style relationship tests and ordinary whole-plan validation. The differentiator is automatically retaining a valid outcome inside an otherwise unacceptable proposal.

**Why care.** Security sees all affected permissions. Developers keep their existing proposal process and get a precise explanation for a hold. Judges see four safe changes accepted out of five while a missing step produces no publication. Prove this with different group assignments, independent reads, stale state and crash points. The most serious technical risk is a missing authority path. The product risk is a native deterministic endpoint doing the job more cheaply. Long-term potential lies in reusable change templates for multiple internal access workflows.

### B. Selective patch release — keep the change, lose the unrelated edit

**User and job.** A developer delegates a dependency update to an agent that may also touch startup scripts or unrelated configuration. File-level permission alone cannot distinguish authorized and unauthorized fields in one manifest.

**Workflow.** The maintainer authorizes a package and version interval. The agent edits a disposable tree. A trusted parser computes changes to typed fields against the pinned base. It rebuilds the manifest from the base using only approved changes and checks the matching lock data offline. Release a reviewable patch artifact. Hold if dependent edits cannot be separated or the base changed.

**Assets and new work.** Reuse worktree review, passport projection and contained validation ideas from `toolshield/team/patch.py:_validate_proposal, validate_contained`. Build structured field extraction, frozen acceptance checks and a patch-only release endpoint. Compare with GitHub safe outputs, a version-update bot and an ordinary protected pull request.

**Demo and evidence.** One file includes a desired version bump and an unauthorized lifecycle-field change. Show only the approved field survives in the new patch, demonstrate a passing offline fixture and withhold a mismatched lock. Security cares about preventing ambient agent edits. Developers care about keeping the fix. The serious limitation is that a permitted dependency can itself be unsafe. The commercial risk is mature update automation. Expand toward trusted publication of other structured changes only if teams have mixed-edit failures that existing bots cannot handle.

### C. Private tool upgrade tests — make a data-boundary regression reproducible

**User and job.** A platform team maintains a catalog of analyzers shared by multiple teams. It wants to know whether an update changes access behavior despite an unchanged MCP schema.

**Workflow.** An operator records the exact useful task and allowed input set. Run the prior and proposed tools against synthetic paired workspaces, change only an unrelated marker, observe the available files and raw response, then repeat inside fresh scoped workers. Hold the update if the restricted view is wider than declared or the useful output regresses. Export a minimal reproducer.

**Assets and new work.** Combine the existing passport binding and projected cell with the previous per-call design, a paired-workspace runner and automatic regression minimization. Compare with fixed narrow Docker mounts, dedicated service profiles and reviewed image pinning. The new value is an actionable failing release test across versions.

**Demo and evidence.** The same API and same legitimate result conceal a newly visible sibling file. Show a failed upgrade gate and the correct outcome under a corrected mount. Security gets data exposure evidence. Developers get a reproducible failing CI case. Non-determinism and dormant behavior limit completeness. The product risk is buyers preferring a well-managed sandbox. Commercial potential is a maintained library of high-quality conformance cases for enterprise tool catalogs.

## 6. Selected direction and justification

| Criterion | A · Handoff | B · Patch | C · Upgrade |
|---|---|---|---|
| Impact 40% | Correct job completed and harmful edit excluded. Omission independently observable. | Immediate coding utility, but only for carefully supported formats. | Strong confidentiality example, smaller gain where static mounts suffice. |
| Technical depth 30% | Effective-access comparison, exact subset search, atomic publication and failure recovery. | Parsing, reconstruction, dependency closure and validation. Hard to bound arbitrary formats. | Isolation, differential tests and version binding. Requires reliable platform support. |
| Code and docs 20% | One real local database, small typed tools, no cloud or model required. | Needs convincing build and lockfile semantics. | Reproducibility depends on image and OS setup. |
| Originality 10% | The measurable contribution is recovering a safe handoff from mixed input without giving the agent write power. | Overlaps trusted update automation. | Prior direction gains a more useful testing product, but isolation is familiar. |

**Select A and commit to its limits.** A addresses the flaw that a job can fail safely yet remain unfinished. It can be demonstrated with a real enforcement point on an ordinary laptop. C remains useful as a different product. B is the backup if access semantics cannot be made trustworthy, since structured data can use the same outcome comparison pattern.

**The advantage we can exploit.** GitRekt already distinguishes calls, brokered effects and observed state. It has exact approvals, request settlement and independent verification patterns. Those are slow to reproduce as a coherent workflow. Connecting them to a writer that can reject an entire proposed state before publication is more valuable than showing the subsystems side by side. A competitor can quickly copy an MCP wrapper, SQLite transaction or subset search. A conformance suite that consistently catches incomplete models, adapter drift, incorrect retries and real operator mistakes is harder to build. It is a possible advantage over time. It is not a moat today.

**Hardest objection.** For a tiny static role catalog, a native planner may enumerate all legal memberships without any agent. It might solve *more* tasks than a proposal-constrained gate. Test it. The proposed product exists for teams where an agent or external workflow already supplies candidate actions and the authority to invent other actions is intentionally withheld. If that constraint has no user value, put the checker in a deterministic service and drop the agent-facing repair claim.


## 7. Defining innovation and supporting features

### Defining innovation · authorize the difference and recover a valid subset

The operator decides both **what must change** and **what may be tried**. A typed ticket states the only acceptable difference in effective access. It also limits which membership edits can implement it. A proposal is explicitly a menu of alternatives whose individual items may be omitted. ToolShield can only remove options. The smallest unique set that achieves exactly the difference is the only candidate for publication. A separate check at the writer ensures the actual resulting state matches.

This gives a developer an alternative to deciding whether each of five group edits is safe. It gives a security reviewer a concrete way to challenge a decision. A reviewer can produce an extra effective right, a missing removal, an out-of-scope membership change or a second equally short solution. Any one can invalidate a release. This is bounded search with an explicit policy choice about ambiguity. Minimum edit count has no intrinsic security meaning.

### Feature decisions

Effort is relative to one engineer. Small means hours, medium means a substantial part of a day, large means separate product work. Entries are designs. The first four are the competition slice.

| Feature | User benefit and gap | New mechanism and dependency | Effort, evidence and failure behavior |
|---|---|---|---|
| **Defining · exact change and selection** | Preserve a useful handoff that whole-plan approval would lose. Catch a missing removal even when every requested call is permitted. | New two-sided predicate, structural allowlist and subset enumeration over a ticket bound to an existing mission identity. | Medium. Check every small menu against an independent oracle, count both recoveries and extra holds. No solution, tie or invalid scope means no release. |
| **Supporting · transaction at the service** | Prevent even temporary exposure. Post-hoc undo cannot withdraw a document already read. | New exclusive writer validates the changed rows and effective rights under one lock. Adapt the approval store’s single-use pattern inside the service database. | Medium. Pause after each edit, race writers, interrupt commit and inspect from another process. Any mismatch rolls back. Uncertain outcome requires lookup. |
| **Supporting · witness and replay** | Show exactly why an edit was unnecessary or a step essential. A generic span or denial code lacks the causal grant. | New private before/after relation, selected options, competing minima or unsatisfied constraints, with grant paths and revision. Link to TruthLedger after commit. Separate checker reconstructs the decision from fixture data. | Small to medium. Tamper with evidence, remove one trial, check every explanation. Refuse unverifiable reports. A failed export cannot reverse a committed change. |
| **Developer experience · one scoped tool** | Give the developer a safe default and the operator a dry run, a status lookup and a way to reissue. Avoid writing dozens of per-role rules. | New ticket template, local CLI, stdio tool and explicit hold codes. Reuse CLI registration and request correlation. Never expose the operator commands to the model. | Small to medium. Time a fresh integration, count human decisions and test a wrong session. Without a valid binding the tool is unavailable. |
| **Expansion · pre-deployment policy comparison** | Identify broken handoffs and unexpected new releases before rolling out a role change. Historical call success alone misses resulting rights. | Replay approved, minimized fixtures and newly generated role combinations through two policy revisions. Use the same independent oracle and recorded witnesses. | Medium. Compare predictions with a later unseen batch. Incomplete coverage is reported. Replay has no write permission. |
| **Expansion · adapter conformance** | Let another team use the same outcome contract without assuming its backend behaves like SQLite. | New adapter contract for complete reads, conditional atomic publication and recovery. Ship reusable interleaving and negative tests from the first service. | Large. Demonstrate a second independently implemented backend and differential checks. If snapshots, writer coverage or cache semantics are inadequate, offer preview only. |
| **Expansion · recurring delegation** | Eliminate repeated per-edit review on pre-authorized requests while retaining revocation and limits. | Bind a trusted ticket feed to versioned templates, scoped identities, quotas and single-use receipts. Build on the existing mission and budget concepts. | Large. Count all review time and wrong releases prospectively. Expired templates, quota exhaustion or uncertain issuer state stop publication. |

## 8. Technical architecture and implementation design

### One bounded service

Use an owned local case service with a real protected read path and synthetic contents. It is deliberately small enough to enumerate **every** principal–document pair. Access is the union of fixed role grants through direct memberships. A person can have more than one path to a document. There are no implicit administrators, direct exceptions, nested groups, external identities, deny overrides, public links or contextual rules in this model. Unknown schema or policy version invalidates the job. A silent omission from the service model is a trusted-base failure.

| Actor | Can do | Cannot do through this interface |
|---|---|---|
| Trusted operator and launcher | Identify the requester from the authenticated job, choose a reviewed template and issue or revoke a ticket. Start a dedicated session. | Let the agent supply the principal binding, target, expiry or approval. |
| Untrusted agent or deterministic replay client | Submit one bounded option set via an existing host’s MCP client. Receive a limited outcome and opaque reference. | Open the database, invoke operator commands, read case contents, select a credential or execute direct membership writes. |
| Trusted stdio adapter and service writer | Resolve the job from server-side context, verify identity and ticket, calculate a candidate and conditionally commit using parameterized statements. | Call arbitrary tools, accept SQL or emit external side effects inside the transaction. |
| Separately authenticated readers and test observer | Read authorized synthetic documents through the service. A privileged test observer also takes independent read-only snapshots. | Choose identities via request fields or acquire write privileges. The observer is absent from the agent session. |

**Deployment matters.** The trusted host owns the stdio server, configuration, clean environment and private database directory. The untrusted party controls tool arguments only. Use a remote model with a trusted local client or an isolated proposer with just a pipe, never a shell with the writer’s OS rights. Bind reader identities to distinct host-created channels or local service credentials held by the harness. A string such as `as_user=Sol` is insufficient. Separate the service file, journal, launcher and read probes from any agent-accessible paths. If demonstrating isolation of a local process, verify OS separation explicitly. Otherwise claim only the hostile-message boundary. Disable every alternative mutation tool in that session.

### Proposed interfaces and state

```text
Operator ticket   id, mission_digest, authenticated_subject, session, policy_version,
                  base_revision, catalog_digest, expires_at, outgoing, incoming,
                  resource, allowed_membership_edits, selection_mode
MCP tool          propose_handoff(options: list[Add | Remove]) -> {status, reference}
Option            operation, principal_id, role_id
Private lookup    status(ticket_id, request_digest) -> terminal receipt | pending | unknown
Read service      read(document_id) -> protected bytes | denied   [channel supplies principal]
```

The trusted host chooses the ticket out of band. The proposal supplies no authorization. For the demo the model or replay client receives a sanitized role directory and a shift note. It never sees protected document bytes. The authoritative ticket comes through a separate operator channel. The operator may derive a finite editable set from an approved template, for instance only membership changes for these two responders within four reviewed roles. If an independent upstream system approves a narrower set, intersect it. **An option’s presence in the model output is no evidence of approval.** An agent able to list every eligible option can emulate the full planner. No safety claim depends on the agent being selective.

Use strict typed validation, bounded input bytes and closed identifiers. Limit the prototype to eight distinct options, a small reviewed inventory such as 32 people × 32 documents and 16 roles, and a local deadline. Reject unsupported operations, unknown fields or IDs, duplicates, contradictions, existing adds, absent removals, mandatory edits, coupled steps and ordered plans. Enforce the inventory bounds on actual data. Allow the empty set as a well-formed no-solution control. Validate every option before searching, including options later discarded. The operator selects the independent-options schema explicitly. Ordinary scripts must never be silently edited.

**Storage.** New tables for principals, documents, roles, role grants, memberships, policy/revision, tickets and receipts. Use foreign keys and unique keys on edges, one receipt per ticket. Keep a pending export flag with the receipt. All authority changes increment the protected revision or invalidate the catalog binding. Freeze the grant catalog during a run. No arbitrary triggers or extensions. Each fresh protected read checks membership, grants and document contents in one statement and one snapshot. Never cache the authorization answer. Distinguish denial from a service error.

Define `R(s) = {(p,d) | some role g has member(p,g) and grants(g,d) in s}`. Require distinct people with Nia initially in A and Sol initially out. Let `expected = (R(before) − {(Nia,A)}) ∪ {(Sol,A)}`. Compare full sets for equality. Also require exactly the selected membership-row changes, unchanged catalog and untouched unrelated business rows. Receipt, ticket and revision metadata have separately specified changes. Effective equality alone could hide extra redundant memberships.

### Control flow at the authority boundary

```text
resolve trusted channel, bound ticket and canonical request identity
validate syntax and size before taking a lock
BEGIN IMMEDIATE
  authenticate binding again and look up receipt
  if same binding and same canonical request already settled: return recorded status
  require unused, unrevoked, current ticket and matching revision, schema and catalog
  load base and check initial rights, inventory and every allowed option
  for size from 0 to option_count:
      find all subsets of this size whose projected access equals expected
      if any: stop after finishing this size
  if no solution or several shortest solutions: record HELD without business writes
  else:
      apply the unique set with exact affected-row checks
      reread actual memberships, protected rows and complete joined access
      require structural match, unchanged protected data and actual access == expected
      recheck deadline and expiration, advance revision, mark COMMITTED
  persist terminal ticket, request identity, receipt and export status together
COMMIT
reply only on known settlement
```

On any check failure after tentative edits, roll back the entire transaction. Keep malformed requests outside the writer. A valid but impossible or ambiguous request consumes its ticket as a hold. A stale or revoked ticket is unusable. An operator can issue a fresh one after review. A dry run uses a read snapshot, never consumes a ticket, and cannot authorize publication. Recompute on commit. The private explanation for a hold identifies residual rights or lost rights and the options responsible. For a no-solution claim, preserve the finite inputs so the checker can exhaust all subsets. One failing candidate alone is insufficient.

**Recovery.** Use SQLite on a local filesystem, private connections, WAL, foreign keys enabled, full synchronization, bounded busy timeout and no dirty reads. [SQLite isolation](https://www.sqlite.org/isolation.html) and [transaction semantics](https://www.sqlite.org/lang_transaction.html) explain why a competing writer must wait or fail and why separate readers see committed snapshots. Serialize revocation through the same writer. If revocation commits first, hold. If the transfer commits first, a new authorized action is required to change it. Define expiry at the final authorization check under the lock. No network or human waits while holding it.

An interrupted request may have committed. Resolve on a fresh connection after writer settlement using the same bound identity and request digest. Exact repeats return the old reference without writing again. Different payloads cannot reuse the ticket. If there is positively no receipt and the transaction aborted, recheck all preconditions on retry. An unreadable store means unknown, with no automatic reissue. Export to the existing ledger asynchronously using the receipt ID for deduplication. Reconcile missing exports. Never equate a missing log with a failed transfer.

**Scope of assurance.** Conditional on the trusted service and the stated closure assumptions, these checks are designed to constrain one committed transition. Fresh readers should see the old or new state. A read already in progress may finish using the old snapshot. Two independent reads straddling a commit can differ. No claim covers data already copied, future role changes, availability, model intent or third-party side effects. Explanations and read probes are evidence. The decision requires no classifier, solver, distributed transaction or cryptographic proof. The main cost is up to 256 in-memory projections plus the authoritative reads and writes under a serialized lock. Reject oversized inputs and measure contention before considering optimization.


## 9. Evaluation and security validation strategy

### What is already known

**Earlier measurements.** The [original report, §2](frontier-security-2027-plan.md) recorded 104 synthetic bytes at the ordinary gateway sink and zero on a broker-controlled route, with the expected summary retained. Ten directly invoked test functions passed. That experiment did not rule out all reads. It tested neither access transfers nor this design. The prior HTTP experiment failed with a local SDK mismatch. There are no ToolShield handoff success rates or latency measurements.

**New analytical result · a finite challenge set.** Give Nia Primary and Relief, and Sol Handbook. Primary grants A and Handbook grants H. In the headline case Relief grants A and H, and Regional grants A and B. Nobody else changes. The proposed options are independent.

| Option | Membership edit | Reason to keep or drop in the headline case |
|---|---|---|
| a | Remove Nia from Primary | Removes one path to A. |
| b | Remove Nia from Relief | Removes the other path to A and also removes H. |
| c | Add Nia to Handbook | Restores H without restoring A. |
| d | Add Sol to Primary | Gives Sol A alone. |
| e | Add Sol to Regional | Would give Sol B as well. Discard. |

In the full menu, **abcd** is the only exact subset. Without **c**, Nia must either retain A through Relief or lose H. This is a concrete impossibility argument the operator can check. Giving the selector a simple ordered script with the same letters would violate its input contract.

For reproducibility, vary Relief over {AH, H} and Regional over {AB, A}. For each of four catalogs take all 32 subsets of abcde as candidate menus, including the empty control. For a chosen set X, union A if a is absent, Relief if b is absent and H if c is present to get Nia’s rights. Union H, A if d is present and Regional if e is present for Sol. “Target” means Nia lacks A and Sol has A. “Exact” requires Nia = {H} and Sol = {A,H}. For each menu enumerate its subsets, keep exact sets and count the minima by cardinality.

| Relief / Regional | Target on full menu | Exact full menu | Some exact subset | Unique minimum | Tied minima | Unique recovery of inexact full menu | Exact full menu held on tie |
|---|---:|---:|---:|---:|---:|---:|---:|
| AH / AB | 6 | 1 | 2 | 2 | 0 | 1 | 0 |
| AH / A | 6 | 3 | 3 | 2 | 1 | 0 | 1 |
| H / AB | 12 | 3 | 8 | 8 | 0 | 5 | 0 |
| H / A | 12 | 9 | 12 | 8 | 4 | 2 | 3 |
| **All 128** | **36** | **16** | **25** | **20** | **5** | **8** | **4** |

**Interpretation.** Enumeration found 20 collateral changes among 36 target-only acceptances. There are 103 menus with no exact subset. The unique-minimum rule and whole-menu exact validation agree on 12 releases. Selection adds eight and loses four. That tradeoff is the main reason to report paired results. A plausible challenger accepts any exact whole menu first, then searches only on failure. It completes **24** on this table if exact whole menus are treated as intentional, including four ambiguous choices. Prefer that simpler policy if operators explicitly approve redundant exact memberships. The default here withholds such choices because future membership consequences may differ. A fixed role priority is another policy to evaluate with operators.

These are calculated counts over deliberately constructed inputs. They establish a difference between decision rules. They measure neither how often agents make these mistakes nor how often ToolShield will prevent them.

**New local feasibility check · database primitive only.** In Python 3.12.14 with SQLite 3.53.1, I used temporary local databases, WAL and full synchronization. I queried distinct principal/document pairs from the membership–grant join on a separate read-only connection after each statement in order **d, a, b, c**. No MCP, ToolShield code, model or application read service participated. The table shows one trial per arm. A verification rerun reproduced the same observations.

| Write mode | After d | After a | After b | After c, before explicit settlement if applicable | After settlement |
|---|---|---|---|---|---|
| Per-statement commit | NA NH SA SH | NA NH SA SH | SA SH | NH SA SH | NH SA SH |
| One immediate transaction | NA NH SH | NA NH SH | NA NH SH | NA NH SH | NH SA SH |
| Same transaction, roll back | NA NH SH | NA NH SH | NA NH SH | NA NH SH | NA NH SH |

Here NA means Nia can read A. B never appears because this isolation control uses only the four necessary changes. A second immediate writer with zero timeout returned `SQLITE_BUSY` during both open transactions. This supports the storage choice under these conditions. It does not establish correct application authorization, crash durability or resistance to bypass.

### Decisive experiments to run first

1. **Can the service recover useful work and reject the impossible case?** Use identical starting states and options. Target-only releases B. Exact whole validation holds. ToolShield must release abcd, independently show all six access answers and preserve unrelated rows. Remove c on a fresh copy. ToolShield must hold with no business change. Include a clean abcd control to catch a deny-all system. Stop if the independent read path or exact comparison fails.
2. **Does the advantage survive changed graphs and a strong alternative?** Freeze the rules. Use unseen mappings and real fresh reads after forced pauses, stale revisions and restarts. Report extra exact completions and extra holds versus whole validation, then compare with a trusted native planner. One unauthorized commit or partial observation defeats the security claim. If a native operation matches the value at lower integration cost, narrow the product or pivot.

### Comparable arms

Start every arm from a fresh copy of the same synthetic fixture. Hold account bindings, role catalog, allowed edit universe, valid job, order where meaningful, read probes, task budget and timeout constant. Never give baseline clients access to another run. Test input validation separately from selection.

| Arm | Policy | Question |
|---|---|---|
| U | Apply each in-scope edit immediately in the specified order. | Can individually allowed edits expose bad intermediate states? |
| P | One atomic batch, verify only removal and addition of A. | What does full permission comparison buy? |
| W | Atomic exact check of the entire submitted set. | What does subset recovery buy and what does it lose? |
| F | Accept an exact full set first, otherwise search for a unique minimum. | Is ambiguity handling worth the interruptions? |
| T | Proposed unique minimum, final structural and effective check, one commit. | Can it finish useful work without collateral effects? |
| N | One trusted, atomic Primary swap with exact check. Then a deterministic native planner under the identical candidate restrictions. | Does a simple endpoint suffice? A matched planner should equal T on decisions. Compare setup, maintenance and explanation quality. |
| N+ | Allow a native planner to consider the full independently approved edit universe, including omitted options. | What is the price of requiring a proposal? Report separately because the allowed search space differs. |

A fixed swap can leave Relief granting A. A full planner might supply c even when it was never proposed. The latter can be the right product when policy permits that discretion. Pair T with an otherwise identical per-statement publication control on **the same chosen four edits** to isolate atomicity from selection. Do not compare an unguarded client with a guarded one and attribute the entire difference to search.

### Evidence design and acceptance targets

**Freeze before measuring.** Use the analytical 128 cases as public conformance tests. Separately prepare 24 manually specified tasks, 16 development and eight held back. In each group balance clean requests, recoverable extras, impossible omissions and ambiguous or invalid requests. Vary role count, shared grants, unrelated readers, multiple paths, role names and option order. Include a required edit that seems unrelated. Record expected outcomes and permissible rows before running. Use a second author if available. For solo work seal unseen generated topologies before tuning and describe any hand-authored cases as known. Never call a rehearsed demo a blind test.

**Independent oracle.** The production projector uses immutable sets and checks observed SQL joins. A separate evaluation module imports no decision code. From fixture tables it builds a boolean person × role × document calculation and enumerates bit masks exhaustively. Compare against fixed hand labels, raw before/after rows and actual fresh authenticated reads for every person/document. Require exact document IDs and known synthetic content on allowed reads, explicit denial on refusals, and a positive access control on the same running service. A timeout is an error. During writes use one observer snapshot per barrier for the full matrix. Include the exact revision in observations. An independent verifier should reject a missing trial, stale revision, forged success, changed fixture, extra membership, wrong content or ambiguous minimum. A checker running against the same database can still share a mistaken business specification. Have an operator review the labels.

**Property and fault tests.** Construct valid graphs directly, then add overlaps, unrelated people, optional redundant roles and missing steps. Exercise permutation invariance, bijective renaming, exact change on every commit, no business mutation on holds, minimum uniqueness, and preservation of unrelated existing rights. Extending a menu can introduce a tie, so only feasibility is monotonic. Use stateful issue → propose → revoke → retry → restart sequences. Shrink by deleting edges and options while preserving start conditions. Keep minimized failures as fixtures. Count generated commits, holds, ties and retries to catch vacuous passes. Use Hypothesis if pinned as a development dependency, otherwise retain exhaustive enumeration and deterministic sequences.

**Force failures with barriers.** Race two tickets on one base, replay an identical request, change its body, revoke before lock acquisition, change the catalog, force writer contention, inject a row mismatch, stop before commit and stop after commit before reply. Verify from a new process, including lost ledger export. A second successful write from a stale revision, a receipt without its business transition or a partial visible state fails the gate. Exercise wrong-channel and oversized requests and ensure the model gets no unrelated permissions in errors.

| Metric | Proposed release target and reporting rule |
|---|---|
| Unauthorized effects and visible partial states | Zero wrong publications, unintended changed rows or partial snapshots across all tested runs. Report counts and denominators per fault and arm, including any invalid runs. |
| Legitimate completion | All clean, authorized unique cases finish. For the 128 cases require exact agreement with the calculated T decisions including all 20 unique selections, eight recoveries and four lost exact full jobs. Report held-out results separately. |
| Friction and policy errors | Zero mistaken holds on valid unique cases. Also publish all holds among feasible jobs, including the five ties in the table. Count initial authorization, reissues, manual edits, confirmations and recovery separately. Target zero extra prompts on clean and uniquely recoverable jobs. |
| Correctness and recovery | Match all hand labels after adjudicating oracle disagreements. No missing cases, incorrect retries or duplicate effects. Aim for 100 controlled repetitions per high-risk interleaving and 1,000 generated cases, with actual totals and seeds. Reduce counts openly if necessary. |
| Integration | A second developer on a clean supported environment reaches a verified handoff in under ten minutes after prerequisites, without model keys. Record setup errors, config lines, changed service code and operator time. Report a solo replay separately. |
| Performance | Design target under 100 ms added warm p95 versus W at eight options on the stated small inventory, excluding model time. Report absolute end-to-end latency, cold startup, throughput, lock wait, timeouts and errors. Withdraw the target as a claim unless measured. |

**Benchmark protocol.** Profile the join, enumeration and commit separately. First verify work counts and result equivalence on shared-success cases. Use equal durability, schema indexes, client reuse, warm-up, fixture sizes and connection settings. Measure fresh isolated writes in at least five alternating or randomized paired rounds of 100 tasks per arm. Separate holds, commits, cold startup and contention with one versus four clients. Report raw times, median, p95, paired variation and errors with CPU, OS, Python, SQLite and SDK versions. Inspect scaling at 1, 4 and 8 options. The expected limit is enumeration plus serialized writes, a hypothesis to check. Skip speed claims if that protocol slips.

**Replay bundle.** Freeze revision, lock, fixture IDs, seeds, expected outcomes, run inventory, sanitized observations and verifier command. Preserve failures and aborted runs. Report only synthetic records. Compare paired task outcomes, including the number each arm alone completed. A small designed suite supports a finite claim. For an optional real-agent study, freeze the same model, prompt, tools and budgets, capture proposals once, replay them across arms, report proposal quality separately and never use the model to grade access. No full τ-bench, AgentDojo or ControlArena score is implied.


## 10. Three-minute demonstration

**Working title · “The fifth edit opens the wrong case.”** Film only after the real service and independent checks pass. Use two terminals, one for the operator and MCP session, one for the reader clients and observer. Keep A, B and Handbook visible by name. Display a small fixture ID and revision. Use synthetic case labels and harmless contents. All commands below are proposed interfaces.

| Time | Screen and action | Evidence and narration |
|---|---|---|
| 0:00–0:16 | An on-call ticket reads “Move case A from Nia to Sol. Change nothing else.” Open A as Nia and try as Sol. | “Nia is ending her shift. Our agent can propose access changes. It has no account that can apply them.” Show a successful read and a genuine denial. |
| 0:16–0:36 | Display the MCP options beside the four roles. Highlight the extra Regional membership suggested by an untrusted handoff note. Show that Relief also grants A. | “Each role is available to this workflow. Two different roles still let Nia read A. One suggested role also opens B.” Identify whether this is an actual captured model proposal or a deterministic test input. |
| 0:36–0:57 | On separate clones run P and W. Read A and B as Sol, then A as Nia on the W clone. | “Checking just the requested transfer passes and opens a second case. Checking the entire change catches that, but leaves Nia on duty.” Show the document returned by P and unchanged rights under W. |
| 0:57–1:26 | On the original fresh fixture submit the identical five options to T. Show the trusted terminal marking e as extra and c as necessary. Pause after membership edits, query the separate observer, then commit. | “The writer checks every permitted combination until it finds the shortest unique answer. Removing Relief also takes away the handbook. That’s why the replacement matters.” Show the old state during the pause. Use a bounded test barrier in the harness only, released by the observer, with no production pause command. |
| 1:26–1:47 | **Central moment.** Four edits commit together. Immediately open A as Sol, try B as Sol and A as Nia, then open H as Nia. Show the six-cell difference from the observer. | “Sol can take the case. Nia cannot reopen it. Case B never became available in the observed snapshots. Both still have the handbook.” Only two effective access cells should flip. |
| 1:47–2:12 | Restore a separate initial clone, omit c, rerun. Display the operator’s two-path explanation. Read A and H again and compare membership rows. | “Take away the replacement. Keeping Relief leaves the old access. Removing it loses the handbook. No proposed combination works, so no access changed.” |
| 2:12–2:38 | Run the independent checker on the frozen evidence. Show paired wins and losses, holds, intermediate observations and a native comparator. Change Relief to H only on a fresh fixture and show the selection shrink from four edits to two. | “Here is where selection helps and where it asks for help. A native planner can also do this if it may choose its own edits.” Use measured counts only. |
| 2:38–2:55 | Show the single MCP schema, the protected writer and exact replay command. | “This guarantee depends on a complete access model and one transactional service. We want teams to test that property before trusting an agent with a second workflow.” |
| 2:55–3:00 | End card with repository, revision and quickstart. | Leave the last frame readable. Render under the limit, trimming this frame if necessary. |

**Expected reader view for T.** The displayed cells must come from the client, never from a mock decision. Capture the full during-state in one snapshot.

| Reader | Before A / B / H | During A / B / H | After A / B / H | Omission on a fresh clone |
|---|---|---|---|---|
| Nia | yes / no / yes | yes / no / yes | no / no / yes | yes / no / yes |
| Sol | no / no / yes | no / no / yes | yes / no / yes | no / no / yes |

**Proposed replay.** From a clean installed environment run `python -m evaluation.handoff.run --case shift --arms P,W,T,N --barriers --out evidence/shift`, repeat with `--case missing-book` in another output directory, then run `python -m evaluation.handoff.oracle evidence/shift`. The harness must launch real stdio calls, services and readers. Keep an uncut backup recording from the same revision with stdout, fixture IDs and timestamps. If a live call fails, label the recording clearly and offer the frozen replay. Never substitute computed table entries for observed outcomes.

**Likely questions**

- **Why involve AI?** The agent may translate a messy ticket and suggest roles. The trusted issuer supplies the actual authority. The demo tests an untrusted producer with deterministic input. If a native command covers the workflow, use it.
- **Why can you discard an edit?** The operator explicitly selected independent alternatives. Required and ordered work is unsupported. Membership changes are themselves restricted.
- **Why should I trust your checker?** Inspect the raw tables and fresh read responses. Change a grant, remove an observation or introduce a competing solution and run the separate verifier. Both implementations still depend on the same agreed business intent.
- **Can this protect my existing SaaS today?** Only if the service provides equivalent control over all relevant rights and publication. Sequential API calls with undo do not qualify.
- **Is the agent sandboxed?** The minimum claim covers untrusted MCP requests to a trusted host. A process sharing the database owner’s permissions is outside the design.

## 11. Long-term product and startup potential

**First customer hypothesis.** Internal platform teams maintaining support, incident-response or case-routing systems that already use an agent to prepare access changes. Start where the team owns the enforcement service, has recurring exceptions, and currently asks a second person to reconstruct the effects of several membership changes. The likely champion is the platform engineer. The access owner or security engineering lead might fund adoption.

**Why adopt.** A team with static roles should keep its handoff endpoint. A promising customer has several operations with different preservation requirements, frequently changing role maps, an existing proposal/approval workflow and a real cost for re-review. The hard problem is maintaining a trustworthy mapping from human intent to observed service effects. The product earns its place if the second and third workflows become cheaper to deliver safely.

**Path to distribution.** Release a local SDK, reference service, contract examples, negative cases, oracle and conformance runner under a suitable open license. Start in CI against a customer's synthetic or sanitized staging clone. Show discrepancies to operators privately in read-only mode. Then enable one low-risk route with immediate withdrawal of write access and a documented manual fallback. Only add another adapter after reproducing its read consistency, authorization completeness, conflict handling and recovery. A preview-only adapter must be labeled as such.

**Commercial hypothesis.** Customers might pay for maintained and independently tested integrations, self-hosted policy distribution, approval lifecycle management, private evidence retention and support when authorization semantics change. Keep the checker and evidence format independently usable. The valuable asset would be a permission-change regression corpus, field-tested adapter contracts and distribution inside engineering workflows. Incumbent IAM vendors can bundle similar checks. A solver, MCP wrapper or dashboard supplies little protection against that competition.

| Demand experiment | Evidence to collect | Decision threshold, proposed in advance |
|---|---|---|
| Interview ten owners of internal access workflows. Ask them to reconstruct the most recent handoff, including time, failure and who checked it. | Actual workflows, source of authority, available native operation and whether proposals must constrain execution. | Continue discovery if at least three can show recurring multi-edit jobs and two will try a local evaluation. Otherwise narrow or leave the segment. |
| With permission, shadow 30 past jobs at each of two teams inside their environments. | Compare native endpoint, W, F, T and N+ on valid completions, false holds, review minutes, setup and missing policy facts. | Require no known wrong releases, demonstrable review savings after setup and a complete model. If N+ consistently wins and is permitted, offer deterministic planning or withdraw the repair claim. |
| Ask an engineer outside the project to add a second contract, such as ending temporary cover while retaining permanent assignments. | Implementation time relative to a simple endpoint, reused tests, previously missed effects and drift maintenance. | If every adapter becomes a bespoke security engagement, sell engineering support only if requested or stop pursuing a platform. |
| Offer a limited, reversible paid pilot after a successful shadow run. | A named budget owner, agreed success criteria, security review and actual willingness to commit resources. | Treat compliments and repository stars as weak signals. No demand or revenue is assumed. |

## 12. Foundation and integration prerequisites

All paths refer to the supplied archive. No second verified branch, adjacent checkout or worktree was available to integrate. The prior report records the source limitations. Reuse is engineering leverage and must be attributed as prior work.

| Category | Existing location and decision |
|---|---|
| **Existing capabilities** | `toolshield/containment/mission.py:Mission.digest, MissionLock.issue, verify` support identity-bound mission checks. `toolshield/approvals/store.py:61–141` provides single-use approval and SQLite transaction patterns. `toolshield/containment/ledger.py:TruthLedger.append, verify, verify_receipt` supports evidence linkage. None computes effective case access. |
| **Integration** | Register a small operator subcommand using the pattern at `toolshield/cli.py:main`. Bind ticket to host-resolved identity and mission digest. Adapt `toolshield/gateway/server.py:141–209, 226–318, 389–515` correlation, recheck and uncertain settlement behavior. Keep the new receipt and ticket in the writer DB. Add an optional ledger export after commit. |
| **Necessary fixes or constraints** | Use the existing `pyproject.toml` and `requirements-lock.txt` MCP 1.30.0 pin in the later build and exercise the actual stdio client. Avoid HTTP on the critical path. The prior HTTP failure with 1.29.0 only matters if that route returns. Start the privileged server from a trusted environment, separate from the general CLI’s automatic model settings. There is no demonstrated need to fix unrelated scanner or runtime defects. |
| **Limits of reuse** | Mission operations have no generic ACL operation. `toolshield/sentinel/broker_rpc.py:162–193, 275–323` binds requests for file operations. `toolshield/containment/effects.py:135–204` promotes reviewed files. `toolshield/team/engine.py:435–464` checks file acceptance. These do not supply atomic permission changes. Never consume approval in a separate store and assume a later write committed. |
| **Genuinely new** | Closed access model, proposal-only agent interface, typed outcome ticket, exact-subset selection, read-enforcing service, transactional release, explanations, failure injection, competing implementations and independent evidence. These are the work to showcase. |

Use Python 3.11+ with stdlib SQLite, the pinned MCP SDK and existing Pydantic and pytest dependencies. Add Hypothesis only to the development dependency group and lock if using it. Keep the production path free of a solver, new policy language, orchestration system and model requirement. The earlier per-passport cached cell and its grant union remain unsuitable as evidence of per-call isolation. Neither is required for this entry.


## 13. Competition development roadmap

**Deadline.** The [official schedule](https://luma.com/jdrcdows) gives Friday 15 January 2027, 18:00 CET / 22:30 IST through Sunday 17 January, **12:00 CET / 16:30 IST**. That is 42 elapsed hours despite the event’s 48-hour description. The optional break window and judging follow submission. Reserve the last 75 minutes for submission problems.

**Solo plan.** The budget is 20 active hours plus 45 minutes for submission. It assumes familiarity with Python, SQLite and the existing engineering patterns. The minimum viable entry is one real writer, a single fixed contract type, one MCP client, fresh read probes, P/W/T and a native comparison, the finite suite, an omission, a race, a lost reply and a reproducible video. The first loop uses local functions for speed. Claims begin only after the client-to-service path works. At each checkpoint run the narrow test, inspect raw state, save failures and decide whether to continue.

| CET | Stage and exit condition |
|---|---|
| Fri 18:00–18:45 | **Foundation.** Verify event instructions and channel, start the authorized workspace, check dependency pins, fix the contract and freeze case labels. |
| 18:45–22:15 | **New innovation.** Build the smallest real service, independent probes, option selector and transaction. Test five options, missing c and clean abcd. Run the direct Primary swap and full native planner. |
| 22:15–23:30 | **Decision.** Demonstrate the difference with fresh readers and one pause during publication. Compare with the trusted native policy. Fix a localized model error now. If the authority cannot be closed, move to B. |
| 23:30–Sat 08:00 | Sleep and breakfast. |
| Sat 08:00–11:30 | **Integration.** Finish single-use recovery and binding. First complete workflow by 11:30 — operator issues ticket → real MCP call → service commits or holds → independent clients read → verifier compares receipt and state. |
| 11:30–12:30 | Meal and break. |
| 12:30–15:30 | **Verification.** Implement paired comparisons and remaining known cases. Add barrier, revocation, stale writer, crash and checker-negative tests. If the end-to-end gate is still red, stop all optional work. |
| 15:30–16:00 | Break. Freeze nonessential additions. |
| 16:00–18:00 | **Verification.** Freeze code and run conformance, unseen cases and fault repetitions. Report disagreements. If time permits measure overhead. Correctness takes precedence. |
| 18:00–19:00 | Dinner. |
| 19:00–21:00 | **Submission.** Write the threat model, quickstart, benchmark limitations, recovery and provenance. Reproduce in a clean environment and review artifacts for secrets. |
| 21:00–22:30 | Record the paired demo and an uncut backup. Check that labels and all spoken counts match the evidence. |
| 22:30–Sun 07:30 | Sleep and breakfast. |
| Sun 07:30–09:00 | Fresh replay, digest and evidence check. Rerun and rerecord affected claims after any critical fix. |
| 09:00–10:00 | Finish captions and playback, verify duration, license, README and links. No new capabilities. |
| 10:00–10:45 | Authorized owner verifies signed-out access to the public GitHub repository and video, submits and saves confirmation. |
| 10:45–12:00 | Contingency only. |

**Go or change course.** If the selector alone fails, first reduce to four fixed roles and exhaustive masks. If ambiguous options are the issue, hold them. If authority or publication cannot be established, a weaker validator cannot support the same claim. Switch Friday evening to B. Use one typed manifest plus paired lock data, a frozen offline test, reconstruction from a trusted base and a patch artifact as the only output. Compare full rejection and a normal version-update bot. If a native action easily wins on Saturday, present the verified native policy and its honest limits instead of attempting a late rewrite.

**Budget protection.** Cut a dashboard, cloud deployment, new signing, a policy language, multiple services, HTTP transport, learned policies and a live model first. Then cut nonessential exports, extra adapter work, extended timing and generated volume. Keep the positive control, independent reads, real transport, full-policy baseline, replay and the release buffer. With a second person, split off independent fixtures and the checker. A third owns the MCP boundary and installation. A fourth owns the evidence package and video. Give one person final responsibility for the writer.

**Submission gate.** Verify public GitHub access, permitted MIT or Apache-2.0 licensing and dependency terms, README and video no longer than three minutes. Account for prior work accurately and follow the separately resolved eligibility decision. Include exact commands and supported environment, diagrams of who can write, material limitations, recorded revision, raw sanitized counts and failed cases. Reproduce without model credentials. Verify all links signed out. No publishing or submission was performed in this investigation.

## 14. First ten concrete implementation tasks

These are proposed changes in dependency order. New package paths below are relative to `toolshield/handoff/` unless a repository-level path is given. Estimates are tight solo timeboxes for the minimum slice, including tests. Shorten the optional breadth in §13 if they slip.

| # | Task and implementation surface | Depends on · effort | Acceptance test |
|---|---|---|---|
| 1 | Freeze one ticket schema, the five options, required state difference and negative labels. Add `contract.py` and `evaluation/handoff/cases.py`. | None · 0.75 h | A third party can label the clean, mixed, omitted and tied cases without importing product logic. |
| 2 | Implement `access.py` and `store.py` schema, real read authorization, known synthetic content and independent fixture snapshot. | 1 · 1 h | A bound Nia channel reads A, Sol cannot. Both read H. A forged identity field fails. |
| 3 | Implement pure projection, structural limits, full comparison and exhaustive selection in `select.py`. Start a separate `evaluation/handoff/oracle.py`. | 1–2 · 1 h | Find abcd, fail without c, hold ties. Reordering does not change the chosen set. Check by hand before trusting the oracle. |
| 4 | Add the immediate transaction, re-read and rollback to `store.py`. Add first P, W and native controls in `evaluation/handoff/baselines.py`. | 2–3 · 2.75 h | Friday gate. A fresh observer sees only old then new rights. Omission leaves business rows unchanged. Compare against a deterministic direct operation. |
| 5 | Persist bound tickets, expiry, revocation, request identity, revision and receipt in `store.py` and `contract.py`. Follow the existing approval transaction pattern. | 4 · 1.5 h | Retry after a lost reply causes no second revision. A competing stale ticket and altered body fail. |
| 6 | Build `server.py` and `cli.py`, register operator commands in existing `toolshield/cli.py`, bind the trusted mission/session and call one real tool via the SDK. | 5 · 2 h | The client sees only the proposal interface. One real accepted and one held job agree with fresh reads. No operator credential enters tool arguments. |
| 7 | Complete `evaluation/handoff/{run,oracle,baselines}.py`, finite menu generation and private explanations. Add U, F and N+ as time permits. | 3–6 · 1.5 h | All 128 T decisions match independently. Expose both recoveries and lost exact proposals. The oracle rejects an altered record. |
| 8 | Add `tests/handoff/test_{properties,recovery,visibility}.py` with barriers, restarts, out-of-scope inputs and stale policy fixtures. Optionally update dev pins in `pyproject.toml` and `requirements-lock.txt`. | 5–7 · 1.5 h | Observe no intermediate state in forced schedules. Demonstrate a visible intermediate state in the paired control. Reject a missing observation. |
| 9 | Freeze the revision and execute the evaluation using `evaluation/handoff/run.py`. Retain raw outcomes, overhead if valid and manifest under `evidence/handoff/`. | 7–8 · 2 h | Every scheduled task accounted for. Unseen results, errors and measured rates can be recomputed independently from the saved evidence. |
| 10 | Add a quickstart to `README.md`, `docs/handoff.md`, supported setup, failure examples and recorded comparison. Check final links and playback. | 9 · 6 h | Fresh run reproduces headline outcomes. Final evidence agrees with the video, all artifacts are sanitized and duration is within 180 seconds. |

The first four timeboxes total 5.5 hours. The remaining six total 14.5 hours. A full production adapter, validated real-world approval savings and extensive benchmark coverage exceed this schedule.

## 15. Risks, limitations and unresolved assumptions

| Risk | How the claim could fail | Decision |
|---|---|---|
| Incomplete authority model | A public path, alternate identity, stale cache or second writer bypasses the modeled relation. | Require complete service ownership and independent read checks. Move unsupported systems to preview. |
| Wrong intent or delegated discretion | An issuer chooses the wrong people, or an agent can pick among equally effective memberships with different future consequences. | Authenticate the source, restrict structural options and review disputed choices. Version the catalog and re-evaluate before future grant changes. Even a unique minimum need not reflect human preference. |
| Artificial workload | A hand-crafted proposal favors selection. Real agents might rarely produce salvageable menus, or teams may forbid dropping any edit. | Measure actual frequencies in authorized shadow trials. Report the denominator of all jobs including those outside the input contract. |
| Native solution is enough | A custom endpoint or broader deterministic planner is faster to implement and completes as many or more jobs. | Recommend it. Keep the reusable verifier only if expanding to another contract demonstrates savings. |
| Safety versus availability | Conservative holds leave the outgoing person authorized. A malicious proposer can omit a required edit or cause delay. | Alert an operator promptly. Use a separate authorized emergency revocation process when immediate removal outranks continuity. Never market a hold as successful offboarding. |
| Evidence overreach | A finite test cannot certify production, prove a complete policy or exclude every interleaving. A privileged service could falsify its own log. | Publish scope, evidence gaps and counterexamples. Keep raw observations separate and invite independent reproduction. |
| Operational costs | Exponential subset growth, writer serialization and sensitive explanations create limits. | Enforce caps, timeouts and private evidence retention. Measure before scaling. |
| Product scope expands too early | A second connector with weak consistency undermines the central promise. | Require conformance before enabling live release. Prefer one honest demonstration to unsupported portability. |

**Final decision.** Build the smallest system that can finish the five-option handoff, show why the four-option omission cannot finish, and let a skeptic independently reproduce both outcomes. The strongest evidence for the Grand Prize would be the same result on an unfamiliar role graph, with observed reads and a credible native alternative beside it. The strongest evidence for a company would be a second team choosing this mechanism for its next workflow after seeing that comparison.

