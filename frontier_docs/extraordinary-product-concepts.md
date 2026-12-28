# ToolShield · What if the agent never needed the incident?

**Final invention round · Frontier Security Hackathon 2027 · Defend · 26 December 2026**

[Standalone decision](final-competitive-shortlist.md) · [Combinations](innovation-combinations.md) · [Feature portfolio](extended-feature-portfolio.md) · [Demo scripts](exceptional-demo-concepts.md)

The most productive question in this round was **what can we remove from the agent’s job entirely?** For a coding agent, remove access to the incident and remove the need to run its code on confidential data. For an operations agent, remove the need to see the answer to a question when it only needs an action performed. For a long-running agent, remove its ability to carry an old decision forward as permanent authority.

These designs are proposals. Examples are synthetic. Arithmetic describes specified domains. No product performance, adoption, safety certification or organizer decision is inferred. Research below comes from original papers, including recent preprints, and public technical documentation. Earlier ToolShield facts come only from the seven named hackathon reports.

## P05 · Clean Repro becomes a two-way boundary

### The incident

A support engineer has a private case where a confidential alert appeared during a customer’s quiet hours. Sharing the raw record would reveal the account, a contact schedule and message metadata. Scrubbing names may preserve identifying facts. Removing dates or times may destroy the failure. The coding agent needs a failing example and a behavioral contract. It has no reason to see an individual’s schedule.

The bigger risk comes **after** a public test exists. Someone still has to evaluate the proposed fix. If the candidate is unrestricted code and the private CI system runs it on customer records, the original confidentiality problem has returned in another form.

### The product experience

1. **Support selects “prepare a shareable regression.”** A trusted local adapter classifies the failed *property*, using an approved finite catalog. Record private inputs, version, expected behavior and observed outcome inside the protected environment. A support operator sees exactly which public label could leave.
2. **Create public evidence from an independent generator.** Use the releasable module version, a public grammar and a fixed iteration order. Find a failure without starting from the customer record. Minimize only over public candidates. A second clean machine must regenerate the same test without a private seed, identifier, stack trace or data-dependent ordering.
3. **Check that it is a meaningful twin.** Privately compare the failed property, affected component, version, direction of error, decision branch and response to a small approved family of alternative rules. If the public case implicates a different failure, decline the link. A correlated response is evidence of a common defect, never proof of identical root cause.
4. **Open a conventional engineering issue.** The proposed public artifact contains a synthetic regression, expected result, publicly releasable rule module, reproducible command and boundary conditions. Private ticket references stay in a separate internal mapping. A reviewer may withhold the issue even when generation succeeded.
5. **The coding agent works entirely on public material.** It submits a bounded rule, or source plus a public implementation of that rule. Its own test cannot decide acceptance. Fresh public checks search for a counterexample to the proposed change. Give it a public failing neighbor if one exists.
6. **Only approved behavior enters private evaluation.** A trusted converter produces a fixed-size array of decisions over the entire public input domain. The private service parses only the canonical, independently checked array. It ignores comments, supplied IDs, filenames, programs, object formats and hidden metadata. Private lookup uses trusted code already installed locally. No agent-supplied executable is imported by this process.
7. **Close both loops separately.** In the private environment, replay the original and comparison cases against the checked array. The operator sees the results. Publish only the public regression and public CI results. A private failure, choice of next test, retry count, issue timing or merge status can itself disclose information. Keep these paths separate. Never offer an agent an adaptive private pass/fail endpoint.

### The competition specimen

A versioned quiet-hours rule takes start hour, end hour and current local hour, each 0–23. The output is DEFER or ALLOW. The product owner specifies a half-open interval with equal endpoints meaning no quiet hours. Freeze the local-hour conversion outside this test. No daylight-saving, date or minute correctness claim.

A conventional same-day comparison misses windows crossing midnight. The public generator can discover a failing synthetic case without private data. For example, a 22–06 window must defer at 01 and allow at 06. Have a judge choose a different overnight window and its closing boundary.

There are **24³ = 13,824 input tuples**. A canonical one-bit representation needs 1,728 bytes before framing. A small trusted enumerator can check every decision. Use a different reference construction, such as walking the permitted quiet hours around a 24-position clock, to check a proposed arithmetic expression. Reject duplicate, missing or invalid cells and discrepancies in unaffected behavior. The public checker also tests rotation of the clock, equal endpoints and directed boundaries. These are design counts and properties, with no measured timing.

**Two implementation choices.** Prefer a limited expression with no loops, callbacks or I/O, evaluated by a trusted public interpreter over all tuples. Alternatively, run untrusted source only in a genuinely isolated public build with no private inputs or credentials. Sampled behavior from arbitrary code establishes no source equivalence. In either case the private artifact is the validated table. Never promote arbitrary candidate source because its sampled output passed. To claim a deployed fix, the service must actually use the approved table or separately establish equivalence for what it deploys.

**What if the original module is confidential?** The public generator requires a releasable implementation or approved behavior model. A private module cannot simply be copied into a public issue. With no safe model, keep reproduction local or release only a pre-approved specification challenge. Report when no faithful twin exists.

### The stronger version · generate the engineering evidence before anyone files a ticket

For well-bounded decision modules, routinely generate the public failure catalog against each release. The agent can look for and repair public regressions on a fixed schedule. A private incident later points *inward* to a pre-existing public issue. No customer-linked request needs to go out. Keep the schedule and public selection independent of support activity. This costs more public work and can reveal public module defects earlier than an organization wants. For sensitive bugs, keep the “public” lane inside an authorized engineering group.

A second extension makes a candidate distinguish itself from plausible wrong fixes. Generate several public alternatives that all satisfy the headline example. Ask which pair still disagrees somewhere. Return the smallest public disagreement to a trusted rule owner. Add their decision to the permanent suite. This turns a private incident into lasting regression protection without disclosing why a particular customer was affected.

### What earlier work changes

- [Better bug reporting with better privacy, 2008](https://www.microsoft.com/en-us/research/publication/better-bug-reporting-with-better-privacy/) already generated substitute inputs for reproducing errors. [Anonymizing Test Data in Android](https://arxiv.org/abs/2402.07460) examines the privacy–reproduction trade-off. Generating a synthetic failure alone is insufficient differentiation.
- [SWT-Bench](https://arxiv.org/abs/2406.12952), [VeriBRT](https://arxiv.org/abs/2612.33162) and [the failing-test taxonomy](https://arxiv.org/abs/2611.13395) motivate evaluating whether the test discriminates a real failure. [Patch correctness research](https://arxiv.org/abs/2602.07561) highlights overfitting. [Mutation testing](https://stryker-mutator.io/docs/) is an established way to challenge tests.
- [Decision tables](https://docs.camunda.io/docs/components/modeler/dmn/decision-table/), [bounded checking](https://www.cprover.org/cbmc/) and [translation validation](https://github.com/AliveToolkit/alive2) are established disciplines. The proposed contribution is the combination of a reproducible public failure, public-only correction feedback and a restricted return path that never needs to execute an agent patch on a private case.
- [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) is relevant to keeping untrusted changes out of privileged workflows. A restricted CI job still needs actual isolation and independent configuration.

**The strongest objection.** If the complete trusted oracle exists, generate the table directly. That is the native baseline and may be the right deployment. A coding agent adds value when humans need maintainable source changes, new public tests or diagnosis across a family of modules. For partial specifications the checker can establish only the named invariants and the observed private replays. It cannot certify all outputs as correct. Never weaken correctness requirements just to give the agent a role.

**Commercial hypothesis.** A support-to-engineering bridge for companies whose support operators may see customer data and whose developers or model providers should not. Start with decision modules in notifications, entitlements, fee bands or routing. High-dimensional state, nondeterminism, data-dependent language generation and unbounded transformations are outside the finite table approach. The shareable test alone may still help.

## P01 · Recall becomes a contract for work that has not finished

### Turn authorizations into continuing obligations

Represent a job as an authorized purpose, an independently grounded scope, mandatory outcomes, optional parts, permissible substitutions, deadlines and a point after which the service cannot intervene. Store the reason for each effect separately from the model narrative. The worker gets a reference. The writer rechecks current facts and current exclusions at each controlled release.

**A useful new abstraction is a revocable work order.** It records which outcomes may continue if an input disappears, what must stop together, and what the operator must revisit. This changes the operator’s action from “cancel these 300 queue IDs” to “withdraw the basis for this work and show me what is still owed.” A bulk update must never silently substitute a broader authority.

| Proposed workflow | What the user experiences | Repair and real limit |
|---|---|---|
| Temporary device loans | A lab manager ends a visiting team’s sponsorship after an agent has reserved equipment. The locker service rejects the old pickup code. A researcher with separate active sponsorship can collect the original permitted kit. | Reissue only under an independent entitlement. A required safety component cannot be removed. A device already collected becomes a recovery task. |
| Compute jobs | A research lead withdraws a dataset while jobs wait for capacity. Jobs with alternative approved inputs restart from a clean input manifest. A report dependent on the removed data is withheld. | Discard contaminated checkpoints, summaries and caches. An alternative dataset must be allowed for that purpose. Running computation or prior exposure cannot be undone. |
| Shift dispatch | A dispatcher learns that a technician’s authorization expired. Unstarted work moves to an authorized standby if consent and coverage remain valid. Already started work is identified and escalated. | Recheck assignment, location, capacity, deadline and consent together. Phone calls and travel already underway fall outside the writer. |
| Staged software release | A maintainer withdraws a build input while a deployment is waiting. Freeze affected promotions, show which packages used that input and offer a rebuild from an approved source. | A clean rebuild requires complete build dependencies. No claim of reversing an installation or an external package publication. |
| Time-limited course access | A registrar retracts a group import. Independently enrolled students retain seats. Optional materials requiring a different consent disappear from future downloads. | Access decisions happen on new reads. Previously downloaded files and independent caches cannot be recalled. |

### New capabilities that make the difference

- **Preview the intervention.** Before a discretionary change, show the consequences of withdrawing a source, suspending one recipient or canceling a purpose. Rank only authorized options. Never delay an emergency revocation for preview. Source removal alone cannot represent a global ban when another grant exists.
- **Show the smallest remaining reason.** Give the operator one sufficient set of independent current supports, plus other alternatives and explicit prohibitions. Distinguish two roots from two copies. A supporting file derived from the withdrawn root is also suspect. Incomplete provenance requires fresh reconstruction or a hold.
- **Track obligations through partial completion.** Mark each part unstarted, claimed, committed, externally acknowledged or unknown. Replan only uncommitted steps. Reserve previously committed capacity and forbid duplicate work. A compensating action requires separate authority.
- **Publish against a generation.** Order withdrawal and delivery in one authoritative transaction where possible. A stale generation has no right to act. Explicit cancellation dominates fallback. Expiry is evaluated at the documented final authorization point with a trusted clock. Time passing outside the transaction has no magical rollback effect.
- **Offer a clean-world comparison.** Given a fixed independent campaign, compare the actual outputs after withdrawal against outputs derived without the withdrawn source. Also test whether case selection itself was derived from that source. If so, reconstruct it from a trusted manifest or hold. Removing an attachment alone does not sanitize text, routing, timing or inclusion.
- **Make uncertainty visible.** Show “committed before withdrawal,” “blocked at writer,” “needs new decision” and “external outcome unknown” separately. Do not turn a timeout into a successful cancellation.

[Continuous access evaluation](https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-continuous-access-evaluation) describes practical propagation latency. [RFC 7009](https://datatracker.ietf.org/doc/html/rfc7009) concerns token revocation. [Temporal histories](https://docs.temporal.io/workflow-execution/event) help explain why replay has boundaries. [Consumer-time validity](https://arxiv.org/abs/2611.29004) and [source-aware memory repair](https://arxiv.org/abs/2608.10502) are close research precedents. [ResidualAuth](https://arxiv.org/abs/2609.08062) motivates retaining distinct roots even when current permissions look identical.

**Native-service challenge.** A well-designed local writer can implement these checks directly. Recall earns a separate product if two independent producers can use the same work-order contract, avoid duplicating cancellation logic, and obtain useful explanations across completed and pending obligations. For one queue with a simple lookup, prefer a fresh native join. A generic graph engine adds little. The best new Recall demo is the equipment locker because everyone understands the difference between a held reservation and an item someone has already collected.

## P03 · Mosaic becomes a broker for decisions an agent can safely learn

The earlier six-person puzzle hid the most useful feature. An agent often wants a *particular outcome*, such as booking a service at an acceptable rate. It need not learn the customer's limit, all possible suppliers or the reason one option failed. Make the developer name the goal and the information that may be exposed. Have the broker compare several ways of meeting that goal.

### A developer-facing policy

For an owned procurement service, the confidential fact is a buyer’s spending limit. Public possible values are 40, 50, 60, 70, 80 and 90 synthetic units. Two buying agents share the same audience ledger. Their public knowledge includes a successful eligibility check at 55, leaving 60, 70, 80 and 90. Policy requires at least two possible values at every observable outcome. An agent asks whether 65 is affordable. A no answer would reveal 60. Decline **both possible answers** without looking up the actual limit.

The developer can offer a better operation. If a valid equivalent binding offer at 55 still exists and purchase is authorized, commit that offer, disclose the purchase and withhold the private ceiling. Every remaining possible limit permits the same purchase. If stock, fees, the visible receipt or even failure would vary with the secret, include that variation in the analysis. The product may have to decline. If both candidate products meet the task but one loses quality, require a preauthorized trade-off or ask.

### What the broker must know

| Configuration | Practical rule |
|---|---|
| Protected subject and prior knowledge | Declare bounded domains, public facts, known side information and which observations can be combined. If facts already identify the subject, report that to the authorized owner. A new session cannot erase old knowledge. |
| Audience | Group identities and cooperating agents by who can pool observations. An isolated per-session history is insufficient. If overlap is uncertain, use a conservative combined audience or refuse. |
| Permitted decisions | Supply a short list of approved alternatives with costs, utility and a deterministic public tie-break. Releasing a substitute is itself an observation. |
| Output model | Include action, result, error, summary, notification, destination, retry pattern and any modeled metadata. Free prose can escape a closed model. Generate summaries from already released facts only. |
| Knowledge changes | Recompute the current possible set on public updates. Track data revisions and changes across time when histories can be linked. A later public revelation may destroy earlier ambiguity. Nothing restores it. |

**Mechanism.** At each release, consider the entire observable transcript. For every candidate strategy, compute every attainable output bucket over the remaining possible worlds. Project each bucket onto the protected secret. Require the chosen policy for every nonempty bucket. Select a permitted strategy using the public transcript and policy, then execute. Record the resulting observation before another cooperating client can act. On uncertain exposure, account conservatively for what may have been observed. Limit queries, model size and solver time. Unknown means no release.

**Three stronger experiences.**

1. A purchasing assistant books a qualifying supplier without learning the spending ceiling. A renegotiation agent cannot complete a threshold search through a new session.
2. An incident dispatcher sends help to the correct region without identifying a particular affected facility to the general operations channel. A separate schedule summary would identify the facility. Offer broad coverage instead.
3. A scheduling assistant reserves a compatible meeting without showing individual calendars. A judge contributes prior knowledge about one person’s availability. The acceptable public booking choices shrink, and a privately routed invitation may still be possible. Count who sees dates and attendance.

**An especially useful extension.** Protect *future questions*. A first release may be safe now yet prevent a mandatory audit report tomorrow. For a small predefined workflow, evaluate possible future observations before choosing today’s output. Spend less information early, preserving a permitted path to the later obligation. If no strategy works, explain the conflict privately before collecting or releasing any data.

[PrivGate](https://arxiv.org/abs/2612.23838) studies cumulative disclosure. [Faceted execution](https://arxiv.org/abs/1807.09377) distinguishes what different observers see. [AWS aggregation constraints](https://docs.aws.amazon.com/clean-rooms/latest/userguide/analysis-rules-aggregation.html) and [differential privacy](https://docs.aws.amazon.com/clean-rooms/latest/userguide/differential-privacy.html) address related practical concerns. [NIST’s guidance](https://www.nist.gov/publications/guidelines-evaluating-differential-privacy-guarantees) is a useful reminder that privacy claims need precise units and assumptions. Counting possible secret values is a logical ambiguity property. It does not bound uneven probabilities, prevent all inference, handle arbitrary outside knowledge or provide differential privacy. Initial customers might be teams with closed, repeatable decision menus and a small domain. For open-ended analytics, established privacy mechanisms are a better starting point.

## P02 · Blind Batch becomes a private personalization service

**Change the tool interface from “fetch records” to “carry out this approved transformation for each eligible record.”** The model sees public types, fictional examples, approved operations and published constraints. A trusted local component owns private joins, authorization, eligibility, rendering, output routes and error handling. A model can choose among permitted templates. It cannot choose private identifiers, arbitrary filters, unreviewed URLs, free-form transformations or an export destination.

| Workflow | The agent plans | The private service does | What the operator gets |
|---|---|---|---|
| Missed transit connection | Select a policy for disruption handling, accessibility and price caps. | Match eligible travelers to existing offers, enforce capacity and preferences, issue private replacement passes locally. | Per-traveler receipts in the right account, with ambiguous assignments held. |
| Workplace benefits enrollment | Compose a sequence of approved reminders and translated templates. | Compute each recipient’s missing steps, language and authorized channel. Avoid disclosing who qualifies to the agent. | Personalized checklists. An approved aggregate may be available separately. |
| Device maintenance | Select a campaign for a version range and a local-time window. | Match owner and device within one tenant, schedule eligible jobs, re-evaluate ownership before release. | Correct notices or work orders without an inventory export. |
| Support triage | Choose escalation and routing rules on fictional cases. | Use confidential service tiers, contact restrictions and capacity in a local decision service. | Private assignments. The agent receives only the approved public response. |

**New developer experience.** Show a preview on deliberately fictional rows, a list of which fields could reach each output and a compilation error if a route is ambiguous. The developer sees that a contact field may reach a recipient lookup while no message template can interpolate it. Require each output to be keyed by the same trusted tenant and beneficiary as its data, unless a distinct reviewed sharing rule exists.

Offer three reporting modes. A fixed acknowledgement says only that a public recipe was accepted. A private owner sees full completion and exceptions. An optional aggregate goes through a separate privacy mechanism appropriate to its domain. Never turn counts, debug dumps, per-row errors or response timing into a hidden query interface. Test a pair of private datasets that happen to produce different exception patterns.

[RefCompiler](https://arxiv.org/abs/2612.18054) supplies a close opaque-reference precedent. [MCP execution](https://www.anthropic.com/research/code-execution-with-mcp) discusses tokenization. [Minim](https://arxiv.org/abs/2606.13949) investigates restricted views and [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) addresses database access. The useful extension is enforcing the relationship between records, recipient and transformation at release. If the task requires interpreting unstructured personal narratives, empathic personal writing or an optimization with no trusted private implementation, the model needs more context or a different deployment. An approved mail merge is better when the recipe never changes.

## P09 · Outcome Repair becomes a negotiation interface

Offer the agent a **menu of changes to the proposal that would restore feasibility**, ranked by the cost the operator has approved. Distinguish missing evidence, missing resources and missing authority. The agent may obtain a fresh slot or supply a missing record. It cannot relax a prohibition, reinterpret a required part as optional or invent consent. The operator sees the protected reason, while the agent receives a limited correction type.

A conference organizer needs four rooms, one accessible entrance and two independent facilitators. A booking disappears. Show the least disruptive valid reshuffle, identify any mandatory commitments that prevent it and preserve issued tickets. Protect attendees’ underlying preferences inside the local solver. Offer to wait for a replacement room rather than reveal which participant needs access. Retain the previous assignment whenever still valid. Require a new decision if changing assignees alters an explicitly approved outcome.

Use matching for simple allocations, a constrained optimizer for linked capacities and a small checker for the result. [OR-Tools scheduling](https://developers.google.com/optimization/scheduling/employee_scheduling) and [solver statuses](https://developers.google.com/optimization/cp/cp_solver) matter here. Failure to find an answer before a deadline is not a proof of impossibility. [Kaer](https://arxiv.org/abs/2611.24839) motivates bounded replanning messages. The new advantage over the earlier [Outcome Repair design](verified-handoff-evolution.md) is pricing **disruption to existing commitments**, then telling the user which single legitimate resource would resolve a conflict. Against a native scheduler, compete on cross-producer policy, explanations and verified repair.

## P04 · Safe Passage becomes a way to reserve recovery options

Do not just display a plan that could finish if a replacement resource remains available. Hold a real fallback slot while proceeding. A technician scheduling agent can switch a service desk only after it has a standby location, the lead’s acceptance and enough time to return to the old desk if the new one fails its check. A second agent may compete for the same slot. A reservation with a live expiry is stronger than a cached assertion of availability.

Model irreversible milestones, time remaining, held capacity and bounded failure outcomes. Before each step require a valid continuation or a specified safe stop. Release unused fallback rights promptly. If the environment can destroy all fallbacks, promise only the monitored actions within the controller’s authority. [Runtime shielding](https://arxiv.org/abs/1708.08611), [planning over temporal properties](https://arxiv.org/abs/2609.18674) and [workflow retries](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html) address parts of this problem. The memorable result is that an agent knowingly waits for one slot while allowing other work to continue, then finishes after a real observed failure without undoing an irreversible commitment.

## Six additional products outside the original shortlist

These bets change where trust is placed. Each can stand alone even if the earlier six designs are dropped. IDs continue the [existing inventory](feature-opportunity-inventory.md).

### P14 · Build Match — install the artifact the reviewer actually examined

A maintainer reviews a skill’s source and the package manager receives a release archive. The proposed installer rebuilds the package from the approved revision with a fixed toolchain and compares the executable distribution with the reviewed build. The developer sees an extra startup file in one artifact and an exact match in another. The match permits the next admission step.

[Reproducible Builds](https://reproducible-builds.org/docs/definition/), [diffoscope](https://diffoscope.org/) and [SLSA artifact verification](https://slsa.dev/spec/v1.2/verifying-artifacts) already supply the principles. The opportunity is a single install workflow that binds an agent’s *source review* to the actual installed artifact. Require bit identity for a deterministic toy package. Explain nondeterministic metadata differences separately and withhold the match when uncertain. Even a perfect match does not establish source safety. Most promising where a team maintains a curated skill catalog and controls packaging.

### P15 · Port Check — make a missing power a build-time fact

A plugin author wants a date formatter to work inside a helpdesk agent. The host offers a typed date-conversion function and nothing else. Compile a small component against that interface. A new version requiring a storage interface fails to link before any customer input is supplied. A pure version still processes the same request.

[WebAssembly component interfaces](https://component-model.bytecodealliance.org/design/wit.html) describe imports and exports. [Wasmtime](https://docs.wasmtime.dev/security.html) provides isolation mechanisms. Generate the list of host interfaces required for the installed build and test it against a capability profile. This differs from inspecting a tool description or discovering an unauthorized file read after launch. It requires a trusted runtime, no general host interface hiding wider powers and strict output controls. Existing native plugins need adaptation. A packaging SDK with very small reusable interfaces is the longer-term bet.

### P16 · Confirm the Object — approve a specific business object through a trusted view

An office assistant arranges equipment rental. The agent’s page describes a familiar vendor. A separate trusted local confirmation surface resolves the actual supplier, inventory, return date and amount directly from the authoritative reservation. The user approves those fields. The supplier changes behind the same friendly label before submission. The old approval no longer applies. If only the page styling changes, it still works.

The inspiration is [W3C Secure Payment Confirmation](https://www.w3.org/TR/secure-payment-confirmation/) and [research on agent interfaces](https://arxiv.org/abs/2504.11281). The product contribution is an independently sourced display plus a conditional commit against the displayed object. Require an authenticated directory and a trusted surface outside agent control. No generic browser overlay can manufacture that authority. A purpose-built confirmation page is the correct comparator. This is particularly interesting when the proposing interface and final action owner are separate.

### P17 · Order Check — find the one bad order before agents run together

A release assistant starts two legitimate jobs. One updates a project’s default destination. The other creates an internal report using whichever destination is current. Either job works in isolation. Running them together can place the report in an unintended location. The operator should see the shortest conflicting schedule, a proposed ordering constraint and which unrelated work can still run concurrently.

Use a bounded model of reads, writes and required observations. Enumerate or systematically schedule the permitted interleavings. For a supported adapter, pin the intended destination or enforce a dependency before running. Check that every allowed schedule in the model preserves the business condition. Where the baseline is serial execution, compare the remaining independent work. [Coyote](https://microsoft.github.io/coyote/) and [Shuttle](https://github.com/awslabs/shuttle) demonstrate systematic concurrency testing. ToolShield would turn a harmful schedule into a specific restriction the executor applies. Uninstrumented actions, unbounded retries and missing effect descriptions defeat exhaustive claims. Valuable as a CI step for concurrent agent workflows.

### P18 · Independent Review — stop an agent from supplying its own acceptance criteria

A maintainer asks an agent to modify a billing rule. The assistant includes convincing tests alongside its patch. ToolShield separately draws acceptance criteria from a frozen, independently controlled contract. A second reviewer gets the original requirement and a clean base with no access to the proposed patch or its reasoning until the reviewer’s tests are committed. Evaluate both proposals on a small set of deliberate, harmless alternative rule implementations. Show which incorrect alternatives each test set accepts.

The new product is a review protocol with **separate inputs and authority**. It can also use a human reviewer. [Separation of roles](https://csrc.nist.gov/projects/role-based-access-control/faqs), [mutation testing](https://stryker-mutator.io/docs/) and [SWT-Bench](https://arxiv.org/abs/2406.12952) are useful precedents. Two models may share the same mistaken prior. Hiding one proposal reduces direct anchoring but cannot make their judgments statistically independent. A simple existing protected suite wins if it already captures the requirement. Preserve this for teams whose reviewers otherwise approve agent-authored changes and tests together.

### P19 · Quiet Channel — stop a private operation from announcing its result through job shape

A benefits assistant submits a fixed batch once per period. Whether one or fifty people qualify, the agent-facing interface returns one fixed-format acknowledgement on the same published schedule. Recipient work happens privately. A trusted operator can still inspect errors. The audience compares two permitted transcripts including counts, message lengths, progress events and retry behavior.

Bound the batch, pad envelopes, separate private work from public acknowledgements and budget a fixed release cadence. Treat overruns as part of the observation model. If a public late signal must exist, it is an explicit release. [Oblivious HTTP](https://datatracker.ietf.org/doc/html/rfc9458) separates routing roles and [RFC 8467](https://www.rfc-editor.org/rfc/rfc8467.html) discusses padding in another protocol. Neither guarantees this product’s privacy. Fixed-format messages still leave physical timing, host contention and downstream actions outside the simple model. This could become a specialist integration for high-sensitivity jobs where status leakage has a measurable cost.

## How to test large claims without inventing them

| Ambition | Structural change | Comparison that could disprove it |
|---|---|---|
| Eliminate case-by-case data export review for a supported rule family | Precompute the public regression catalog before incident intake. Keep private association local. | Count staff decisions, triage and unresolved incidents including setup against an approved public fixture library. |
| Remove repeated approvals during a correction | Preauthorize permitted fallback obligations and enforce them at each actual writer. | Compare with native re-evaluation, including holds and unjustified substitutions. |
| Reduce repeated disclosure decisions by an order of magnitude | Give assistants a supported action that avoids releasing the raw data used to make it. | Compare full task completion and human escalation against an ordinary restricted endpoint. |
| Cut a hundred manual package checks to one campaign review | Require an exact reproducible build for every member and escalate unmatched builds. | Count all build fixes, exceptions, initial review and subsequent manual decisions. The 100× figure is a hypothesis only. |

The relevant measure is useful work completed under the same protections. A lower review count achieved by accepting less evidence or discarding difficult work is a regression.
