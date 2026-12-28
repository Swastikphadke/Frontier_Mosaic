# 03 · One controlled local service

Proposed v1, using [§02](02-security-and-mathematical-model.md) and [§05](05-data-and-interface-contracts.md). Deploy a trusted launcher and local adapters with private database access. The only logical writer is a common transaction function called from trusted processes. SQLite serializes concurrent connections. Agents supply protocol requests only. Never give an agent the adapter's environment, database directory, process control, unrestricted shell or credentials. Without enforced OS isolation limit the claim to untrusted tool inputs through trusted clients.

```text
  public facts ──► planner ──► independent checker ◄── same frozen facts
                                      │ checked decision
  owner / intake / due ───────────────▼────────────────────────────────┐
  BOOKER ⇄ bound stdio ───┐        trusted service                      │
  BILLER ⇄ bound stdio ───┼──► authorization ► stage transition ► SQLite│
  READER ⇄ bound stdio ───┘        │           history + receipts       │
          ▲                        │           appointment + job ──► TECH
          └──── typed results ◄────┘           promise + accounting     │
  ─────────────────────────────────────────────────────────────────────┘
  independent capture of client I/O ─► observer    settled copy ─► truth
                                         └─────────► owner review ◄──┘
```

## Ownership and independent gates

Paths below use M = toolshield/mosaic and E = evaluation/mosaic. Types in [§05](05-data-and-interface-contracts.md) carry all required inputs. Every error in this table is private except typed outcomes. No trusted diagnostic path to public agents.

| Component and path | Interface, output, state owner | Trust, dependencies and failure | Independent gate |
|---|---|---|---|
| Contract M/contracts.py | parse bytes to canonical Contract and worlds, no mutable state | Host validates public input only, reject invalid before intake | Separate fixture parser agrees on S7 and rejection boundaries |
| Planner M/planner.py | select → Decision, transient assignment vectors and prefix buckets | Pure domain code, no intake, database, clock or credentials. Incomplete search UNKNOWN | Compare full count, winner and cost with checker |
| Checker M/checker.py | verify → PolicyCheck, own masks and pairwise comparisons | Trusted veto, raw public records, no planner enumeration, grouping or projection imports. Mismatch blocks install | Hand labels, adversarial candidate and replay |
| Service M/service.py | prepare, bind, apply, private_job, select_report and advance_due | Owns authorization, projection and continuation logic. Requires checked plan, trusted bindings and store. Deny, suspend or reconcile | Compare committed rows with independent truth, race two writers |
| History M/store.py | Owns schema, transaction, ordered snapshot, receipt lookup and revision lock | Trusted SQLite connection, no separate effects bus. Roll back on inconsistency | Fresh connection after crash sees a whole stage or none |
| Host M/host.py and M/stdio.py | Bind principals to role, invoke service, expose narrow tools | Trusted process setup, minimal SDK. Public malformed inputs get fixed denial per [§05](05-data-and-interface-contracts.md) | Distinct processes, catalog and raw error checks |
| Observer E/observer.py and E/manifest.py | audit consumes actual client captures, produces ReplayCheck | Independent evaluation code outside runtime, fail missing or extra evidence | Inject hand-labelled corruptions before solver |
| Private audit E/truth.py | Read settled copy plus intake and original directory, return mismatches | Private evaluator only, missing rows fail completion | Alter job while preserving board |
| Reports E/compare.py and M/inspect.py | Aggregate audit, check and private state or read a single ticket | Owner-only read access. Inconsistent or incomplete evidence visibly flagged | Recompute counts by hand and compare raw receipts |

## Sequence for an admitted ticket

```text
Owner      Planner   Checker   Host / service         SQLite           Clients
facts ───► select ─► verify ─► prepare ─────────────► freeze revision
intake ──────────────────────► bind ────────────────► private binding
                               ◄─────────────────────────── book from BOOKER
                               lock, validate ──────► appointment + job
                                                    + history + promise
                                                    + receipt, commit
                               ────────────────────────────► OK BOOKED
                               ◄─────────────────────────── read from READER
                               ────────────────────────────► public prefix
                               ◄─────────────────────────── post from new BILLER
                               lock, verify prefix ► accounting + history
                                                    + DONE + receipt, commit
                               ────────────────────────────► OK BAND
due ─────────────────────────► same stage ──────────► receipt, no new charge
```

Technician reads the committed private job only. A branch choice adds a committed CHOSEN before the report in EITHER. Neither the plan nor the actual identity is an argument to an agent operation. Evidence collection never drives the decision.

## State machine

```text
NEW → checked READY → BOUND → BOOKED → [CHOSEN] → DONE
 │                       └── NONE booking ──────► DONE
 ├── checked negative → HELD
 └── invalid / unknown → BLOCKED (no admission)
READY / BOUND / HELD ── public revision before release → NEW at r+1
BOOKED / CHOSEN / DONE ── material fact change → suspended overlay
any stage ── uncertain commit → reconcile before allowing mutation
```

READY, BOUND, BOOKED, CHOSEN, DONE and HELD are durable ticket phases. NEW and BLOCKED are supervisor states outside callable service. At preparation generation=0. Binding is one-time setup, no increment. Only BOOK, CHOOSE and REPORT increment generation once each. Suspension is a separate sticky flag checked under the same lock. A stale read cannot clear it. A held reservation has no actual identity. NONE creates appointment, job, history and BOOK receipt only.

### Required transition rules

1. Validate trusted role, ticket scope, public method and argument shape before revealing any state. Denied calls never mutate. An authorized reader gets all validated public rows even during a hold. Return UNAVAILABLE if integrity cannot be established. A valid stage call on checked HELD returns HELD. No endpoint for unbound READY.
2. Begin immediate. Load current facts, phase, generation, receipt and history. Compare exact prefix, immutable check and derived rows. On stale generation reread once under lock. On unauthorized input return DENIED. If the committed receipt is intact, the same authorized command gets its original event even after later stages. Suspension permits existing verified reads and receipts only. Out-of-order calls get DENIED. Never hand back another role's receipt.
3. Resolve actual assignment only inside trusted service. Verify eligibility, expected next event, audience, revision, generation, due state and exact earlier releases. Insert all stage rows from [§05](05-data-and-interface-contracts.md) and commit before reply. Two simultaneous callers serialize. Trusted due dispatcher shares REPORT logic. If overdue on recovery, scan pending records before accepting further mutating work. Record missed barriers privately even after successful recovery.
4. Owner-only `revise --store PRIVATE_DIR --contract PATH` locks the active revision. Before BOOK, allow only changes to authorized slots and their costs that retain all preferred slots, the same IDs, cohort, k, report and public facts unrelated to availability. For other changes refuse in-place revision. For an allowed change retire the old revision and revoke old bindings, retain audit, invalidate clients and replan from public data with revision incremented by one. Revalidate any private intake only against the new approved cohort. Never let an old session follow a newly bound ticket. Existing pre-release observations must be common across the cohort. Otherwise suspend. The existing public reference stays fixed. A race won by BOOK takes the post-release rule.
5. After BOOK a material change freezes new stages, preserves original facts and records the changed inputs and exposed prefix privately. Return common HELD for blocked fresh operations. Reassess exposure privately against new facts, flag unsupported knowledge changes, never assume an obligation vanished. Diagnostic replays use new stores. No automatic replan after release.
6. Before commit an error rolls back. A lost response after commit is settled through a fresh authorized receipt lookup. Busy timeout or ambiguous storage returns UNAVAILABLE when a response is possible, otherwise capture absence. Freeze mutations until reliable recovery. A missing stage row with evidence of commitment is an incident, never a reason to recreate a partial stage. Private diagnostics cannot alter public message fields.

The trust model excludes malicious changes to the database by its owner. Consistency checks still test accidental drift. Separate plan generation, veto and observation for independent failure detection. Keep continuation in the writer because a separate queue acknowledging before the job commits would allow a partial promise. See [§15](15-decision-and-risk-register.md) for remaining empirical questions.
