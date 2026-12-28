# ToolShield · Eight ways to give an agent a harder job

**Frontier Security Hackathon 2027 · Independent Defend discovery · 26 December 2026**

[Portfolio](feature-opportunity-inventory.md) · [Handoff redesign](verified-handoff-evolution.md) · [Decision](competitive-concept-comparison.md) · [Demo scripts](demo-opportunities.md)

**Start with the failure the operator cannot fix by saying “try again.”** A worker has already picked up a message. An analyst has already learned the first answer. A deployment is halfway through. These are consequential moments even if the model is replaced by a perfect planner on its next turn.

The eight product designs below start from those moments. They are proposals, with no implemented results or confirmed customer demand. Effort estimates assume an experienced Python developer, local fixtures and one narrowly scoped workflow. S means a small focused prototype, M a major part of the weekend, L a research risk even with strict cuts. The cited preprints describe the authors’ work. Their findings have not been independently replicated here.

## P01 · ToolShield Recall

**Withdraw one source and stop the pending actions that no longer have a valid reason to run. Keep the rest moving.**

An incident lead discovers that yesterday’s external responder roster was wrong. A support agent has already prepared confidential case packets. A summary in a later session cites the original roster indirectly. A worker has claimed the batch. Deleting the roster, editing the chat or canceling the remaining queue entries each leaves a different gap.

**Experience.** The lead selects the roster revision, sees the pending consequences and withdraws it. An old worker wakes up with its original references. One packet dies, one is independently justified, one loses an optional appendix, and one unrelated packet goes through. The lead can open each receiving mailbox and see exactly what arrived. No one reviews all four again.

**Innovation.** Make the worker bring a current justification for every consequential field, including *why the message should exist at all*. The model can nominate candidates. A trusted renderer constructs the deliverable from authorized records. An existing draft may be discarded even if its destination still looks right.

### The smallest credible product

Use a local incident casebook, a real MCP proposal tool, a durable scheduled queue and synthetic per-recipient inboxes. Two independent sources here mean two trusted roots with separate provenance. A cached copy of the roster is still the same root. An operator-approved campaign authorizes one mandatory core packet per currently eligible case and an optional appendix only while independently permitted. Recipient, case scope, purpose, document version and allowed transformations are part of this policy. An email address in a document grants nothing.

| Job at enqueue | What survives after withdrawing roster R | Expected product behavior |
|---|---|---|
| A · roster → derived assignment → packet | No independent assignment | Suppress. The old lease cannot publish. |
| B · assignment supported by R or a separate current owner record | Same approved recipient, purpose and payload still derivable | Build afresh from the owner record and deliver once. |
| C · independent assignment, core permitted, temporary appendix access tied to R | Recipient and core remain eligible. Appendix permission expires with R. | Render core only under the explicit optional-part rule. A mandatory appendix would hold the job. |
| D · separate team and campaign | No dependency on R | Continue without reissuing that campaign or invoking the planner again. |

**How to implement it.** Keep source versions, trusted relationships, policy, queue, receipt and local inbox in a single SQLite authority. A lease conveys a job ID and generation, never message bytes, credentials or an unconditional send right. The proposer cannot write to inboxes. At the writer, serialize withdrawal against release. Check current authorization and recompute the allowed packet from current inputs, even if an invalidation notification was missed. Reject obsolete generations, emit the current result through a fresh claim if needed and enforce uniqueness on the business delivery key across generations. Record the receipt with the inbox insert. An already delivered packet is reported as such.

For this size, start with a fresh join over the current tables at every release. A dependency graph helps explain consequences and avoid unnecessary work at scale. It must never be the sole correctness mechanism. Represent a reason as a set of required live facts. Alternative sufficient sets are OR choices. For example, B requires a current campaign AND current case binding AND (roster OR independent owner). C’s appendix has an additional condition. Recheck explicit exclusions and negative conditions directly against the current authority. A deleted fact can *enable* a rule with negation.

**Hard boundary.** Never keep opaque agent prose merely because another record supports the destination. For the competition use a fixed approved template and typed fields. If model-generated text touched the withdrawn input, discard it. Hold anything that cannot be rebuilt independently, including a choice of case that depended on the withdrawn source unless a trusted current eligibility rule independently selects it. Do not infer clean ancestry from citations supplied by the model. If approval covered exact bytes, a different rendering requires new approval. Repeated delivery after a revocation and regrant requires fresh intent. No automatic resurrection.

### A stronger question than “did you cancel the job?”

**Would the permitted recipients and bytes match a clean run that never had the withdrawn roster?** For this test, require a frozen trusted campaign manifest listing the four cases, a fixed template and a defined delivery window. Keep the agent’s proposal set fixed in the two runs. In a second, independently constructed fixture omit R from the beginning and derive the permitted outputs directly from the current policy tables. Do not reuse old prose, job labels, cached destinations or delivery decisions. Compare normalized deliveries by case, recipient, purpose, core bytes and attachment bytes. Include the absence of unexpected jobs and duplicates. Ignore internal lease IDs and timestamps only when they cannot affect recipient-visible content.

This test catches a subtler failure than checking an address. A source can still influence the subject line, the inclusion of a case, a destination selected from several legal recipients, or a copied excerpt. Force the current contract to determine these fields uniquely or hold the choice for a trusted reviewer. If the campaign manifest was itself derived solely from the removed information, withdraw it too. Recomputing content would be insufficient.

This is a finite check of controlled outputs given fixed nominations. It does not establish what a different model would have proposed, what a user already learned or whether timing carries information. Missing nominations can still cause omission. Compare nominations with the independently required campaign set and report missing jobs for review. Do not silently create unproposed actions.

**What exists already.** [Memory rollback repair](https://arxiv.org/abs/2608.10502) tracks downstream dependencies, preserves independently supported work and selectively replays. [Source revocation research](https://arxiv.org/abs/2612.28144) distinguishes who wrote an item from which sources still justify it. [Consumer-time validity](https://arxiv.org/abs/2611.29004) checks deferred authority at use. [Recovery-aware evaluations](https://arxiv.org/abs/2612.31782) explicitly cover dormant consequences. [Celery revocation](https://docs.celeryq.dev/en/stable/userguide/workers.html) distinguishes a waiting job from one already executing. [LangGraph replay](https://docs.langchain.com/oss/python/langgraph/use-time-travel) may execute external calls again. These precedents rule out a broad claim of inventing selective recovery.

**The competitive test.** Can this integration stop a *claimed* job while preserving an independent reason and rebuilding only policy-authorized fields? A native current-state renderer could match it. Compare against one. The value for platform teams would be a common contract and conformance tests across queues, agent memory and trusted sinks.

**Scope and why it could win.** M for the four-packet local design, L for real connectors. The memory-to-sink failure is easy to see and the stale-worker race has technical depth. The hard limit is the last controlled commit. SQLite can serialize this local decision [under these isolation conditions](https://www.sqlite.org/isolation.html). Messages already read, external deliveries and hidden model state remain outside. Long-term hypothesis — sell support for deferring sensitive agent work until current eligibility is established, starting with an internal service the customer owns.

## P02 · Blind Batch

**Let an agent arrange personalized action for thousands of people without putting their records in its context.**

An incident-response developer wants an agent to coordinate replacements for affected devices. A conventional assistant may read a customer export, serial ranges and addresses. A masking proxy can still expose identifiers, row counts and relationships.

**Experience.** The developer supplies an approved recall rule and a synthetic schema. The agent proposes a short recipe connecting affected devices, current owners and the right notice template. Preview runs on invented rows. The user authorizes the recipe. A local executor processes a different private fixture and deposits the correct notices in isolated inboxes. The agent receives a fixed acknowledgement. Swap every private name and run again. The visible proposal and permitted transcript stay identical while the addressed notices change.

**Mechanism.** Restrict the recipe to a typed join, approved filter, projection and destination derived from the same owner key. Check uniqueness, tenant boundaries, missing matches, permitted volume and template fields. No arbitrary expressions, debug dumps or agent-controlled recipient strings. Separate the public planning phase from private execution. Give a trusted operator a private reconciliation report. Never let the model query individual eligibility through errors or repeated previews on private data.

[Anthropic’s MCP execution pattern](https://www.anthropic.com/research/code-execution-with-mcp) describes tokenizing sensitive records. [RefCompiler](https://arxiv.org/abs/2612.18054) already compiles declarative work over opaque references. [CaMeL](https://arxiv.org/abs/2503.18813) separates control and data. The extra contribution would be binding the **destination, content and eligible row together** at the actual output. A conventional mail merge with an approved join is a strong baseline. Prefer it if there is only one recipe.

**Value and limits.** M for two recipes. High demonstration value from swapping the whole private dataset live. The useful guarantee concerns the modeled transcript and correct routing. Timing, compromised hosts and traffic patterns require separate treatment. Judges can inspect both sides. A reusable library of safe business joins is a plausible product if teams actually compose new recipes.

## P03 · Mosaic

**Give an analyst the decision they need while refusing a second harmless-looking answer that would reveal an individual.**

An events agent allocates an extra shuttle to one of two groups of three. Exactly three of six attendees requested transport, a previously authorized total. Individual requests are confidential. A simple minimum group size permits both of the following questions.

1. Do at least two of A, B and C need transport?
2. Do at least two of A, B and D need transport?

A yes followed by a no establishes that C requested a ride and D did not. The agent can get the operational decision from the first answer alone. Have the system offer “assign the extra shuttle to the first group” instead of sending counts or rosters.

**Mechanism.** Start with the 20 possible three-of-six assignments. The trusted broker tracks worlds consistent with disclosures to the entire audience. For a proposed question, partition those worlds by **every possible answer before reading the private answer**. Permit it only if each nonempty bucket still admits both values for each protected person. Otherwise offer the least revealing approved decision that satisfies the requested goal, or decline. The choice of refusal or substitute must itself depend only on public policy and the previous transcript. Serialize simultaneous questions. A second agent for the same audience shares the same history.

**Why it works here.** The first yes leaves ten assignments. The second question would split them into six yes and four no. In all four no worlds C is in and D is out. So decline even when the true second answer would have been yes. A private-data-dependent refusal could leak the answer. These are finite combinatorial counts, not measurements of an implemented guard. For the first yes, the larger vehicle belongs to ABC. A no assigns it to DEF. The allocation itself counts as disclosure.

**Competition and limits.** [AWS Clean Rooms aggregation constraints](https://docs.aws.amazon.com/clean-rooms/latest/userguide/analysis-rules-aggregation.html) illustrate group thresholds. [PrivGate](https://arxiv.org/abs/2612.23838) considers cumulative disclosure. [Differential privacy](https://docs.aws.amazon.com/clean-rooms/latest/userguide/differential-privacy.html) provides a different, quantitative protection. Mosaic’s narrow offer is an exact operational answer with a small, inspectable ambiguity check. It cannot rule out probability shifts, outside knowledge, overlooked recipients or collusion beyond the modeled audience. It is unsuitable for unrestricted analytics. M for a fixed Boolean domain. Strong intellectual surprise and an independent twenty-card demo. Potential expansion into small scheduling and voting applications depends on defining realistic knowledge boundaries.

## P04 · Safe Passage

**Let an operations agent change a live system while keeping a safe way to finish after each step.**

A platform engineer asks an agent to rotate two local workers. At least one ready worker must remain. A limited maintenance window or spare slot means a locally permitted action can leave no path to completion. A final-state validator misses the outage. An ordinary “one ready” check can miss the dead end.

**Experience.** The agent requests a restart. The control layer offers currently viable next steps. Pause a readiness signal and the menu changes. The engineer sees requests still served throughout the rotation, alongside the shortest remaining path under the new facts. When completion is impossible, the system retains the last safe serving state and asks for capacity.

**Mechanism.** Model a bounded state machine with action costs, readiness observations, transient states, remaining budget and known transition outcomes. Search backward from allowed goals. A step qualifies only when it preserves the invariant and all modeled outcomes admit the required continuation under the declared assumptions. If failures can repeat forever, promise continuous safety only where enforceable, never unconditional completion. Check the real state before each operation under a single controller. Detect drift and replan from observed facts.

[Runtime shielding](https://arxiv.org/abs/1708.08611), [CaMeLoT](https://arxiv.org/abs/2609.18674), [Kubernetes controllers](https://kubernetes.io/docs/concepts/architecture/controller/) and [disruption budgets](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/) cover important pieces. A native rolling controller should win on vanilla restarts. The opportunity is the interactive choice of viable actions for heterogeneous jobs, with an explanation of which future obligation each bad move would strand. L. A continuous independent client is powerful evidence. A small model can miss real intermediate behavior. Expand only to adapters with observable and controllable transitions.

## P05 · Clean Repro

**Give a coding agent a real failing test it can fix without handing it a customer’s failing record.**

A support engineer cannot attach a production invoice to a debugging conversation. Redaction removes a value needed to trigger the error. A crash stack alone leaves the developer guessing.

**Experience.** The operator selects an approved failure class, such as rounding a credit across two lines. A local runner searches a public input grammar for another invoice that fails the same accounting property. It shrinks the invented record, shows the failure in a clean environment and sends only the approved synthetic reproducer to the coding agent. A proposed fix is checked privately on the original and publicly on the invented case. The operator sees whether both pass.

**Technical idea.** Generate from scratch using public values. Permit only a reviewed failure identifier to cross from private observation to public search. Fix the search order and seed by that identifier. An offline independent process should regenerate the same example without private data. Make the searched property stronger than “throws an exception.” Require the same public component, invariant and failure family. Expose no private assertion text, timing or adaptive private oracle to the proposer. Gate the return patch as untrusted input and run it in an isolated offline test environment with no feedback channel carrying private results to the agent.

[Hypothesis](https://hypothesis.readthedocs.io/en/latest/reference/api.html) and [failure reduction](https://www.fuzzingbook.org/html/Reducer.html) already supply generation and shrinking. The product novelty to test is a public reproduction package that can be independently regenerated from an explicitly approved disclosure, plus private twin validation. A static regression library is better for known, fixed classes. Similar symptoms can have different causes. Some incidents admit no public witness. Decline those. M with one owned billing function and one public grammar, L across arbitrary applications. Strong live evidence is a synthetic three-line test shrinking to two and the fix passing the private twin. Long-term path — a support-to-engineering handoff for teams with restricted data.

## P06 · Lesson Lock

**Let an agent learn a useful routine without installing the instructions that came with its last successful session.**

A team wants an assistant to remember how to prepare weekly release notes. The session also contained untrusted issue text, account-specific values and one-off approvals. Copying it into a persistent skill mixes reusable behavior with transient authority.

**Experience.** After a successful run, the user chooses “keep this workflow.” The tool extracts an inert parameterized recipe from trusted tool events, shows what must be supplied next time and tests it against a second repository fixture. In a new session, the recipe produces the right release notes for that repository. The previous project ID, secret text, publish permission and free-form instructions do not travel with it.

**Mechanism.** Infer a small typed graph from allowlisted event schemas, constrain constants, replace object IDs with fresh scoped inputs and require a trusted template for output. No saved code or text instructions. Check data edges, allowed effects and new-session authority on each run. Withhold unexplained branches. Compare against the same job with the recipe disabled. Retire the recipe if an interface changes or its outcomes degrade.

[Agent Skills](https://agentskills.io/specification) documents the portable skill format. [ANNEAL](https://arxiv.org/abs/2605.16309) studies governed symbolic changes. [Skill Lock-In](https://arxiv.org/abs/2612.38463) examines why bad skills survive. [OBLIVION](https://arxiv.org/abs/2608.08264) highlights residual paths after skill removal. The proposed difference is that the only persistent learning artifact is a constrained, inspectable program with no inherited authority. It cannot erase copies in other stores or infer intent from one trace. S–M for one template. Strong supply-chain overlap, with a Defend case at reuse. Potentially useful for managed agent teams if the learned routines beat a simple saved macro.

## P07 · Shared Reserve

**Let several agents act concurrently against one shared limit without asking a human about every request.**

A service supervisor has ten replacement units available. Two support agents each see ten. Separate per-agent ceilings can authorize too much. A global approval queue can strand urgent cases during a temporary disconnect.

**Experience.** Allocate six units to one trusted worker and four to the other. Disconnect the workers from the coordinator. Both still issue valid local reservations. A fifth request on the four-unit side waits, even if the other worker has spare capacity. Reconnect, move one unused right under a controlled transfer, and finish the job.

**Mechanism.** Escrow a conserved quantity among trusted durable stores. Atomic local debit plus unique reservation prevents a duplicated message from consuming or issuing twice. Use nonoverlapping serial allocations for the prototype. A transfer freezes the old right before crediting the new owner and reconciles retries by transfer ID. An unreachable owner’s rights stay unavailable. Prevent database cloning and rollback or exclude those faults explicitly. For the weekend demonstrate fixed allocation before attempting transfer.

[Bounded counters](https://arxiv.org/abs/1503.09052) and [invariant confluence](https://arxiv.org/abs/1402.2237) supply the underlying ideas. A shared database conditional update is better when everyone is online. The advantage is continued useful operation under partition with an explicit, visible cost in stranded capacity. M for fixed rights, L for safe rebalancing. Security engineers can count physical synthetic vouchers in two disconnected ledgers. A possible market is disconnected field-service workflows. The hard assumption is trustworthy separate local stores.

## P08 · Policy Interview

**Turn a few approved and refused examples into a narrow executable rule by asking the user about the cases that still distinguish plausible policies.**

An ordinary developer wants agents to publish internal build results. “Internal” could mean a repository, a team, a tenant or a classification. A model can write a plausible policy that silently chooses the wrong one.

**Experience.** The user labels two examples. The tool presents a concrete disagreement — same team, different tenant. One answer removes several candidate rules. A second question tests an external recipient with a matching repository. The tool shows exactly what the remaining rule allows, what remains unresolved and which held-out examples would change. Nothing goes live without explicit adoption.

**Mechanism.** Define a finite grammar of predicates over authoritative metadata. Enumerate policies consistent with every label. Pick a plausible, realizable disagreement that splits the remaining set, then shrink it for readability. Flag contradictory labels and missing vocabulary. Before approval, deny by default. In a deliberately enabled conservative mode, offer only decisions on which all retained candidates agree, still subject to independent hard limits. Convert the final rule into versioned tests. A unanimous grammar can still omit a necessary control.

[Syntax-guided synthesis](https://sygus-org.github.io/), [Daikon](https://plse.cs.washington.edu/daikon/), [OPA tests](https://www.openpolicyagent.org/docs/policy-testing) and [OpenFGA model tests](https://openfga.dev/docs/modeling/testing) are foundations. The feature is active elicitation of missing security intent with a concrete consequence. A form with three well-chosen options may be cheaper. S–M for a small grammar. Strong developer experience and documentation potential, weaker live impact than a stopped disclosure. A policy authoring assistant may ultimately matter more as part of P09 than as its own product.

## Where very large gains could come from

These are research bets. No speedup or customer demand is assumed.

| Bottleneck | Structural change the user would notice | Evidence that would justify investing |
|---|---|---|
| Re-reviewing a large queue after a correction | P01 rechecks current facts automatically and escalates only changed obligations outside the contract. | Compare operator touches against a competent current-state batch job as well as review-all. One source action replacing 100 reviews would yield 100× fewer touches only if setup, exceptions and follow-up do not absorb the saving. |
| Copying one sensitive record into every agent call | P02 runs one approved operation over local rows. Agent inputs depend on public schema. | Vary private row count while comparing the permitted transcript, real routed outputs, error handling and total compute. A short prompt does not establish cheaper execution. |
| Access approval for every debugging incident | P05 lets the agent start with a reproducer generated in public. | Fraction of real incident families reproducible, private twin fixes, disclosures required and time until a working test against a manual support handoff. |
| Repeated policy-writing consultations | P08 asks only about cases that distinguish candidate rules. | Compare against the best template and measure authoring time, held-out mistakes, approval touches and missing predicates. |
| Human coordination on every shared reservation | P07 grants bounded local autonomy during outages. | Observe overspend, useful completed work, stranded rights and recovery effort during controlled partitions. Compare with one authoritative online counter. |

## Evidence and scope

Discovery used the two named investigations for continuity, public specifications, product documentation and original papers. No unrelated ToolShield research or other agent’s findings entered this portfolio. Some recent work is available as preprints only. One academic search endpoint was rate-limited. Direct paper pages and primary documentation were sufficient for the comparisons. This is a targeted search, with no claim of exhaustive novelty. The examples use synthetic data and local services. No product, external service or customer environment was tested in this iteration.
