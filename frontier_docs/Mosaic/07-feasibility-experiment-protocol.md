# 07 · Decisive experiment protocol

**Future experiment. No runs.** First authorized work is W01 in [§11](11-implementation-backlog.md). Build the observer before any planner. Question for the first four active hours — can two separate clients finish one real local job without making any public history too specific, even when the fixed table stops working?

## Freeze the inputs

Use [§05](05-data-and-interface-contracts.md) exactly. Version and revision 1 for each independent fixture, audience PUBLIC, roles BOOKER, BILLER, READER in that order, known ALL, every prior ALL, k=2, BAND due 1. One fresh database for each actual row, technician TECH1, ticket 32 zeroes. Independent public principals BOOK1, BILL1 and READ1. Slot strings have two characters. Cost for preferred = 0. A dash means no second option. Omit category outside S5 and S6.

| ID | Band | Preferred | Alternative | Penalty | Category if enabled |
|---|---|---|---|---|---|
| A | Red | 09 | 11 | 1 | X |
| B | Red | 11 | 09 | 2 | Y |
| C | Red | 11 | — | — | X |
| D | Red | 11 | — | — | X |
| E | Blue | 09 | — | — | X |
| F | Blue | 09 | 11 | 1 | Y |
| G | Blue | 09 | — | — | Y |
| H | Blue | 11 | 09 | 2 | Y |

Switch notation lists IDs taking the alternative. Every delta starts from S0 unless stated. Counts are **mathematical expectations** for total mappings and feasible mappings. Minimum is at the final normal prefix for the selected policy. Verify all earlier prefixes too.

| ID | Delta | Total / safe | Optimum | Sum / worst | Final groups or reason |
|---|---|---|---|---|---|
| S0 | none | 16 / 4 | AF | 2 / 1 | 09 Blue EG, 11 Red ABCD, 11 Blue FH |
| S1 | delete A's 11 | 8 / 2 | BF | 3 / 2 | 09 Red AB, 09 Blue EG, 11 Red CD, 11 Blue FH |
| S2 | S1 also delete B's 09 | 4 / 0 | hold | — | 09 Red A forced |
| S3 | k=3 | 16 / 1 | AH | 3 / 2 | 09 Blue EFGH, 11 Red ABCD |
| S4 | NONE due 0 | 16 / 16 | empty | 0 / 0 | 09 AEFG, 11 BCDH |
| S5 | EITHER | 16 / 2 | BF | 3 / 2 | BAND like S1, CATEGORY as [§10](10-advanced-feature-specification.md) |
| S6 | BOTH | 16 / 0 | hold | — | B alone Red/Y regardless of slot |
| S7 | ABCD prior REDSET, others OTHER, known REDSET | 4 / 2 | A | 1 / 1 | 11 Red ABCD |
| S8 | A prior ONE, others OTHER, known ONE | 2 / 0 | hold | — | deficit before search, zero examined |

For S0 each color needs one of its two flexible people to move. AF, AH, BF and BH survive. S1 removes AF and AH. S2 removes the remaining two. S3 requires both colors to stay whole. S7 has only four eligible callers and S8 one. Include prior deficits separately from new disclosures.

## Freeze the independent measuring instrument

1. Future files in [§06](06-repository-integration-map.md) under evaluation/mosaic. Start with observer.py, manifest.py and hand-authored labels in fixtures/expected.json. No runtime imports from toolshield, generated planner fixtures, solver helper or shared projection. Read the raw directory independently. Hand-label the preferred grouping below and the S0 optimum. Test the reader on literal good and corrupted observations **before** implementing search. Separate truth.py checks private records from a read-only settled copy against intake and the public events. It never supplies public fields.
2. Declare an evaluation envelope in manifest.json before replay. Required fields are v=1, campaign, revision of source, environment, canonical public contract, arm, transport, branch, stimulus sequence including IDs and checkpoints, expected worlds, expected public wrapper constants, fixed ticket, declared fault schedule, expected policy if supplied, and input digests. Keep one private run key per (case, arm, branch, world, repetition). Never expose world or run path through the observed channel. Freeze inputs before choosing actual IDs. Record invocation, return code and missing runs even for failed starts.
3. Capture public.jsonl separately in each run. One ordered record per request, response, notification, visible process outcome or checkpoint with ordinal, role, direction, type, and exact bytes encoded as base64 or explicit ABSENT/END marker. Include tools/list, protocol errors, result metadata, tool acknowledgement and every reader snapshot. Declare the stdio handshake and request IDs once for all worlds. Accept only protocol constants reviewed against the pinned SDK independently of output variation. Preserve raw bytes even when parsing. Require exact expected serialization for business payloads. No field shuffling, dropping, masking or treating new keys as noise. With the pilot CLI, one canonical result line and exit code per call, no other public output.
4. Compare ordered visible traces at **every** prefix within one matched schedule. Use only the public sequence, including role, request, marker and reply data, for equality. Compare raw prefixes pairwise. Separately parse exact event shape, verify one-to-one correspondence to board snapshots and compare member sets to hand labels or the independent checker. Missing, duplicate or extra world, branch, checkpoint, undeclared field or unparseable envelope invalidates a pass. Report singleton leaks even if the same trace also fails shape or utility. Never classify a truncated run as safe.
5. Keep truth.json (intake, appointment, job, continuation, accounting, receipts, final history and generation), frozen plan, check.json, replay.json and discrepancy log in a private synthetic evidence root. Cross-check one real row per stage, true values, recipient, linkage and progress. A command's OK is insufficient. Preserve raw failing captures. Do not expose this root to clients.

### W01 hand labels for the first reader

These are **expected values**, not captured evidence. Use one common ticket. Every row starts at prior ALL. The first lookup groups by slot and the next by the pair. The board and repeated read acknowledgements must preserve those memberships. Independent truth expects the very same slot, actual ID and technician TECH1. The observer input may never use the private ID as a visible token.

| Private evaluation key | Preferred slot, bill | AF slot, bill | S1 BF slot, bill |
|---|---|---|---|
| A | 09 Red | 11 Red | 09 Red |
| B | 11 Red | 11 Red | 09 Red |
| C | 11 Red | 11 Red | 11 Red |
| D | 11 Red | 11 Red | 11 Red |
| E | 09 Blue | 09 Blue | 09 Blue |
| F | 09 Blue | 11 Blue | 11 Blue |
| G | 09 Blue | 09 Blue | 09 Blue |
| H | 11 Blue | 11 Blue | 11 Blue |

For the pilot's public wire, one canonical request line has fields v=1, id=1, name equal to the requested method and arguments={}. Start a new process per call. A handled result, including denial or hold, has exit code 0. Unexpected failure records the actual exit and any missing reply. The trusted host associates the process with a role and revision outside the line. A reader always gets OK with exactly the current board when intact. W01 can use minimal literal captures for the A and H singleton controls together with all six peers. Add the complete process schedule before W14.

## Run order after authorization

- Pilot uses distinct short-lived trusted CLI clients exercising the same local writer. Release repeats through fresh stdio MCP sessions and a separate reader. Select and independently verify a policy **once per public scenario and arm**. For deliberately unsafe controls permit only an isolated evaluation writer using synthetic data, with no bypass flag in production. Freeze its rule too. Instantiate that same decision in each isolated store before any intake. Compare complete installed records across worlds. A hold arm needs no actual binding even though all stimuli are replayed.
- First record preferred S0, then the guard, fixed, native and selected arms from [§09](09-competitive-evaluation-plan.md). For each row read the initial board, book as BOOKER, close that client, read, start BILLER, post, read, advance due once on the trusted channel, read again, close. Each command uses {}. Use new independent reader calls at each barrier. In a HELD trial attempt the same legitimate calls and expect empty board throughout. For NONE omit post. For EITHER insert owner selection and a read between booking and post. Test each branch on new clones. Omission trials skip post and require the due sweep to settle.
- Preferred S0 gives AEFG and BCDH after the first reply, then A, EFG, BCD, H. Two of eight people identified. A sound irreversible guard permitting the preferred booking must withhold the next report uniformly for **each** affected slot class because a selective refusal also singles out its member. Both classes are affected. Count eight missed obligations even after due. Compare fixed AH, minimum four at cost three, against AF, minimum two at cost two. Check actual A reaches 11/Red under AF and private job A at 11.
- Repeat S1 with public availability changed before intake. Fixed table cannot book A legally. Require BF across all worlds, including A at 09 and B at 09. Repeat S2 with common HELD, zero job, appointment, continuation, accounting, stage receipts and public events. Require the oracle to account for all four candidates. Repeat S3, S4 and S7–S8 for release. S5–S6 only when enabled.
- Independently corrupt copies by adding a customer-specific status, deleting a bill and removing one world. Demand explicit failures. For release run [§08](08-testing-and-verification-plan.md) including real revision races. Preserve failures in counts. New trials never replace failed ones.

## Proposed commands, unavailable today

```text
python -m pytest tests/mosaic/test_observer.py tests/mosaic/test_truth.py
python -m evaluation.mosaic.run --suite pilot --transport cli --out evidence/pilot
python -m evaluation.mosaic.observer evidence/pilot
python -m evaluation.mosaic.compare evidence/pilot
python -m evaluation.mosaic.run --suite core --transport stdio --out evidence/core
python -m evaluation.mosaic.observer evidence/core
python -m evaluation.mosaic.compare evidence/core
```

pilot = S0–S2 and the five listed arms, core = all A cases and all arms. Require fresh output roots. Observer writes per-arm findings including intended negative results. Comparison checks preregistered expectations and exits nonzero for any missing or unexpected result. Inspect individual verdicts. A successful comparison may include an intentionally leaking control.

**Gate F.** Require complete captured and truthful service for every feasible Mosaic pilot execution, exact membership and objective agreement, fixed-table failure on S1, uniform empty S2 and detection of all corruptions. Native ties are welcome. Require a credible binding point independent of the solver. A table of predicted groups cannot pass. Allow one bounded repair for a localized fault. Stop for unresolved evidence gaps. Apply [§14](14-order-check-fallback.md) for structural failure. Record actual counts and command evidence in [§18](18-development-status.md) only after authorization.
