# 15 · Decisions, evidence and risks

Selection follows [final decision](../hackathon-discovery/final-decision.md), [architecture](../hackathon-discovery/winning-product-architecture.md) and [earlier evaluation](../hackathon-discovery/implementation-and-evaluation-strategy.md). The local specifications resolve implementation detail. Nothing here reports a Mosaic run.

## Closed design choices

| Decision | Rationale and rejected path | Reopen only if |
|---|---|---|
| D01 Mosaic primary, Order Check fallback | Later challenge supersedes earlier Clean Repro, Verified Handoff and tool confinement recommendations. Keep their evidence. | [§14](14-order-check-fallback.md) threshold reached |
| D02 One confidential caller and public roster, one pooled audience | Actual policy determines peers. Independent per-agent budgets ignore linkage. | Another workflow needs explicitly reviewed projections |
| D03 Deterministic assignment before intake | A secret-dependent plan can encode the answer. Cap 4,096 candidates. | New semantics independently checked |
| D04 BAND mandatory, NONE diagnostic | Historical “both releases” means booking and tariff. New BOTH means booking plus a joint tariff/category report. | A new owner contract is admitted before release |
| D05 Minimize sum, worst, vector subject to floor | FIXED can provide stronger anonymity at greater penalty. No utility claim from cost alone. | Public objective changes and is rechecked |
| D06 Separate independent mask checker, raw observer and private truth | Planner prediction, committed state and received observations answer different questions. | Equivalent independent coverage demonstrated |
| D07 One trusted SQLite writer and role-bound stdio | Generic gateway, separate outbox and ledger cannot jointly commit a private job and release. Pilot CLI is a temporary transport. | A replacement offers equivalent isolation, recovery and capture |
| D08 Session replacement and stale protection essential | Revoke and recheck before publication. Suspend afterwards. A fresh process cannot erase earlier observations. | Post-release knowledge model specified and verified |
| D09 Due tick is logical | Require operator or supervisor advance and recovery. No promise of real-time or remote completion. | Reliable dispatch evidence exists |
| D10 EITHER universal at planning, exclusive at runtime | Separate safe marginals cannot authorize a joint release. | New observation model and full checker extension |
| D11 Bounded private explanations | Evidence can itself narrow a group. Keep reasons, IDs and costs out of agents. | Explicit new release passes the same prior test |
| D12 Historical reports are provenance | The old ten-task sketch is expanded in [§11](11-implementation-backlog.md). No eligibility inference from engineering feasibility. | New rules or verified target changes require a documented delta |

## Open questions and response

Severity describes consequence, not an estimated probability. Owners are implementation roles, not assigned people.

| Risk | Owner, severity | Missing evidence and trigger | Response |
|---|---|---|---|
| U01 Audience or prior unrealistic | Domain owner, critical | Confirm roster, prior, information flows and independence of chooser/agents. Actual private context reaches public role. | Restrict claim to synthetic setting or apply pivot. No outside-knowledge guarantee. |
| U02 Hidden public signals | Observer owner, critical | Raw CLI and pinned stdio captures include extra fields, errors, ordering or private logs. | Fix boundary and rerun. Never redact the evidence to pass. |
| U03 Independent implementations share a mistake | Reviewer, high | Hand labels, adversarial decisions, controlled corruptions or native comparison disagree. | Isolate first differing prefix and suspend certification. |
| U04 Trusted writer bypass | Host owner, critical | Actual execution environment exposes private files, other writers or shared credentials. | Restrict capability surface or narrow to trusted clients. Stop if no real mediation. |
| U05 Crash or concurrency | Store owner, critical | Lost receipt, partial operation or multiple charges in W15–W18 | Reconcile, freeze ambiguous tickets and fix before release. |
| U06 Missed continuation or late availability loss | Operator, high | Omission, restart or revision breaks delivery. | Record missed work and residual privacy exposure separately. Do not quietly rebind. |
| U07 Scale and time | Evaluator, medium | Real search, replay and setup costs, sample coverage and available event hours | Report bounds and unknowns. Cut extensions first. |
| U08 Native alternative as good | Product owner, high | Equal optimizer, writer, independent evidence and adoption effort | Credit parity, remove superiority language, reassess value at gate. |
| U09 Target and dependency drift | Maintainer, high | Real Git state, installed SDK or packaging differs from archive | Verify before changes. Preserve unrelated edits. Revalidate envelope and setup. |
| U10 Eligibility, rights and schedule | Entrant, critical | Organizer clearance, license, event terms and authorized publication unresolved | Follow [§13](13-competition-execution-plan.md), retain written decisions and withhold unsupported claims. |
| U11 Branch races and transfer | Extension owner, high | Actual choice, default and independent rosters disagree | Keep advanced mode disabled. |
| U12 Demo reproducibility | Release owner, high | Clean setup, capture duration, legibility or unsupported statements fail | Use verified labelled backup or remove claim. |

## Change control

Keep the model, observable alphabet, expected fixtures and checker distinct. When evidence forces a change, record date, W and T IDs, raw counterexample, affected invariant, alternatives, decision, owner and affected documents in [§18](18-development-status.md). Reconcile the normative source first, then tests and handover. Preserve any prior failed result. Changed assumptions require fresh evidence. Never weaken a model to fit observed output without making the change explicit and re-evaluating all arms.
