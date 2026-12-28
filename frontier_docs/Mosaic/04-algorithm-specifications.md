# 04 · Algorithm specifications

Design pseudocode only. Use contracts from [§05](05-data-and-interface-contracts.md) and the definitions in [§02](02-security-and-mathematical-model.md). Let n be surviving identities, N the full roster, m the product of surviving option counts, b branches, d maximum observation count and L maximum observation bytes. Bounds below assume bounded labels, exact byte equality and at most two slots per identity. Include canonicalization cost. Unless specified otherwise, reject malformed inputs before computation. Never return a partial positive decision. Each example refers to [§07](07-feasibility-experiment-protocol.md).

## A01 · Enumerate the possible callers

Objective is exactly the set consistent with the disclosed prior. Input is a structurally valid public Contract, no Intake. Output is a sorted immutable list or INVALID.

> Validate all rows including excluded ones. Reject repeated IDs or choices, illegal costs and unsupported report attributes. Filter by prior = known. Sort by id. Require nonempty. Record deficit if length below k.

Preserve one entry per real possible ID. O(N log N) time, O(N) space. Empty prior match is invalid, S8 is a valid deficit. Expect ABCD on S7. Independently mark eligible rows directly on the roster.

## A02 · Construct logical observable outcomes

Given total legal f, surviving world w and authorized branch, return ordered model tokens. The objective is the public projection from actual facts. No hidden metadata.

> Emit known prior, then BOOKED(f[w]). For EITHER emit CHOSEN(branch). Append exactly the required true value or atomic pair. For NONE stop at booking. Expand each token into stage status and board views for the declared schedule. Repeats echo the stored event. Include the final barrier.

Keep order, linkage and multiplicity. Constant fields may be represented by fixed tokens in planning only when identical across worlds. Unsupported mode or missing value invalidates computation. O(dL) time and output. AF/A yields 11 then Red. Independently compare with raw captures including wrappers. Runtime observation must retain every field.

## A03 · Partition by visible prefix

Given complete ordered traces for one branch and matching stimuli, return every reachable prefix and its distinct IDs.

> Create root for common prior. For each identity walk a trie keyed by the exact next token, inserting that ID into each visited node. Include termination or declared absence as a token. Never pool branches.

Each node holds exactly the worlds matching its path. Require full coverage. Unexpected truncation makes evidence incomplete. Expected O(ndL) time and space with exact-key maps, plus materialized prefix export up to O(nd²L). Preferred 09 splits AEFG into A and EFG. Verify via pairwise equality of raw slices.

## A04 · Decide the floor

Given partitions and k, output pass or the first deficient reachable group in canonical branch, depth, byte order.

> Include prior. Visit nonempty groups, count distinct IDs, mark size below k. Return minimum and first failure. Empty evidence gives UNKNOWN.

Never count a row twice. Linear scan of membership plus deterministic ordering if needed, O(nd log(nd) · dL) upper bound with sorted prefixes. A common hold preserves S0 prior but does not repair S8. Preferred A has size one even though B can take 09. Check against hand-labelled sets.

## A05 · Generate legal total policies

Given A01 with adequate prior, generate all assignments without reading a secret.

> Compute product of domain sizes with a cap check. Traverse rows in ASCII order. For each, extend the prefix by each sorted authorized slot. Yield only complete vectors. Count leaves.

Each leaf has every ID once, distinct leaves differ somewhere. O(mn) time, O(n) traversal memory. Oversize supported search budget gives UNKNOWN, empty options INVALID. S0 has 16 leaves and S2 four. Compare with A10 mask count.

## A06 · Evaluate required work

Given a candidate and one branch, require legal, useful completion for every caller.

> For each world rederive the slot authorization, technician target requirement and true accounting value. Reject omissions, substitutes, duplicate releases and forbidden extras. Construct A02 traces. Apply A03 and A04 to the whole cohort.

Output per-branch legality, privacy, minimum and witness. The technician obligation is private, never counted as a public peer. Complexity per branch follows A02–A04. Impossible modeled actions disqualify a candidate. Internal evaluation faults stop the search. S4 needs no bill, S0 always needs one. Independently inspect job and accounting rows via E/truth.py.

## A07 · Quantify future choice

Input one fixed f and public obligation. Output conjunction and per-branch evidence.

> BAND and NONE each use one A06 pass. EITHER evaluates BAND and CATEGORY from identical booking vectors in separate trials. BOTH evaluates one A06 pass with the pair as the report. Require all relevant passes.

O(b times A06), reusable branch memory. No switching an assignment after choice. Unknown branch invalid. AF fails S5 at 09/X E. BF survives. S6 fails despite both marginal checks passing under BF. Verify with the two independent replay schedules and joint oracle in [§10](10-advanced-feature-specification.md).

## A08 · Select the optimal public rule

Given validated contract, enumerate legal mappings and minimize the lexicographic triple (sum of penalties, largest penalty, vector of slot strings in sorted ID order).

> Run A01, then A05. For each leaf run A07. On a pass increment feasible and replace incumbent only on strictly smaller triple. Retain truth-derived costs and branch names. Check complete count. Emit canonical READY with the winner or call A09.

Invariant after j leaves is the minimum over exactly the safe leaves seen. No input ordering or private tie-break. O(m · (n + b · A06 cost)), one candidate plus best and current partitions in memory. An interruption discards the incumbent as an installable decision. S0 picks AF over AH despite AH's larger minimum. Independent A10 checks all three coordinates.

## A09 · Certify a negative

Given validated domain, prior, counts and search completion flag, distinguish mathematical impossibility from uncertainty.

> If prior deficient, return INFEASIBLE PRIOR with examined zero. Otherwise if interrupted, unsupported by budget or count differs from m, return UNKNOWN LIMIT. If complete and feasible zero, return INFEASIBLE NO_POLICY with examined m. Never install without A10 confirmation.

Invalid schemas or modes give INVALID before search. Constant additional time. S2 requires four failed mappings, a witness for A alone cannot substitute for exhaustive evidence. S8 uses the prior bound. Verify counts and reason separately.

## A10 · Independent exhaustive veto

Input raw frozen facts and proposed Decision. Output PolicyCheck. No planning helpers. Use a separate public reader and rederive domain legality, cost and allowed emissions. Share wire types only.

> List flexible IDs independently in reverse order. For each integer from 0 through 2^r−1 for r flexible IDs, choose preferred or alternate by bit. For each required branch construct tuples directly from raw columns. For each person count distinct matching peers including self by pairwise comparison at each prefix. Require threshold and useful actions. Rank passing vectors independently in canonical ID order. Compare counts, exact assignments, costs, branches, outcome and negative reason with the proposal.

Full search or prior bound required. An incorrect recommendation fails even if individually safe. An incomplete check is UNKNOWN. O(mbn²d²L) simple slice comparisons, O(ndL+n) transient storage per branch. S1 has BF and BH, BF wins. Confirm checker with hand counts, wrong costs and independent traces. The veto evaluates the model. It cannot attest actual publication.

## A11 · Validate a continuation

Input authenticated binding, current ticket, stage, approved immutable facts and persisted prefix under lock. Objective is exactly one admissible next effect.

> Authorize, check integrity and look up stage receipt. Return a verified duplicate unchanged. Otherwise reject suspension or wrong phase. Rebuild the allowed earlier history from the frozen plan and actual row. Match exact audience, revision, generation, pending branch and sequence. Derive the only permitted next event. Hand it to A12 in the same transaction.

No fresh privacy budget. Public invalid calls get fixed denials. Internal inconsistency withholds effects and raises a private incident. O(n+dL) plus storage. An S0 A bill is Red on ticket slot 11 regardless of session. Verify by changing revision, selected branch or earlier slot on isolated copies.

## A12 · Advance history atomically

Input A11-approved event with immediate lock. Output committed receipt or unresolved failure.

> Insert appointment and job plus pending promise on BOOK, set branch on CHOOSE, or insert accounting and close promise on REPORT. Append exact next event. Increment generation and next seq together. Insert unique receipt. Commit. Only then acknowledge. On ambiguous reply recover through the stored receipt.

NONE omits promise. Each committed stage has one matching receipt, no gaps. Bounded rows per transition, indexed lookup O(log R) for R stored rows plus sync cost. Failure before commit leaves no stage. A retry after S0 REPORT returns seq 2 with one accounting entry. Verify via independent connection before and after fault injection.

## A13 · Explain without disclosing the actual row

Given public contract and a rejected candidate, derive an operator-only reproducible witness.

> Recompute A07. Select first failing branch and shortest deficient prefix, breaking ties by canonical prefix bytes. List matching distinct IDs and show why each other eligible option was not chosen under this rule. Include candidate and counts. For a global negative attach A10 counts. For a prior deficit use prior alone, no invented assignment.

For a prior-only witness use empty tried list and the first declared branch. Unknown outcomes get no impossibility witness. O(A07 + n log n) plus optional full independent check. Preferred 09 Red contains A, B was sent to 11. Check by an independent replay of that candidate. Never emit membership, witness or costs in agent responses.

## Method choice

Use enumeration at ≤12 rows and ≤4,096 vectors. It is explainable, gives exact negatives and leaves room for a structurally distinct oracle. Greedy or sequential filtering misses later composition. Band decomposition is a strong native control but overlapping categories invalidate independent band optimization. Branch-and-bound may prune only with proved bounds. For larger domains consider constraint programming with one choice per row, nonempty cell count ≥ k for every branch, and successive objective minimizations. Validate against the bounded reference first. A solver timeout remains UNKNOWN. No performance assumption is a measured result.
