# Supervised Local Agent Execution Worker

**Status:** implementation-ready architecture proposal; runtime not implemented or verified  
**Audience:** AI Coding Hub implementers, agent-runtime adapter authors, security reviewers, future implementation agents  
**Purpose:** define how a lead cloud/native agent can delegate bounded implementation work to a replaceable local model/runtime without creating a second orchestrator or weakening engineering controls.

## 1. Decision and scope

Use a **lead-agent plus supervised local-worker** pattern:

- Claude Code (or another explicitly selected lead agent) owns design clarification, task decomposition, architecture decisions, risk assessment and final review.
- The existing AI Coding Hub and Engineering OS remain the authorities for task state, run attempts, permissions, budgets, ownership, approvals and evidence.
- A local execution controller exposes a narrow lifecycle interface to the lead agent, preferably through the existing MCP integration boundary.
- A replaceable local runtime adapter invokes an approved local coding runtime such as OpenCode against a local inference endpoint served by Ollama or llama.cpp.
- Each implementation task receives its own Git worktree and explicit file ownership.
- An independent verifier checks the resulting diff and test evidence. The lead agent reviews the result; a human approves publication, merge and deployment.

This is an optional execution profile, not a replacement for the existing native Claude Code workflow, Hermes adapter, Agent Router, DAG Scheduler, Workspace Manager, or AI Hub. Do not create another task database, scheduler, provider router, Brain, usage ledger or orchestration service.

### Intended benefits

- Reserve expensive/high-capability lead-agent reasoning for design, ambiguity, architecture and review.
- Use local inference for bounded implementation, mechanical refactoring, test authoring and repair tasks when it passes capability and quality gates.
- Keep source code and task context on the workstation when the task's data policy permits local-only execution.
- Make local compute replaceable without changing task contracts or the Hub's canonical lifecycle.
- Compare local-worker performance against native-agent execution using equivalent tasks and evidence rather than assuming cheaper inference means lower total cost.

## 2. Existing contracts to reuse

| Existing work | Reuse boundary |
|---|---|
| PR #156 — AI-native control plane and local-first companion | Local integration, normalized events, policy cache, outbox and shared workflow observability |
| PR #42 — workspace-wide agent and Brain orchestration | Sol/Luna role separation, workspace discovery, task lifecycle, Brain privacy and worktree ownership |
| PR #53 / #59 — orchestrator module contracts and Workspace Manager plan | Agent Runtime, Agent Router, DAG Scheduler and task-scoped workspace boundaries |
| PR #61 / #87 — Claude preflight and deterministic role routing | Evidence-based runtime capability; role labels do not imply a model is usable |
| PR #96 — offline-first operation and local-model readiness | Read-only local runtime/model discovery, operation classification and successful-smoke-test gate |
| PR #22 — Hermes runtime adapter | Optional runtime comparison and shared task/evidence contracts |
| PR #108 — durable local outbox | Reuse the existing idempotent event-delivery path; do not add another queue |
| Existing Engineering OS / AI Hub contracts | Canonical task state, immutable run attempts, permissions, budgets, approvals and audit |

The repository is a reusable distribution/contracts layer. Executable controller services, process supervision, local model servers, private host configuration and private execution logs belong in the appropriate local runtime or AI Hub implementation repository—not in this public template repository.

## 3. Logical architecture

```mermaid
flowchart LR
  HUMAN[Human owner] --> LEAD[Lead agent: design and review]
  LEAD --> OS[Engineering OS task contract]
  OS --> HUB[AI Hub run and policy authority]
  HUB --> CTRL[Local execution controller]
  CTRL --> WM[Workspace Manager: isolated worktree]
  CTRL --> ADAPTER[Local runtime adapter]
  ADAPTER --> CODE[OpenCode or compatible coding runtime]
  CODE --> MODEL[Ollama / llama.cpp local inference]
  CODE --> WM
  WM --> VERIFY[Independent verifier]
  VERIFY --> HUB
  HUB --> LEAD
  LEAD --> APPROVAL[Human PR / merge approval]
```

The controller is a narrow adapter between the existing Hub lifecycle and a local process. It does not decide which task should run, change the canonical task state independently, grant permissions, or create a second scheduler.

### Roles

| Role | Owns | Must not own |
|---|---|---|
| Human owner | Product intent, architecture trade-offs, risk acceptance, PR/merge/release/deploy approval | Routine execution telemetry |
| Lead/advisor agent | Design interview, approved task contract, decomposition, final review | Unapproved policy changes or self-certification |
| AI Hub / Engineering OS | Canonical task/run state, permissions, budget, ownership, approvals and evidence | Local model internals |
| Local controller | Start/status/logs/cancel/result bridge, process supervision, event normalization | Task prioritization, authorization policy or canonical task state |
| Workspace Manager | Worktree creation, path isolation, dirty-worktree preservation and cleanup gates | Agent reasoning or task acceptance |
| Local runtime adapter | Translate the normalized execution request to a specific CLI/API | Task ownership, permission escalation or provider policy |
| Local model server | Inference only | Git, filesystem or deployment authority |
| Independent verifier | Read-only diff review and required checks | Editing the implementation or approving merge |

## 4. Execution contract

The Hub creates the canonical task and immutable run attempt before asking the local controller to execute. The controller accepts only a versioned, validated request.

### Request fields

| Field | Requirement |
|---|---|
| `contract_version` | Required versioned contract identifier |
| `task_id`, `run_id`, `correlation_id` | Canonical task, immutable attempt and trace references |
| `project_id`, `repository_id` | Authorized project/repository scope |
| `base_revision` | Exact commit SHA from which the worktree is created |
| `worktree_ref` | Hub/Workspace-Manager-owned worktree reference; never an arbitrary path |
| `task_brief_ref` | Approved design/task contract and acceptance criteria |
| `owner_files` | Required allowlist of files/directories the worker may change |
| `forbidden_paths` | Protected paths and explicit exclusions |
| `allowed_commands` | Narrow command/test allowlist, with working-directory rules |
| `runtime_profile`, `model_ref` | Approved local adapter and model alias; no free-form provider selection |
| `timeout_seconds`, `resource_limits` | Bounded execution time and host resource policy |
| `network_policy` | Default deny; explicit per-task exception if required |
| `context_refs` | Scope-authorized source/Brain references, not copied unrestricted private content |
| `output_policy` | Required diff, test evidence, summary and artifact references |

Reject a request if the task contract is unapproved, the base revision is missing, ownership is ambiguous, paths escape the worktree, the runtime/model is unverified, the host is not ready, or policy/entitlement/budget evidence is stale.

### Lifecycle interface

Expose a small interface through the existing local companion/MCP boundary:

| Operation | Input | Output / behavior |
|---|---|---|
| `local_agent.run` | Validated execution request | Returns a run reference; idempotent for the same request key |
| `local_agent.status` | Run reference | Current normalized state, timestamps, exit status and capability gaps |
| `local_agent.logs` | Run reference, bounded cursor/range | Redacted, bounded log chunks; never raw credentials or unrestricted prompt dumps |
| `local_agent.cancel` | Run reference and reason | Requests cooperative cancellation, then bounded process termination; preserves worktree and artifacts |
| `local_agent.result` | Run reference | Structured summary, changed-file list, diff reference, test evidence, exit code and unresolved risks |

These are proposed logical operation names, not a claim that the tools already exist. Reconcile them with the current MCP server/tool naming before implementation. The MCP surface is a transport; authorization and business rules remain in the controller/Hub domain services.

### Normalized states

`accepted`, `queued`, `starting`, `running`, `cancelling`, `completed`, `failed`, `cancelled`, `timed_out`, `blocked`.

Every transition records the actor, source timestamp, observed timestamp, reason code and evidence reference where applicable. A lost connection must not be interpreted as success or cancellation. Reconciliation queries the controller for the existing run rather than starting a duplicate.

## 5. Local runtime and model adapter

Keep the local inference and coding-runtime layers replaceable:

- **Inference server:** Ollama or llama.cpp; additional compatible servers may be added through adapters after validation.
- **Coding runtime:** OpenCode or a custom bounded runner that can consume the approved task contract and report changed files, process exit status and artifacts.
- **Transport:** a local-only OpenAI-compatible endpoint where supported; bind to loopback or an authenticated private interface, not an unauthenticated public listener.
- **Model profile:** a single local model at a time for the first pilot. A discussed Qwen3 32B Q4 configuration is an example candidate, not a mandatory model or a verified performance claim.
- **Capability evidence:** record exact runtime version, model identifier/digest, host profile, context limits, tool support, successful smoke-test evidence, latency, memory use and known limitations.

Do not equate a model file, server process or OpenAI-compatible endpoint with a working coding agent. The local model must pass the existing P8 smoke-test gate and the task-class-specific golden tasks. A runtime that cannot reliably use tools, preserve structured output or honor the task contract must remain ineligible for implementation work.

The model adapter must not silently route to a cloud provider. If local inference is unavailable, stop or return the task to the existing authorized native-agent path only when the Hub policy explicitly permits that alternate route. Do not silently switch billing mode or provider.


### Hardware sizing and procurement decision record

The November 28, 2026 discussion used a **single 32B Q4 local coding model** as the initial target, with a replaceable inference server and no requirement to build a multi-model GPU cluster.

The options discussed were:

| Candidate | Discussion estimate | Advantages | Trade-offs |
|---|---:|---|---|
| Mac mini M5 Pro, 64 GB unified memory | Approximately €3,229–€3,450; roughly 11–17 tokens/s for the discussed 32B Q4 workload | Quiet, low-power, compact, simple always-on local worker | Lower inference throughput; memory and thermal limits are less upgradeable |
| RTX 3090 workstation | Approximately €2,800–€3,300; roughly 30–40 tokens/s for the discussed 32B Q4 workload | Higher CUDA throughput, upgradeable workstation and broader GPU experimentation | Larger, noisier and higher power; more host maintenance |

These figures are **conversation-era planning estimates**, not verified current market prices, measured results on the user's workload, or a procurement recommendation. Actual performance depends on quantization, context length, backend, memory bandwidth, prompt size, concurrency and coding-tool overhead. Re-run a reproducible benchmark on the exact candidate hardware before purchasing.

For the first implementation, prioritize a stable 64 GB-class single-worker host and a successful local coding smoke test over buying the largest possible machine. A Mac Studio-class 128 GB+ configuration was not required for the initial single-model scope discussed; revisit only if measured memory/context requirements justify it.

A hardware decision must compare end-to-end accepted task quality, time-to-verified-result, sustained throughput, peak memory, idle/loaded power, noise, reliability, maintenance and total cost. Tokens/second alone is insufficient. Keep the worker interface and model adapter portable so the platform can change hardware without changing task contracts.

## 6. Security and isolation requirements

- Create a dedicated task worktree from the exact approved base SHA. A Git worktree is not itself an OS security sandbox.
- Enforce owner-file allowlists in the controller and verify the final diff independently. Reject writes outside the task scope.
- Run the worker with the least host privileges available; use an OS/container sandbox where supported and record the actual isolation level. Do not claim sandboxing from a worktree alone.
- Do not mount SSH keys, cloud credentials, provider OAuth files, browser profiles, production secrets, Docker sockets or unrelated home-directory data into the worker.
- Do not expose secrets in prompts, environment dumps, process arguments, logs, traces or result artifacts.
- Default network access to denied. If package installation or external documentation is necessary, request an explicit policy-approved capability rather than enabling unrestricted egress.
- Prohibit force-push, direct push to protected branches, PR merge, release, deployment, production access, migrations and destructive host operations.
- Preserve dirty worktrees, failed/cancelled work and diagnostic artifacts. Cleanup requires an explicit artifact/acceptance gate and owner policy.
- Apply per-run timeout, CPU/memory/disk limits, bounded output, bounded retries and a small concurrency ceiling.
- Validate all tool inputs and treat model-generated shell commands as untrusted data. Only execute commands permitted by the task policy.
- Keep private logs and model prompts local by default. Emit only sanitized lifecycle metadata and approved artifact references through the existing outbox.

## 7. Verification and acceptance

The local worker is an implementer, not the verifier or approver.

1. Controller records the exact request, runtime/model evidence and run ID.
2. Worker executes only in its assigned worktree and reports its actual exit code.
3. Workspace Manager confirms the worktree and diff remain within scope.
4. Independent verifier runs the project-derived checks and reviews the diff read-only.
5. Failed checks return bounded, evidence-backed findings to the lead agent. A repair run is a new immutable attempt, not an overwrite of prior evidence.
6. Lead agent checks the approved acceptance criteria, unresolved assumptions and verifier report.
7. Human reviews the draft PR and authorizes merge/release/deployment separately.

A result is not accepted merely because the model says “done,” the process exits zero, or a patch exists. Required checks must be explicitly classified as passed, failed, skipped, blocked or not run. Missing evidence remains missing.

### Minimum conformance scenarios

| Scenario | Expected result |
|---|---|
| Valid task request | One run starts in the exact approved worktree/base SHA |
| Duplicate request | Existing run is returned; duplicate process is not started |
| Missing/stale model evidence | Request is blocked before execution |
| File-scope violation | Violation is detected; task is not accepted |
| Protected-path write attempt | Denied and recorded |
| Timeout/cancellation | Process stops within policy; worktree and artifacts are preserved |
| Controller disconnect | Run remains reconcilable; no false success or duplicate start |
| Local model unavailable | No silent cloud/API fallback |
| Worker reports success but tests fail | Independent verifier rejects acceptance |
| Worker requests merge/deploy | Denied; human approval remains required |
| Secret scan/log redaction | No credentials or private host paths escape |
| Two concurrent tasks with overlapping ownership | Scheduler serializes or rejects the conflict |

## 8. Evaluation plan

Compare the local worker with the existing native workflow on the same labeled task set and equivalent repository revisions.

Record per run:

- task class, risk, base SHA and acceptance criteria;
- lead/runtime/model versions and local host profile;
- context size, concurrency, wall time, retries and cancellation;
- CPU, memory and accelerator utilization where available;
- token counts or local inference estimates, clearly labeled as measured or estimated;
- tests, type checks, lint/build results and reviewer findings;
- out-of-scope edits, escaped defects, rework and human acceptance;
- total cost per accepted outcome, including hardware amortization and operator time where measurable.

Report median and failure distribution across repeated runs. A local worker is adopted only if it meets the required quality and safety threshold and improves total cost, privacy or throughput for a defined task class. Do not use raw tokens/second, model benchmark scores or agent count as the acceptance metric.

## 9. Phased implementation plan

| Phase | Deliverable | Exit evidence |
|---|---|---|
| L1 — Contract | Versioned request/result/state schemas and threat model | Schema validation, synthetic fixtures and reviewed ownership mapping |
| L2 — Local adapter | Controller with run/status/logs/cancel/result against a fake runner | Idempotency, cancellation, timeout, redaction and no-network tests |
| L3 — Runtime preflight | Ollama/llama.cpp + coding-runtime discovery and smoke test | Exact versions, model identity, successful local inference and golden-task evidence |
| L4 — Workspace integration | Hub/Engineering OS dispatch through Workspace Manager | Isolated worktree, owner-file enforcement and preserved failure artifacts |
| L5 — Independent verification | Test-impact selection, read-only reviewer and acceptance evidence | All conformance scenarios pass with reproducible evidence |
| L6 — Supervised pilot | Small approved task set; compare with native agent baseline | Quality, safety, reliability and total-cost report plus human go/no-go |

These phases are a focused implementation sequence under the existing Hub/orchestrator roadmap, not a new platform roadmap. Update the owning roadmap only after confirming the canonical registry and dependency branch.

## 10. Future implementation-agent instructions

Before writing runtime code:

1. Audit the current default branch, open PRs and relevant branches. Read PR #156, #164, #42, #53, #61, #87, #96 and #22, plus the current Workspace Manager, Agent Runtime, offline policy and local companion contracts.
2. Confirm the actual AI Coding Hub runtime repository and its canonical task/run APIs. Do not implement the controller or server in this distribution repository.
3. Map each proposed operation to existing Hub/Engineering OS ownership. If an equivalent operation exists, extend it rather than adding a duplicate.
4. Produce schemas, synthetic fixtures, a threat model, failure-state table, conformance tests and a rollback plan before enabling a real local process.
5. Start with a fake runner and no network access. Prove idempotency, cancellation, timeout, redaction and worktree preservation first.
6. Run local-model smoke tests only on an explicitly selected host with operator approval. Do not download models, start daemons, alter system settings or inspect private credentials without explicit authorization.
7. Keep the local model optional and the native-agent path intact. No API fallback, account rotation, quota pooling or unapproved provider changes.
8. Keep the first pilot single-model and low-concurrency. Benchmark against native execution before adding parallel local workers.
9. Report contract tests, fake-runner tests, live inference evidence and supervised pilot results separately.
10. Open a draft PR for each bounded implementation slice. Do not merge, deploy or change the user's workstation without approval.

## 11. Relationship to existing documentation

- [AI Native Discussion-to-Implementation Map](ai-native-discussion-to-implementation-map.md)
- [AI Native Local-First Developer Companion and Workflow Observability](ai-native-local-first-companion-and-observability.md)
- [Offline-first operation and entitlement-aware capabilities](offline-first-mode.md)
- [Workspace-wide Agent and Brain Integration](workspace-agent-brain-integration.md)
- [Hermes runtime integration contract](../packs/multi-agent-orchestration/hermes-runtime-integration.md)
- [AI-assisted development orchestrator plan](ai-development-orchestrator-plan.md)

This document specifies one optional local execution path within those existing authorities. If a linked contract disagrees, the canonical owner document wins; resolve the conflict before implementation.
