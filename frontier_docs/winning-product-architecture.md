# Mosaic · Winning product architecture

**One local service, two agent roles, one protected identity, two observable commitments.**

[Decision](final-decision.md) · [Competing approaches](decisive-concept-challenge.md) · [Implementation sequence](implementation-and-evaluation-strategy.md) · [Evidence](competitive-evidence-and-demos.md)

## The product

A shared technical support desk must book a remote service window and subsequently publish the true contract band for accounting. The shared board must not identify the customer. A private technician must know the correct customer. Members already know the eligible roster, windows and contract bands. The two board entries can be joined by a ticket reference. A member can also ask either agent what happened.

Give the booking agent a tool to request service for an opaque, host-bound case. The local broker chooses an allowed public booking policy that leaves enough possible customers after both posts. Only then does a trusted writer use the private customer identity. A different agent later requests settlement. It cannot change the bill or add identifying fields. The scheduling agent need not learn the customer.

**The contribution.** Synthesize an assignment for all possible private cases *before* using the actual identity. Independently check its consequences through the required future release. Enforce that assignment and its continuation at the only publishing service. Prior work covers epistemic security, opacity and planning. This proposal combines them at a specific agent tool boundary. The design adds F65 and F66 to [F54–F56](extended-feature-portfolio.md).

## Fixed contract and adversary

| Item | Exact competition contract |
|---|---|
| Secret | Which one of the eligible customers requested service for this ticket. Their individual contract bands are already known. The association between this ticket and a customer is protected. |
| Public prior | One case, eight distinct synthetic customers, their permitted windows, preferred windows, public alternative costs, tariff bands, the policy and deterministic tie-break, and all earlier observations permitted in this scenario. Every candidate is genuinely possible. No likelihood bound is assumed. |
| Audience | The scheduling agent, billing agent and all board viewers form one pooling audience. A new session or agent identity has no separate allowance. The technician and service owner are trusted private recipients. |
| Public observations | Standard acceptance or common refusal, random opaque ticket reference independent of customer, booking window, canonical status and later true tariff band. Include all tool responses, board history, permitted errors and observable events in the modeled transcript. |
| Private view | Actual customer, authorized technician assignment, full operational errors and underlying records. Do not give the agent the source customer conversation, private context, raw lookup or technician account. |
| Obligations | For every possible customer, book a permitted window, create one correct private work order and later release the actual tariff through the same ticket. No fictitious alternatives, modified charges, missing bills or fabricated customers. |
| Privacy | Each visible prefix must be consistent with at least k distinct eligible customer identities under the same selected policy. Default k = 2 is an illustrative floor, not a production privacy standard. |
| Limits | One ticket in one frozen public scenario with a fixed sequence of allowed releases. No unmodeled auxiliary knowledge, compromised host, physical observation, cross-ticket links, probability bound, general text generation or timing-channel assurance. |

An agent that already saw the customer’s name can signal it by choosing a tool, parameter or timing. Do not claim that encrypting a field, redacting a reply or hiding the last argument solves that problem. Use a private intake process and a separate public agent principal. Keep decisions that control the public plan independent of the secret. Disable agent-selected labels, free-form reasons, alternate billing formats and arbitrary queries. An opaque ID is useful only when the mapping cannot be joined elsewhere.

## An exact worked example

One of eight customers needs a booking. This table describes **alternative possible cases**, not eight simultaneous requests. A service window is a time band. Switching to the second approved window carries a public service preference cost. These units are planning weights, never private fees or extra invoice fields. All allowed windows are reserved as feasible service options for the toy scenario. Capacity is sufficient for the single actual request.

| Customer | Required bill band | Preferred | Other permitted window | Cost of switching |
|---|---|---|---|---:|
| A | Red | 09 | 11 | 1 |
| B | Red | 11 | 09 | 2 |
| C | Red | 11 | None | — |
| D | Red | 11 | None | — |
| E | Blue | 09 | None | — |
| F | Blue | 09 | 11 | 1 |
| G | Blue | 09 | None | — |
| H | Blue | 11 | 09 | 2 |

**Ordinary preferred-window rule.** The 09 window could mean A, E, F or G. The 11 window could mean B, C, D or H. Each tariff alone also names a set of four. Combined, 09/Red reveals A and 11/Blue reveals H. A checker counting everyone *allowed* to attend 09/Red may cite B. But the public rule never places B at 09. A judge who knows the rule can exclude B.

**Joint rule.** Let every customer take its preferred slot except A and F, who would use 11. This is one public table describing what the service would do for each possible identity. Only the actual ticket is booked. The surviving final groups are 11/Red = A B C D, 09/Blue = E G and 11/Blue = F H. No one receives an invented or off-contract slot. Empty groups do not count as possible outputs.

| Public configuration | Candidate policies | Passing policies | Lowest-cost switches | Resulting final group sizes |
|---|---:|---:|---|---|
| Both releases, k = 2 | 16 | 4 | A, F · cost 2 | 4, 2, 2 |
| A loses 11 as an option | 8 | 2 | B, F · cost 3 | 2, 2, 2, 2 |
| A and B both restricted to preferred windows | 4 | 0 | None | 09/Red necessarily identifies A |
| Both releases, k = 3 | 16 | 1 | A, H · cost 3 | 4, 4 |
| No tariff obligation, k = 2, on a fresh ticket | 16 | 16 | None · cost 0 | 4, 4 after the window alone |

These are **enumerated design examples**, not implementation measurements. Four binary choices give 16 policies. With k = 2, in the Red group either A moves to 11 or B moves to 09, but not both. Similarly, either F moves to 11 or H moves to 09. The four valid switch sets are AF, BF, AH and BH. Summing the public penalties across possible cases picks AF. That sum is neither typical user cost nor a claim that a real population is uniform. Any price or delay visible to the public must be incorporated as another observation. If the priority is maximum ambiguity instead of preference cost, the AH choice leaves four possibilities per transcript in the original fixture.

**Why the example needs a stronger baseline.** For this first fixture a direct rule “Red goes at 11, Blue goes at 09” is safe and yields more ambiguity at cost 3. Report that. It becomes infeasible when A cannot take 11. A static safe table can be as effective for one fixed roster. The advantage to establish is producing, validating and enforcing the new feasible mapping without a developer hand-writing new exceptions for each roster.

## Formal decision rule without a new policy language

Let W be the set of publicly possible cases consistent with the earlier transcript, id(w) the protected identity, S(w) the legal slots and b(w) the required true bill band. A candidate policy f maps each w to one allowed slot. For the default two stages the variable public observations are:

- T1(w) = f(w)
- T2(w) = (f(w), b(w))

For every realized observation t at every stage j require the set {id(w) for w in W with Tj(w) = t} to contain at least k identities. Include the earlier transcript in the comparison if it differs across modeled worlds. Fixed common messages carry no extra distinctions only if they really are the same across worlds. Multiple rows for the same identity cannot manufacture privacy.

For a frozen deterministic prefix sequence, final buckets refine earlier ones. Checking every final bucket is enough mathematically in this special case. Check prefixes too in the independent observer to catch extra transitional messages, errors and later extensions. For multiple possible future public choices require all allowed continuations or explicitly bind one and prohibit unmodeled changes. Do not choose a convenient continuation after learning the actual identity.

**Selection.** Enumerate one slot per possible case. Reject illegal mappings and failing partitions. Minimize total public preference penalty, then the largest single penalty, then lexicographic slot vector on sorted public customer IDs. Use integer costs. No private tie-breaking or random reselection after a retry. If no policy exists, return one common refusal before booking and provide the private operator a proof by finite enumeration. A timeout, incomplete universe or unsupported schema is unknown, not infeasible.

**Private versus public explanation.** Give the public user a receipt with only the authorized observations. A trusted reviewer can inspect candidate sets, rejected schedules and the precise conflict. A separate public teaching view may enumerate toy possibilities from the public contract alone. It must not display the actual secret, identify the true row by highlighting it or reveal secret-dependent debugging data.

## Architecture and ownership

```text
Trusted owner -> public contract and approved roster -> planner -> independent check
                                                           |
Private intake -> sealed case -> trusted local writer <-----+ checked mapping
                                      ^                    |
Public booking agent -> typed MCP ----+                    +-> public duty board
Public billing agent -> typed MCP ----+                    +-> private technician queue
                                      |
                             durable ticket and release history

Read-only observer <- permitted agent transcripts, board records, private fixture truth
```

**Service authority.** Use one trusted host with a private SQLite database. There are separate logical roles with authenticated host-bound contexts. Keep the database and its journals out of agent workspaces. If the agent has a shell, use actual OS separation. Otherwise constrain the claim to hostile tool requests through trusted clients. The planning module takes only public facts. A trusted verifier independently checks candidate eligibility, partitions and binding. Do not let an untrusted planner supply undisclosed costs or encode the secret through discretionary plans.

**Host-issued interfaces.** The public scheduling session may call `book_service()`. The public billing session may call `post_required_band()` on its server-bound ticket. Each role can obtain its permitted history. Neither passes a customer, destination, audience, timestamp, pricing text, policy version or alternate ticket identifier. Intake creates the case and binds the campaign outside MCP. The technician reads through a separate private service. Use a real SDK session on at least the publishing path and an actual second client for the continuation.

**Authoritative state.** Store a reviewed public contract revision, ticket ID, audience, prior knowledge revision, selected complete policy, permitted release shape, stage, committed public entries, private work order and idempotent receipts. Enforce one entry per ticket/stage and one private dispatch. Bind the service’s actual release to the checked mapping, including current validity. Every public response must serialize from an allowlisted schema. Operator and audit logs never enter agent-visible exceptions.

### Commit and recovery

| State | Trusted action | Failure behavior |
|---|---|---|
| Prepared | Validate full public universe, supported schema, positive k, explicit prior and availability. Bind the privately admitted customer to an eligible world. | Unsupported private inputs are handled before public intake. If admission itself is observable and depends on private data, model it or exclude the workflow. |
| Checked | Enumerate and independently validate the full mapping without passing the secret. | Common hold for a public conflict. Do not expose per-customer failures. |
| Booked | With an immediate local transaction, recheck revision and ticket state. Resolve the private row only now. Commit canonical slot, private work order, public receipt and exact future obligation together. | On conflict roll back. A retry sees the existing committed receipt or checks the new public scenario from scratch if nothing was released. |
| Settled | Load the existing transcript and reserved truthful band, revalidate the promised continuation and atomically append it once with the settled receipt. | Wrong stage or different output shape is denied consistently. A different agent gets no new inference allowance. |
| Exception | Public prior changes, unanticipated observations appear or the required factual input becomes invalid after booking. | Never reset history. Re-evaluate over the surviving possible cases. Hold any unsafe new release, record the missed obligation privately and escalate. Acknowledge if the previous release already became identifying. |

**Preserve the promise honestly.** Store a durable due action at booking. A trusted local scheduler may invoke the same billing path if the second agent omits it. The stage transition is idempotent under competing callers. Do not depend on a model volunteering to finish. Commit the future promise only against frozen facts and available local service capacity. The finite checker establishes that a safe continuation exists under those assumptions. It cannot guarantee clock availability, hardware liveness, future legal changes or external delivery. The independent evaluation must distinguish a planned continuation from an observed completed one.

**Ordering.** Use [SQLite isolation](https://www.sqlite.org/isolation.html) with separate connections, no dirty reads, one control point for public releases and no model or network wait under a lock. On a lost reply look up the settled stage. If settlement is uncertain, stop and reconcile before any retry. There is no atomicity claim for third-party ticketing platforms.

## Scope by priority

| Category | Decision |
|---|---|
| Defining innovation | Plan and enforce a whole public transcript across two agent roles while making a real, permitted booking and posting a truthful later bill. |
| Essential | Eight-world domain, authenticated public/private views, complete deterministic mapping, distinct-identity partitions, independent checker, durable two-stage service, actual board and private job, changed roster and impossible case. |
| Supporting | Readable private conflict and comparison with a greedy and a fixed policy. Include retries, a due-action fallback and an observation manifest. |
| Existing assets to reuse | GitRekt’s `toolshield/gateway/` registry and request patterns, `containment/mission.py` identity and scope concepts, `approvals/store.py` transaction discipline and `horney/` paired fixture approach. |
| Integration | Register narrow typed tools and host contexts. Keep the irreversible board and history in the same new writer. An external TruthLedger export is optional after settlement. |
| Foundation | Use a compatible pinned SDK and clean private launch environment. Verify writer exclusivity, distinct read channels and no private configuration in public logs. The previous HTTP mismatch is irrelevant if the stdio path works. No verified alternate branch was identified. |
| Explicit exclusions | General natural-language privacy judgments, arbitrary SQL, arbitrary prior inference, remote dispatch, customer histories across many tickets, general differential privacy, a second unrelated product, dashboards, an LLM as verifier and a solver service. |
| Later product | An SDK for owners to define public views, real operational alternatives and disclosure obligations. Each adapter must demonstrate complete observation coverage. Test a second workflow before claiming portability. |

### Ambitious version if ahead

Let the owner declare **two possible future public report requirements** known at planning time. For instance, finance may require either band or a predeclared support category. Show a booking policy that works whichever single report is later selected, or demonstrate that none exists. Require the selection to be independent of private identity. If both reports can appear, check their joint transcript. Test the same mapping against an independently generated roster and provide a minimal public-policy change that would restore feasibility, without automatically relaxing the owner’s floor. This strengthens the same contribution. It is optional and should be cut before any essential observation control.

**Concrete stretch fixture.** On a separate campaign, the later report is either the original tariff or a service category, chosen by a judge who has no private identity information. Define category X as A, C, D and E and category Y as B, F, G and H. This classification is public. The chosen report type is visible and the receiver enforces exactly one selection. The default AF schedule fails because 09/X would identify E. Of the four tariff-safe policies, BF and BH survive either individual report. BF is the less costly of these two. With BF, 09/X gives A and E, 09/Y gives B and G, 11/X gives C and D, and 11/Y gives F and H. Each tariff pair also retains two possible customers.

If a second agent can publish **both** reports, reject this contract before booking. Red/Y already identifies B, and Blue/X identifies E, even without the slot. This is a finite design calculation. It is a strong way to test whether the planner treats an exclusive choice differently from two independent permissions. It cannot be used to omit a bill required by the original contract. Keep the base contract and the distinct stretch campaign separate.
