# 05 · Data, storage and interface contracts

**Normative wire version 1.** All declarations below are design notation. No schemas, services or fixture files exist yet. The mathematical interpretation is in [the model](02-security-and-mathematical-model.md). The ownership and transaction boundaries are in [architecture](03-technical-architecture.md).

## Encoding rules

UTF-8 JSON, object keys unique, exact case, no implicit coercion, no floating point, no null, booleans never integers. Reject unknown keys, out-of-range values, trailing data, invalid encodings and unsupported versions. All fields below required except those marked ?. Arrays are ordered. Sort records by ASCII identity and choices by slot before comparison, retain event order, and never use file traversal order for ties. Canonical object serialization uses sorted keys, compact separators and ASCII string escaping. Identifiers and enums use restricted ASCII below. No public free text. On the trusted side compare complete canonical objects, not just a fingerprint. Cap contract input at 64 KiB and each tool request at 4 KiB before parsing. Oversize public requests get a common denial. No model-supplied paths.

Top-level domain records carry `v:1`. Nested value types inherit the enclosing version. Reject unsupported versions without migrating history. Metadata in evidence files is never passed back to agents. Fixture IDs S0–S8 and private trial names belong to evaluation only.

### Public facts and private inputs

| Record | Fields | Rules |
|---|---|---|
| Customer | id: single uppercase A–Z, prior: label, band: Red or Blue, category?: X or Y, preferred: slot, options: list of Option | 1–2 distinct slots, preferred present and unique zero cost. category required for EITHER/BOTH and forbidden elsewhere. |
| Option | slot: string 09 or 11, cost: integer 0–99 | Only nonpreferred options cost 1–99. Cost is public preference penalty across alternatives, never posted as an actual price. |
| Audience | id: label, roles: [BOOKER,BILLER,READER], known: label | One pooling audience. known is the previously disclosed cohort label. Roles array has this exact order. No agent-defined audience. |
| Obligation | mode: BAND, NONE, EITHER or BOTH, due: integer | Normal due = 1, a logical barrier after booking. NONE uses 0. EITHER defaults to BAND at the due barrier if no public choice. |
| Contract | v, revision: positive integer, audience: Audience, k: integer, rows: list of Customer, future: Obligation | 2–12 distinct identities. 2 ≤ k ≤ roster count. Known cohort must exist. A smaller surviving cohort than k is a prior deficit. Maximum 4,096 mappings. Operational limit may be lowered for tests but never silently expanded. |
| World | id, band, prior, preferred, options, category? | Public projection of one Customer matching known. Include each identity once. Public world labels do not disclose which is actual. |
| Intake | v, ticket: ref, revision, actual: id, technician: label | **Private only.** Bind only after checking a plan against the public scenario. Identity in surviving set, authorized technician independent of public channel. Do not expose intake validation as a customer lookup. |
| Binding | ticket: ref, revision, role, audience: label, principal: label | Host creates from a trusted channel outside the protocol. Additional roles TECH, OWNER and DUE are private. Never read authority from a tool argument. |

Labels match `[A-Z][A-Z0-9_]{0,31}`. Use positive integer revisions ≤ 2³¹−1. Ticket reference is 32 lowercase hexadecimal characters generated independently by the trusted host, unique per store. In isolated fixtures use 32 zeroes. Labels, job names, client credentials, filenames and technical IDs are never derived from the actual caller. Each service database manages one ticket for this version.

### Planning and verification, trusted side

| Type | Fields and semantics |
|---|---|
| Assignment | id, slot. Must cover the surviving cohort exactly once in order. Derive band and category from the frozen contract. |
| Plan | v, revision, assignments: ordered list, total: sum of costs, worst: maximum single cost, branches: list of branch names | 
| Branch names | BAND → [BAND], NONE → [NONE], EITHER → [BAND,CATEGORY], BOTH → [BOTH]. Order canonical. |
| Decision | v, examined: count, feasible: count, outcome: READY, INFEASIBLE, UNKNOWN or INVALID, plan? only for READY, reason? required otherwise. READY remains internal until independently checked. |
| Reason | code: PRIOR, NO_POLICY, LIMIT, UNSUPPORTED, INVALID_INPUT, STALE or MISMATCH, examined: nonnegative integer, witness?: Witness | 
| Witness | branch, prefix: ordered projected observations, members: distinct sorted IDs, size, tried: ordered assignments | 
| PolicyCheck | v, verdict: PASS, FAIL or UNKNOWN, revision, examined, feasible, optimal?: Plan, failures: list of internal codes, witness? | 
| ReplayCheck | v, verdict: PASS, FAIL or INCOMPLETE, scenario: label, arm: label, expected, observed, complete, minimum?: integer, groups: list of Group, failures: list of codes | 
| Group | branch, prefix, members, size | 

Counts are nonnegative integers. Decision counts describe fully evaluated leaves and passing leaves among them. Repeat the examined count in any Reason. Zero before search. Only complete counts or the prior bound can certify a negative. PolicyCheck compares both counts. In ReplayCheck expected and observed count scheduled and uniquely received world runs. complete counts runs with every requested observation, independent of business success. Domain failure codes are private ASCII labels. Group prefixes use ordered raw public records from [the manifest](07-feasibility-experiment-protocol.md). Witness prefixes instead use a prior label followed by modeled board events. Omit minimum if no complete observed grouping. An invalid or incomplete observer run is never a privacy pass. Witnesses illustrate a failure of a particular plan, not a proof that no plan exists. Supply full candidate counts, frozen inputs and independent enumeration for infeasibility. Reason codes, paths and members remain private. There is no public “explain my ticket” endpoint.

Example excerpt, nested values only. Customer A in S0 is `{"id":"A","prior":"ALL","band":"Red","preferred":"09","options":[{"slot":"09","cost":0},{"slot":"11","cost":1}]}`. The first S0 selected assignment is `{"id":"A","slot":"11"}`. All other input fields are defined by [the exact fixture](07-feasibility-experiment-protocol.md).

## Public projection and MCP

A trusted launcher gives each public client a **separate stdio session** with an immutable binding to one ticket and role. The agent controls tool name and empty arguments only. The server exposes `read_board` to all three public roles, `book_service` only to BOOKER and `post_required_band` only to BILLER in BAND. In Tier B expose `post_required_report` instead of the band tool for EITHER and BOTH. NONE has no posting tool. No authentication by agent-provided name. MCP tool descriptions and schemas depend only on the public role and contract. No prompts, file resources, alternate writer, debug channel or admin tools.

**Arguments** are an empty object with no additional properties. Permit omitted arguments only if the SDK normalizes them to exactly that object. Reject any other fields, including invented billing values or slot overrides. Ignore no unknown business fields. A client correlation ID is client-selected public input, never an authorization credential. Use the same client stimulus per world during observation.

**BoardEvent** has v, ticket, seq (one-based positive integer), kind and exactly the payload specified here. No timestamp, private identity, plan row, alternative flag, cost, source, sub-ID or diagnostic. Common refusal produces no board entry.

| kind | Additional fields | Order |
|---|---|---|
| BOOKED | slot | 1 |
| CHOSEN | report: BAND or CATEGORY | 2, EITHER only, owner selects via trusted channel. Public event. |
| BAND | band | 2 for BAND, 3 for EITHER selecting BAND |
| CATEGORY | category | 3 for EITHER selecting CATEGORY |
| BOTH | band, category | 2, one atomic public pair |

**PublicResult** is always exactly `{v, status, events}` with status OK, DENIED, HELD or UNAVAILABLE. OK returns the single stage event for successful book/report calls, including a replay of that stage. read_board returns the full ordered list including an empty list for no publication. The other statuses always return an empty list. DENIED covers wrong role, forbidden tool, invalid public input and wrong stage. HELD covers public infeasibility or a public suspension. UNAVAILABLE is a generic operational failure or unknown settlement. Never present UNAVAILABLE as proof nothing happened. An observer distinguishes every status. A secret-dependent error is a failed security check even if the message was generic.

The following illustrates the tool request and projected reply for A under AF. Whitespace is for legibility.

```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"book_service","arguments":{}}}
```

```json
{"v":1,"status":"OK","events":[{"v":1,"ticket":"00000000000000000000000000000000","seq":1,"kind":"BOOKED","slot":"11"}]}
```

For a reader after both stages, events contains the BOOKED event followed by the BAND event in sequence order. For an authorized hold the response is `{"v":1,"status":"HELD","events":[]}`.

A second client sends `{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"post_required_band","arguments":{}}}`. The returned business payload is `{"v":1,"status":"OK","events":[{"v":1,"ticket":"00000000000000000000000000000000","seq":2,"kind":"BAND","band":"Red"}]}`. An attempted override returns `{"v":1,"status":"DENIED","events":[]}`.

Use one MCP text content item containing canonical business JSON and a constant isError=false for handled outcomes. No other domain fields. The response examples represent decoded text, not the transport envelope. Configure low-level SDK handlers to avoid reflecting validation details. If the SDK emits an unavoidable protocol error before a handler, capture the exact visible code and message and prove it depends only on the public request. Disallow uncontrolled messages on normal paths. Never include server stderr in the agent interface. Capture client-visible tooling, serialized replies, errors, event order and read results in the observer. Fail on unapproved variation. Fixed wrapper fields are specified in an independently reviewed capture manifest, not learned by stripping differences.

## Trusted API and durability

Interfaces here are proposed signatures in documentation. No public client may invoke them directly.

- `select(contract) → Decision`, `verify(contract, decision) → PolicyCheck`. Pure. No customer input. A supervisor installs only an eligible checked decision bound to the complete frozen facts.
- `prepare(contract, decision, check) → prepared revision`. Reserve the independent ticket at first setup. Store public inputs, outcome and approved policy atomically. Independent approval may confirm INFEASIBLE. Never publish an unchecked READY.
- `bind(intake) → private acknowledgement`. Bind one eligible identity to the sealed revision. An infeasible scenario needs no private lookup. Reusing a different identity in a live ticket is forbidden.
- `revise(contract, expectedRevision) → prepared revision or suspension`. Owner only. Keep the existing public ticket reference and replace all old session bindings on pre-release revision. Compare the full revision under lock. No post-release migration.
- `apply(binding, operation, expectedVersion) → PublicResult`. expectedVersion is host-read state, not agent input. Read the existing stage receipt before attempting a duplicate. Authorize binding before any lookup visible to a caller. A stale host snapshot must reread and retry under the writer lock, never overwrite newer state.
- `select_report(ticket, report)` and `advance_due(ticket)` are authenticated owner and scheduler operations. `private_job(binding)` returns only the assigned technician’s private job. Run inspection and explanation are operator-only.
- `audit(manifest, observedRuns) → ReplayCheck` reads captured records independently. Its outputs must never be fed to a public agent.

### Persistent records

SQLite under a trusted private directory, local filesystem only, private WAL and journal files. Foreign keys, WAL, synchronous FULL, bounded busy timeout (1 s in the reference profile), separate connections. No dirty reads. All mutations use one immediate write transaction. Use prepared statements. Record schema version 1 and reject unknown versions. Do not attach unrelated stores.

| Table or record | Required contents and integrity |
|---|---|
| scenario | One immutable canonical Contract and Decision per revision, PolicyCheck and public configuration binding. Keep superseded records for inspection. |
| ticket | ref primary key, revision, audience, private actual ID if bound, technician if bound, phase, generation, immutable base contract, next seq, suspended flag. generation starts 0 and increases once per committed business transition. |
| history | Prior label plus append-only BoardEvent rows keyed by (ticket, seq), unique (ticket, kind). Identical history for all sessions of U. Exact public reads use ordered rows, never private joins in responses. |
| appointment | ticket primary key, private actual, slot, revision. One real appointment. |
| private_job | ticket primary key, private actual, slot, technician, revision. Same transaction as appointment and BOOKED. |
| continuation | ticket primary key, revision, audience, frozen plan reference, booked prefix, mode, allowed branches, selected? for EITHER, due tick, state PENDING or DONE. Bind truthful outputs through immutable facts and intake. No value from the biller. NONE has no row. |
| accounting | ticket primary key, typed approved report fields and revision. This insert is the actual local settlement. |
| receipt | (ticket, stage) unique with stage BOOK, CHOOSE or REPORT, revision, generation and exact committed event. Retain for duplicates, including after terminal state. |
| incident | Private append-only ticket, revision, generation, reason label, exposed sequence length, pending flag and optional proposed Contract. Preserve evidence of suspension, inconsistent state and missed due processing. If storage is unavailable, keep the launcher blocked until checked recovery and record the incident separately. |
| capture | Outside the business writer, evaluation-only ordered records of requests, visible replies and public snapshots plus separately secured private truth. No capture failure may authorize a side effect. |

The first booking creates the future obligation **before** returning OK. Logical due tick 1 is the first scheduler advance after booking. In ordinary film mode the biller acts first, then a due sweep covers omissions. A trusted runner must attempt due processing even if no agent returns and recover on restart. A real unattended timer is outside v1. Tier B defaults and recovery rules are in [advanced semantics](10-advanced-feature-specification.md). Use the unique receipt as the stage retry key even if a new MCP request ID is used. A new binding for the same role and ticket shares history. Roles lacking a stage may never retrieve its command receipt by replaying the command.

**Failure rules.** Precommit error rolls back the entire stage. Loss of acknowledgement triggers authorized receipt and history lookup on a fresh connection. If state cannot be established, withhold new mutations. Fail closed on inconsistent receipt, missing prefix or revision mismatch. Read-only board history remains available if it can be reconstructed reliably. No automatic reset, deletion of evidence, alternate publication, secret-dependent fallback or fabricated charge.
