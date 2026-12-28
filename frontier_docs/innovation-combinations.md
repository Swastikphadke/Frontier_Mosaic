# ToolShield · Which combinations earn their complexity?

[Decision](final-competitive-shortlist.md) · [Product studies](extraordinary-product-concepts.md) · [Portfolio](extended-feature-portfolio.md) · [Demos](exceptional-demo-concepts.md)

**Combination rule.** Add a second mechanism when it closes a specific failure created or left open by the first. If removing the extra mechanism does not change a visible user outcome, omit it from the competition build. All proposed experiences below use synthetic local fixtures. K numbers designate combinations. P and F numbers reference the portfolio.

## K01 · Clean Repro + checkable proposals + Blind Batch

**Outcome.** A support operator can get an overnight notification error corrected without putting the incident in an agent’s prompt or executing the returned code on a customer record.

The outward half solves reproduction. The inward half solves a different problem. A public failing test does not make an arbitrary patch safe to run inside private CI. Treat the proposed behavior as a bounded data product. Exhaustively evaluate it using public inputs, validate the decisions in a trusted checker and admit only the canonical decision table to an existing private lookup engine. Reuse the idea of leaving all individualized record evaluation inside a trusted component.

| Boundary | Who supplies the data | What may cross | What must stay behind |
|---|---|---|---|
| Private incident → engineering | Authorized support operator | Approved public failure class, or no incident-specific signal if the public catalog already exists | Customer data, traces, timing, private association and ticket IDs |
| Engineering → public checker | Coding agent | Candidate typed rule, public tests and optional source for human review | Any ability to change the checker, approval policy or frozen reference |
| Public checker → private service | Trusted canonicalizer and independent validator | Bounded fixed-format decisions for an approved version and domain | Executable source, expressions, agent metadata, logs, callbacks and arbitrary message text |
| Private service → agent | No private feedback by default | Only separately approved disclosures | Private pass/fail, counts, retries driven by private failures and status inferred from a public workflow |

**Defining experiment.** A candidate fixes the public example but gets the closing hour wrong. Reject it with a *public* counterexample. The corrected candidate becomes a table. Disconnect the agent and remove the public workspace from the private process’s view. Replay two different private cases with the same accepted artifact. Separately check that the private service needs no candidate runtime.

**Keep separate.** Do not build a private general-purpose sandbox, an inference ledger or a complete support-ticket connector. A native table generator is an essential baseline. If it is sufficient, retain the issue-generation and integration product and credit the native generator.

## K02 · Clean Repro + Independent Review + Policy Interview

**Outcome.** A developer discovers an ambiguity in the business policy before an agent turns its own interpretation into a passing test suite.

Two candidate rules agree on the public incident but disagree when the quiet interval has equal endpoints. Independently generate a public distinguishing example. Ask the authorized owner whether equality means no quiet hours or all day. Freeze the answer as a contract example and rerun both candidates. The reviewer writes its criteria before seeing the patch. This makes a narrow, consequential human decision sufficient where previously someone would have had to review the whole diff.

**Division of labor.** P05 supplies the failing behavior, P18 separates author and reviewer control, and P08 identifies the question that changes the decision. A disagreeing test does not decide business intent. Keep the policy owner involved. In the lead build use a frozen decision, with the interview as a single optional extension. Do not claim a model can set policy independently.

## K03 · Recall + Outcome Repair

**Outcome.** A lab manager withdraws equipment sponsorship without canceling valid pickups, issuing duplicate kits or pretending to recover equipment already taken.

The order describes required equipment, substitutions, authorized evidence and actual point of issuance. Recall decides which facts are still live. Outcome Repair checks whether the remaining kit satisfies the original purpose. A missing optional accessory can be removed. A missing mandatory safety component stops issuance. Consent to a materially different substitute must come from an independent authority.

**Show it.** Suspend the original worker, change sponsorship and resume it. A local custody service must refuse a stale claim. A fresh claim can release a compliant kit under separate enrollment. Check item ownership, reservation counts and pickup records. Unlike an ordinary access lookup, the repaired order remains useful. Keep inventory and pickup inside one writer. Physical possession and external dispatch cannot be revoked by this mechanism.

## K04 · Recall + Blind Batch

**Outcome.** A transit agent adapts a disruption response to thousands of riders in principle, without seeing passenger records or retaining stale authority over reassigned seats.

The agent chooses a typed policy using synthetic examples. The service derives eligible passengers and route alternatives privately. Before each controlled issue it checks the current travel right and the passenger’s active acceptance. If an offer expires, it recomputes only the allowed alternatives while protecting commitments already made. A privacy-only batch can still act on yesterday’s roster. A revocable job can still reveal every passenger to its proposer. Together they address both exposures.

**Show it.** Swap a ticket owner and revoke an offer after planning. Compare actual private passes, eligible counts and unchanged public protocol fields. Give the operator an exception list through a separate channel. Avoid a public progress stream. A native private reservation endpoint may already solve this one workflow.

## K05 · Mosaic + Blind Batch

**Outcome.** A procurement agent completes a purchase without learning the buyer’s maximum price or obtaining enough answers to reconstruct it.

Blind Batch keeps the ceiling local. Mosaic tracks the consequences of price responses across collaborating agents. Instead of releasing another price comparison, the service can execute an already-approved purchase affordable under every still-possible ceiling. Charge the resulting order, price, timing class and exception behavior as observations for the relevant audience.

**Show it.** A second agent tries a new price. The broker rejects that disclosure but uses an equivalent fixed-price offer. Independently inspect the order and the remaining possible ceilings. An offer that changes fees or fulfillment must receive its own decision. Keep the privacy constraint finite. Do not introduce a general natural-language privacy classifier.

## K06 · Mosaic + Safe Passage

**Outcome.** An operations assistant can publish a useful update today without making a mandatory disclosure unsafe tomorrow.

A service desk has four possible affected sites. The general channel is allowed to learn a region or an operational shift while retaining at least two possible sites. A shift report is due later. The product tests the complete two-step disclosure plan before answering the optional region question. It offers a common operational update now and preserves the shift report later.

Checking each answer only when requested may spend all available ambiguity before the mandatory event. A planner that ignores information flow may keep the task feasible while exposing the site. The combined rule considers the whole public observation sequence, including a refusal. A private dispatcher can use a more detailed view only under a separate audience policy. This is the most original combination in this round. It needs a bounded, declared future obligation. Unknown future questions cannot be guaranteed.

## K07 · Safe Passage + Outcome Repair + Shared Reserve

**Outcome.** An agent can continue a maintenance move after losing a room or slot, while a second agent is competing for the same fallback.

Reserve a live alternative before making an irreversible commitment. The first mechanism checks whether a path remains, the second supplies an alternate assignment, and the third prevents both plans from counting the same capacity. Check the expiry on each transition. When the replacement passes its readiness check, return the reserve.

**Show it.** Remove the preferred room after the first move and let another worker request the standby. If the standby is held, the original job can finish. If no reserve was granted, stop before displacing anyone. Use one authoritative ledger first. Full offline rights transfers and general distributed consensus are unnecessary for this demonstration.

## K08 · Order Check + Safe Passage

**Outcome.** A developer can keep useful concurrency while preventing a specific unsafe ordering across agents.

A single-agent safety check cannot see a second agent’s future mutation. Enumerate competing schedules on a small effect model and identify the conflicting read. Pin that resource or introduce just one ordering edge. Keep the remaining independent work runnable. Enforce the selected plan at the common executor and replan on revision changes.

**Show it.** Let the judge switch which job finishes first. The ordinary fixture sends the artifact to the wrong local workspace under one order. The protected executor must preserve the intended workspace under all supported orders while an unrelated job continues. Show a serial baseline too. Keep the small model and actual executor distinct. Model exploration without enforcement is a testing aid.

## K09 · Build Match + Port Check + Lesson Lock

**Outcome.** A team can promote a useful learned routine as a portable, reviewable component with a deliberately tiny interface.

Extract a parameterized transformation from trusted events. Package the reviewed source reproducibly. The destination host links only declared, approved interfaces. This separates three questions — what was saved, whether the released bits match it, and what powers those bits can use. A matching build alone says nothing about its power. A narrow interface does not establish source identity.

**Show it.** Rebuild one clean component, fail an altered distribution and reject a matching build that asks for new storage access. A new project still produces the correct output through the pure version. Keep installation quarantine and general native tool support separate. This combination has a stronger supply-chain case than the current Defend lead.

## K10 · Policy Interview + Outcome Repair

**Outcome.** A service owner authorizes only those partial completions they actually want.

Generate two almost identical examples where the optional charger may be omitted but a mandatory accessibility device cannot. The owner labels them. Compile only predicates expressible over trusted item classifications and re-evaluate existing bookings privately. A conflict or missing classification blocks automatic adoption. A planner alone can optimize the wrong goal. A synthesized rule alone cannot select a compliant substitute.

**Show it.** Change one classification through an authorized policy revision. Re-evaluate the same proposed kit. The user sees why a formerly acceptable pickup now requires intervention. Keep final approval with the policy owner.

## What to combine on stage

**Ship K01.** Use one idea from K02, the public disagreement witness. The witness must be generated from the public contract, independent of private outcomes. Reserve K05 with one K06 example as the alternative. A joint debugging, privacy and logistics presentation would force judges to learn three threat models in 180 seconds.

The strongest later investment is reusable checking of declared decisions at a service boundary. It should support an inert table for a finite rule, a private constrained operation for a booking, or a revalidated claim for a pending job. Each adapter needs its own security argument. The common interface is useful only if it makes the second integration meaningfully cheaper.
