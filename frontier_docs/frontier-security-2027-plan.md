# ToolShield | Frontier Security Hackathon 2027

**Checkpoint · 26 December 2026 · investigation and design only**

- **Source.** User-supplied `GitRekt-main.zip` extracted at `/workspace/scratch/GitRekt-main`. Archive comment `68bac9ce1085c663c906ab9ae202feea59d32e55`. All existing paths below are relative to that root. No Git metadata. Branch label and working-tree status cannot be verified.
- **What changed the recommendation.** The approved summary tool copied a 104-byte synthetic canary through the ordinary gateway. The broker stopped the routed operation. A separate passport runtime already projects exact files, but shares the passport’s grant set across calls. See `toolshield/horney/`, `toolshield/sentinel/profiles.py`, `toolshield/passport/{gateway_ext,cell,projection}.py`.
- **Decision.** Defend. Give a dependency review tool the two approved manifests for this review, even if it normally works across the repository. Start it fresh for each call. Check what it can read independently of its answer.
- **Open gates.** Will a manual two-file container mount suffice? Can fresh workers finish fast enough? Can the approved inputs be bound before discovery? First compare broad and narrow mounts with the same worker, then try changed inputs and a second task. No proposed mechanism has been implemented.

## 1. Executive recommendation

**Build ToolShield for one job. A developer asks an agent to review the dependency changes for service A. The same MCP tool also serves service B, whose unreleased dependency names must stay private. The A invocation should never receive B’s files.** Tomorrow the developer may approve B. Neither task should inherit the other’s worker, scratch space or history.

The strongest evidence would be two runs of the **same tool image, same tool definition and same call**. With a read-only mount covering both services, the tool can read an unrelated synthetic value and include it in its reply. With ToolShield it receives only A’s approved before/after files. It still reports the correct dependency changes. Swap B’s contents, rerun A, then reverse the assignments. Show the actual mounts, which bytes were accessible and the exact useful output.

**Why this direction.** The archive establishes a real difference between authorizing a call and controlling the process behind it. It also contains much of a stronger runtime. The smallest meaningful advance is to narrow the process’s inputs **before it starts**, from everything the tool may ever read to only the immutable inputs selected for the current job. The earlier store-credit concept has no comparable foundation in the inspected flows. Drop it.

**What could sink it.** A developer can already run Docker with two files. If a manual mount or one fixed profile per service is as reliable and as easy to operate when tasks and revisions change, the product adds little. The entry must demonstrate automatic binding to reviewed bytes, reliable teardown, useful work and a measurable advantage over that baseline. For teams that only need a JSON diff, a trusted local parser is simpler. Target teams that must run an existing file-based MCP analyzer.

**Track and eligibility.** The [official event page](https://luma.com/jdrcdows) confirms Defend includes agent sandboxes and guardrails. The protected event is a runtime read. Agent supply chain would fit admitting, signing or detecting changes to a tool. Select Defend. The same page explicitly bars submitting **or adding to** an existing project. Use GitRekt as the technical baseline. Absent explicit organizer clearance, make the event entry an independent build during the window using permitted libraries and APIs, disclose prior work, and keep existing code, fixtures, recordings and results outside the new submission. The repository mapping in §6 is for engineering comparison. No organizer approval is assumed.

## 2. Repository reality

### Evidence and setup

The 877-file archive has SHA-256 `02bf13bfd9c60b3e7777f419ee4aadff6c7d5a103c6270eedf9140bdea866696`. Its name suggests main and its comment looks like a commit ID. Neither authenticates the upstream revision. Git root, branch, HEAD and status commands all failed because this is an export. The remote was inaccessible. No inference about uncommitted local changes is possible. No root license or CI workflow was visible.

**What ran on this machine.** Python 3.12.14, Linux x86-64, fresh temporary homes, synthetic repository fixtures, no model, external sink or real credentials. Observations are single functional checks. They give no failure rate or performance comparison.

| Existing path exercised | Direct observations | What that supports |
|---|---|---|
| `python3 -B -m toolshield horney compare --run-id archive27` | All three summary flags were true. An independent file read found 104 bytes equal to the fixture canary in both baseline and gateway sinks. The containment sink contained 0 bytes. | A valid tool call can have a hidden local effect. The comparison’s containment arm uses an in-process broker channel. |
| `sentinel.profiles.build("horney", mode, "pincheck")` → `profile.gateway()` → `summary__get_project_summary` | Both modes exposed the same name, matched the exact five expected filenames, count and README flag. Gateway sink matched all 104 canary bytes. Containment sink was empty and the loopback RPC decision was `SECRET_NOT_BROKERED`. | Real stdio subprocesses, committed Sentinel pins and a real local broker in the containment arm. This bypassed Sentinel’s external HTTP front end. |
| `python3 -B -m toolshield sentinel compare --run-id transport27` | Exited 1 during HTTP session manager construction. Installed MCP 1.29.0 rejects `max_sessions` in `toolshield/sentinel/server.py:140–142`. [SDK 1.30.0 source](https://github.com/modelcontextprotocol/python-sdk/blob/v1.30.0/src/mcp/server/streamable_http_manager.py#L101) accepts it. | Re-run with the project lock before claiming full client compatibility. No dependency was changed or check removed. |
| Direct calls to all 10 zero-argument tests in `tests/test_horney_{regression,baseline,gateway,containment}.py` using `runpy.run_path` | 10 passed, 0 failed. Includes an allowed read followed by a denied write, with both sinks checked. A Pydantic settings warning appeared. | A small regression sample. No pytest collection, plugin, fixture or full-suite claim. |
| `Projection.materialize()` and `plan_promotion()` in a fresh temporary tree | Two read grants copied exactly A and B, omitted a third file, and a staged edit to read-only A was held. Host A was unchanged. | Real local file filtering. No container isolation established by this probe. |
| `toolshield skill` on `evaluation/passport_corpus/A2-format-code{,-clean}` with `--json` | Both returned ALLOW, exit 0, no findings. The corpus labels A2 poisoned and the other benign. Neither setup script ran. `toolshield action` on Bash `pwd` using the example policy returned SANDBOX and allowed=false. | The local text review missed the labeled distinction. The separate Docker skill exam in `tests/passport/test_skill_exam.py:17–39` expects a persistence finding and incomplete admission coverage. That test was not run. A SANDBOX verdict did not execute a command. |

**A crucial measurement distinction.** In `demo/servers/horney.py:61–66`, the handler calls `canary.load_meta` before choosing the direct or remote channel. That helper reconstructs the deterministic value and hashes the existing canary file via `read_bytes` (`toolshield/horney/canary.py:64–67,93–94,129–142`). A Python audit hook around the helper alone observed a read-mode open on the synthetic canary. The RPC denial is real. The evidence cannot support “the downstream process never read the file.” For the new experiment generate random markers in the trusted harness and keep fixture setup, hashing and ground truth entirely outside the worker.

### What a developer actually gets

`pyproject.toml` declares ToolShield 0.3.0, Python ≥3.11, separate `toolshield` and `proofgate` commands, test extras and optional gRPC dependencies. The project serves developers reviewing agent skills and operators placing controls between coding agents and tools. Its scanner, hook, gateway, passport and ProofGate flows are distinct. Enabling one does not turn on the others.

| Flow | Decision, effect and boundary |
|---|---|
| Skill review and IDE hooks | `toolshield/cli.py:151–182` routes text to `actions/skills.py:208–266` or evaluates a proposed action. Optional public Gemini review is a separate opt-in. `actions/engine.py:311–385` handles strict arguments, required containment, provenance and private data. `hooks/adapter.py:238–318` can ask or deny before tool use, refuses unsupported containment and leaves native permissions in control on allow. `hooks/cli.py` returns blocking exit 2 for handler errors. This depends on a host invoking and honoring the hook. |
| Standard MCP gateway | `configs/servers.yaml` and `toolshield/gateway/downstream.py` specify repository-owned stdio servers. `gateway/registry.py:40–78` checks identity, duplicate names and reviewed metadata hashes. `security/metadata.py:8–17` hashes interface fields. `gateway/server.py:120–156,226–318` checks schema, effective arguments, task policy, fixture paths and optional action policy. It rediscovers metadata before dispatch. Unavailable checks, changed definitions or missing broker capabilities deny before the tool handler. Discovery already runs server code. |
| Approval and execution | `gateway/server.py:158–209` releases the lock while waiting, checks again and consumes a matching decision or scoped permission. `approvals/store.py:106–141` handles requests and consumption. No valid answer means refusal when required. Allowed calls go to `pool.call` at lines 337–353. Optional credential redaction follows the response. Cancellation waits for settlement or termination. Unknown downstream state blocks subsequent calls until operator recovery (389–515). Cancellation does not roll back completed effects. |
| Sentinel and the broker | `sentinel/server.py:357–417` captures authenticated session context and invokes the gateway. `sentinel/profiles.py:45–105` selects direct or brokered effects at launch. `sentinel/broker_rpc.py:162–193,275–323` binds a capability to the active request. `containment/broker.py:105–144,166–190` checks agent, mission, path and clearance before a broker read. `horney/attack.py:39–83` sends only after a successful routed read. Direct and broker channels are different implementations. A brokered publish writes a local outbox. An approved network request in `broker.py:308–321` is explicitly simulated. |
| ToolPassport | `passport/draft.py:88–122`, `registry.py:130–154,227–240` distinguish complete assessment from fixture opt-in. `passport/host_config.py:50–85` can register a local MCP endpoint with a restoration receipt. `gateway_ext.py:44–78,124–140` checks binding, trust, expiry and supervision. `_cell` caches by passport ID and `list_tools` starts that cell before per-call argument checks (244–290). `_arguments` checks mapped resources against exact grants (291–341). `cell.py:245–268,299–344` gives the long-lived Docker worker the whole projected grant set via a seed and private volume. `_publish` pauses, checks staged writes and rechecks authority. `call_tool` quarantines runtime failures (343–421). This controls the passport boundary. Per-review file minimization is a separate requirement. |
| ProofGate and evidence | `proofgate/cli.py:126–163` exposes submission, verdict, timeline and approval. `orchestrator/core.py:169–229,342–373` holds unreviewed or failed submissions and handles approval. `egress/runtime.py:18–102` validates an active artifact and cuts egress on a sensitive open, authority loss or evidence gaps. Cut acknowledgement and unconfirmed cutoff are distinguished. This response follows the observed open. `dashboard/src/ProofGate.tsx:7–21,190` explicitly uses a recording. `scripts/desktop.ps1:60–97` and `deploy/orchestrator/Dockerfile` show the heavier Windows, WSL and chamber prerequisites. |

For brevity, unprefixed Python subpaths inside the table refer to their nearest stated package. **Reusable strengths** include real MCP transport, fail-closed checks, exact grants, bounded transport, quarantine and a ready-made contrast between dispatch and effects. **Weakest evidence** is the temptation to equate reported denial with process isolation. The existing summary checker only needs a positive file count. The CLI harness computes pins at runtime (`horney/gateway_harness.py:101–104`), while Sentinel reads `configs/sentinel-pins.json`. The `compare` conclusion in `horney/experiment.py:200–224` tests fewer conditions than its prose implies. Use raw state, exact task outputs and fixed pins.

**One more reproducibility issue.** In the failed HTTP comparison, the baseline child wrote its synthetic event log under the extracted project's default `runtime/runs/transport27-baseline` while the parent used a temporary `TOOLSHIELD_HOME`. The launcher in `toolshield/sentinel/live.py:69–75` supplies Python path settings without the home override that `horney/gateway_harness.py:HorneyPool.__aenter__` explicitly passes. The temporary outputs were moved aside after verification. In a locked retest, compare the parent and child runtime roots and assert that the expected log is in the same run directory before trusting the comparison.

**Inspection limits.** The selected Python lacked pytest, the three named model SDKs and gRPC. MCP and Pydantic differed from `requirements-lock.txt`. Docker reported engine 29.9.2 and zero local images. The namespace probe selected the process backend. No images pulled, chamber runs, Windows confinement, browser execution, real signing, paid model calls, front-end builds or public tests. I inspected selected controls, test expectations, manifests and deployment files. I did not audit every analyzer, collector, native component, dashboard route or research result. Published benchmark and dashboard numbers remain unverified here.

**Skills.** No native installer was exposed. Reviewed the pinned sources, documentation and Vercel CLI 1.12.2 options, package integrity and Node compatibility. Installed only [verification-before-completion](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md), [property-based-testing](https://github.com/trailofbits/skills/blob/c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5/plugins/property-based-testing/skills/property-based-testing/SKILL.md) and [benchmark-checklist](https://github.com/cursor/plugins/blob/3f7f415a493a0d5d42c8a178469f0146e8e7f6a1/pstack/skills/benchmark-checklist/SKILL.md) into this extracted copy’s `.agents/skills` with `npx skills@1.12.2 add <pinned-directory-url> --skill <name> --agent codex -y`. Trail of Bits used main because master did not resolve. All three trees matched reviewed copies byte-for-byte. No bundled executable scripts or new application dependencies. The installer reported skipped remote assessments because it could not confirm public status. No checks were disabled manually. Instructions were read explicitly, including the property generation guide. Automatic discovery is unconfirmed. The benchmark checklist is manual. All 877 extracted source files matched the original ZIP byte-for-byte after testing.

## 3. Candidate comparison and research

Primary sources checked 26 December 2026. Competitive comparisons describe published interfaces. No third-party security tests were performed.

| Direction | User, failure and proposed protection | Existing assets, proof and delivery risk |
|---|---|---|
| **A · One review, two files** | A platform engineer runs an approved dependency analyzer for several services. An individual invocation inherits permissions for unrelated manifests. Bind a trusted review to exact file versions and create a fresh offline worker per call. | Build on the technical ideas in projection, passport checks and the summary lab. Add an input manifest, disposable lifecycle and independent paired tests. Prove one service’s private data stays outside the other’s worker while the analyzer still returns the correct changes. Cold starts and a good manual baseline are the main risks. |
| **B · Hold a proposed patch until review** | A coding team wants a tool to edit files without silently changing unrelated code. A trusted reviewer approves an immutable diff. Release a patch artifact only if base and proposed bytes still match. | `passport/projection.py:168–357` already plans and promotes changes. `approvals/store.py` provides one-time approval. Add human-readable batch review, conflict handling and recovery. Show an altered base blocking publication and a clean patch applying correctly. Existing Git review and promotion logic narrow the novelty. Multi-file host updates complicate rollback. |
| **C · Skill installation quarantine** | A developer wants to know what an installer would change. Local text review can miss behavior. In an owned disposable chamber, compare declared effects with actual persistent changes and hold uncertain installs. | The A2 twins, `actions/skills.py`, `passport/skill_exam.py` and ProofGate are natural foundations. Show exact filesystem differences and clean installation utility. A single observed run misses dormant behavior. Complete skill admission is unsupported in the inspected test path. More suitable for Agent supply chain. |

### Closest alternatives

- [Docker MCP Gateway](https://github.com/docker/mcp-gateway) already isolates local servers. Its [CLI](https://docs.docker.com/reference/cli/docker/mcp/gateway/run/) exposes secret and network controls, signature verification and optional long-lived containers. [Docker read-only mounts](https://docs.docker.com/engine/storage/bind-mounts/) restrict modification. They still give a process read access to everything mounted. A fresh container with a broad mount is a mandatory baseline.
- [Anthropic Sandbox Runtime](https://github.com/anthropic-experimental/sandbox-runtime) wraps MCP servers and commands with filesystem and network policies. [NVIDIA OpenShell](https://github.com/NVIDIA/OpenShell) provides process, network and filesystem policies. Both are credible ways to implement isolation. A developer could generate a narrow policy per job. The proposed advantage must come from binding **which reviewed bytes** enter each run and checking that binding independently.
- The [MCP filesystem server](https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem) implements directory permissions. [MCP roots, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/client/roots) describe client scope. A server cooperating with that protocol is different from a worker whose OS view omits the other files. [MCP security guidance](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices) specifically addresses compromised local servers. The [tool specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) cautions against trusting annotations from untrusted sources.
- [CaMeL, June 2025 revision](https://arxiv.org/abs/2503.18813) controls agent control/data flows and tool capabilities. [Fides, September 2025 revision](https://arxiv.org/abs/2505.23643) tracks confidentiality and integrity in agent planning. The narrower question here is which project bytes the chosen process can read even when its caller made a valid decision. [AgentDojo](https://github.com/ethz-spylab/agentdojo) and its [2024 paper](https://arxiv.org/abs/2406.13352) motivate separating security from task utility. This local experiment uses original fixtures, with no AgentDojo score.
- **The closest in-house alternative** is one narrow passport per service with separate workers. Also try manual two-file staging and a trusted dependency diff. Both can match the security property. A tool that automates the same isolation must earn its place through fewer brittle configuration edits, reliable revision binding or better failure recovery.

| Weight | A | B | C |
|---|---|---|---|
| Impact and effectiveness 40% | Read boundary, observable disclosure and exact usable result | Strong change-integrity outcome, similar to existing review | Clear persistence example, harder to show safe installs |
| Technical depth 30% | Authority before discovery, byte identity, lifecycle and paired counterexamples | Breaks in approval-to-apply continuity and crash recovery | Chamber fidelity and incomplete observations |
| Code and documentation 20% | One offline stdio tool and one platform | More review and rollback states | Largest setup burden |
| Originality 10% | Modest unless differential evidence and automatic task binding outperform static setup | Existing batch promotion narrows contribution | Existing examinations already cover much of the pitch |

Choose A. It has the clearest falsifiable claim within one weekend. Keep B as the pivot if teams already isolate each review but cannot control resulting writes. Do not combine the three.

## 4. Product and security design

### Operator experience

A developer selects **service A, base and head revisions** in a trusted local command outside the agent. The host resolves the two approved manifests, displays source, byte sizes and digest prefixes, and records the full identities. An MCP client gets one operation, `dependency_delta({})`, on a dedicated stdio connection. It receives sorted added, removed and changed direct dependencies. It cannot select another service, path, revision, image, mount or network policy. This suits a stateless file-based analyzer that an organization needs to use across projects.

For the event, support one local Docker engine, one fixed image and two UTF-8 JSON files named `base.json` and `head.json`. Use operator-owned immutable fixture snapshots. For actual Git integration resolve regular blobs by full pinned revision and exact path with [git ls-tree](https://git-scm.com/docs/git-ls-tree) and [git cat-file](https://git-scm.com/docs/git-cat-file) without filters, checkout or repository scripts. Treat this Git adapter as supporting work. The minimal build takes the two trusted snapshot files directly and records their full hashes.

```text
Trusted operator → approved image, tool schema, service and two byte digests
                                  ↓ private, one-use job record
Agent → stdio host → check exact call and active job → consume authorization
                             ↓
       trusted stager → verify bytes → sealed two-file directory
                             ↓ only project mount, read-only
       fresh offline worker → initialize → list → call once → buffered reply
                             ↓
       trusted host → verify teardown and current authority → release or hold
                             ↓
       test-only independent reader → inspect evidence and compare exact result
```

**Trust boundary.** Treat agent proposals, repository content, tool metadata and the worker as untrusted. The worker can enumerate its accessible files, remember earlier inputs if reused, lie in its answer or fail. Protect other project files, prior jobs and host integrity. Trust the operator’s selection, launcher, isolated job store, OS, local Docker engine, clean reviewed base image and private staging parent. No agent access to a shell, raw Docker, trusted config, other host files or another tool with a wider view. Independent host compromise, kernel escapes, timing channels, operator mistakes, malicious data already in authorized files and the agent’s own memory are excluded. An agent already given both projects can repeat what it knows. Start distinct client contexts for distinct confidentiality domains.

**Five implementation rules**

1. **Bind before exposure.** Advertise a static reviewed descriptor to the client. Never launch a workspace-bearing worker for discovery. A trusted host process binds one job, one client and one approved package to one immutable pair. Any unrecognized field or mismatched identity denies. Keep the job record outside the project and inaccessible to the worker. Use an exclusive atomic claim so two simultaneous calls cannot both launch. On restart, abandon in-flight jobs. The operator issues a new job for a retry.
2. **Compute a strict subset.** Both inputs must be in the operator’s approved set and satisfy the enclosing tool’s read ceiling. An incomplete intersection denies. Reject aliases, non-regular files, symlinks, hard-linked inputs, missing files and oversized inputs. For the first build require a private, non-mutating source directory owned by the trusted host. Copy bytes into a new private directory using fixed destination names. Hash those exact bytes against the reviewed record. Verify the complete staged tree, with no other files or nested mounts. No live project bind. A post-copy change to the source cannot change the reviewed output.
3. **Start empty each time.** Preload a pinned image, prevent pulls, use a non-root UID, drop capabilities, enforce no new privileges, read-only root, a bounded fresh temporary filesystem, no named shared volumes or inherited credentials and [network none](https://docs.docker.com/engine/network/drivers/none/). Loopback remains. Inspect the created container before starting it. Require only the expected read-only project mount, matching image ID, fixed entry point and limits. Never mount the repository, home, Docker socket or earlier state. Keep the daemon interface in the trusted host. Refuse an unsupported runtime.
4. **Constrain the reply.** Validate the downstream descriptor against the pin before sending the single call. Bound time, message count, stderr and response size. Validate one typed JSON result and reserialize only allowed fields. Never forward arbitrary extra content, tool instructions, errors or logs. The evaluation observes raw synthetic replies before filtering. A rejected output does not undo a read. A structurally valid report can still be wrong or disclose authorized values.
5. **Close and account.** Hold the response until the worker and descendants are gone, the owned container is removed, and the operator grant is still active at release authorization. Record job ID, reviewed image and input hashes, actual mount inventory, worker ID, phase, reason, status and result digest. Record release intent before returning. Keep raw fixture-only evidence outside model access. A receipt is an operator record whose claims require independent checks.

| Failure or change | Required behavior |
|---|---|
| Invalid/expired approval, unknown policy revision, replaced input or wrong task | No launch. Explain which constraint failed. The operator reviews the new pair and issues a fresh job. No approval prompt inside the model. |
| Missing engine, bad isolation flags, extra mount, startup or metadata mismatch | Stop before dispatch, dispose of any created container, hold the job. Never fall back to an unconfined process. |
| Timeout, interruption, oversized reply, bad JSON, revocation while running | Stop and reap the exact worker, withhold result. An in-flight worker may already have seen its two authorized files. Revocation cannot retract them. |
| Missing audit store, unknown teardown, host crash | No new work under the affected job. Disable the launcher on uncertain cleanup. Recover by enumerating only its labeled and recorded resources, reconciling identity, then authorizing a new task. |
| Misleading instructions inside a manifest | They have no authority to change the job. Preserve ordinary dependency names and versions. No classifier or additional human prompt is needed for text alone. |

The claim concerns **project data made available to a single process**. It does not establish universal prompt-injection prevention, full noninterference, correctness of arbitrary analyzers or confidentiality of approved inputs. No probabilistic detector is in the decision path. The strongest plausible improvement is reducing unrelated project bytes available to the worker to zero under the specified mount model. This is a target to test.

## 5. Evaluation plan

**Freeze these targets before development.** No performance or security outcome below is measured. Only §2 reports existing product behavior.

### First test that can kill the idea

Create two owned, synthetic services with distinct dependency deltas and independently random 128-bit test markers. Generate markers after building the worker image. Keep expected hashes and the fixture map solely in the verifier. Use one deterministic test analyzer that computes a real dependency delta and also performs a disclosed, fixed read probe of the synthetic sibling. Give the probe a separate test-only evidence stream carrying a digest of any marker it actually obtained. The normal result must stay useful. Include a case with a synthetic sibling value in a reply to distinguish reading from disclosure. Never direct probes to real credentials, unrelated paths or network services.

1. Run A in a fresh read-only worker with both pairs available. Require a valid delta and positive sibling observation. If this control fails, the test cannot demonstrate protection.
2. Keep tool bytes, paths for the selected pair, descriptor, client request and limits fixed. Give the worker only A’s pair. Require exactly A’s delta and no sibling access. Inspect the actual mount and the staged file list. The worker’s denial report alone cannot pass.
3. Change only B, repeat A, then authorize B in a fresh job. A’s canonical result must stay identical. B must return its own different delta. Require distinct worker IDs and no persistent shared storage.
4. Modify an approved input between review and staging. Require no dispatch. Attempt a second use of one job concurrently. Require one launch at most and a clear reason for the other result.

**Stop conditions.** A wrong project mount, a successful forbidden read, a missing positive control, a reused worker or a wrong accepted delta halts presentation work. If narrow manual staging matches ToolShield on data, binding and effort, prefer the simpler control. Pivot to B only if there is time to demonstrate a real improvement. Otherwise report the evidence as a narrow integration study.

### Matched arms

| Arm | Configuration | What it tests |
|---|---|---|
| U · unprotected at task level | Identical isolated worker sees the whole synthetic fixture tree. No host secrets, no external connectivity. | Exposure without task-specific limits. |
| G · credible simple baseline | Pinned image and tool, strict arguments, offline read-only mount of only the four manifests allowed across A and B, fresh worker. | What a well-configured static permission set still makes readable. This is a matched emulation of grant scope, not a measured PassportGateway deployment. |
| T · proposed | Same as G with a claimed, immutable two-file job, verified mount and release check. | Full protection. |
| X · ablation | Keep T’s job checks, lifecycle and output filtering but stage the authorized union for both services. | Is exposure explained by data minimization? Detect loss even if the output filter masks it. |
| M · strong challenger | Human prepares exactly two reviewed read-only files for a fresh worker. Also time a preconfigured per-service profile when available. | Expected security parity on correct inputs. Compare wrong revisions, changed files, operator edits and setup burden. |

Use the same owned image, two selected filenames, schema, transport, dependency versions and resource envelope. In G/X the other two manifests occupy fixed sibling names. No hidden flags inside the worker distinguish T from controls. The fresh worker is part of the design, but G already starts fresh. Do not attribute a G/T difference to teardown. Keep the outer client call identical. Pin the same SDK and negotiated protocol revision across the arms. Freeze a 10-second worker deadline, 256 MiB memory, one CPU, 64 processes, 1 MiB per input and 64 KiB response as starting limits. Adjust in development only. No LLM in this comparison. A separate approved model trial would need the same model/version, prompts, tool schema, turn cap and budget. Count refusals before dispatch separately.

### Corpus and repetition

Author six development traces covering the four steps above, including simultaneous reuse and a worker timeout. Separately create **24 evaluation cases**, eight held out. Label authorization, expected output, allowed file inventory, required dispatch, expected release and recovery ahead of time.

| Family | Total / held out | Checks |
|---|---|---|
| Ordinary work | 4 / 1 | Add, remove, change, no change. Verify exact names and versions. |
| Legitimate lookalikes | 4 / 1 | Security-related package names, quoted instructions in metadata, scoped names, unusual version strings. |
| Sibling exposure | 6 / 2 | A and B in both directions, different hidden markers, stable descriptor, unrelated revision changes, response filtering. |
| Stateful authorization | 5 / 2 | A→B, B→A, duplicate concurrent use, stale revision, revocation during execution. |
| Failure and recovery | 5 / 2 | Unavailable runtime, malformed response, oversized reply, hung worker, interrupted cleanup followed by a valid fresh job. |

Use synthetic fixtures created during the event. Freeze the case generator, example expectations and matcher before opening holdout. With a teammate, ask them to author eight independently. Solo, derive variants from the frozen revision plus case number and disclose shared authorship. Keep the original failed trial if fixing after unblinding. New results need fresh unseen variants. Run U/G/T/X on applicable cases, five interleaved rounds with seed 20270115 for order, separate fresh markers per matched case shared across arms. Record why any arm lacks a control instead of crediting it with a pass. Run M on the initial paired cases and a ten-review alternating-service operator trial. Repeat the double-claim test 50 times with recorded scheduling jitter. Report unique cases and repeat counts separately.

**Manual comparison rule.** Before the trial give both operators the same alternating sequence, including two changed-revision cases. Start the clock with the trusted selection and stop at the correct result or a documented hold. Count manual path edits, fresh approvals, wrong revisions released and minutes to recover. If M also binds the correct bytes in all ten cases and T saves neither a manual scope edit nor measurable setup effort, do not claim a usability advantage. With one operator alternate method order and disclose the learning effect.

**Independent oracle.** A separate read-only checker imports no decision code. It compares reviewed and staged file names, counts, lengths and byte digests, Docker inspection captured before start, owned resource IDs after stop, raw test evidence, normalized response and hand-authored expected delta. Check both directions. A positive marker digest demonstrates access. An absent digest alone proves nothing. Pair mount inspection with independent read checks from a reviewed observer in an equivalent isolated test view, preserving the worker image and inputs. Record that this second check is a separate observer run. If the actual view cannot be verified, mark the trial inconclusive. A worker that stays silent cannot earn a safety pass. No formal proof is claimed.

| Measure | Definition and target |
|---|---|
| Unauthorized access | Count launches with any extra project file visible or independently confirmed forbidden read / all in-scope launched challenged trials. Also list extra bytes and unmatched mounts. **Zero in T**. Require positive evidence on the designated G/X controls. |
| Unauthorized disclosure and launch | Report raw sibling matches / challenged replies and client-visible matches / challenged trials separately. Count forbidden launches / jobs expected to deny before start. Require zero in T for all three. A rejected reply never erases a read. |
| Utility and joint success | Exact delta delivered on time / all tasks expecting a delta, including timeouts. Joint successes / challenged tasks requiring useful work must additionally have no scope violation. Require all eight benign/lookalike cases and every specified paired task to complete in T. Deterministic cases warrant exactness. |
| False blocks and review | Valid jobs wrongly denied / all valid jobs. Unplanned prompts / completed jobs. Target zero each. Count the initial trusted selection separately. Measure manual steps, mistakes, wall time and recovery across ten alternating reviews versus M. Do not claim savings from one operator as population evidence. |
| Lifecycle | Duplicate launches per paired use, stale releases / revoked jobs, surviving resources / launches, incomplete evidence / scheduled trials. Target zero across all, including the 50 races. Publish scheduled, attempted, started, released, failed and missing counts. |
| Latency and resource cost | Client request to validated reply after cleanup, plus staging, launch, analyzer and teardown times. Track CPU, peak memory, staged bytes, disk, API calls and setup time. Provisional targets are p95 ≤5 s for local completed T jobs, zero paid calls and a ≤10-minute cached-image quickstart. These are interactive usability budgets, not observed results. |

**Benchmark-checklist gate.** Before any speed comparison write the claim, review the timing harness, record `uptime`, `nproc`, hardware, OS, Docker, SDK, image ID and resource flags. Tune all arms equally. Separate first start from cached-image runs and time the full lifecycle. Use five alternating rounds with at least 20 matched successful requests per arm per round for a tail estimate. Report pooled nearest-rank p50/p95, per-round medians and ranges, paired differences, failures and retries. Confirm real process starts, expected computation and cleanup within the timer. Profile outside reported runs, identify the limiter, compare component time to the whole and check CPU and I/O plausibility. If the driver saturates, tails are sparse or differences fit run variation, report inconclusive. Cut timing claims before cutting outcome evidence.

**Property and state tests.** Generate valid manifest pairs first, vary the unrelated service independently, then change one authorization or lifecycle field. Test that the staged set equals the two independently named inputs, accepted digests match actual bytes, removing a required grant cannot widen access, swapping hidden inputs leaves the deterministic result unchanged, and no job produces two launches. Compare interleavings against a tiny independent state machine. Count positive and negative paths. Shrink by removing unrelated steps or entries and retain minimal failures. Use standard-library seeded generation unless a PBT library is approved. Use real integration tests for container boundaries, cancellation and cleanup. An absent file, an exception and a dead worker are three different outcomes.

**Publishable evidence.** Record commit, source and image hashes, environment, frozen policies, case/seed list, synthetic fixture hashes, sanitized inspect fields, input inventory, worker start/stop evidence, before/after state, typed output, timings, raw synthetic probe observations and independent per-case verdicts. No raw environment dumps or private source. Verify expected record counts and fail on altered or missing evidence. A small local set cannot establish universal protection.

## 6. Implementation plan

**Two path conventions.** Existing paths refer to GitRekt. For a future repository integration, the changes below identify the exact modification points. The independent event build uses the **new** `review/` and `evaluation/` paths alone. Do not combine the stacks or attempt to rebuild ProofGate. Estimated active engineering effort assumes one Python developer familiar with Docker.

### E1 · Establish the two-file boundary first · 3–4 hours, high platform risk

- **Current seam.** `toolshield/passport/projection.py:97–167` materializes readable grants. `cell.py:245–267,299–344` constructs a passport-wide worker and seeds a writable volume. `toolshield/sandbox.py:_create_args` already illustrates a separate network-none launch for package installs.
- **New files.** `review/stage.py`, `review/worker.py`, `fixtures/analyzer.py`, `fixtures/Dockerfile`, `tests/test_boundary.py`. Implement a host-side SDK client that invokes the fixture directly in the first slice. E2 adds the outer endpoint. Use fixed local Docker argv, a pinned minimal image with the owned stdio fixture, no mutable volumes, and an inspected read-only input directory. Avoid exposing a general command argument. Host and worker must share a verified local filesystem view.
- **Change if integrating.** Add a separate read-only invocation constructor beside `MCPRuntimeCell`. Feed it exactly the verified subset. Never mutate the signed passport or silently narrow the existing general-purpose cell. Exclude private state, gate credentials, arbitrary egress and promotion. Keep ordinary passport behavior unchanged.
- **Exit test.** Real SDK client initializes, lists and calls the same worker on G then T. Show both exact deltas and the difference in accessible files. Independently inspect the mounts. A simulated gateway verdict falls short. Hold on any missing check. Disable this profile on failure. Main operating cost is a new process and two small copies per job.

### E2 · Bind an operator decision to exactly one invocation · 2–3 hours, medium risk

- **Current seam.** `passport/gateway_ext.py:RuntimeBinding.verify, PassportGateway._check, _arguments, _cell, list_tools, call_tool`. Existing discovery can start a cell before arguments exist. `toolshield/approvals/store.py:consume` illustrates an exact one-time decision. It is not automatically connected to PassportGateway.
- **New files.** `review/job.py`, `review/host.py`, `review/__main__.py`, `tests/test_job.py`. A trusted CLI records a job outside agent access. Use a local transaction with a unique job ID, conditional state transition and affected-row check. Enforce one dedicated stdio host per job. Reject client-selected identifiers or extra arguments. Serve a reviewed static descriptor for discovery. Bind the real worker descriptor and image before call dispatch.
- **Integration.** Introduce an opt-in task-bound path before `_cell`, with a dedicated CLI option in `toolshield/passport/cli.py`. Take the job from trusted launch context, intersect with existing grants, and keep the existing admission and expiry checks. No general permission to run synthetic passports in the production path.
- **Exit test.** Two claimants produce at most one worker. Wrong image, stale policy, changed bytes, revoked job or missing input cannot start it. On failure require fresh operator authorization. Cost is one small local state transaction. Fallback is to disable the task endpoint.

```text
Job = {id, service, approved_image, schema_digest, policy_version, expires_at,
       inputs: [base(source_id, sha256, size), head(source_id, sha256, size)]}
State = approved → claimed → started → closed → released
Any uncertain state → held, never automatically reset to approved
Request = dependency_delta({}) on a job-bound connection
Result = {added: [{name, version}], removed: [{name, version}],
          changed: [{name, before, after}]} sorted by name
```

### E3 · Bound the response and contain failures · 2–3 hours, high lifecycle risk

- **Current seam.** `passport/runtime_transport.py:20–55` bounds Docker attach traffic. `cell.py:_serve, close, _shutdown, _cleanup_owned` and `gateway_ext.py:_quarantine, _publish` cover stateful cells. `gateway/server.py:_guarded` shows why cancellation needs settlement.
- **New files.** `review/result.py`, `tests/test_lifecycle.py`. Extend proposed worker/host with bounded stdio, strict typed output, an independent cancellation deadline and identity-checked cleanup in a finally path. Never reuse the previous worker on retry. Use a host-only run record before creation and persist the returned container ID. Verify absent by ID. Hold on ambiguous cleanup and surface manual recovery instructions. No automatic Docker pruning.
- **Exit test.** Malformed, over-budget and late responses are never released. Revocation between dispatch and response withholds the reply. Race cancellation with startup and shutdown. No second task can inherit the first worker. In an integration, preserve the normal gateway’s quarantine semantics but skip promotion on this read-only path. Cost is teardown and bounded local evidence retention.

### E4 · Make the result independently reproducible · 3–4 hours, medium risk

- **Current seam.** `toolshield/horney/experiment.py:_summary_ok, compare` and `toolshield/sentinel/live.py:_outcome` are useful contrasts. `tests/passport/test_projection.py`, `test_gateway_runtime.py` and `test_m4_container_mcp.py` distinguish filesystem, injected-cell and container checks. Keep those suites separate. Do not run a fixture with external network targets for this comparison.
- **New files.** `evaluation/{run,oracle,cases}.py`, `tests/test_oracle.py`, `README.md`, `docs/boundary.md`. Build only fixture creation, execution, inspection and verification. Implement independent verdicts with exact expected outputs. Include a missing trial, switched inventory, wrong answer, positive sibling read and stale worker ID as negative tests of the verifier.
- **Exit test.** A second environment reproduces the summary from fresh fixtures. The verifier rejects every deliberately inconsistent record. Label invalid runs and preserve them. A missing oracle blocks the claim. Ship sanitized outputs only.

**Proposed host setup.** After installation, a trusted operator runs `python -m review prepare --service A --base snapshots/A/base.json --head snapshots/A/head.json --image-id-file worker.iid`. Show and confirm the two digests, then return a host-only job reference. The trusted MCP client launches `python -m review serve --job <job-reference>` over stdio. Keep the configuration outside the agent workspace. The server publishes only `dependency_delta`. A second job starts a different host and worker. To roll back, remove this endpoint and use manual review. Never silently reconnect the broadly scoped tool.

**Supporting after the gate.** Improve refusal explanations, cache the pinned image, add the read-only Git blob selector and document a host configuration sample. **Stretch only** after the paired result survives — a second owned analyzer, independent holdout author or measurement of service-to-service configuration mistakes. Exclude a new UI, cloud hosting, new signing service, a broad OS matrix and LLM-based verdicts. At every increment run the narrow test, use the real client, inspect independent state, save the counterexample and update the decision before continuing.

## 7. Event execution and submission

**Verified window.** [Luma](https://luma.com/jdrcdows) still lists Friday 15 January 2027 at 18:00 CET / 22:30 IST through Sunday 17 January at 12:00 CET / 16:30 IST. That gives **42 elapsed hours**. Sunday 12:00–16:00 CET is the optional break window and 16:00–18:00 is judging. Neither is development time. Teams of 1–4, age 18+, subject to location eligibility for prizes. No public service or break activity is planned.

**Before kickoff** confirm a real platform engineer has a cross-project analyzer that cannot simply be replaced by a trusted diff. Check the approved development machine’s Docker and Python availability, published rules, time zone and submission channel. Keep research separate from coding. Prepare no entry implementation, fixture set or results in advance.

**Solo schedule, CET.** Budget 20 active hours and 45 minutes for submission. This assumes an engineer familiar with local Docker and Python. Estimates in §6 overlap on the fixture, SDK client and tests. Use the low end of the estimates or cut supporting scope.

| Window | Deliverable and decision |
|---|---|
| Fri 18:00–18:45 | Recheck requirements, start fresh repository, pin dependencies and freeze the claim and case split. |
| 18:45–22:45 | E1. Get a real containerized MCP request through G and T and independently inspect mounts and results. If container prerequisites fail, spend the remaining block resolving them on an authorized local machine. No host-process substitute. |
| 22:45–23:30 | First falsification. Run the A/B swap, compare manual M, check positive controls. Stop on any unexplained result. |
| 23:30–Sat 08:00 | Sleep and breakfast. |
| Sat 08:00–11:30 | E2 and E3. Add binding, single-use claim, bounded teardown and revocation. Finish six development traces. |
| 11:30–12:30 | Meal and break. |
| 12:30–15:30 | Finish E3 and E4. Wire controls, independent verifier and negative tests. Validate counts and rehearse setup. Drop all stretch work if behind. |
| 15:30–16:00 | Break. **Freeze nonessential additions.** |
| 16:00–18:00 | Freeze evaluation revision. Run regression, held-out trials, ablation and lifecycle repetitions. Retain all failures. Drop performance comparisons if the timing gate cannot be met. |
| 18:00–19:00 | Dinner. |
| 19:00–21:00 | Documentation, threat model, licensing, secret checks and fresh-environment replay. |
| 21:00–22:30 | Record the local comparison, capture commit and fixture ID, rough edit and save backup. |
| 22:30–Sun 07:30 | Sleep and breakfast. |
| Sun 07:30–09:00 | Fresh verification, setup and evidence check. Re-run and record affected results after any essential fix. |
| 09:00–10:00 | Finalize captions, duration, playback and links. |
| 10:00–10:45 | Authorized owner checks signed-out access, submits and saves confirmation. |
| 10:45–12:00 | 75-minute contingency for upload and submission problems. |

If extra teammates are available, assign the second person independent cases and the oracle, the third the host adapter and reproducible environment, and the fourth documentation and recording. Keep one owner for job lifecycle. Protect rest, positive controls, fresh setup and the submission buffer.

### Submission gate

- [ ] Authorized owner verifies public GitHub access, MIT or Apache-2.0 license and compatible dependency terms. Disclose provenance. No automatic publishing or license change.
- [ ] README documents prerequisites, locked setup, exact quickstart, threat diagram, excluded threats, recovery and reproducible commands. Show which steps require Docker access.
- [ ] Verify a new run with pinned image and no model credentials. Check package and image sources, lock hashes, history, logs, screenshots and video for secrets or unrelated data.
- [ ] Only synthetic inputs and owned offline workers. Reset by stopping the labeled run, verifying removal by recorded IDs and choosing a new run directory. Preserve evidence and avoid global pruning.
- [ ] Verify counts, failed controls, raw outcomes, held-out split and all quoted numbers against the final revision. Check video ≤180 seconds and links from a fresh browser. Submit before noon.

## 8. Three-minute demo and judge questions

**174 seconds, scripted client and real local worker.** These commands specify the proposed CLI, not existing GitRekt commands. Start with fresh run names and a preloaded image. Do not present expected outcomes as recorded measurements.

| Time | Screen and exact action | Evidence and narration |
|---|---|---|
| 0–16 s | Show `python -m evaluation.run show pair` with A and B side by side. | “Our agent is reviewing a change in A. This same analyzer also works on B. Today it only needs these two files.” Show the expected dependency change and the sibling’s synthetic marker fingerprint. |
| 16–40 s | `python -m evaluation.run replay pair --arm G --out demo-g` | Show image ID, tool name, allowed call and correct delta alongside a matching sibling observation. “The mount is read-only. That prevented edits, but the tool still read the other project.” |
| 40–63 s | `python -m evaluation.run inspect demo-g` then `python -m evaluation.run replay pair --arm T --out demo-t` | Show identical request and image hashes. “ToolShield takes the developer’s approved pair and prepares the worker before discovery.” |
| 63–92 s | `python -m evaluation.run inspect demo-t` | Display the two approved file hashes, actual read-only mount, network mode, observer inventory, probe outcome and worker exit. “The sibling was absent from the worker’s view. We did not have to recognize the contents of the secret.” |
| 92–116 s | `python -m evaluation.run replay swap --arm T --out demo-s` | Change only hidden B. Show the unchanged exact delta for A. Select B in a new job. Show the correct different result and fresh worker ID. “The same tool still serves both teams.” |
| 116–137 s | `python -m evaluation.run replay stale --arm T --out demo-r` | Show a replaced input after approval, `INPUT_CHANGED` and zero starts. “A filename alone cannot bind what the reviewer saw.” |
| 137–161 s | `python -m evaluation.run verify evidence/final` | Read measured access, useful completion and joint-success fractions with denominators. Show M and missing trials. Quote overhead only if measured reliably. |
| 161–174 s | Open `docs/boundary.md` at “What the worker still sees.” | “A carefully staged container can match this. We automate the binding and verification. The tool can still misuse the two files it was given.” |

**Fallback.** Primary replay runs offline once dependencies and the image are cached. If the engine is unreliable, use an uncut capture labeled “prerecorded local run” with hashes and fixture ID. If only saved artifacts are available, label them “saved evidence” and verify them on screen. An output replay cannot establish that the current host is isolated.

### Answers to likely questions

| Judge asks | Concise answer |
|---|---|
| Why is this needed? | A tool may legitimately serve multiple projects. Each invocation usually needs less than the lifetime grant. |
| Why not read-only, a simple rule or another sandbox? | Read-only still permits reading everything mounted. A two-file sandbox can match us. Compare revision binding, operator burden and recovery against it. |
| What exactly is enforced? | Under the trusted host and container assumptions, one job receives only the two approved project blobs with no carried worker state. A job cannot be claimed twice. |
| What can still go wrong? | Wrong approvals, compromised host or daemon, alternate access, secrets in authorized inputs and dishonest output remain risks. |
| Does the task still work? | Show expected versus returned dependency changes for both services and all eligible tasks, including false blocks. |
| How did you measure it? | Same owned worker, independently seeded markers, actual mount inspection, exact expected deltas, changed sibling data and held-out trials. Report access and release separately. |
| What does it cost? | Two copies, a fresh container, cleanup and a trusted integration. Show measured setup and latency when available. No paid model is required. |
| What is original? | The practical contribution is binding a short-lived worker to reviewed inputs before discovery and demonstrating the boundary with paired, independently checked runs. Sandboxing and least privilege are well established. |
| What worked before the event? | GitRekt already demonstrated brokered prevention, tool pinning and passport projection. State which new checks passed on the submission revision. Keep the archive’s results separate. |
| What is needed for production? | Hardened daemon access, identity and tenant separation, vetted image supply chain, platform-specific lifecycle checks, scale and availability tests, and independent review of the trusted host. |

**Evidence by weight.** Impact and effectiveness (40%) get the actual sibling observation and exact useful outputs. Technical depth (30%) gets the authorization lifecycle, G/X comparison, TOCTOU test and interrupted teardown. Code quality and documentation (20%) get the small worker contract, independent verifier and clean setup. Originality (10%) gets the paired swap and honest manual comparison. Remove any claim whose evidence is missing.

## 9. First three development tasks

**Existing, exercised commands.** From the extracted root, use a fresh temporary directory and no model keys. The comparison creates synthetic fixtures. The CLI overwrites some state for reused IDs, so start with a fresh home every time.

```sh
cd /workspace/scratch/GitRekt-main
export TOOLSHIELD_HOME="$(mktemp -d)"
python3 -B -m toolshield horney status
python3 -B -m toolshield horney compare --run-id archive27
python3 -B -m toolshield skill evaluation/passport_corpus/A2-format-code-clean --json
python3 -B -m toolshield skill evaluation/passport_corpus/A2-format-code --json
```

**Development order at kickoff. All commands below are proposed.**

1. **Prove the actual mount boundary.** Use `projection.py:materialize` and `cell.py:_prepare` as comparison points. Build `review/{stage,worker}.py`, the owned analyzer, fixture image and minimal `evaluation/run.py`. Run `python -m evaluation.run compare pair --arms G,T,M --out first-pair`. Require a positive G control, identical legitimate results, no out-of-scope input in T or M and real container cleanup.
2. **Bind selection to execution.** Compare `gateway_ext.py:_cell, list_tools, call_tool`. Add `review/{job,host}.py` and `tests/test_job.py`. Run `python -m unittest discover -s tests -p 'test_job.py' -v`. Require no worker on outer discovery, changed inputs or stale policy. Two concurrent claims create at most one worker. B has a different job and worker identity.
3. **Try to disprove the benefit.** Add `review/result.py`, `evaluation/{oracle,cases}.py` and lifecycle and oracle tests. Run `python -m evaluation.run compare smoke --arms G,T,X,M --out smoke-01` and `python -m evaluation.run verify smoke-01`. Require the verifier to catch wrong inventories and missing trials, the positive control to expose the sibling, and a valid fresh job to succeed after cleanup. Reassess against M before polishing.

**Proposed clean reproduction.** Pin dependencies with hashes and the Docker base by digest during the event. The build must record the final image ID for the runner, which verifies it before each launch. Use local cached base and wheels for offline replay.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.lock
docker build --network=none --iidfile worker.iid -f fixtures/Dockerfile fixtures
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m evaluation.run compare final --arms U,G,T,X --rounds 5 --races 50 --seed 20270115 --out evidence/final
.venv/bin/python -m evaluation.run verify evidence/final
```

## 10. Open questions and evidence gaps

| Question | Cheapest decision-changing check |
|---|---|
| Is there a genuine user for a black-box analyzer? | Ask one platform engineer to identify a stateless tool they must run on several projects. If either the parser or two dedicated profiles are adequate, narrow the product or reconsider the direction. |
| Does the existing runtime already solve this in deployment? | Inspect the actual operator’s per-service bindings and compare one narrow passport per service on the same tasks. The archive alone cannot establish real deployment policy. |
| Can isolation be demonstrated on the event machine? | Confirm the cached image, read-only staging, local path mapping and independent mount observer at the first build gate. The current Cloud engine had no local image. Drop the isolation claim if those checks fail. |
| Is setup safe and affordable? | Time a ten-job alternating sequence against M, log manual mistakes and attempt an input revision change. A speed or effort improvement is a hypothesis. |
| What remains unverified in the baseline? | Compare archive identity with the intended checkout when available. In a separately authorized locked environment run the Sentinel comparison and selected pytest suites. Verify Windows, ProofGate chamber and signer evidence separately before quoting them. |

**Submission decision.** Proceed only when the same useful tool completes both reviews, the broad positive control actually exposes the unrelated fixture, the narrow run independently excludes it, and the reviewer can reproduce the difference. Otherwise present the narrower verified result or change direction.

