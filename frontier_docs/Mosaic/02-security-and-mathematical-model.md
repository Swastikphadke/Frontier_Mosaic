# 02 · Confidentiality and completion model

**Normative v1.** This document controls meaning. [Contracts](05-data-and-interface-contracts.md) fix the encoding. [Fixtures](07-feasibility-experiment-protocol.md) instantiate the mathematics. All results below are deductions or previously calculated examples, not product runs.

## Protected fact, observer and trust

There is exactly one remote service ticket in a scenario. The secret is **which publicly listed customer requested it**. Everyone knows the roster, all rows’ preferences, alternatives, bands, public prior labels, applicable public rules, costs, thresholds, selection and tie-breaking algorithm. No assumption of an ignorant observer. The private technician may know exactly who called. Scheduling and finance clients, their model sessions and public board readers pool information perfectly. They are one audience U. The private recipient must not pool with U.

A trusted host admits the ticket, binds authenticated roles to separate channels, installs the public facts, controls every public effect and mediates the private work order. Agent inputs may be hostile. The agents receive only public information. If the agent already knows the secret, even choosing whether to call can signal it. Do not use a customer’s private conversation as the public agent prompt. A public directory must be an honest model of **genuinely possible** callers, not padding.

## Finite semantics

- W₀ is the public finite universe. One world w is one possible private customer with one deterministic tariff and a nonempty set A(w) of real authorized slots. Exactly one row per distinct identity in v1. Let id(w) denote the customer. Do not count duplicate records as peers.
- h₀ is a previously disclosed public cohort value. Compute W = {w in W₀ with prior(w) = h₀}. A universal cohort represents no earlier disclosure. This is a bounded prior, not an arbitrary query language. Every candidate in W is possible under the same externally visible facts. Reject unsupported inputs. If 0 < |W| < k, hold with a private prior-deficit explanation. No decision can erase the deficit. A zero-sized cohort is invalid setup.
- A plan f is a total mapping W → slots with f(w) in A(w). Only one booking is ever executed per ticket. The other rows specify the rule for alternative possible tickets. The same mapping must be selected using **public inputs only** in every possible world.
- For each public branch b, P(f,w,b) is the ordered sequence of visible observations under that policy and the fixed public stimulus schedule. Include the public prior. The normal variable observations are slot, then a truthful report. Slot, role, outcome, order, event kind, choice, value, ticket linkage, status, retry, refusal and caller-visible metadata all count. See [the event alphabet](05-data-and-interface-contracts.md). An identical public acknowledgement does not partition W. An extra status visible in only one world does.
- At prefix h, K(f,b,h) = {id(v) for v in W whose execution under f and the same public stimuli has h as its visible prefix}. A shorter execution cannot match a longer prefix. Include observable end, non-delivery at the declared checkpoint and failure as observations. For asynchronous comparisons, use the same deterministic input and observation barriers across worlds.
- **Confidentiality condition.** For every permitted public branch b, every w in W and every observable prefix h of P(f,w,b), require |K(f,b,h)| ≥ k. Include the initial prior. Evaluate only reachable prefixes, never count empty buckets as failures. k is fixed by public contract. No weighted posterior claim follows.
- **Utility condition.** For each such execution exactly one actual booking in A(w) and one correct private technician order must commit together. Every required report must be truthful, linked to that booking, committed once and visible by the declared due barrier under service availability and the prescribed public choice. No extra publication, missing job or duplicate. The diagnostic no-report mode ends at booking. Rejections cannot count as completions.
- **Feasibility.** There exists one public f satisfying both conditions for every w and required branch under normal service assumptions. Do not choose a different planner result after learning w. A common pre-booking refusal preserves the current knowledge if the prior was adequate. It does not satisfy a feasible contract. Infeasibility needs a complete negative search or the prior bound. Missing evidence, search cap, unsupported input and operational faults are separate outcomes.

### Future semantics

| Mode | Required observations after slot | Quantification |
|---|---|---|
| BAND | The true Red or Blue value | Same f works for all callers. Tier A. |
| NONE | No further report | Diagnostic control on a fresh contract only. Never a way to suppress billing. |
| EITHER | Exactly one later public choice of BAND or CATEGORY, followed by its truthful value | One f must work for **each** branch separately. The chooser is independent of the secret, may use already public facts and may not request both. |
| BOTH | Both true values in one linked joint report | Check the pair together. Separate checks are insufficient. This also covers the privacy of deterministic projections of that pair. |

EITHER and BOTH are Tier B. The branch name is visible. With deterministic outputs and fixed external inputs, the final transcript refines all earlier prefixes. Final group size is a sufficient optimization for pure normal paths, but the implementation and evidence checker should inspect every prefix. For adaptive public agents, equal transcripts induce the same permitted next-input choices. Branch comparisons condition on a common public strategy or a fixed external choice. A secret-dependent chooser, availability change or fault schedule breaks this reasoning.

**Nondeterminism.** No random mapping, private tie-break, secret-dependent fallback, probabilistic output or unmodeled report selection. The only supported variability is public choice, public requests and exogenous service scheduling independent of identity. Fix public coin values and interleavings in matched replays. Tickets use opaque independent references. The same test reference is assigned in separate isolated worlds. A random identifier is not safe if a user can join it to a private source. Separate empirical checks from the assumptions about independence.

### Witness and counterexamples

In [S0](07-feasibility-experiment-protocol.md), the ordinary preferred rule yields 09 = AEFG, 11 = BCDH. Red = ABCD, Blue = EFGH. The final groups are 09/Red A, 09/Blue EFG, 11/Red BCD and 11/Blue H. Each projection has four possible identities, yet two complete transcripts are singletons. B is legally eligible for 09 but the preferred policy sends B to 11. Counting B as cover for A would be false.

AF means A and F take their nonpreferred windows. Its final groups are 09/Blue EG, 11/Red ABCD and 11/Blue FH. Minimum two. The k = 3 case needs AH, which has minimum four. Raising the threshold can reduce feasibility. Lower preference cost need not maximize privacy. The declared objective is minimum public cost subject to the floor.

If the scheduler emits an additional “alternative used” flag, A’s 11/Red trace now differs from B, C and D. A field with no customer name can invalidate the witness. A second failure occurs if the billing client gets a fresh ledger and judges Red in isolation. U remembers the prior booking. A third occurs if a refusal appears only for one customer. Group the refusal itself, not just successes.

### Enforcement argument and exclusions

At admission, freeze public facts and a plan independently checked over W. Actual publication is permitted only as an exact projection of that plan through trusted code. Each normal transition preserves the checked prefix by construction if the implementation matches the model. Duplicate delivery returns the same stage receipt and public invalid requests have uniform outcomes for identical public inputs. By induction on controlled releases the normal transcript belongs to a checked group. This is a conditional design argument. The separate observer must challenge every link. It is not a formal proof about a running product.

Planning establishes the existence of a compliant continuation. Durability, recovery, a fair due dispatcher, stable authorized facts and service availability are additionally required for actual completion. A fault must not create a secret-dependent public error. If it might have done so, mark the trial invalid or failing and preserve the evidence. A later fact change may make an old prefix identifying. Freeze, account for that exposure and report the lost obligation rather than resetting history.

Out of scope are arbitrary outside knowledge, probability skew, collusion with trusted recipients, a compromised host, linkable cross-ticket history, private input-dependent timing, packet size below the declared application interface, CPU/cache/network side channels, traffic analysis, external delivery and physical observation. Application-level strings, status, count and ordering remain in scope. This is not differential privacy, guaranteed real-world anonymity or a guarantee that unknown future releases are safe.
