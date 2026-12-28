# Beyond Verified Handoff · ToolShield Outcome Repair

**P09 · Separate design study for Frontier Security 2027**

[Original design and finite example](../frontier-security-winning-strategy.md) · [Independent alternatives](new-product-concepts.md) · [Portfolio IDs](feature-opportunity-inventory.md) · [Selection](competitive-concept-comparison.md)

## Decision

Keep the **exact outcome comparison**. Make subset selection an optional strategy. The strongest evolution is a service that can answer three questions about a proposed change.

1. What would actually change for the people involved?
2. Can the authorized outcome be reached using only the available operations?
3. If it cannot, which missing fact or permitted operation would make a difference?

An operator should be able to ask “Why didn’t this finish?” and receive a precise explanation such as “Both replacement slots depend on the same unavailable reviewer.” A useful product can show how to restore feasibility without silently granting itself the missing authority.

The original document handoff is an effective first test and a narrow standalone business. A native transfer function is a serious threat to the product thesis. A product earns its place if it can handle **different obligations on the same underlying records** and produce better operator decisions without custom planner code for each request.

## What the previous calculation actually buys

The [original §9](../frontier-security-winning-strategy.md#9-evaluation-and-security-validation-strategy) enumerated 128 small role-map/menu combinations. Checking only the intended transfer accepted 36, including 20 with collateral changes. Checking the entire effective relation on the full menu accepted 16. A unique-minimum subset rule accepted 20, recovering eight and withholding four correct full proposals on ambiguity. A full-first policy would accept 24 if the full edit sets are themselves authorized as intentional. These are analytical counts under different policies. The previous SQLite check established visibility behavior for one fixture. Neither result establishes product performance.

**A more serious objection than a bad prompt.** If the agent may propose any edit in a small approved universe, its menu is an arbitrary restriction. An authorized planner can enumerate the whole universe. It might finish even when the model forgets a required edit. If someone chose the edits deliberately, dropping some may instead violate their intent. “Find the smallest subset” is justified only when alternatives are explicit, separable and independently permitted.

## Turn the proposal into a set of choices

A better interface separates **requirements**, **candidate means** and **evidence**. The authority defines the required changes and the hard prohibitions. The proposer supplies possible edits or scarce resources it has obtained, such as expiring reservation offers. Trusted sources supply factual constraints. The product can change the route to the result only inside that envelope.

### Worked example · move a support shift without dropping a live case

A lead must move Nia’s two cases onto qualified responders. A needs a French speaker. B requires a particular clearance. Sol can cover either case, but has one free slot. Mei can take A only. The agent nominates Sol for A and B, plus Mei for A as an alternative. Each individual nomination is legal. Choosing Sol for the first case leaves nobody for the second.

| Decision | Effect shown to the lead |
|---|---|
| Take both primary suggestions | Sol exceeds capacity by one. |
| Drop one suggestion | One case has no on-duty owner. |
| Use the alternate for A and Sol for B | Both cases covered, no extra access, Nia released. |
| Withdraw Mei’s offer on a fresh run | Two cases now share a single eligible slot. Hold the change. |
| Find a new approved A-only slot | A feasible assignment becomes available again. Ask the authorized source for that slot. Never create one by assumption. |

A small bipartite matching algorithm is the natural implementation here. The authority supplies case eligibility and slot capacities. The independent checker confirms that every required case has one valid owner, no slot is overused, and unrelated owners and effective permissions remain unchanged. The pair of cases with just one eligible slot is a checkable shortage witness. This problem exposes a real reason for a proposal boundary — the planner cannot invent a held reservation or a responder’s consent. If offers are external, import them only as fixture data unless the authoritative reservation service can consume them atomically.

**Why this is better than the original stage example.** The audience understands why two individually good choices fail together. A missing alternative has an explanation in ordinary language. Changing one constraint visibly changes the outcome, and the agent cannot retry its way into more capacity.

## Three more outcomes using one interface

| Outcome and actual operator experience | Complete state and checked invariant | Repair method and boundary |
|---|---|---|
| **Permission handoff.** Show the smallest authorized set of membership edits and the rights it preserves. | Principal–role–document relation, allowed membership diff and frozen catalog. Exactly one removal and one grant of effective access. | Enumerate up to eight optional edits. Decline if another grant path or protected state is unmodeled. A direct grant swap is preferable where supported. |
| **Prepare a customer export.** The agent requests a report with internal notes. Keep the required rows, replace an optional raw identifier with an approved public reference and omit the notes. | Fixed row schema, trusted customer relation, classification and allowed transformations. All required rows present exactly once, every field justified for its destination. | Project deterministically from original records, recreate the file privately and publish one artifact to an owned store. Never edit arbitrary prose or email a guessed recipient. Compare with a typed export template. |
| **Produce a release patch.** A version change comes with an unrelated lifecycle edit. Keep the approved change only with matching lock data. | Pinned manifest, trusted parsed schema, approved version, lock and frozen offline checks. No other structured change or extra artifact. | Validate an indivisible manifest–lock bundle and reconstruct from the base. Publish a patch for review. No guarantee about the dependency’s behavior or atomic application across a repository. |

A fifth category, **live maintenance**, violates the hidden-state assumption. If users observe intermediate steps, choosing a valid endpoint is inadequate. Use [P04 Safe Passage](new-product-concepts.md#p04--safe-passage), which checks intermediate states and future viability. A read that already disclosed a record cannot be repaired by restoring its permission bit.

## What is actually reusable

The portable piece is a decision procedure over **typed facts, constrained changes and a checked witness**. The facts and the ability to publish remain domain-specific. Keep the core small enough for a reviewer to read.

| Proposed interface | Responsibility and failure behavior |
|---|---|
| `snapshot(scope) → state, revision, coverage` | Authoritative adapter declares represented tables and rules. Missing coverage or unknown schema fails closed. |
| `contract(state, ticket) → obligations, prohibitions, permitted choices` | Trusted template, scope and operator authority. Never infer authorization from proposal text. |
| `project(state, choices) → candidate, consequence diff` | Pure model of the permitted, side-effect-free transformation. Record required additions, forbidden changes, preserved relations and affected rows. |
| `solve(problem) → witness / conflict / unknown` | Select the simplest domain method. An unavailable solver, time limit or missing input is unknown. |
| `check(snapshot, ticket, witness) → accept / counterexample` | Small independent predicate checks all obligations and structural limits. A feasible witness alone says nothing about optimality or uniqueness. |
| `publish_if_current(revision, witness) → receipt` | Recheck permissions and observed state inside a trusted conditional publication boundary. Return precise status after a lost response. |

### A contract an ordinary developer could add

For a service that already exposes case, slot, eligibility and assignment relations, the following **illustrative, unimplemented** template adds weekend coverage. It should compile to a small enumerated set of predicates with typed identifiers, bounded inputs and no embedded code.

```yaml
template: weekend_cover_v1
scope: ticket.open_cases
choose: one_available_offer_per_case
require:
  - current_qualification
  - current_clearance
  - slot_capacity_respected
  - every_case_has_one_owner
preserve:
  - owners_outside_scope
  - document_rights_outside_selected_cases
atomic_group: case_owner_and_scoped_membership
prefer: fewest_owner_changes
ambiguity: ask_on_different_assignees
release: owned_case_service
```

Adding a mandatory language predicate over already modeled data is a template change. Adding a delegation graph, external HR authority, different permission inheritance or remote calendar is a new adapter and a new security argument. Run the second template without touching the engine before claiming reuse. [OPA filtering](https://www.openpolicyagent.org/docs/filtering) and [OpenFGA tests](https://openfga.dev/docs/modeling/testing) provide useful precedents for distinguishing queryable rules from one-off decisions.

### Dependencies and ambiguity

- Represent joint operations such as changing an owner and assigning case access as one indivisible unit. Validate every option, even a discarded one.
- Express prerequisites as implications, incompatible alternatives as exclusions, and allocations as exactly-one and capacity constraints. Compute dependency closure before validating. Reject cycles unless explicitly modeled as a simultaneous bundle. Never rearrange effectful calls.
- Distinguish **equivalent** solutions from materially different ones. Two permutations of identical rows are the same. Two people with equal clearance are different choices unless an operator authorizes a tie-break. Exact full proposals can take priority only when explicitly intended.
- Bind reasons to the input revision. After a changed fact, evaluate again. If the authority or evidence is incomplete, hold and identify the unknown. An unknown must never be reported as an impossibility.

### Let the agent bring the answer

A useful extension is a **checkable proposal**. The model, a domain scheduler or an outside optimizer can submit the chosen slots and supporting record IDs. The trusted checker resolves those IDs against current data, verifies each row, recomputes the complete consequences and commits through its own writer. This unbundles expensive planning from authorization and makes alternative planners interchangeable.

[CapProof](https://arxiv.org/abs/2612.28569) already explores proof-carrying authorization. [CaMeLoT](https://arxiv.org/abs/2609.18674) checks plan behavior against temporal policies. A useful distinction here is checking a proposed **business outcome** and returning a human-readable shortage where the model permits one. There is no need to invent a proof system. For eight choices, re-enumerate to establish uniqueness. For matching, check a submitted assignment directly. An infeasible subset of constraints explains one conflict. It need not be minimal, unique or evidence about an unmodeled world. [Z3 optimization](https://microsoft.github.io/z3guide/docs/optimization/intro/) becomes relevant only if simpler methods are inadequate.

## Where to spend the repair budget

| Mechanism | Prefer it when | Why it can beat Outcome Repair, or where it falls short |
|---|---|---|
| Native deterministic operation | The goal and legal moves are stable and fully known. | Lowest ambiguity and usually the least code. Use this for ordinary direct transfers. |
| Whole-proposal validation | The authored bundle is intentional. | Preserves user meaning. Rejects extras even when explicitly optional. |
| Reject, explain and let the agent revise | The missing solution needs fresh evidence, outside negotiation or semantic judgment. | Can discover missing options. It also introduces delay and may repeat an error. Recheck independently. [Kaer](https://arxiv.org/abs/2611.24839) motivates bounded diagnostic feedback. |
| Deterministic projection | The destination and permitted fields are known. | Simpler and more reliable for exports than a combinatorial search. |
| Exhaustive subset search | Small independent menus with meaningful restrictions on inventing alternatives. | Exact finite result. Scales exponentially and can impose arbitrary priorities. |
| Matching or capacity planner | Many choices compete for scarce slots. | Finds non-greedy solutions and produces useful conflict witnesses. Generic constraints beyond that structure need another method. |
| Broad authorized planner | All legal options are available to the trusted host. | Can do better than a restricted menu. It should win when policy allows it. |
| Checkable witness plus revision | An outside planner has more context than the writer. | The writer can verify a good choice cheaply. An invalid witness does not establish that no valid result exists. |

**Default strategy.** Accept an exact intentional proposal if policy permits. Otherwise use a deterministic transformation when one is unambiguous. Use search only for genuine choices. If a new fact is needed, give the agent the smallest permitted correction request, such as “Supply another eligible A offer.” Preserve detailed witnesses privately. If intent must change, ask the human.

**Decision-changing comparison.** Give whole-plan revision the same feedback and up to two revisions, including a deterministic rule-based reviser. Run native planning both with the submitted resources and with all permitted resources. Compare correct finished jobs, external negotiations, operator decisions, time, new authority required and rejected valid work. If the simple reviser matches the deterministic method, ship the checker and the explanation. If only the unconstrained planner wins, disclose the difference in authority.

## What to build and what to defer

For a P09 entry, build **one case service, two contracts and one shared checker boundary**. Show a role handoff followed by the constrained shift allocation. Build the shortage explanation before a generic rule editor. A second template should reuse the service, publisher, receipts and verifier protocol. The two planning strategies may legitimately differ.

For P01 Recall, borrow the field-level obligation check and evidence binding. Rebuilding an approved packet from current data is a deterministic projection. It does not require a solver, an allocation engine or multiple services.

Longer term, pair P08 with this design to suggest candidate invariants from approved examples and test them against disagreement cases. Likely invariants are suggestions. Only an authorized policy decision can make them enforceable. Decline live release where visibility, authorization, completeness or atomicity cannot be established. Under those conditions the useful product is a preview and a counterexample.
