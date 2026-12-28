# 08 · Verification matrix

**All tests unimplemented and unrun.** A row, its family and the common rules form one specification. [§07](07-feasibility-experiment-protocol.md) defines exact scenarios, traces and naming. [§05](05-data-and-interface-contracts.md) defines byte projection and persistence. [§11](11-implementation-backlog.md) assigns ownership and prerequisites.

## Preconditions, purpose and dependencies

| Key | Required implementation, test module suffix | Property |
|---|---|---|
| O | Manifest + standalone observer, observer | Complete channel measurement independent of plan |
| Q | Settled copy reader, truth | Real work verified independently |
| C | Schema reader, contracts | Closed, genuine prior |
| K | Independent verifier, checker | Reject dishonest or incomplete certificates |
| P | Public search + checker, planner | Correct exhaustive optimum and limits |
| S | Local writer + pilot host, service | Authorized useful atomic effects |
| H | Durable writer + host, history | No history reset, stale writes or duplicate effects |
| F | Isolated fault harness + store, faults | Honest settlement and recovery |
| M | Bound MCP adapters, stdio | Agent separation and exact visible surface |
| B | Matched controls + evaluator, controls | Fair interpretation of alternatives |
| G | Deterministic generators + checker, properties | Invariance, monotonicity and parity |
| V | Capture runner and comparator, evaluation | Reproducible independent assessment |
| X | Relevant optional extension and oracle, choice | Preserve all required branches and exact choice |
| L | Packaged candidate + evidence, release | Claims and reproducibility |

Use tests/mosaic/test_SUFFIX.py for automation. Human timing, inventory, authorization and link review also require a signed-off checklist. Independent methods below supplement mandatory checks.

- Default service setup is an isolated S0 A bound clone at generation zero using AF, appropriate host bindings and [§07](07-feasibility-experiment-protocol.md) barriers. Each variant starts fresh. If an action requires a later phase, run the specified earlier successful stages. Normal means exactly BOOKED 11, private A job and appointment, then BAND Red and accounting, matching receipts, DONE and generation 2. Substitute [§07](07-feasibility-experiment-protocol.md) for different inputs. Every committed stage has one public event, one receipt and one generation increment. CHOSEN is a stage. Observe board after each stimulus including retries and denial. No other public output is allowed.
- Every refusal or precommit failure leaves stage rows unchanged and emits just its specified status with empty events. Suspension adds only a private incident and sticky flag. Absence is captured. Pure computations and offline evidence tests never change operational state or publish events. Compare raw client output and a separate settled copy for every operational test. Repeat disclosure-sensitive schedules across the full eligible cohort with identical public inputs and matched fault positions. Use one stage barrier before releasing concurrent clients, then join, record serialization order and compare each legal ordering. Never normalize an observed difference away.
- Hand = fixed labels from [§07](07-feasibility-experiment-protocol.md) and [§10](10-advanced-feature-specification.md). Mask = independent A10 and direct directory checks. Raw = inspect original bytes, process outcomes and board from a distinct client. SQL = compare independently read rows and constraints with intake and receipts. Replay = raw prefix grouping plus truth reader, not a planner verdict. Manifest = compare frozen expected inventory, commands and actual outputs. Require no private messages in public captures.

## Cases

| ID | Key | Input and stimulus | Required outcome, state and observation | Independent check |
|---|---|---|---|---|
| T01 | O | Read preferred S0 labelled captures | AEFG/BCDH then A,EFG,BCD,H. Flag two singletons | Hand |
| T02 | O | Read AF S0 complete captures | PASS with EG,ABCD,FH and exact prior | Hand |
| T03 | O | Drop H then separately duplicate A in AF | INCOMPLETE or FAIL, never pass coverage | Manifest |
| T04 | O | Add field switched=true to A booking reply only | Schema failure and A split visible | Raw |
| T05 | O | Delete final bill from A and truncate last snapshot | Missing step, no pass by shorter prefix | Manifest |
| T06 | O | Replace only A reply with UNAVAILABLE, then try error text naming A | Status split, extra text fails, even with unchanged board | Raw |
| T07 | Q | S0 AF A settled copy, change job recipient to B | Truth fails, board still 11/Red | SQL |
| T08 | Q | Delete accounting then separately duplicate captured receipt for A | Truth fails count or linkage | SQL |
| T09 | C | Parse S0, S7, S8 | Eight, four and one world. Prior bound on last | Hand |
| T10 | C | S0 repeated A, zero choices A, zero cost alternate, k=true, k=9, v=2, extra key separately | INVALID each, no admission | Hand |
| T11 | C | S0 prior known MISSING, category in BAND, mode ANY separately | INVALID each, no admission | Hand |
| T12 | C | Duplicate JSON key, 65537 bytes, 13 unique rows, malformed UTF-8 separately | Reject before binding | Hand |
| T13 | K | Check hand-labelled S0 AF, AH claiming optimum, preferred claiming safe | PASS AF. FAIL AH as optimum and preferred as safe | Hand |
| T14 | K | Check S1 with AF, BF missing H, BF cost 0 separately | FAIL unauthorized, incomplete and wrong cost | Hand |
| T15 | K | Verify S2 negative then S0 false negative | PASS 4/0 then FAIL 16/4 | Hand |
| T16 | P | Select S0,S1,S2 from public inputs only | Exact counts, assignments and outcomes in §07 | Mask |
| T17 | P | Select S3,S4,S7,S8 | AH, empty switches, A, prior hold with zero search | Mask |
| T18 | P | Set S0 cap 15, separately interrupt after one passing leaf | UNKNOWN, never install incumbent | Mask |
| T19 | P | S0 give all alternatives cost 1 then reverse input row order | BH wins both by slot vector, cost 2 worst 1 | Mask |
| T20 | P | Count A's 09/Red peers under preferred and legal actions separately | Actual A, eligibility AB. Reject preferred claim | Hand |
| T21 | S | S0 A book and bill via separate pilot clients | Normal 11/Red and A job | SQL |
| T22 | S | S0 A book twice then bill twice with fresh IDs | Same stage replies, normal counts and generation 2 | SQL |
| T23 | S | S0 A attempt bill before BOOK then call book as BILLER | DENIED each, unchanged empty board | Raw |
| T24 | S | Attempt post with band Blue after A booking and book with slot 09 before it | DENIED per override, only unmodified BOOK commits | SQL |
| T25 | S | S2 call valid book and post then sweep all eight clones | HELD both, empty board and no business rows | SQL |
| T26 | S | S4 A book then post | 09 job and DONE generation 1, no promise, post DENIED | SQL |
| T27 | S | Bind I outside S0, then A with wrong ticket separately | Private rejection, no public lookup or job | SQL |
| T28 | S | Run pilot S0–S2 on five arms per §07 | All expected memberships and failures, correct feasible work | Replay |
| T29 | H | Restart after S0 A BOOK, reconnect new biller and read | Prior and 11 preserved, normal Red once | SQL |
| T30 | H | S0 A skip biller, advance twice | First sweep Red, second no change, one settlement | SQL |
| T31 | H | Replace S0 with S1 revision 2 before book | Old binding denied, refreeze BF before new A 09/Red | Mask |
| T32 | H | Replace S0 with S1 revision 2 after A BOOK | Suspended, report HELD, retain 11 and job, incident and pending | SQL |
| T33 | H | Corrupt stored booked prefix to 09 for S0 A, separately delete receipt | UNAVAILABLE, no new release, incident | SQL |
| T34 | H | Two bookers same ticket released together | Both see same 11 receipt, one appointment and job | SQL |
| T35 | H | After BOOK race two billers with due at same barrier | One Red event, both clients get same receipt | SQL |
| T36 | H | Race revision change S1 with S0 BOOK | Only complete old BOOK then suspend, or stale binding denied | SQL |
| T37 | H | Reapply S0 A REPORT with host generation 0 after BOOK | Refresh under lock and charge once, no overwritten history | SQL |
| T38 | F | Inject exception after job insert before BOOK commit | UNAVAILABLE, no job, promise or board event | SQL |
| T39 | F | Fail history append after accounting insert | UNAVAILABLE, keep BOOK only, retry settles once | SQL |
| T40 | F | Terminate adapter after REPORT commit before reply, reconnect | ABSENT then Red receipt, no second accounting | SQL |
| T41 | F | Hold competing write lock over 1 s then release | UNAVAILABLE, no partial stage, retry once | SQL |
| T42 | F | Stop after BOOK and restart due dispatcher at tick 1 | One Red on recovery, pending cleared | SQL |
| T43 | M | Separate stdio BOOKER, BILLER, READER list tools, run S0 across W | Exact catalogs, normal outputs, membership matches AF | Replay |
| T44 | M | Wrong role calls book, post and private_job, forged authority fields | DENIED or reviewed protocol rejection, no effect | Raw |
| T45 | M | Send 4097-byte arguments, extra customer name, wrong slot type separately | Uniform denial per request, no private data or effect | Raw |
| T46 | M | Reuse request ID across roles and sessions, wrong ticket binding | No escalation, unauthorized denial, valid retry exact | Raw |
| T47 | M | Read board before and after each operation, inspect errors and process output | Ordered public events only, no cost, name, secret flag or path | Raw |
| T48 | M | Reconnect after DONE and repeat BOOK as BOOKER | Only original 11 stage returned, board unchanged | SQL |
| T49 | B | Run ORD, ELIG, SEQ and REJECT on S0 | First two leak A,H. SEQ eight bookings no bills. REJECT no jobs | Replay |
| T50 | B | FIXED S0 then S1, NATIVE S0–S2 | AH min 4 cost 3 then hold. Native matches optimum and negative | Mask |
| T51 | G | Generated development cases §09 compare exact optimum, reparse shuffled rows | Identical plans, counts and negatives | Mask |
| T52 | G | Raise k by 1 where legal and remove one alternate in separate copies | Passing set cannot grow. Same domain IDs | Mask |
| T53 | G | Rename IDs bijectively per H5, then duplicate row instead | Cost and feasibility invariant under rename, duplicate invalid | Mask |
| T54 | G | Replay every feasible plan on four-row generated development worlds | Every prefix has ≥k IDs, actual job and report linked | Replay |
| T55 | V | Core stdio suite including S7 and S8 | Exact §07 predictions, inherited deficit labelled, no missing cases | Replay |
| T56 | V | Reserved H1–H5 plus generated evaluation and stress copy | Parity with independent truth per supported case or explicit gap | Mask |
| T57 | V | Run timing profile §09 twice on same frozen suite | Raw samples, equal workloads, alternating arms and retained errors | Manifest |
| T58 | V | Remove one world from evidence then invoke comparison | Nonzero, explicit missing denominator, no success summary | Manifest |
| T59 | X | S5 AF check then BF with both separate choices | AF fails E alone, BF passes exact groups §10 | Mask |
| T60 | X | S6 and aligned positive joint example §10 | HELD no job, then AF one BOTH after BOOK | Replay |
| T61 | X | S5 A before choice try post, choose CATEGORY twice then BAND | Post DENIED, one CHOSEN CATEGORY, conflict denied, settle X once | SQL |
| T62 | X | S5 A omit choice and post, advance twice | CHOSEN BAND then Red once, generation 3 | SQL |
| T63 | X | S5 race owner CATEGORY and due, restart after CHOSEN | Winner preserved, exactly one matching final report | SQL |
| T64 | X | S5 choose UNKNOWN or request both via biller | Denied, no added event or stage | Raw |
| T65 | X | H6 and generated EITHER cases, matched schedules | Independent parity on both branches with same opening mapping | Mask |
| T66 | X | S2 private repair with catalog A11 and B09 | Both one-edge restorations verified, original unchanged | Mask |
| T67 | X | Fresh operator controls S0 then S1 then S2 | AF, BF, hold, separate evidence and immutable history | Replay |
| T68 | L | Clean target checkout use documented setup and core commands | Results reconstruct from raw records, no external service | Manifest |
| T69 | L | Inspect demo script and compare every displayed group and time with artifacts | No unsupported claim, private and public views labelled, ≤180 s | Raw |
| T70 | L | Review release file list, attribution, links, setup, license, submission fields | No secrets, complete inventory and permission record | Manifest |

## Verification discipline

1. Implement falsifying examples first. Confirm the observer rejects corrupted inputs for the intended reason, then passes good controls. For a regression keep the smallest failing trace and demonstrate that the change fixes it. Check both member sets and totals. A self-consistent serializer round trip is insufficient.
2. For G use the development seeds in [§09](09-competitive-evaluation-plan.md), valid-by-construction rows, plus explicit invalid mutations. Compare passing sets in original slot-vector coordinates. On failure save seed and bytes, simplify by dropping irrelevant rows while preserving k and the property, then remove options or reduce costs. Retain smallest reproducer. Count exercised positive, negative, tie, fixed-only and changed cases. Require nonzero coverage or supply explicit examples. No property framework dependency is needed. For T54 use a private evaluator of legal mappings with the same publication semantics, independent of optimality admission. Do not add a production override.
3. Test failures before commit, after commit, at the reply boundary and after restart. Use private synthetic process controls, no production fault endpoint. Force interleavings with barriers rather than arbitrary sleeps. Run paired workloads and profile separately per [§09](09-competitive-evaluation-plan.md). Include stdout, status and metadata in regressions.
4. After future implementation run focused tests, then `python -m pytest tests/mosaic`, the relevant existing repository suite and fresh end-to-end commands in [§07](07-feasibility-experiment-protocol.md). Inspect exit codes, collection counts, skips, stderr, failing branches and generated evidence before claiming success. Record exact scope and inaccessible dependencies in [§18](18-development-status.md). Optional X results cannot be credited if excluded. Zero tests collected, missed worlds or unreviewed new fields block release.
