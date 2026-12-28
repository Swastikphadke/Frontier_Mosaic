# Mosaic · Implementation and evaluation strategy

**Build target.** A local service that gives two separately authorized agent clients useful work, enforces a disclosure plan across them and lets an independent reviewer reconstruct exactly what the public audience learned.

[Decision](final-decision.md) · [Contract and worked directory](winning-product-architecture.md) · [Films](competitive-evidence-and-demos.md) · [Fallback product](final-three-product-blueprints.md)

Everything below is a future development task. Paths are relative to the supplied GitRekt engineering root. No product files were added in this investigation.

## First development task and decisive experiment

**Start with an observer that does not import Mosaic.** Write down the eight-customer directory, public projection, prior, allowed inputs, costs, obligations and explicit failure conditions. Before writing a planner, create two independent fixture readers. One replays actual published business events exactly as clients receive them. The other checks that the private work order names the right customer and slot. Label the expected preferred-slot groups by hand. A missing customer or extra observable field must invalidate the run.

**First experiment, opening four active hours.** Can one public policy make a real booking and a later truthful bill through independent clients, preserve identity alternatives for every possible caller, and adapt when a simple fixed policy becomes infeasible? A toy search returning “safe” does not pass.

1. Start from the public contract alone. Freeze the selected mapping **before** choosing the private fixture. Keep all planning inputs and logs. Verify the exact same mapping is used for all eight executions of that scenario.
2. Start one isolated clone per possible caller. Invoke a real local booking path, terminate the client, then settle through a different client. For the first vertical slice separate CLI processes suffice. Require actual MCP integration before the competition claim.
3. Collect both public tool responses, observable failures, shared board entries and a separate private work order. Use the same reference in isolated test clones or a predeclared independent nonce schedule. Never suppress a business field to improve the grouping.
4. Independently group the eight **observed** public histories at each prefix. Compare these groups with the predicted mapping. Verify the optional public fields did not split a group. Demand useful bookings and correct billing for all eight. An empty board is not a privacy success on a feasible roster.
5. Run the ordinary preferred rule, a fixed band-to-slot table and the proposed selection. Restrict A to 09. The fixed table is no longer feasible. Require the new shared policy to work across all callers. Restrict B to 11 as well. Confirm there is no compliant mapping under this contract and no partial release for any customer.
6. Give the evaluator a corrupted *synthetic trace* with an extra per-customer status field, a missing bill or an omitted world. It must expose the error. Do not change the system to hide it. Record a red-team-style challenge only as a local defensive test, with no real service.

**Go.** The result must survive real public I/O, at least one public perturbation and the stronger control while allowing useful completion. **Repair once** if the fault is a well-understood serialization or scope bug. **Switch to Order Check** if correct publication depends on hiding a genuinely public signal, private plan selection, an unobservable agent state or a model of the audience nobody can defend. Do not spend Saturday making a failing privacy claim prettier.

## Engineering decisions

- **Language and deployment.** Use the repository’s Python 3.11+ conventions, stdlib SQLite, the project’s pinned MCP SDK and strict request models. Keep the actor-facing demonstration offline and synthetic. Reuse an independent developer environment with pinned versions. Do not depend on cloud credentials, a remote model, a web server or downloaded containers for correctness.
- **Planner.** Immutable public records, bounded Cartesian enumeration, strict maximum candidate count computed before iterating. Eight customers and four binary choices yield 16 candidates in the headline case. Set a configurable small cap, for example 4,096 mappings. Unknown or out-of-bounds scenarios must hold before any secret-dependent selection. No optimization service is needed.
- **Compiler boundary.** Produce a complete table of permitted slots and expected bill bands, a public policy revision and cost explanation. Independently recheck the mapping against the owner’s original facts. A digest can identify the policy but cannot establish that it is safe. Never call the model to score privacy.
- **Writer.** A single trusted local component owns both views, the durable job and the public history. Use uniqueness on ticket and stage. Resolve the trusted role from the host channel. A public caller cannot supply a policy, audience, identity, private query, bill code or alternate destination. Keep the existing general CLI’s environment loader out of the private service path.
- **Operation.** A small trusted launcher starts a public client with a restricted tool list and a separate private observer. Use bounded return types and stable common errors. No exception strings, filenames, database row IDs or model reasoning in public responses. Treat any uncontrolled private-data path as a failed gate. Fixed response format does not prove timing-channel security.
- **Presentation.** Prefer plain command output and a real board read side by side. A generated comparison table can display the verifier’s data but must remain dispensable.

## Reuse, integration and new work

| Existing seam | Decision |
|---|---|
| `toolshield/cli.py:main` and the existing subcommand registration pattern | Register a proposed operator command for public scenario preparation and checks. Private launch uses a separate explicit entry point and configuration. |
| `toolshield/gateway/server.py:Gateway.call_tool, _guarded, _hold` and `toolshield/gateway/registry.py` | Reuse request correlation, declared schemas, cancellation discipline and identity checks where they fit. A session ID alone cannot define the audience ledger. |
| `toolshield/sentinel/server.py:_current_session`, `toolshield/containment/mission.py` | Use as references for trusted context and scope. Do not depend on the HTTP comparison or broaden file capabilities to cover the new service. |
| `toolshield/approvals/store.py` and `toolshield/containment/ledger.py` | Adapt the transaction pattern inside the Mosaic store. Export sanitized evidence after settlement if time permits. Never treat a second database or log as part of the public commit. |
| `toolshield/horney/` and `toolshield/sentinel/` | Reuse the paired comparison approach. Keep private fixture setup outside measured public clients. |
| `pyproject.toml` and `requirements-lock.txt` | The prior HTTP run showed an SDK mismatch. Use the existing MCP 1.30.0 pin for the planned integration and exercise the actual transport. Avoid unrelated remediation. |

The previous repository investigation found no verified secondary checkout to merge. Existing code is an engineering asset. All knowledge-state logic, contract binding, observer reconstruction, booking and billing authority are new. Attribute provenance accurately and follow the separate eligibility decision.

## First ten tasks

The estimates are **timeboxes** for a focused solo prototype, not measured effort. Each row ends with a decision or independently observable test. Paths under `mosaic/` refer to a proposed `toolshield/mosaic/` package. The evaluation package must remain independently runnable.

| # | Build | Dependencies and active budget | Acceptance |
|---|---|---|---|
| 1 | `evaluation/mosaic/cases.py` and `observer.py`. Freeze the fixture, observable schema and grouped-history reader. | None · 45 min | Hand-label A’s preferred singleton. Reject a missing customer and an unexpected public field. |
| 2 | `mosaic/contract.py`, initial `store.py` and `evaluation/mosaic/baselines.py`. Create an owned board, separate private reads and two native policies. | 1 · 60 min | Two processes complete actual booking and billing. The observer reconstructs the expected leak and the fixed-policy control. |
| 3 | `mosaic/plan.py` and `check.py`. Enumerate candidates, partition actual assignments, select by public costs and independently validate eligibility and privacy. | 1 · 60 min | Obtain the four valid starter mappings, the changed roster and a finite no-solution result without private input. |
| 4 | `evaluation/mosaic/run.py`. Connect planner and service. Run all callers and historical prefixes under one policy per fixture. | 2–3 · 75 min | Entire first experiment passes or invoke the fallback decision. Retain actual public records and private correctness separately. |
| 5 | Complete `mosaic/store.py` and `settle.py`. Add stage transitions, policy pinning, due work, duplicate suppression, stale checks and recovery. | 4 · 2 h | Two settlement attempts create one bill. Lost reply returns the same outcome. A changed public contract cannot erase history. |
| 6 | `mosaic/server.py`, `mosaic/cli.py` and narrowly scoped registration in `toolshield/cli.py`. Launch distinct real MCP clients. | 5 · 2 h | Public agent cannot request another identity. Billing after client replacement respects the original plan. A technician can actually obtain the correct job. |
| 7 | `tests/mosaic/test_observations.py` and `test_recovery.py`. Capture the complete public transcript and exercise fault controls. | 6 · 1.5 h | Independent checker catches a leaked field, wrong band, hidden extra job, missing stage and invalid rerun. |
| 8 | `evaluation/mosaic/compare.py` and `tests/mosaic/test_properties.py`. Add strong native comparison, varied rosters and ambiguity challenges. | 4, 7 · 2 h | Reproduce changed and infeasible cases. Compare with a separate finite oracle and report explicit limitations. |
| 9 | Freeze the evaluation revision and prepare a sanitized evidence bundle, `README.md` and `docs/mosaic-boundary.md`. | 7–8 · 3 h | Fresh offline replay produces the documented groups. An independent reader can find all controls and check assumptions. |
| 10 | Record the actual comparison, rerun critical checks on the submission revision, verify instructions, video length and links. | 9 · 4 h | One complete film under 180 seconds agrees with the raw results. Preserve an uncut backup and room to submit early. |

**Total active prototype and evidence timebox — 18.5 hours**, plus the submission period. Use the schedule’s remaining active allowance for faults, breaks and recapture. With teammates, separate the observer author from the planner author. Keep one owner for the publication transaction.

## Independent evaluation

### Matched controls

| Arm | What it tests |
|---|---|
| Per-call permission and preferred window | All operations are permitted. Establish actual identity loss through composition. |
| Eligibility counting | Count every customer eligible for the slot, even when the actual rule sends them elsewhere. Demonstrates why a list of possible bookings overstates privacy. |
| Sequential inference guard | Allow a safe first observation, refuse an unsafe next one. Treat visible refusal as a release. Report a missed bill. If the refusal itself depends on the private answer, mark its leakage too. |
| Full-plan reject-only | Reject the whole preferred policy when one branch fails. Preserves safety by giving up useful work. |
| Static band policy | Red at 11 and Blue at 09. Compare its stronger original ambiguity, higher preference cost and failure after A’s restriction. Validate the full table before use. |
| Native joint optimizer | Independently implement a direct assignment oracle, for example decomposing choices by tariff for this fixture. It should match the optimum. Score actual integration effort and binding across calls separately. |
| Mosaic | Same directory, scope, domains and obligations. Compare plan, publication, exception handling and observed utility, with no extra access to secret facts. |

Model the same audience and permitted outputs for every matched policy. If a baseline produces a variable refusal, include it. Compare per-case service costs, total public objective, valid contract count and worst group size without collapsing them to one score. The static arm’s four-person minimum can be preferable. Allow the owner to raise k.

### What must be observed

- **Security.** For each fixture, use a separate clean clone per possible customer. Hold the public plan fixed. Record public return values, committed board records, status changes and any caller-visible error. Group full prefixes by exact observation under a common public history. Count distinct possible identities. Every released group must meet k. Include actual outcomes of both roles.
- **Utility.** For every declared feasible case require one allowed booking, exactly one correctly addressed private order and one true linked charge. Report completions over all eligible cases, completion over feasible cases, failures, unresolved holds and costs. A missing bill is a failure of utility, even if privacy remains intact.
- **Correct rejection.** Independently enumerate the supported domain to confirm true infeasibility. Expect the same public hold for every possible customer and no committed private job. Count timeout and unsupported coverage separately. Deny-all fails positive controls.
- **Robustness.** Force a contract revision between planning and publication, concurrent settlement attempts, client replacement, an interrupted reply and a missing second agent. Exercise the deadline trigger. No duplicate effects, history reset or unreviewed release may occur. Test a public fact change after booking and show the service explicitly refusing to make an unsupported guarantee.
- **Independence.** Keep the expected directory and hand labels outside the planner. The oracle must consume actual returned data, not a proposed privacy verdict. An undeclared field fails schema validation rather than disappearing during normalization. Challenge it with controlled malformed copies. A second implementation can still share incorrect policy assumptions. Publish those assumptions.
- **Scale and friction.** Count mappings considered, record planner latency separately from cold startup, service commit and observer replay, and time fresh setup. Benchmark only after semantic equivalence. Use equal settings and alternating paired rounds, at least five for any comparative timing claim. No speed claim is required.

**Predeclared examples.** Use the original matrix, A restricted, A and B restricted, k raised to three, and the changed obligation on a fresh ticket. Freeze additional public rosters before tuning. Vary the number of bands, remove an option, add a customer, duplicate a row without adding a new identity, and permute IDs. A bijective renaming preserves achievable cost and feasibility. A tie-break may choose a different equal-cost schedule. Tightening k cannot expand the feasible set for a fixed prior. A hard refusal can never retroactively make a revealing prefix safe.

**Success targets.** Exact agreement with the independent oracle on every supported test. Zero observed below-floor releases, duplicate effects, missing required posts on feasible completed runs or incorrect assignments. No additional approval prompt per booked case within a frozen, approved contract. Report the actual denominators and setup burden. These are release gates, not measured outcomes.

### Proposed replay contract

```text
python -m evaluation.mosaic.run --suite core --transport stdio --out evidence/core
python -m evaluation.mosaic.observer evidence/core
python -m evaluation.mosaic.compare evidence/core
```

These are future interfaces. Package pinned setup, revision, run manifest, fixtures, known seeds, separate public transcripts and synthetic private truth, oracle output, invalid trial list and one example rejected policy. A judge should be able to change a roster and rerun without touching source code. Document the supported client roles, where the secret is held, observable exclusions, reset semantics and the difference between a replay fixture and a live model.

## Competition execution sequence

[Published schedule](https://luma.com/jdrcdows) gives Friday 15 January 2027 18:00 CET through Sunday 17 January 12:00 CET, or 42 hours. That is 22:30 IST Friday through 16:30 IST Sunday. The optional break period follows the deadline.

| CET | Exit condition |
|---|---|
| Fri 18:00–22:00 | Tasks 1–4. Force the hard case and decide whether to pivot. |
| 22:00–23:00 | Address one localized blocker or begin the Order Check fixture. Freeze scope. |
| 23:00–Sat 08:00 | Rest. |
| Sat 08:00–12:00 | Tasks 5–6. Complete the two-client enforcement path. |
| 12:00–13:00 | Meal and break. |
| 13:00–16:30 | Tasks 7–8. All controls, variation and fault handling. |
| 16:30–17:00 | Break. Freeze added features. |
| 17:00–19:00 and 20:00–21:00 | Task 9, with dinner between blocks. |
| 21:00–22:30 | Record the uncut demo and verify all counts. |
| 22:30–Sun 07:30 | Rest. |
| Sun 07:30–10:00 | Finish task 10. Fresh run, captions, links, recapture if required. |
| 10:00–10:45 | Authorized owner checks the public repository, MIT or Apache-2.0 license, provenance, README and video against event requirements, submits and saves confirmation. |
| 10:45–12:00 | Protect 75 minutes for upload and submission problems. |

**Fallback.** If Friday’s gate fails, keep the two-client host, observer pattern and local board. Replace the hidden customer model with a guest showcase and temporary staff roster. Reproduce the bad serial order, enforce incompatible intervals and keep independent work live. Verify all six bounded schedules and the native guard. Drop the extra adapter before sacrificing correct guest reads. Never submit two incomplete projects.

**Scope discipline.** Drop dashboards, general rule authoring, remote transport and unbounded history first. Only add the two-possible-future-reports extension after the core passes on a fresh environment. If the privacy assumption itself is wrong, a longer video cannot fix it.
