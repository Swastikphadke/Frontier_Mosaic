# 10 · One booking, two possible reporting requirements

**Preferred stretch, MB01 + MB02.** Enable only after the Tier A release checks work. One policy f must satisfy ∀w ∀b in {BAND,CATEGORY} completion and the prefix floor in [§02](02-security-and-mathematical-model.md). The selected b becomes public later. The report is truthful. A fixed band-only mapping and a different category-only mapping are insufficient. Requiring both means one joint observation and its prefixes, a separate mode.

## Concrete acceptance witness

Use S5 from [§07](07-feasibility-experiment-protocol.md). Same tariff-safe switch sets as S0. X = ACDE, Y = BFGH. Among tariff-safe schedules AF and AH leave only E at 09/X. BF and BH preserve either marginal with costs 3 and 4 respectively. BF wins. The same initial buckets are ABEG and CDFH.

| Slot | BAND Red | BAND Blue | CATEGORY X | CATEGORY Y |
|---|---|---|---|---|
| 09 | AB | EG | AE | BG |
| 11 | CD | FH | CD | FH |

Under BF, 09/Red/X leaves A alone. More generally B is the only Red/Y and E the only Blue/X anywhere. S6 has zero legal joint schedules out of 16. Do not actually release both to illustrate the failure. Show the private reason and the empty held board.

## End-to-end extension

- Extend contract validation and both independent evaluators. Enumerate one booking assignment, derive each branch's projected trace separately and take the conjunction. Store the unchanged assignment and allowed set before intake. Validate **both** branch labels even when only one is ultimately chosen. Refuse unsupported values at admission.
- At BOOK persist both allowed alternatives with selected absent. Owner chooses from public information via `python -m toolshield.mosaic choose --store PRIVATE_DIR --report CATEGORY` or BAND. Owner process has a restricted public-choice view without intake or technician data. The demonstration judge has that same view. A secret-aware choice invalidates the model.
- Under the same immediate lock, check BOOKED and unselected. Record selected, CHOSEN history, receipt and phase together. A matching repeated selection replays its receipt. A conflicting one is denied without effect. No agent tool accepts this choice. Before selection, a post request gets DENIED. Afterwards post_required_report returns the bound true field, never the other one. No post_required_band alias in this mode.
- At tick 1, if unselected, due worker commits the default BAND choice via the same transition. Then invoke the common REPORT path using the winner. If the owner wins the race, honor that value. Recovery between commits must finish the saved choice. An attempted second selection after reporting cannot create an extra release. Record actual ordering of races and compare only matched schedules.
- BOTH if feasible uses BOOKED then atomic BOTH, no CHOSEN, no separate posts. A held S6 alone cannot establish this path. Use positive control S5 with ABCD all X and EFGH all Y, mode BOTH. Expect AF and the S0 groups. Unsupported features remain closed in Tier A.

## Evidence and cuts

Run the choice suite independently on fresh clones using the exact same frozen public policy. For S5 collect eight BAND and eight CATEGORY executions, plus separate default and race trials. Require one settlement, no combined transcript per live ticket, identical opening assignments and verified member sets above. Cross-check with separate mask oracle and client capture. The paired trials are alternative possible executions, never license to query twice. Show the judge the booking, take one choice and display the other branch's **separate** evidence. Fail on any additional field, hidden choice, ambiguous winner, lost promise, branch-specific booking, missing world or unsupported leakage. Remove the whole stretch surface if incomplete.

| Order after the branch proof | Optional supporting work | Acceptance and cut |
|---|---|---|
| MB05 | Independently varied rosters, crash between choice and posting | Require [§09](09-competitive-evaluation-plan.md) held-out parity and recovery for generalization claims. Otherwise state fixture-only. |
| MB03 | Enumerate owner-approved single restored edges in ID/slot order on a copy, then larger subsets by cardinality up to two. Recheck each with the oracle. Rank by restoration count, objective, then edge order. | S2 restoring A11 gives AF, restoring B09 gives BF. Both minimal by count. Report as options requiring genuine availability. No automatic live edits or lower k. If none, say none within catalog and bound. |
| MB04 | Operator buttons run fresh public scenarios and display revision, verdict, raw evidence link and remaining obligation | Require immutable old results, new case ID and no use of private input to steer. Drop buttons first. |

Do not add audience splitting, a learned policy, free-text explanations, random noise, format changes or a general solver to this competition path. One pooled audience already covers collusion among these clients. [§01](01-product-specification.md) preserves the broader work.
