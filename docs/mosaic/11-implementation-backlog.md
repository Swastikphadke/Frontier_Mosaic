# 11 · Implementation backlog

**36 future tasks.** No development authorized by this document. See [§18](18-development-status.md) for live state. A = 30 essential, B = 3 linked advanced tasks, O = 3 optional tasks. S single localized change, M multi-function change, L integration or evidence gate. These are separately verifiable increments, not 36 separate subsystems.

## Contract for every row

- Read [§01](01-product-specification.md) feature rows, [§06](06-repository-integration-map.md) R paths and proposed path aliases, [§05](05-data-and-interface-contracts.md) interface and [§08](08-testing-and-verification-plan.md) T rows including family preconditions. Inspect dependency outputs too. A range includes both endpoints and all intervening IDs. Future writes include corresponding T/test_SUFFIX modules and ledger entry even when omitted for space. Human release checks use the checklist instead.
- Implement only the named increment. Preserve public-only planning, exact bytes, truthful output, independent observer and checker, private intake, one writer and no history reset. Every row inherits these security constraints. Treat the risk in the last column as a required adverse review. Each shorthand interface is defined in [§03](03-technical-architecture.md)–[§05](05-data-and-interface-contracts.md) or [§07](07-feasibility-experiment-protocol.md)–[§10](10-advanced-feature-specification.md).
- The T IDs are tests to introduce or extend. When a test spans multiple rows, first assert the available component obligation with hand inputs, then complete the integration case at the last dependency. Never record full test success on partial coverage. For example W06 checks individual leaves before W07 ranks them. W08 checks rollback with a hand-described stage before W10 exercises the service. W13 checks SEQ before W21 adds ELIG. Each row must supply its independent evidence plus fresh command, status, revision, counts and artifact location per [§18](18-development-status.md). A blocked prerequisite blocks dependents.

## I · Independent evidence before planning

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W01 A · Freeze hand-labelled public capture | MA03 · – | R9 → E/manifest E/observer F/expected | Define ordered capture reader and hand-label preferred and AF, no runtime imports | T01–T02 → Raw labels and both membership tables | M extra fields |
| W02 A · Challenge observer completeness | MA03 · W01 | R9 → E/observer | Implement audit coverage, exact bytes and failure inventory | T03–T06 → Corrupted copies fail for named reasons | M silent normalization |
| W03 A · Read private truth separately | MA08 MA03 · W01 | R6,R9 → E/truth | Compare intake, job, charge and receipts on hand samples then settled copy | T07–T08 → Wrong recipient caught despite good board | S circular validation |

## II · Core model and independent veto

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W04 A · Freeze public contract and cases | MA01 MA02 · W02,W03 | R1 → M/contracts F/directory F/cases | Strict parse, filter prior, freeze S0–S4 and S7–S8, no actual input | T09–T12 → Independent roster counts and negative log | M coercion |
| W05 A · Build independent veto first | MA06 MA04 · W04 | R8,R9 → M/checker | Implement verify A10 directly on raw facts, check totals and branches | T13–T15 → Hand-labelled 16/4 and 4/0 plus forged decisions rejected | M shared logic |
| W06 A · Project obligations and alternatives | MA04 MA05 · W05 | R8 → M/planner | Implement A01–A07, count distinct IDs and prefixes for BAND and NONE | T17,T20 → Preferred false peer and S4 contrast | M eligibility confusion |
| W07 A · Select and certify decisions | MA05 MA07 · W06 | R1 → M/planner | Implement select A08–A09 with full budget and total order, no intake | T16–T19 → Independent winners and interrupted search blocked | M silent timeout |

## III · Decisive local service experiment

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W08 A · Create private transaction store | MA08 MA10 · W04 | R5,R6 → M/store | Create v1 schema, immediate writes, ordered snapshots and one revision | T21,T38 → Separate connection sees no partial stage after rollback | M partial commit |
| W09 A · Install checked scenarios | MA07 MA09 · W07,W08 | R4,R5 → M/service M/host | Implement prepare and bind, negative reservation, principal scope, reject mismatch | T15,T25,T27 → No admission on false negative or wrong intake | M identity before plan |
| W10 A · Commit booking and job | MA08 MA09 MA10 · W09 | R6 → M/service M/store | Implement BOOK A11–A12 with appointment, private_job, history, receipt and promise | T21–T24,T26 → SQL job and board agree, overrides denied | M dual writes |
| W11 A · Settle truthful bill | MA08 MA11 · W10 | R5,R6 → M/service | Implement REPORT and advance_due from frozen facts and pending state only | T21–T23,T30 → One truthful settlement on explicit and omitted calls | M duplicate settlement |
| W12 A · Drive isolated CLI clients | MA03 MA12 · W03,W11 | R2,R9 → M/host M/__main__ E/run | Pilot only subprocess roles, read_board barriers, capture actual bytes and settled copies | T21,T25,T28 → Different client processes, identical installed policy | M leaked environment |
| W13 A · Create pilot controls | MA14 · W05,W08 | R8,R9 → E/controls E/native | Implement ORD SEQ FIXED and native §09 in isolated evaluator, never production bypass | T49–T50 → Independent predicted singleton, misses and native optimum | M weak baseline |
| W14 A · Decide Gate F | MA03 MA14 · W12,W13 | R9 → E/run E/compare | Replay pilot, compare manifests, reject incomplete or unexpected outcomes | T28,T58 → §07 pilot evidence, counts and recorded continue or stop decision | L missing witness |

## IV · Persistent enforcement and agent integration

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W15 A · Validate persistent continuity | MA10 MA11 · W14 | R5,R7 → M/store M/service | Verify prior, revision, generation, exact receipts and prefix on restart | T29,T33,T37 → New connection retains prefix, rejects corruption | M reset |
| W16 A · Handle changing constraints | MA13 · W15 | R4,R6 → M/host M/service | Implement revise, invalidate old bindings or suspend, retain incident | T31–T32,T36 → Race yields only legal serialization, no reset | M stale admission |
| W17 A · Reconcile failures and due work | MA11 MA09 · W15 | R5,R6 → M/service M/host | Reopen uncertain commits, scan pending on recovery, exercise staged faults | T30,T38–T42 → SQL and reply audit across interruptions | L unknown commit |
| W18 A · Serialize competing operations | MA09 MA11 · W16,W17 | R5 → M/store M/service | Force duplicate and concurrent calls with real connections and barriers | T22,T34–T37 → One receipt per stage in every ordering | M lock contention |
| W19 A · Expose narrow stdio roles | MA12 · W14 | R1,R2,R3 → M/stdio M/host | Bind trusted session, expose exact catalog, no resources or private inputs | T43–T46 → Fresh independent clients and denied wrong role | M SDK reflection |
| W20 A · Capture transport and restart | MA03 MA12 · W18,W19 | R2,R3,R9 → E/manifest E/run E/observer | Freeze wrappers, record full requests and outcomes, check cross-session state | T43–T48 → Raw review and SQL match after reconnect | L hidden response |

## V · Controls, variation and evidence

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W21 A · Finish fair controls | MA14 · W14 | R8,R9 → E/controls E/native E/compare | Add ELIG and REJECT, matched writer, separate effort and cost denominators | T49–T50 → All seven arms accounted for, native ties visible | M incomparable utility |
| W22 A · Challenge public model | MA02 MA05 MA06 · W14 | R1,R9 → E/generate F/heldout | Freeze seeds and held-out bytes, vary inputs, shrink failing cases | T51–T54 → Independent mask parity, recorded nonvacuous counts | M tuning leakage |
| W23 A · Build operator review | MA07 MA14 · W16,W20 | R7,R10 → M/inspect M/__main__ | Expose plan, bind, revise, advance and inspect, private witness A13 and pending work | T20,T25,T32,T47 → Private reason reproducible, absent from client bytes | M sensitive logs |
| W24 A · Run independent evaluation | MA03 MA14 · W20,W21,W22,W23 | R9 → E/run E/compare P/results | Core stdio, held-out, generated, faults, exact result tables and failed denominators | T55–T56,T58 → Fresh independent checks and truth match §09 | L missing cases |
| W25 A · Measure timing and setup | MA14 · W24 | R1,R9 → E/benchmark P/results | Measure matched rounds, warm and cold paths, setup and failures | T57 → Raw samples and comparison limits visible | M unequal work |

## VI · Conditional extensions

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W26 B · Extend future semantics | MB01 · W24,W25 | R1,R8 → M/contracts M/planner M/checker F/cases | Add EITHER and BOTH to planner and independent oracle behind closed surface | T59–T60 → BF both branches, impossible and positive joint controls | M marginal confusion |
| W27 B · Persist one chooser | MB02 · W26 | R4,R5 → M/store M/service M/host M/__main__ | Implement owner choose, due default, CHOSEN receipt and joint commit path | T61–T64 → Recovery preserves winner, no second choice | L selector race |
| W28 B · Verify branch publication | MB01 MB02 · W27 | R2,R9 → M/stdio E/run E/observer E/compare | Expose post_required_report only in enabled modes and replay separate branches | T59–T64 → 16 S5 alternative executions plus default and joint evidence | M two posts |
| W29 O · Stress future branches | MB05 · W28 | R9 → E/generate E/run | Run H6, generated choice and interrupted choice on fresh clones | T63,T65 → All scheduled branches counted and checked | M missing choice |
| W30 O · Explain smallest repair | MB03 · W24,W25 | R8 → M/inspect | Search approved restoration catalog on private copy, rerun checker | T66 → Independent one-edge approvals, no live edit | S implicit relaxation |
| W31 O · Add fresh-case controls | MB04 · W24,W25 | R9 → D/replay | Offer labelled reruns using new stores and immutable old links | T67 → S0 through S2 history isolated | S store reuse |

## VII · Documentation, demonstration and submission

| Task and objective | Features · depends on | Inspect → future writes | Interface and required behavior | Tests → independent completion evidence | Size and risk |
|---|---|---|---|---|---|
| W32 A · Prepare operator documentation | MA14 · W23,W24 | R1,R10 → P/operator-guide README.md | Document scope, setup, replay, private custody, provenance and limitations | T68,T70 → Fresh reader can locate and reconstruct evidence | M assumed checkout |
| W33 A · Stage evidence-backed film | MA14 · W24,W32 | R9,R10 → D/replay D/storyboard.md | Implement §12 display and case selection, separate owner from client views | T55,T69 → Displayed groups traced to raw artifacts | M misleading projection |
| W34 A · Freeze submission candidate | MA14 · W25,W33 | R1,R10 → P/results P/operator-guide | Record selected optional scope, rerun all relevant tests and clean replay | T55–T58,T68 → Independent fresh checkout command log and exception list | L environment drift |
| W35 A · Record and verify film | MA14 · W34 | R10 → D/captions.vtt D/storyboard.md | Capture real candidate, check labels and narration against evidence | T69 → Reviewed recording under cap, no private paths | M runtime overrun |
| W36 A · Audit release and submission | MA14 · W35 | R1,R10 → README.md P/results | Review license, eligibility, credits, links and fields. External actions only with authorization | T68–T70 → Checklist, permission record, receipt only if authorized | S eligibility |

## Ordering and release gates

The critical chain runs W01–W05, W06–W07 and W08 converging at W09, then W10–W12 with W13 joining at W14. **Stop there for the F decision** per [§07](07-feasibility-experiment-protocol.md). The pilot exercises the real writer, two separate CLI clients and minimal controls. It need not ship a polished CLI. No MCP or product claim from that gate alone.

After F, do W15–W18 alongside W19, join at W20, then W23. W21 and W22 can proceed independently after F. W24 and W25 close the A evidence gate. Require complete [§08](08-testing-and-verification-plan.md) A coverage for the relevant stage, reviewer access to raw evidence, no unresolved release failures and honest timing. W32 may begin after W24. W33–W36 close the release. Recheck changed paths and all integrated optional work at W34. Do not count W34 done with unfinished enabled features.

Parallel-safe units if a team is available include W02 with W03 after the capture contract, W08 with W05 after schema freeze, and W13 with W09 once writer shape is settled. Keep one owner for service and store changes. Freeze fixture bytes before tuning. W26–W28 are all-or-none for release. W29 depends on that complete slice. W30 and W31 are discretionary and can be cut independently. Merge display changes sequentially with W33. No optional work on the required path. Use [§13](13-competition-execution-plan.md) time limits even if an estimate proves optimistic.
