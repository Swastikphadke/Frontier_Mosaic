# Final decision · Build ToolShield Mosaic

**Frontier Security Hackathon 2027 · Defend · 27 December 2026**

**Build a service that lets an agent book a real appointment now and a second agent post the required bill later, without the two public entries identifying the customer under a declared knowledge model.**

The defining result is a *different useful action*. The agent books another permitted slot because it can see what the later bill would reveal. If no slot assignment works across the possible customers, the service holds before anyone makes a revealing commitment.

This is the competition selection. **Order Check is the fallback. Clean Repro ranks third.** These are product designs. No implementation, measured product result or winning probability is claimed.

## What judges see

A technical support cooperative has eight eligible customers. Members know the contract directory, permitted slots and booking rule. They share a duty board and a linked accounting feed. The actual customer is confidential. The technician receives the right identity through a private service.

A scheduling agent posts **09**. That could be A, E, F or G. A different agent posts **Red** as the truthful billing band. Red covers A, B, C and D.

**There is only one name in both lists. The audience has identified A.**

The preferred schedule passed both individual checks. A cautious broker that waits until billing time can withhold the bill, but it has already made the first commitment. Mosaic plans for both facts before publishing either.

In a fresh run it books **11** for A, a permitted alternative. The correct technician receives the private work order. The second agent posts the same true Red band. Under this published rule A, B, C and D all produce the same public pair. Every other public pair also has at least two possible customers.

Then a judge removes A’s 11 option. Mosaic keeps A at 09 and changes which slot B would take. Run the service separately for A and B under the same policy. The public business records match and the private assignments differ. Remove B’s alternative too. The system must explain the conflict and refrain from booking on that new contract.

**The memorable moment is that B’s permitted schedule determines whether booking A is safe.** Nobody creates a fake appointment. The service books only the real customer. It checks what it would actually do for every possible customer before acting.

## Why this deserves the build

The security challenge is composition. An agent may observe individually permitted actions, combine them across tools or sessions, and learn a protected fact. This example needs no malicious prompt, compromised plugin or changed credentials. It also requires useful work to finish. Rejecting every operation cannot pass.

The technical contribution is the connection between a bounded privacy planner and an enforcing service. Declare what the audience already knows. Search over complete public decision rules that respect real constraints. Check every observable prefix, including the required future report. Bind separate clients to the checked continuation. Demonstrate the result with an independent reader of actual receipts.

The strongest precedent is [planning under partial observation](https://arxiv.org/abs/1802.06137), together with [opacity enforcement](https://arxiv.org/abs/2602.22713), [database inference control](https://arxiv.org/abs/1706.02473) and [cumulative disclosure protection](https://arxiv.org/abs/2612.23838). We are proposing an engineering integration and an operator experience. No new algorithmic priority claim is needed.

### The numbers the first implementation must reproduce

Four customers each have one alternative window. There are 16 candidate policies. At a floor of two possible identities, four policies satisfy the worked booking and billing contract. The lowest public preference penalty is two units. A fixed policy assigning all Red customers to 11 and Blue customers to 09 gives a stronger minimum of four identities at cost three. It becomes infeasible when A loses 11. Replanning then leaves two valid policies. Restricting A and B to their original slots leaves none.

These are **finite design calculations** with synthetic costs, not measurements or a claim of general efficiency. The [full roster and derivation](winning-product-architecture.md) let anyone check them.

## The actual choices

| Candidate | Strongest argument | Why this placement |
|---|---|---|
| **1 · Mosaic** | Two individually permitted observations break confidentiality. A different action preserves the job and the privacy rule. | The judge can derive the leak, change the constraints and check every alternative. The build is narrow enough to test exhaustively in its supported model. |
| **2 · Order Check** | A staff roster becomes guest-visible during an unsafe interleaving even though the final state looks correct. | Strong live fallback. A native interval guard or private staging area is a tough competitor. Automatic restrictions need to show value on a second conflict. |
| **3 · Clean Repro** | Give developers a public failing case and apply checked bounded behavior without loading untrusted code into private CI. | A trusted generator solves the original quiet-hours example outright. Partial requirements create a legitimate role for a proposer and human adjudication, but make the security and correctness story harder to establish in three minutes. |

Recall and Verified Handoff retain value for selective recovery and outcome checks. For a single owned service a fresh native authorization check or deterministic assignment endpoint can be simpler. Keep both as future investigations.

## Exactly what to ship

- One public roster, one private case and one declared pooling audience. Two typed agent calls, one private technician channel, one shared board.
- A small deterministic planner with a separately implemented checker. It receives public facts only. Exactly one assignment rule applies across all possible private cases for that contract.
- A trusted local writer with durable stage history, a reserved truthful bill, duplicate protection and a due-action trigger. A replacement client cannot reset the audience’s history.
- An independent replay of every possible customer against real public and private readers. Include the visible leak, useful completions, changed roster, impossible case, losses and stronger baseline.
- A concise README, threat boundary, one-command local replay, raw synthetic evidence and a three-minute video.

**If ahead**, support two predeclared possible future reporting obligations. Require a single booking policy to survive either allowed continuation. Show a judge picking the later obligation after the booking. Include the selection itself among the observations. In a separate worked campaign, two mappings survive either single report but none survive both. The [stretch fixture](winning-product-architecture.md#ambitious-version-if-ahead) specifies the groups. Cut this if it distracts from the base case.

**Exclude** arbitrary query languages, free-form public summaries, claims about unknown knowledge, distributed atomicity, new policy infrastructure, a general dashboard and a second product demo. A model may request the job but cannot be the privacy oracle.

## Limits and disqualifying conditions

The protected property is at least k distinct possible customers after every modeled observation. It is not differential privacy or a posterior probability guarantee. An observer with extra knowledge, an agent that already knows the customer, a private technician sharing details, an identifying error or uncontrolled timing can defeat it. Bound the claim to the stated business transcript. Use one owner-controlled service and restrict public intake to a known domain. No later correction can erase earlier knowledge.

A native planner with the same state and obligations can match the result. The product must justify its use by handling changed constraints, checking independently and enforcing across real clients. If the two public releases are optional, omit one. If the trusted service cannot mediate both, if the actual outputs identify a customer, or if the task works only by ignoring a visible signal, stop claiming protection and use the fallback.

## First development action

Write the independent observer and the hand-labeled eight-case fixture **before the planner**. In the first four active hours make actual booking and billing clients reproduce the ordinary leak, then test a complete secret-independent assignment against all eight customers. Remove A’s later option. A fixed solution should fail and the new rule should work. Remove B’s early option and verify a common safe hold.

Use the GitRekt gateway, identity, scoped approval and paired-test patterns as engineering assets. The planner, controlled booking authority, continuation binding and independent observation checker are new. The [published event schedule](https://luma.com/jdrcdows) gives 42 elapsed hours from 15 January at 18:00 CET to 17 January at noon CET. Target submission by 10:45 CET Sunday. Eligibility and existing work provenance remain separate.

## Supporting reports

- [What survives the strongest alternative](decisive-concept-challenge.md) includes three Clean Repro scenarios, three Mosaic scenarios, two Order Check scenarios and the portfolio addendum.
- [Three complete product blueprints](final-three-product-blueprints.md)
- [Rubric, objections and three 180-second films](competitive-evidence-and-demos.md)
- [Mosaic architecture, decision rule and scope](winning-product-architecture.md)
- [First ten tasks, feasibility gate and execution plan](implementation-and-evaluation-strategy.md)

The [existing portfolio](extended-feature-portfolio.md) is preserved in full. F65 and F66 describe the additional policy-reachability check and enforced continuation. **Start with the eight-case observer and the two real publishing clients.**
