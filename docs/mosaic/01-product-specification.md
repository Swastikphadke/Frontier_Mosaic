# 01 · ToolShield Mosaic

**Selected for Defend.** The person operating a service desk wants an agent to arrange a visit and another to post a truthful charge without identifying the caller to either team. Both tools can be permitted and both answers individually ordinary. The combination can name someone. The owner needs to finish the job, including what happens on the next shift.

Mosaic plans and enforces observable agent outcomes under explicit confidentiality requirements. It uses previous disclosures, real alternative actions and required later work. The distinctive test is whether the same publicly predictable policy would actually give other possible callers the same observed history. It must still work when a second client starts from scratch. F65 and F66 in [§19](19-preserved-opportunity-index.md) describe the two ideas.

## Product experience to build

1. **Install locally.** In a verified GitRekt checkout use an isolated Python 3.11+ environment and the pinned repository dependencies in [§06](06-repository-integration-map.md). No hosted model, network account or real customer data. Run the core replay from [§07](07-feasibility-experiment-protocol.md) for a synthetic walkthrough. All commands here are future interfaces.
2. **Owner configures.** Use the S0 contract or edit its public options, threshold, known cohort and required report in a fresh campaign. Run `python -m toolshield.mosaic plan --contract PATH --store PRIVATE_DIR`. The trusted console lists revision, prior size, candidate count, verdict, proposed mapping and costs, independent check, smallest classes and reason for hold. Refuse a nonempty new store. Revisions use the separate controlled path in [§03](03-technical-architecture.md). No identity prompt during planning.
3. **Admit once.** Use `python -m toolshield.mosaic bind --store PRIVATE_DIR` with private Intake on protected stdin. The host supplies an independent ticket reference. For a checked hold the launcher reserves a reference without admitting a customer. No identifier on the command line. Plan/store creation includes reservation of a random reference, supplied via the fixture host in replay. Intake must match it.
4. **Work.** A trusted supervisor launches fixed-role adapters per [§05](05-data-and-interface-contracts.md). The booker sees the role's tool list, requests a service and receives one slot. The private technician receives the real job via the private service. The reader sees the same slot on the board. The first agent disconnects. Finance posts the bound charge with one empty request and sees the truthful result. Nobody supplies a billing value or decides to waive it. A trusted due sweep covers an absent biller.
5. **Recover.** The operator uses `python -m toolshield.mosaic advance --store PRIVATE_DIR` at the first logical barrier or on recovery with a pending due action. Lost replies can be retried by authorized roles. A changed fact after publication preserves the record and suspends new work. A private incident shows the exposed prefix and missed obligation. Never imply a hold retracts a release.
6. **Inspect.** Owner-only `python -m toolshield.mosaic inspect --store PRIVATE_DIR` reconciles plan, check, ordered history, job, charge, receipts and pending work. Show predicted classes separately from independently replayed classes. A single live ticket cannot establish counterfactual observations. Use the replay command for that. Agents see only [§05](05-data-and-interface-contracts.md). Separate the private inspector from any public display.

## Feature register

IDs here identify build units. Historical F numbers keep their original meanings. Rows are in delivery priority within each tier, with dependencies controlling build order. A is mandatory, including its supporting evidence. A dependency written as a number inherits the row's prefix unless specified. Dependencies describe completed features. A test reader or component slice can precede the full feature per [the backlog](11-implementation-backlog.md). Acceptance is required in addition to [§08](08-testing-and-verification-plan.md). The last column identifies the security boundary and the principal unresolved risk.

| ID | User outcome and mechanism | Needs | Acceptance | Boundary and uncertainty |
|---|---|---|---|---|
| MA01 | Owner declares threshold, linked roles, bounded prior and obligation via versioned contract | — | S0 accepted, unknown fields rejected | False public facts invalidate inference |
| MA02 | Inspect possible callers and genuine options via filtered unique directory | 01 | S7 four, S8 one, duplicates invalid | Real availability may drift |
| MA03 | Compare what agents saw via separate raw prefix observer | frozen schema | Detect extra field, missing case and two preferred singletons | Hidden transport output |
| MA04 | Require later work via deterministic slot and report projection | 02 | S4 differs from S0 | Missing release surface |
| MA05 | Choose one least-cost complete rule via bounded enumeration | 04 | AF then BF, deterministic ties | Enumeration cost at cap |
| MA06 | Check policy independently via exhaustive second implementation | 02 | Reject legal but identifying or suboptimal mappings | Shared specification mistakes |
| MA07 | Receive a uniform hold and private reason on impossibility | 05,06 | S2 no effects, incomplete search unknown | Distinguishing errors |
| MA08 | Complete real local appointment, technician job and accounting through sole writer | 01 | Exact business truth in each clone | Local integration fidelity |
| MA09 | Publish only approved typed events with atomic stage receipts | 06,08 | No partial public/private pair | Writer isolation |
| MA10 | Retain prior and releases across agents via one durable history | 09 | Restart yields identical ordered reads | Corrupt or stale snapshots |
| MA11 | Bind settlement at booking, retry and dispatch due once | 10 | One charge after omission or race | Scheduler liveness |
| MA12 | Give distinct clients narrow MCP sessions with trusted host bindings | 09,11 | Cross-role commands denied across sessions | SDK error projection |
| MA13 | Invalidate stale plans, recheck before release and suspend after | 10 | Revision race cannot publish obsolete choice | Late fact change can itself leak |
| MA14 | Inspect independent truth, classes, witnesses, control comparisons and cost | 03,07,12,13 | Reproduce [§07](07-feasibility-experiment-protocol.md) and [§09](09-competitive-evaluation-plan.md) with separate views | Evaluation blind spots |

### Exceptional scope, conditional on the A evidence gate

| ID | User outcome and mechanism | Needs | Acceptance | Boundary and uncertainty |
|---|---|---|---|---|
| MB01 | Preserve either later report via universal branch check | MA01–MA14 | S5 BF in both branches | Chooser must lack secret |
| MB02 | Bind one choice atomically and contrast joint release | MB01 | S6 held, no second selection | Default/owner race |
| MB03 | Explain a failed policy and smallest approved option restoration privately | MA14 | Recheck one-edge S2 repair | No automatic policy weakening, candidate catalog may omit repairs |
| MB04 | Interactively restrict options on a new campaign with independent replay | MA13,MA14 | S0→S1→S2 without mutating history | Avoid mixing live and synthetic state |
| MB05 | Challenge transfer on independent category rosters and disturbed recovery | MB02 | Both branches checked on held-out cases | Small domain may overstate generality |

The basic operator edit, private failure witness, stale check, independent test variation, restart and session replacement are already A. MB04 adds a convenience control. Implement MB01 and MB02 together or leave the choice surface closed. [§10](10-advanced-feature-specification.md) defines cuts and failure semantics.

### Future only, exclude from competition

| ID | User outcome and mechanism | Needs | Acceptance before promotion | Boundary and uncertainty |
|---|---|---|---|---|
| MC01 | Separate viewer policies via role projections and explicit coalitions | MA14 | Check every declared coalition including union | Undeclared collusion |
| MC02 | Adapt after release via remaining-world replanning on identical prefixes | MA13,MC01 | No forgotten evidence across each revision | External facts can destroy feasibility |
| MC03 | Choose formats, coarsening or private delivery from approved truthful templates | MB02 | Preserve actual utility and all observable template choices | Legal substitute semantics |
| MC04 | Larger policies via constrained optimization and small-instance oracle | MA06 | Exact parity on bounded domain, honest timeout | Solver or model error |
| MC05 | Cross-ticket SDK and second service adapter with persistent subject linkage | MC01,MC02 | Replay linked campaigns including deletions and joins | Identity resolution and retention |
| MC06 | Durable external delivery, recovery and unattended deadlines | MA11 | Reconcile remote commits under dropped replies | Uncertain settlement |
| MC07 | Stronger isolation, traffic shaping and auxiliary-knowledge models | MC05 | Separate threat analysis and independent channel tests | Residual side channels |

**Claim boundary.** One actual ticket, one pooled audience, a declared finite prior, trusted local service and typed visible channels. [§02](02-security-and-mathematical-model.md) governs exclusions. Existing authorization gates can decide whether a call is allowed. A native optimizer can equal this plan. Demonstrate added value through binding, independent measurement and continued useful service under change. Claim neither a new privacy theorem nor a competition outcome.
