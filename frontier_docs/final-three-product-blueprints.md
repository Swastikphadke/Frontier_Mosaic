# Three competition product blueprints

**Frontier Security Hackathon 2027 · Defend · All three products are proposed.** Each has a different protected asset and a different enforcement point. The order below is the recommended order of investment.

[Decision](final-decision.md) · [Research and challenges](decisive-concept-challenge.md) · [Films and judging evidence](competitive-evidence-and-demos.md) · [Winning architecture](winning-product-architecture.md)

## 1 · ToolShield Mosaic

**Promise.** Book a real service call and post its required bill later without letting agents identify the customer by putting those two records together.

**For whom and why.** A support cooperative operates a shared duty board and accounting feed. The agents handling them need genuine operational facts. Only a private technician needs the customer identity. An ordinary access policy allows each public entry. Someone who knows the membership roster can infer the customer from a pair of entries with no name in either.

**Complete experience.** The owner imports public service windows, preferences and tariff bands, then declares who shares the board, which identity to protect, the minimum remaining alternatives and the report due later. Trusted intake receives one private ticket. An agent requests a booking without naming the customer. The broker finds a common decision rule or holds before disclosing a slot. The technician receives the real job. A second agent posts the required bill against the existing ticket. Operator-only inspection explains which simpler schedule would have identified a member.

**Defining contribution.** Plan the observable consequences of a present action and a required future action together. Count only peers who would produce the same observations under the actual chosen policy. Bind both agents to that policy at publication.

**Core and supporting capabilities.** A closed-domain policy selector, a checker independent of the selector, a private assignment writer and a durable shared transcript are essential. Add a due-action trigger, a conflict explanation, exact duplicate handling and a reader that independently groups the real outputs.

**Architecture.** Public facts and the fixed obligation enter a secret-independent planner. It enumerates complete mappings from possible customers to allowed slots. A second routine verifies the smallest set of distinct identities remaining after every observable prefix. A trusted local service applies the checked rule to the actual ticket. One authoritative transaction records the booked slot, private order and future obligation. A later transaction settles the bill once. Both feed a common controlled board. See the [complete trust boundary](winning-product-architecture.md).

**Security contract.** Assume a complete public prior, fixed truthful tariffs, one case, controlled release paths, a trusted private recipient and no agent access to private facts. Under those conditions the design aims to keep at least k distinct identities consistent with every permitted observation. It does not provide differential privacy, protection against arbitrary external knowledge, control of physical observation or a promise that external services will stay available.

**Alternatives and differentiation.** A static shared window, native accounting service and custom privacy-aware planner are credible. A purpose-built optimization service can match the algorithm. Mosaic should show a reusable contract and two independently scoped tool calls whose combined output obeys it, including an automatic response to a changed public roster.

**Essential implementation and evaluation.** Use eight synthetic identities, two windows, two bands and one required report. Launch distinct clients against real local state. Freeze the policy separately from the private customer. Across fresh clones, execute every possible identity under that same policy and reconstruct each viewer’s complete transcript. Compare with greedy, joint reject-only, fixed and hand-authored optimal policies. Detect an extra field, a lost reply, a changed bill request, a missing case and an infeasible roster.

**Three minutes.** Expose the singleton created by a valid booking and truthful bill. Make both actions succeed under a changed slot assignment. Restrict A’s availability, then B’s. Show why the same service now has no compliant choice. Keep the authorized private order visible only on the separate synthetic observer.

**Generalization and risk.** The same mechanism could handle private procurement followed by mandatory expense reporting. A real deployment needs a defensible account of everything the relevant audience knows and observes. The strongest objection is that the roster is unrealistic or the extra outputs leak identity. If the team cannot control that boundary or show an actual useful action, switch to Order Check. Long-term potential is a library for taking previously approved business actions under explicit release constraints.

## 2 · ToolShield Order Check

**Promise.** Let agents run independent jobs together while keeping a restricted roster out of a temporary public showcase, even when each individual call is authorized.

**For whom and why.** A platform engineer hosts agents for events and staff operations. The guest agent temporarily opens a showcase. The staff agent temporarily stages a roster for internal processing. Both leave the workspace private and empty. A guest may still read the roster in the middle.

**Complete experience.** The developer registers a workspace adapter describing public visibility and restricted presence. Independent clients declare bounded plans through typed operations. The operator sees a short unsafe interleaving and which pair of intervals conflicts. The executor admits one interval and queues only its incompatible peer. An unrelated index job runs. A newly proposed step triggers a fresh check. The guest reader can inspect the showcase but never the roster under the supported conditions.

**Defining contribution.** Turn an unsafe observable execution order into a limited restriction that is actually enforced, while retaining other useful concurrency. Separate a preflight schedule witness from a final runtime invariant.

**Core and supporting capabilities.** Required state includes visibility, restricted membership, authoritative version, owner of each interval and permitted transitions. Enumerate order-preserving schedules, check the guest-read predicate at each prefix, and either add a precedence dependency or isolate the private staging area. A separate transition guard denies unexpected overlap even if planning fails. Supporting features are cancellation, lease recovery, a blocked-step explanation and a captured schedule.

**Architecture.** Two untrusted agent clients submit requests. A trusted adapter infers effects from the concrete operation, never from agent descriptions. A small explorer computes allowed orderings. A coordinating writer owns the actual workspace and guest read path. Commit each allowed transition against current state and revision. Do not hold a database transaction while waiting for an agent. On lost ownership or unknown settlement, keep the guest view closed until the state is known.

**Security contract.** Require complete mediation, truthful adapter semantics, separately bound staff and public channels and a finite workload. The intended invariant is that a guest can never retrieve protected content from this writer’s visible states. It does not establish safety of arbitrary endpoints, all possible schedules of unbounded clients, cached prior disclosures or unobserved mutations.

**Alternatives and differentiation.** An isolated private staging area is preferable where practical. A shared lock, native cross-state database rule, whole-job serialization, [Coyote](https://microsoft.github.io/coyote/) or a coordination layer such as [CloudWeaver](https://arxiv.org/abs/2607.25883) also merit comparison. Individually serializable calls can still form a bad serial sequence. The incremental value must be visible in automatically derived restrictions that respond to independently revised plans, not in rebranding a mutex.

**Essential implementation and evaluation.** Use a real local guest view, staff staging service and three clients. Cover all six ordered shuffles of the two operation pairs. Compare unrestricted calls, whole-job serialization, a hand-coded interval guard and the proposed executor. Observe every committed phase through a second reader. Demonstrate progress on the unrelated job at an actual pause, alongside the two useful completed tasks. On a fresh run add a harmless public-only stage. The system should no longer need the same restriction.

**Three minutes.** Display the correct final state after a failed baseline, then the intermediate guest read that proves disclosure. Under the guard, pause the guest interval, finish the independent job and release the roster only after guest access ends. Change the item’s trusted classification and repeat.

**Generalization and risk.** A second adapter can bind an approved accounting batch to the intended destination across a default change. The main risk is demonstrating an avoidable application bug that private storage fixes trivially. Preserve the concept if automatic restrictions transfer between distinct workloads. Its long-term opportunity is concurrent workflow testing connected to an enforcing executor.

## 3 · ToolShield Clean Repro

**Promise.** Turn a private calendar export failure into a shareable regression, then apply a constrained repair without running the proposer’s program against a customer schedule.

**For whom and why.** A support engineer and an external coding assistant need to fix an export that incorrectly exposes a busy interval as bookable. Real calendars contain sensitive associations. Removing appointments to anonymize them can remove the interaction causing the failure.

**Complete experience.** Support maps the incident privately to a known public module and a failed property. A public generator discovers a symbolic eight-slot example. The coding agent proposes a general merge rule. An independent reviewer challenges it with public masks. Two valid alternatives preserve different booking opportunities. An owner approves the business trade-off. The protected service imports only approved masks, replays the original privately and verifies the conflicting booking is no longer possible. Engineering retains the public test.

**Defining contribution.** Separate private failure correspondence from public debugging, and transfer bounded checked behavior back instead of a candidate executable. The agent explores strategies where some intent is unknown. The model is neither the oracle nor indispensable to every repair.

**Core and supporting capabilities.** A public grammar, a trusted correspondence check, a frozen change region, tests for existing behavior, owner adjudication, a fixed-domain table and a private renderer are essential. Support them with a public disagreement witness, an issue artifact, a private receipt and no agent-visible private CI signal.

**Architecture.** Keep support cases and the mapping to public failures private. The public evaluator accepts constrained expressions, enumerates 256 occupancy patterns and checks independently after compilation. For each input the output is an eight-bit mask with at most two busy runs, containing every original busy slot. Preserve inputs already expressible exactly. The owner specifies any additional overblocking bounds. A trusted importer checks all 256 rows and the authorized version. A private service uses indexed lookup with no candidate runtime.

**Security contract.** Assume a publicly releasable module, approved issue label or independently scheduled public catalog, trusted private input encoding and a one-way approval boundary. Only declared mask properties can be exhaustively checked. Similar failures need not share a cause. Correctness of arbitrary source, arbitrary calendars, hidden preferences and protection against inference from repeated exports are outside scope.

**Alternatives and differentiation.** A native optimizer, public property tests, [substitute failure inputs](https://www.microsoft.com/en-us/research/publication/better-bug-reporting-with-better-privacy/), conventional CI or a policy interpreter may suffice. Prefer direct optimization when the loss function is known. Measure whether the two-way handoff helps actual developer work without allowing a private-data feedback loop.

**Essential implementation and evaluation.** One owned calendar simulator with real booking semantics, a separately permissioned public workspace, two valid repair policies and one weak candidate. Independently build the mask oracle, compare all protected cells, check synthetic booking behavior and inspect the exact return artifact. Run a direct optimizer and hand-authored regression on identical cases.

**Three minutes.** Show the false opening, reproduce from public patterns and reject a candidate that blocks the whole day. Present the two useful repairs and let the judge choose which neighboring gap to preserve. Disconnect the agent. Look up the private mask and attempt the conflicting booking again.

**Generalization and risk.** Extend to digest preview policies and bounded retry transitions. The finite abstraction may cover too few real incidents, and an already complete reference can remove most of the repair challenge. This is a strong scoped developer tool. It ranks third because the outward and inward boundaries both need convincing evidence within one short film.
