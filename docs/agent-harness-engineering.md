# Agent Harness Engineering for Reliable AI-Native Software Delivery

**Status:** implementation-ready architecture guidance; documentation only  
**Audience:** Engineering OS, AI Coding Hub, Agent Intelligence, runtime-adapter, Brain and project engineering owners  
**Purpose:** translate the supplied conference-talk subtitles into a provider-neutral harness design, while reusing the repository's existing Brain, task, runtime, evidence, approval and workspace contracts.

## 1. Executive decision

Treat an **agent harness** as the deterministic control environment around a non-deterministic model. The harness makes agent execution bounded, observable, policy-controlled and verifiable. It is not another model, prompt, agent loop, task scheduler, workflow engine or provider-specific coding tool.

The harness owns the controls around an execution attempt:

1. Resolve an approved task, role, provider/model capability and isolated workspace.
2. Assemble a scoped, versioned context package from existing instruction, skill, task and Brain sources.
3. Expose only authorized, typed tools through a capability registry.
4. Execute the model/tool loop under explicit budgets, timeouts, cancellation and policy checks.
5. Apply deterministic preconditions, postconditions and recovery handlers where appropriate.
6. Verify the requested outcome using independent evidence rather than the model's completion claim.
7. Emit structured traces, usage, artifacts, verification results and a truthful terminal state.
8. Return control to Engineering OS and the human approval workflow; never self-authorize merge, release or deployment.

**Core rule:** model output is a proposal or observation, not proof that an operation happened. A successful tool call is not necessarily a successful task. A task is complete only when its required acceptance conditions are independently verified.

## 2. What the talks contribute

The Second Brain presentation describes five increasing retrieval capabilities. The harness presentation explains how deterministic controls make an unreliable model useful in a real environment.

| Concept from the subtitles | Engineering interpretation | Existing owner to reuse |
|---|---|---|
| Explicit folder/file routing | Agents need predictable discovery paths and bounded retrieval | Project instructions, Brain taxonomy, context compiler |
| Markdown and linked wiki | Human-readable, portable knowledge with source provenance | Project Brain, LLM Wiki |
| Semantic retrieval | Find relevant passages by meaning when lexical search is insufficient | Second Brain retrieval contract |
| Typed entities and relationships | Trace decisions, systems, dependencies and evidence across sources | Brain GraphRAG |
| Durable vs transient context | Promote evergreen reviewed knowledge; retrieve changing operational data live | Brain ingestion, trust and source lifecycle |
| Tool registry | Expose named tools with schemas, authorization and execution adapters | Hub tool/MCP policy and runtime adapter |
| Guardrails | Enforce iteration, time, token, tool, cost and action limits outside the model | Hub policy, usage gate, runtime |
| Verification | Check external state and acceptance conditions deterministically | Evidence contract, verifier role, CI |
| Recovery handler | Apply narrowly scoped, idempotent remediation and report its result | Workflow/runtime retry and recovery policy |
| Structured trace | Preserve tool events, policy decisions, context versions and evidence | Hub audit and run-event contracts |
| Always-on memory | Schedule governed ingestion and maintenance, not uncontrolled memory accumulation | Brain ingestion and lifecycle policies |

The five Brain levels are **capability choices, not a maturity ladder that every project must climb**:

- **Level 1 — routed files:** exact paths, stable indexes and short instructions.
- **Level 2 — linked wiki:** reviewed topic/entity pages and source-backed backlinks.
- **Level 3 — semantic/hybrid retrieval:** lexical plus vector retrieval when evaluation justifies it.
- **Level 4 — knowledge graph:** typed relationships and bounded traversal for multi-hop questions.
- **Level 5 — continuously maintained Brain:** scheduled capture, refresh and reconciliation under explicit governance.

A single Brain may use different levels for different data classes. Start with the simplest approach that answers real questions. Do not introduce embeddings, a graph database or always-on ingestion merely because the data volume grows.

## 3. Repository audit and canonical ownership

This specification deliberately reuses existing repository authorities:

| Concern | Canonical artifact / owner | Harness integration |
|---|---|---|
| Brain scopes, types, trust and promotion | `docs/brain-taxonomy.md`, `docs/brain-ingestion-contract.md` | Context inputs carry scope, trust, sensitivity and provenance |
| Wiki synthesis | `docs/llm-wiki-knowledge-compounding.md` | Retrieve reviewed synthesis, then validate claims against sources |
| Hybrid and graph retrieval | `docs/second-brain-retrieval-contract.md`, `docs/graphrag-brain-retrieval.md` | Request scoped context; never bypass authorization or use a graph as truth |
| Task lifecycle and approvals | Engineering OS / task state machine | Harness receives immutable task/action authorization; does not own task status |
| Agent roles and anti-jobs | `core/contracts/agent-contract.md`, Agent Intelligence | Enforce role permissions outside prompts |
| Runtime lifecycle | `core/contracts/agent-runtime-contract.md` | Extend the existing provider-neutral runtime boundary |
| Workspace isolation | Workspace Manager contract | Bind every attempt to a supplied workspace and base revision |
| Evidence and completion | `core/contracts/evidence-contract.md` | Record machine-observed outcomes and verifier results |
| Workflow retry/approval | `core/contracts/workflow-contract.md`, autonomy policy | Apply bounded retry, cancellation and escalation rules |
| Provider/model selection | Agent Router and account/usage/capacity policies | Accept only a route authorized by current capability and usage evidence |
| Secrets and tool authorization | Hub policy and `core/instructions/security.md` | Resolve narrowly scoped credentials through a trusted host, never through model context |

The repository already has Second Brain architecture, LLM Wiki, GraphRAG, context engineering, agent roles, runtime, workspace, evidence and approval contracts. This document does not create another knowledge store, retrieval service, task database, scheduler, model router or agent registry.

The public repository remains the reusable distribution plane. Personal Brain records, source transcripts, private project knowledge, credentials, runtime databases, indexes, logs containing private data and deployment state remain in private stores.

## 4. Harness architecture

### 4.1 Logical components

| Component | Responsibility | Must not do |
|---|---|---|
| Harness entrypoint | Validate task envelope and start an attempt | Invent task scope or permissions |
| Context assembler | Request a bounded, authorized context manifest | Read every repository/Brain file by default |
| Tool registry | Publish typed tool name, description, schema and executor | Treat model-provided tool arguments as trusted |
| Policy/guardrail engine | Enforce budgets, path/action permissions, rate and risk limits | Rely on prompt instructions for enforcement |
| Agent loop | Exchange model responses and tool results until stop/failure/budget | Decide task completion from its own assertion |
| Tool executor | Validate inputs, authorize, execute and normalize results | Give the model raw ambient host privileges |
| Deterministic handlers | Apply approved pre/post processing and known recovery steps | Perform unrelated or unapproved side effects |
| Verifier | Check acceptance conditions using independent observations | Trust builder self-report or merely replay its tool call |
| Trace/evidence recorder | Persist redacted events, outputs, command results and provenance | Log secrets or treat trace volume as proof of correctness |
| Approval gateway | Obtain action-bound human authorization | Reuse approval after the action payload changes |

The harness wraps the existing agent loop. It is possible to implement the harness around different model providers and agent runtimes as long as they satisfy the shared contracts.

### 4.2 Attempt lifecycle

```mermaid
flowchart TD
  A["Approved task envelope"] --> B["Resolve role, route and workspace"]
  B --> C["Compile scoped context"]
  C --> D["Create tool registry and policy"]
  D --> E["Run bounded agent attempt"]
  E --> F{"Tool call requested?"}
  F -- "Yes" --> G["Validate schema and authorize"]
  G --> H["Execute tool in isolated host"]
  H --> I["Run deterministic post-handler"]
  I --> J["Record redacted trace and result"]
  J --> E
  F -- "No / stop" --> K["Run independent verifier"]
  K --> L{"Acceptance verified?"}
  L -- "Yes" --> M["Emit verified result and evidence"]
  L -- "No, retryable" --> N["Check retry budget and recovery policy"]
  N --> O["New bounded attempt or approved recovery"]
  O --> E
  L -- "No, terminal" --> P["Fail / block / request human input"]
```

This diagram is a logical lifecycle, not a mandate to add a new orchestration service. Engineering OS owns task state; Hub owns run and attempt state; the runtime owns process execution; the verifier owns verification evidence.

### 4.3 Task and attempt boundaries

A task may have multiple attempts. Each attempt must have a unique ID and immutable references to:

- Task ID and task revision.
- Agent role/profile revision.
- Provider, model and runtime adapter identity actually used.
- Workspace ID, repository, branch and base commit.
- Context manifest ID and retrieval configuration/data snapshot.
- Tool registry and policy versions.
- Iteration, tool-call, token, cost, wall-clock and retry budgets.
- Approval references and authorized action payload hashes.
- Trace, artifacts, verification plan and terminal result.

Do not silently change the model, workspace, write scope, task acceptance criteria or policy mid-attempt. A material change requires a new attempt or a reviewed task revision.

## 5. Deterministic guardrails

Guardrails are enforced by trusted runtime/Hub code, not by asking the model to behave.

### 5.1 Required budget classes

| Budget | Example limit | Enforcement |
|---|---|---|
| Iterations | Maximum model/tool-loop turns | Stop before another turn |
| Tool calls | Maximum total and per-tool calls | Reject or terminate at the limit |
| Wall clock | Task and individual-tool timeout | Cancel process and descendants |
| Tokens/context | Input/output ceiling and compaction trigger | Compact through a tested strategy or stop |
| Cost | Per-attempt and per-task ceiling | Block additional paid inference without approval |
| Retries | Maximum attempts per failure class | Stop retrying and escalate |
| Concurrency | Existing tested provider/workspace capacity | Dispatch only within capacity authority |
| Scope | Allowed paths, tools, network destinations and actions | Deny out-of-scope operation |
| Risk | Human approval for consequential action classes | Pause until action-bound approval |

Values must be configurable by task class and provider capability, not copied from the demo's six iterations, three attempts or message count. Defaults must be conservative and observable. Unknown budgets or unsupported enforcement capabilities fail closed for consequential work.

### 5.2 Context management

The talk's example compressor keeps system/user prompts and recent messages while dropping the middle. That is a teaching simplification, not a production policy.

Production context management must:

- Preserve system/developer policy and the approved task envelope.
- Preserve unresolved decisions, current plan, tool outcomes and required evidence references.
- Summarize older history with source/event IDs and hashes.
- Never discard a failure, approval, denial or safety-relevant event without preserving its structured record.
- Avoid treating summaries as original evidence.
- Re-fetch exact source/code evidence when the verifier or task requires it.
- Record compaction strategy/version, before/after token estimates and omitted event references.

If context cannot be compacted without losing required evidence, stop and request a new context package or human intervention rather than silently dropping critical state.

### 5.3 Loop termination and human wake-up

A bounded loop needs explicit terminal and waiting states. The model's statement that it is finished is not a stop condition.

The runtime must stop or yield when one of these conditions occurs:

- Required acceptance conditions are independently verified.
- The task is blocked on a human decision, permission or missing input.
- The iteration, tool-call, time, token or cost budget is exhausted.
- A non-retryable error occurs, or the retry policy is exhausted.
- The task is cancelled or its authorization becomes invalid.
- The available evidence is inconclusive and another attempt is not authorized.

A human wait is a durable workflow state, not an invitation to keep generating or polling indefinitely:

1. Persist the run checkpoint and append a structured `approval_requested` or `input_required` event.
2. Record the exact action or decision requested, its target, risk class, task/run references and payload hash. Do not expose secrets in the notification.
3. Transition the existing task/run through its canonical waiting state and notify the operator through a configured channel.
4. Release execution resources while waiting; do not burn model tokens or retry the same blocked action.
5. Resume only after a valid response or action-bound approval is received. If the task, target, payload, permissions or policy changed, require a new authorization and re-verification.
6. Record the response, resume event and subsequent verification in the same trace lineage.

Notifications are delivery mechanisms, not authorization. A notification click or acknowledgement must not itself approve a consequential action. Use the existing Engineering OS approval and Hub run/checkpoint contracts; do not create a second inbox or notification database.

The existing `loop-harness` skill remains the file-based fresh-context workflow. This section specifies the runtime behavior needed when a long-running loop is paused for a human, including a coding agent waiting for tool permission.

## 6. Tool registry and execution security

Every exposed tool needs a stable identifier, version, JSON input schema, output schema, risk class, required capability, authorization rule, timeout, idempotency behavior, audit policy and deterministic executor.

Tool execution sequence:

1. Parse the tool request and validate it against the registered schema.
2. Resolve caller, task, role, project and workspace identity from trusted runtime state—not model arguments.
3. Check tool/action permission and current approval where required.
4. Validate path, resource, network and data-scope constraints.
5. Resolve short-lived credentials through the trusted host only when authorized.
6. Execute with bounded resources and an explicit timeout.
7. Normalize the result and redact sensitive fields.
8. Record the operation, outcome and correlation IDs.
9. Return only the minimum useful result to the model.

**Secrets must never be placed in prompts, context manifests, tool descriptions, model-visible logs or Brain knowledge.** A login handler may use a credential broker or environment-injected secret in the trusted executor, but the model must not receive the credential. The browser demo's direct credential injection is a pattern to adapt carefully, not permission to automate arbitrary account access.

For external side effects, require an idempotency key where supported, explicit target confirmation and action-bound approval. A retry must not duplicate a payment, message, deployment, vote or other non-idempotent operation.

## 7. Verification: observe outcomes, not intentions

Verification is separate from the model's claim and separate from whether a tool returned exit code zero.

For every task, define acceptance conditions before implementation. Each condition maps to an evidence source and a verification method.

| Task type | Weak signal (not sufficient alone) | Stronger verification |
|---|---|---|
| UI/browser action | Agent says it clicked a control | Inspect resulting application state or authoritative page/API state |
| Code change | Agent says implementation is complete | Inspect diff, run required tests/type-check/lint/build and verify acceptance |
| Git operation | Tool returned success | Inspect branch/ref/commit and expected repository state |
| API integration | HTTP request returned 2xx | Validate response contract and resulting durable state |
| Database change | Migration command exited zero | Verify schema/data invariants and migration rollback/recovery plan |
| Deployment | CLI says deployment started | Check deployment identity, health/readiness and intended version |
| Knowledge ingestion | File was written | Validate schema, provenance, scope, deduplication and retrieval fixture |

The verifier should be independent of the builder where feasible. Verification commands, exit codes, test reports, state snapshots, evidence references and timestamps must be recorded by the host. A screenshot is supplementary evidence, not a substitute for functional, accessibility or authoritative-state checks.

A verification result should be one of:

- `verified`: all required acceptance conditions passed with sufficient evidence.
- `failed`: one or more conditions demonstrably failed.
- `inconclusive`: evidence is missing, stale, contradictory or insufficient.
- `blocked`: verification requires unavailable access or human input.
- `not_run`: verification was not executed.

Never map missing evidence or a tool-call success to `verified`.

## 8. Recovery, retries and failure semantics

Recovery is a policy-controlled operation, not a model improvisation loop.

Classify failures at minimum as:

- Transient infrastructure failure.
- Rate/quota/capacity denial.
- Authentication or authorization failure.
- Validation/schema failure.
- Tool execution failure.
- Application/business-rule rejection.
- Acceptance verification failure.
- Context/budget exhaustion.
- Human approval required.
- Cancellation or timeout.

For each failure class, define retryability, maximum attempts, backoff policy, idempotency requirement, recovery handler, escalation destination and evidence to preserve.

A deterministic handler may resolve a known condition—for example, refreshing an expired authorized session or returning a browser to a known safe state—only when the action is explicitly allowed, bounded and auditable. It must not bypass MFA, access controls, CAPTCHA, user consent, rate limits or service policy.

After recovery, the agent receives a concise structured event describing what the harness did and the observed result. The verifier still checks the final acceptance condition. Recovery success is not task success.

## 9. Tracing and observability

Record a structured event stream for each attempt:

- Attempt start/end, task and workspace references.
- Provider/model/runtime identity and capability evidence.
- Context manifest, retrieval snapshot and compaction metadata.
- Model turn and tool request/result references.
- Policy decisions, denials, approval requests and approval payload hashes.
- Budget consumption and termination reason.
- Recovery handler invocation and result.
- Verification command, exit code, result and evidence references.
- Final status, failure classification and retry linkage.

Use correlation IDs across task, attempt, tool execution, workspace and evidence. Redact secrets and private payloads before persistence. Store full private traces only in the authorized Hub/runtime store; publish safe aggregate metrics to the reusable repository only when synthetic or privacy-reviewed.

Useful measures include:

- Verified task success rate by task class and model/runtime.
- False completion rate (agent claims success but verifier does not).
- Verification coverage and inconclusive rate.
- Retry/recovery rate and repeated failure classes.
- Tool denial and policy violation counts.
- p50/p95 attempt duration and time-to-first-valid-evidence.
- Tokens/cost per verified task, not just per model call.
- Context compaction frequency and evidence-loss incidents.
- Escaped scope violations and secret-redaction failures (target: zero).

Do not optimize for raw tool-call count, autonomy percentage or generated code volume.

## 10. Brain knowledge policy for engineering agents

The Brain should improve future work without becoming a dumping ground.

### 10.1 Durable knowledge vs live operational data

| Data | Default treatment | Reason |
|---|---|---|
| Architecture decisions, domain rules, stable project conventions | Reviewed, versioned knowledge | Remains useful across future tasks |
| Validated debugging lessons and reusable engineering patterns | Candidate knowledge; promote after review | Compounds learning with provenance |
| Meeting decisions and approved action summaries | Store decision/summary with source reference | Retains durable outcomes without every raw message |
| Raw chat, Slack/email threads and meeting transcripts | Preserve in authorized source archive; retrieve on demand | High volume, changing and often sensitive |
| Current tickets, deployment status, logs and customer state | Query authoritative system live | Frequently changes and becomes stale |
| Agent scratch notes and intermediate reasoning | Session-scoped, expiring by default | Not reviewed knowledge and may contain errors |
| Credentials, tokens, private keys and secret-bearing config | Never ingest | Security boundary |

Ask: **Will this information still be useful and accurate later?** If not, keep it in its source system and make that source discoverable through authorized connectors.

### 10.2 Retrieval order

For a project question, a typical policy is:

1. Read the task envelope and project instructions.
2. Check the current authoritative project document, ADR or code.
3. Search the relevant wiki/index for synthesized context.
4. Use lexical/hybrid/graph retrieval only where the question needs it.
5. Query live operational systems for changing facts.
6. Open original source passages or current code to verify consequential claims.

This is a configurable routing policy, not a universal fixed order. The context compiler must enforce authorization before retrieval and record the sources actually used.

### 10.3 Controlled maintenance

Ingestion and memory maintenance must be explicit, idempotent, source-backed and reversible. New information first becomes a candidate with provenance, scope, sensitivity and trust state. Existing knowledge is reconciled for contradiction, supersession and freshness. Promotion to canonical Global Brain or cross-project knowledge requires the existing review/approval workflow.

Always-on agents may schedule approved source discovery, index refresh, link checks and candidate generation. They may not silently promote unreviewed content, broaden access, delete canonical knowledge or rewrite durable memory without approval.


## 10.4 Governed self-improvement: memory, skills, code and models

Self-improvement is a controlled change process around the harness, not permission for an agent to rewrite its own authority. The four improvement surfaces have different risk profiles and must use the existing Brain, skill, code-review, provider-routing and evaluation owners.

### Four improvement surfaces

| Surface | What may improve | Candidate evidence | Required promotion path | Explicit boundary |
|---|---|---|---|---|
| **Memory (knowledge)** | Durable facts, decisions, validated lessons, project conventions and retrieval metadata | Verified task outcomes, approved decisions, corrections, repeated discoveries and source-backed incidents | Candidate with provenance → scope/sensitivity and contradiction checks → retrieval/eval regression → existing Brain review and promotion | Never turn raw transcripts, scratch notes, private project data or model summaries into trusted global memory automatically |
| **Skills (procedural memory)** | Reusable workflows, checklists, tool-use recipes, troubleshooting and task-specific instructions | Repeated successful workflows, reviewer corrections, stable task patterns and measured reduction in rework | Draft/versioned skill → representative-task benchmark → portability/security review → registry/pack update through normal PR | A successful single run is not a reusable skill; no automatic installation, permission expansion or silent edits to canonical skills |
| **Code and tools (capabilities)** | Agent extensions, scripts, adapters, deterministic validators and workflow automation | Repeated manual bottlenecks, reproducible failures, missing tool capabilities and validated prototype results | Isolated branch/worktree → scoped implementation → tests/security review → independent verification → normal PR and human approval | Never edit the live harness, production data, policy engine, evaluator or its own acceptance criteria in place |
| **Models (inference and training)** | Provider/model selection, routing policy, prompt/context configuration and—only in a separate ML workstream—fine-tuned model artifacts | Version-pinned task results, quality/cost/latency evidence, capability changes and legally approved training data | Shadow comparison → safety/non-inferiority gate → approved routing-policy promotion; model training requires a separate governed dataset and MLOps pipeline | An agent harness does not recursively train or replace model weights. No unreviewed RL, fine-tuning, dataset creation, provider switch or API spend change |

Memory is primarily *what is known*; a skill is *how to do something*. Do not store every workflow as a fact or every fact as a skill. Code creates executable capability and therefore has a higher change-risk class. Model-weight training and reinforcement learning are separate research/ML operations, not a side effect of ordinary coding-agent sessions.

### Learning signals and evidence quality

Useful feedback signals include deterministic test outcomes, independent review findings, accepted/rejected changes with reasons, user edits to generated artifacts, repeated support-ticket resolution, incident recurrence and measured human rework. Capture the source event and its context; do not infer approval from silence, a tool's exit code, an agent's confidence or one successful example.

Before investing in a self-improvement loop, assess each workflow against three conditions:

1. **Scorable outcome:** a low-cost, reproducible signal exists (for example, test/contract pass, citation validity, ticket resolution or reviewed edit distance).
2. **Detectable errors:** mistakes can be identified with sufficient reliability and attributed to the relevant step.
3. **Recurring workload:** the task repeats often enough to justify the cost and maintenance of learning.

If one condition is absent, keep the agent assistive and collect evidence; do not manufacture a numeric reward or automate promotion. For subjective outcomes, use versioned rubrics, calibrated independent reviewers and human sampling rather than pretending a weak LLM judge is ground truth.

### Candidate lifecycle and promotion gate

```mermaid
flowchart TD
  A[Verified task and feedback event] --> B[Classify signal and source]
  B --> C[Create versioned improvement proposal]
  C --> D[Check scope, privacy, provenance and owner]
  D --> E[Evaluate in isolated offline or shadow environment]
  E --> F{Quality and safety gates pass?}
  F -- No --> G[Reject, record reason, retain baseline]
  F -- Yes --> H[Independent review]
  H --> I{Approval required and granted?}
  I -- No --> G
  I -- Yes --> J[Promote through normal versioned change]
  J --> K[Canary and monitor against baseline]
  K --> L{Regression or policy violation?}
  L -- Yes --> M[Disable candidate or revert to known-good version]
  L -- No --> N[Retain evidence and schedule re-evaluation]
```

Every proposal must include: target surface and owner; problem statement; source-event references and data classification; baseline version; proposed diff; expected benefit; compatibility impact; test/evaluation suite and pre-registered thresholds; cost/latency budget; risk classification; rollback target; and author/reviewer identities. The candidate must be evaluated against a pinned baseline using the same task set, permissions, context scope, budget and verification requirements.

**Promotion is conjunctive, not a weighted average.** All mandatory correctness, privacy, security and authorization checks must pass. A gain in speed or cost cannot compensate for a critical safety regression. Report results by task class and include sample size, uncertainty, failed runs, cost basis and human rework. Keep the known-good version available and make rollback observable and testable.

### Surface-specific evaluation

- **Memory:** evaluate answer correctness, source citation/traceability, freshness, contradiction handling, retrieval recall/precision and cross-project isolation. Compare against the prior memory snapshot and raw-source retrieval. Stale or contradictory facts must not become more authoritative because they were retrieved frequently.
- **Skills:** evaluate a held-out set of representative tasks against no-skill and current-skill baselines. Measure task acceptance, instruction compliance, failure recovery, tool misuse, token/context overhead and portability across supported providers. Include negative cases where the skill should not trigger. A skill that only improves its own authoring examples is overfit.
- **Code/tools:** require unit/integration/contract tests, static analysis, security checks, permission-boundary tests and independent review. Test denied actions, malformed inputs, cancellation, timeout, idempotency, rollback and compatibility. Run generated extensions in an isolated workspace with least privilege; never grant a new permission because the extension requests it.
- **Models/routing:** pin provider, exact model identifier, runtime version, prompt/skill/context versions and policy. Compare on the same golden corpus and task mix; report quality, safety, latency, measured/estimated cost and cost per verified task separately. Use shadow mode before routing changes. Model fine-tuning or RL additionally requires data rights, consent/privacy review, contamination controls, held-out evaluation, artifact provenance, rollback and explicit human authorization.

### Observability and audit record

Link every proposal and evaluation to the originating task/run/attempt, repository/base commit where relevant, Brain source revisions, skill/agent versions, model/provider/runtime identity, policy and evaluator versions, dataset/corpus hash, budget, tool trace references, reviewer decision, promotion commit and rollback result. Keep private raw payloads in the authorized private runtime; public templates contain only synthetic fixtures and reusable contracts. Redact secrets and minimize retention.

Track at least: proposal volume and rejection reasons; promotion rate; regression/rollback rate; verified task success by class; false-completion and policy-violation rate; retrieval/skill quality; latency and cost per accepted task; human correction/rework; and time from failure signal to verified fix. Do not optimize proposal count or memory/skill volume.

### Implementation sequence and ownership

| Phase | Future-agent work | Reuse / owner | Exit evidence |
|---|---|---|---|
| SI0 — reconcile | Audit current contracts, PRs and runtime state; map each proposed field and event to an existing owner | Agent Intelligence, Brain, Engineering OS, AI Coding Hub | Gap matrix; no duplicate store, scheduler, registry, router or evaluator |
| SI1 — baseline | Select one recurring, low-risk engineering workflow; pin a sanitized golden set and baseline | Existing W7/A63 and R30 evaluation contracts | Reproducible baseline with safety and cost metrics |
| SI2 — memory and skill proposals | Emit candidate memory/skill diffs from verified outcomes; route through existing Brain promotion and skill registry PR workflow | Brain B3/B6, Agent Intelligence W7/W8/W9, `registry/skills.json` | Provenance, scope, deduplication, retrieval and held-out skill tests pass |
| SI3 — guarded code/tool proposals | Convert a repeated bottleneck into a small extension or deterministic automation change through normal isolated development | AI Coding Hub worker/workspace, Engineering OS approvals, CI and review-loop | Independent tests/review, least-privilege checks and rollback evidence |
| SI4 — model/routing experiments | Compare existing eligible provider/model candidates in shadow mode; treat fine-tuning/RL as a separately approved MLOps project | Agent Router, usage ledger, R30/R32 promotion gates | Version-pinned results; no safety regression; approved policy change |
| SI5 — monitored operation | Enable only approved low-risk proposal generation and canary promotion; periodically re-run regression suites | Existing Hub observability, Brain lifecycle and operator controls | Auditable outcomes, tested rollback and explicit owner approval |

Do not start SI2–SI5 until the required Hub H0 execution/isolation gates and evaluation prerequisites are evidenced. Documentation and registry entries do not prove a running self-improvement service. No new programming-language skill is implied: the loop is provider- and language-neutral. Select implementation skills only after inspecting the target repository's actual language/framework versions and resolving capabilities through the existing technology catalog.

### Acceptance criteria for a self-improvement pilot

- [ ] Every candidate has provenance, scope, owner, baseline and a versioned diff.
- [ ] Candidate generation cannot alter its evaluator, acceptance criteria, permissions or approval policy.
- [ ] The evaluator is independent of the proposing agent and uses pinned, held-out cases.
- [ ] Safety, privacy, authorization and correctness are hard gates, not compensable score dimensions.
- [ ] No candidate is promoted solely from model confidence, reward hacking, a single success or user silence.
- [ ] Memory and skill changes use their existing canonical review/promotion paths.
- [ ] Code/tool changes use isolated branches, CI, independent review and normal human-governed PR flow.
- [ ] Model routing changes are shadow-tested; training/RL remains a separate approved pipeline.
- [ ] Promotion, canary, rollback and rejection reasons are recorded and reproducible.
- [ ] The pilot demonstrates measurable improvement in verified outcomes without unacceptable cost, latency, rework or safety regression.

### 10.4 Memory classes and retrieval routing

Use the four memory classes as distinct data lifecycles, not as four interchangeable stores:

| Memory class | Meaning | Canonical representation | Default lifetime / handling |
|---|---|---|---|
| Working | Context required for the current model turn or attempt | Bounded context package and current conversation state | Ephemeral; reconstruct from authorized task, event and knowledge references |
| Procedural | How an agent is expected to behave or perform a task | Versioned instructions, skills, workflows and policies | Durable only through reviewed, versioned promotion |
| Semantic | Stable facts, decisions, domain knowledge and validated lessons | Governed Brain knowledge items and reviewed wiki projections | Durable, source-backed, scoped and freshness-managed |
| Episodic | What happened, when, to which task/entity, and with what outcome | Append-only, timestamped run/task/tool/human events in the owning runtime or source archive | Retained under the source system's privacy and retention policy; retrieved on demand |

Do not copy raw episodic history into semantic memory. Consolidation is a separate, governed projection:

1. Select an authorized cohort or time window from the canonical event/archive source.
2. Deduplicate and group events using stable source IDs, timestamps, entity/task references and outcome labels.
3. Generate candidate facts or lessons with source links, confidence, scope, freshness and contradiction references.
4. Evaluate the candidate against the existing Brain record and relevant retrieval fixtures.
5. Promote only through the existing review and trust lifecycle; preserve the original events as the evidence source.

Batch size and consolidation cadence must be chosen from measured event volume, retrieval quality, latency, cost and freshness requirements. A transcript's illustrative threshold (for example, every 2,000 conversations) is not a universal default. A cheaper summarization model may be evaluated for this offline task, but model choice must be measured and cannot weaken privacy, provenance or review gates.

Route retrieval according to the question:

- **Exact identity, chronology or recent history:** use authorized structured filters/SQL against the authoritative event source (for example, the latest events for one task or customer).
- **Thematic or conceptual question:** use scoped lexical/semantic retrieval over approved text, then open the original event/source records before making consequential claims.
- **Combined question:** apply structured scope/time/entity filters first, then semantic retrieval and bounded reranking within that authorized candidate set.

For example, “show the last ten events for this task” is a structured chronological query. “Find recurring unresolved complaints and compare their outcomes” needs structured cohort filters plus semantic retrieval over the relevant text. Do not retrieve an entire event history into model context when a bounded query can answer the question.

Authorization must be applied before SQL, lexical, vector, graph or reranking operations. Retrieval results must retain stable source/event IDs, timestamps, scope, trust state and snapshot/configuration versions. Summaries are navigation aids, not substitutes for source evidence. Reuse the Second Brain retrieval contract and existing event/archive owners; do not add another memory database or ingestion pipeline.

## 11. Provider-neutral integration

The harness must not depend on Claude Code, Codex, Hermes, a specific model API, browser framework or graph store.

### 11.1 Framework examples named in the talk

The video names LangGraph, LangChain and Pydantic as examples, but they solve different problems and are not interchangeable:

| Technology | Actual responsibility | Fit and adoption decision | Existing reusable guidance |
|---|---|---|---|
| LangGraph.js | Stateful graph execution, checkpoints, interrupts and resumable workflow steps | Optional workflow-engine adapter for workflows where durable pause/resume proves better than the existing engine; not a new task store, router or approval authority | `docs/langchain-adoption-assessment.md`, `docs/langgraph-workflow-contract.md`, `docs/langgraph-adoption-roadmap.md`, `skills/langgraph-orchestration` |
| LangChain.js | Model/tool abstractions and middleware for API-backed model interactions | Optional adapter only when a concrete model/tool integration gap exists; do not replace the existing Claude Code CLI execution path or adopt the full stack by default | `docs/langchain-adoption-assessment.md` |
| Pydantic | Python data validation and typed model parsing | Use only at Python service/CLI boundaries when the project uses Python; it is not an agent orchestrator or a cross-language contract registry | `skills/python-engineering`; shared JSON Schema contracts remain portable across languages |

For TypeScript, validate against the canonical JSON Schema contracts and use the project's established TypeScript validator (for example, Zod where already adopted). For Python, Pydantic may provide runtime validation, but it must enforce the same versioned contract rather than invent a parallel schema. Framework selection requires a bounded adapter, compatibility evidence and a fair comparison against the existing implementation. None of these names justifies installing a dependency into every target project.



- Agent Router chooses a provider/model only from fresh, authorized capability and usage evidence.
- Runtime adapters implement the existing agent runtime contract.
- Tool adapters normalize provider-native tool calling into shared schemas.
- Hub policy owns budgets, authorization, approvals, retries and audit.
- Workspace Manager owns isolated workspaces and process boundaries.
- Brain owns context retrieval and governed knowledge.
- Engineering OS owns task state, dependencies, acceptance and approval lifecycle.
- Verifier owns independent evidence and result classification.

Provider-specific features such as native compaction, hooks, tool APIs and computer-use support are optional optimizations. They cannot weaken the shared contracts. A provider lacking a required control must be blocked from that task class or run in a more restricted mode; do not silently emulate unsupported security capabilities in prompts.

## 12. Implementation sequence for future agents

Implementation must begin with a fresh repository/PR/issue audit and an evidence-backed gap analysis. This document is not authorization to create a parallel runtime.

### Phase 0 — Contract reconciliation

- Read the canonical runtime, task, workflow, evidence, workspace, Brain, routing, usage, approval and security contracts.
- Map every proposed field to an existing owner.
- Identify missing semantics only; do not duplicate IDs, state machines or schemas.
- Write an ADR for any ownership change and obtain human approval.

**Exit:** reviewed gap matrix and no duplicate source-of-truth owners.

### Phase 1 — Harness attempt envelope and lifecycle

- Extend the existing runtime contract only where necessary to represent attempt identity, policy version, budget consumption, trace references and verification status.
- Define deterministic state transitions and failure classifications.
- Validate schemas and synthetic fixtures.
- Preserve provider-neutral adapters.

**Exit:** contract tests cover success, failure, cancellation, timeout, malformed output and missing evidence.

### Phase 2 — Guardrail and tool-policy enforcement

- Implement typed tool registry and schema validation.
- Enforce workspace/path scope, tool capabilities, timeout, cancellation and resource budgets at the trusted host.
- Add secret redaction and credential-broker interfaces.
- Test denied operations and policy bypass attempts.

**Exit:** prohibited actions are blocked independently of prompt wording; no secret appears in model context or test evidence.

### Phase 3 — Independent verification and recovery

- Define task-class verification plans and evidence adapters.
- Separate builder, verifier and reviewer identities.
- Add bounded, idempotent recovery for a small number of deterministic failure classes.
- Ensure recovery cannot mark the task complete.

**Exit:** false-completion fixtures fail; verified completion requires all mandatory evidence.

### Phase 4 — Tracing and operational metrics

- Emit correlated, structured, redacted attempt/tool/policy/verification events.
- Add cost, latency, retry, verification and failure metrics.
- Keep raw private payloads in the authorized private runtime.
- Add retention, access and deletion controls.

**Exit:** an operator can reconstruct why an attempt succeeded, failed, retried or stopped without exposing secrets.

### Phase 5 — Brain and context integration

- Connect context manifests and retrieval snapshots to attempt records.
- Add reviewed candidate-learning output from verified tasks.
- Keep transient source data live and durable knowledge governed.
- Evaluate lexical, wiki, hybrid and graph retrieval on identical golden questions.

**Exit:** provenance coverage is complete, scope leakage is zero, and retrieval improvements are measured before enabling more complex retrieval.

### Phase 6 — Progressive adoption

- Pilot on low-risk, reversible engineering tasks.
- Establish task-class baselines for false completion, verification coverage, cost and latency.
- Expand only after independent review and operator approval.
- Keep merge, release, deployment, destructive changes and external commitments approval-gated.

**Exit:** explicit owner decision backed by measured evidence; no automatic permission escalation.

## 13. Testing and acceptance criteria

Required synthetic conformance scenarios:

1. Model claims success but the authoritative postcondition is false → task is not verified.
2. Tool call succeeds but application state does not change → verifier fails or returns inconclusive.
3. Iteration/tool/token/time budget is exhausted → harness stops with a specific reason.
4. Tool arguments are malformed or out of scope → rejected before execution.
5. Model attempts to access a secret or unauthorized project → denied and safely audited.
6. A transient failure occurs → bounded retry follows policy and records attempt linkage.
7. A non-idempotent action times out after dispatch → no blind duplicate retry.
8. Recovery handler succeeds → independent verification still runs.
9. Context compaction occurs → policy, task envelope and evidence references remain available.
10. Context retrieval encounters a private/other-project item → item is excluded before ranking and summarization.
11. Provider lacks a required capability → route is rejected or restricted; no silent downgrade.
12. Builder reports completion without evidence → task remains unverified.
13. Approval is granted for one action payload, then the payload changes → approval is invalidated.
14. Cancellation occurs during a tool call → child processes are terminated or reported as unresolved.
15. Trace contains secret-like test values → redaction test prevents persistence.

Acceptance requires:

- Existing task, run, Brain and provider authorities remain canonical.
- Every attempt is bounded and cancellable.
- Every tool is schema-validated and policy-authorized outside the model.
- Every terminal state has a machine-observed reason.
- Verified completion requires all mandatory acceptance evidence.
- Retry and recovery are bounded, idempotent where possible and auditable.
- Independent verification is distinct from builder self-report.
- Context is scoped, versioned, provenance-bearing and token-budgeted.
- Private data and credentials remain outside the public repository and model-visible traces.
- Synthetic conformance tests pass; runtime claims are made only after actual execution.
- Human approval remains mandatory for consequential operations.

## 14. Risks and explicit non-goals

| Risk | Mitigation |
|---|---|
| Overengineering a harness for simple tasks | Start with the existing runtime contract; add controls only for demonstrated failure modes |
| Treating a successful tool call as task success | Independent postcondition verification |
| Naive context truncation removes critical evidence | Structured compaction and evidence-preservation tests |
| Retry causes duplicate side effects | Idempotency keys, action ledger and no blind retry |
| Prompt injection or untrusted retrieved content | Treat source data as untrusted; enforce host-side policy |
| Secret leakage through browser/tool automation | Credential broker, redaction and least privilege |
| Excessive memory ingestion creates noise | Durable/live/session classification and reviewed promotion |
| Provider feature drift | Version/capability preflight and provider-neutral conformance tests |
| Duplicate architecture | Existing canonical owners and contract reconciliation |

Explicitly out of scope:

- Replacing the existing agent loop, scheduler, task ledger, Agent Router, Workspace Manager or Brain.
- Creating another vector database, graph database, memory store or orchestration framework.
- Automatically granting permissions based on model confidence or historical success.
- Using model-generated summaries as authoritative verification evidence.
- Unrestricted always-on ingestion or autonomous memory promotion.
- Automatic account rotation, quota evasion, paid API fallback or subscription upgrades.
- Automatic merge, production deployment or irreversible external actions.
- Copying private source data, credentials, real traces or personal Brain contents into this public repository.

## 15. Source and interpretation notes

Source: user-provided subtitle transcript containing two conference presentations: (1) five levels of AI Second Brain architecture and (2) first-principles agent harness engineering with a browser automation demonstration. The original video URLs, speaker identities and visual slide assets were not supplied; no attribution or visual claim is invented.

The browser demonstration is treated as an illustration of deterministic orchestration, not as a recommendation to automate a particular website or account. The proposed engineering architecture is a synthesis of the talks and the existing repository contracts, not a claim that the described runtime is already implemented.
# Agent Harness Engineering
**Status:** implementation specification for future coding agents
**Source:** a talk transcript (auto-subtitles) on agent harnesses. The loop technique it calls "Raw" is the publicly known "Ralph" loop; the subtitle spelling is a transcription error.
**Purpose:** define what a harness is, how it differs from prompt and context engineering, and what this repository should add, reusing existing contracts instead of building a new orchestrator.
## 1. Summary of the source material
1. **Prompt engineering** (2022 onward, ~4k-token windows): one-shot instructions. Still needed, but only to give the agent its persona and rules. It is a small part of the whole system.
2. **Context engineering**: tool calling, MCP and RAG manage a limited window, loading only relevant files, vendor features and data on demand. This enabled the first coding agents.
3. **Limit of context engineering on long tasks**: the agent shrinks its own context by summarizing as it fills. Quality is then bounded by its self-summary, which causes half-finished work, features assumed done but never verified, and skipped work (for example a cloned website with dead buttons and untested features).
4. **Harness engineering** (term coined early 2026) is the layer above: the orchestration layer, execution environment and context management around the agent. Sub-agents, swarms and loops are its building blocks.
5. **The loop pattern** is the most effective piece: run the agent repeatedly, each iteration starting with a **fresh context and fresh prompt** under strict rules for how to start and how to finish. Typical shape:
   1. Generate a large requirements document, outlined into a machine-readable task file (JSON).
   2. Each iteration selects **one** task, implements it, tests it, documents it, marks it done.
   3. The loop repeats until every task passes.
6. **Harnesses are small.** The reference implementations are tiny repositories; the value is in the rules, not in code volume.
7. **Harness does not replace prompt or context engineering.** It uses both and shifts reliance from one long, self-managed session to many short, externally managed ones.
8. **Remote/cloud and triggers**: cloud agents that continue without the developer's machine, requests started from chat tools, and scheduled automation (for example a daily check that updates a site) are the same idea applied to when and where loops run.
## 2. Key principle for this repository
State must live outside the model's context: in files, git and test results. Each iteration reads it, does one bounded unit of work, verifies it and writes it back. Completion is decided by independent verification (tests, checks), never by the agent's own summary.
## 3. Mapping to what already exists
| Harness concern | Existing repository asset | Gap |
| Requirements to task list | Task packets and the task ledger (`docs/task-ledger.md`, `docs/task-state-machine.md`), `skills/supervised-feature-development` | No documented machine-readable "one task per iteration" backlog format |
| Approval and verification gates | `packs/review-loop`, `skills/supervised-*`, hooks (`docs/claude-code-automation-and-hooks-playbook.md`) | Gates are per task, not defined for an unattended multi-iteration loop |
| Fresh context per run | Context engineering model (`docs/ai-native-context-engineering-operating-model.md`), Codex context handoff skill | No explicit "fresh session per iteration, state in files" contract |
| Sub-agents and parallel workers | `packs/multi-agent-orchestration`, `docs/ownership-concurrency-policy.md` | Covered; reuse |
| Evaluation of harness changes | Existing benchmark harness (`docs/auto-research-engineering.md`) | Covered; reuse, do not build a second one |
| Remote/scheduled runs | Hub and automation docs (`docs/claude-code-event-driven-mcp-automation.md`) | Covered at design level; loop-specific limits missing |
## 4. Loop contract (to implement)
A loop run is defined by a small, versioned file set in the target project, with no new database:
- `loop/requirements.md`: approved requirements and non-goals.
- `loop/tasks.json`: ordered tasks, each with `id`, `title`, `acceptance` (checkable commands or assertions), `status` (`todo`, `in_progress`, `done`, `blocked`), `owned_files`, `attempts`, `evidence`.
- `loop/progress.md`: append-only notes per iteration: what changed, what was learned, what failed.
- `loop/config.json`: iteration budget, per-iteration time and cost caps, allowed commands, verification commands, stop conditions.
Iteration rules:
1. Start in a fresh session. Read instructions, `tasks.json` and `progress.md` only; do not rely on prior conversation.
2. Pick exactly one `todo` task (first by order whose dependencies are `done`). Mark it `in_progress`.
3. Implement within `owned_files`; run the project's own verification commands.
4. Mark `done` only when every acceptance check passes, and store the command and exit code as `evidence`. Otherwise record the failure, increment `attempts` and leave `todo` or set `blocked`.
5. Commit on a branch (never main) with a message naming the task; append to `progress.md`.
6. Exit. The runner starts the next iteration.
Stop conditions: all tasks `done`; iteration, time or cost budget reached; a task exceeds its attempt limit; a verification command is unavailable; the working tree contains changes outside `owned_files`. On stop, produce a report: tasks done, blocked, evidence, remaining budget, human decisions needed.
## 5. Safety rules
- Unattended loops need an explicit, recorded human approval of scope, budget and allowed commands before the first iteration.
- No pushes to the default branch, no destructive commands, no secret access, no dependency or infrastructure changes unless the task and config allow them.
- Do not let the agent edit `tasks.json` acceptance criteria or `config.json`; only status, attempts and evidence fields.
- A task is never `done` on the agent's say-so: independent verification output is required. High-risk tasks require a reviewer pass (existing review-loop).
- Summaries are advisory. Anything that matters must be in files, git or test output.
## 6. Implementation plan for agents
1. Add a `loop-harness` skill (SKILL.md plus a reference with the file schemas above) under `skills/`, register it in `registry/skills.json`, and validate with `python3 tests/skills/validate_registry.py`.
2. Add JSON schemas for `tasks.json` and `config.json` under `schemas/` with a small validator test under `tests/`.
3. Add a minimal local runner script that reads `config.json`, starts one fresh agent session per iteration through the existing provider execution layer, enforces budgets and stop conditions, and never decides completion itself.
4. (Done) Extend the existing benchmark harness with one golden long-task scenario: `examples/multi-agent-benchmark/loop-vs-single-session.plan.json` and `tools/multi-agent-benchmark/loop_adapter.py`. Original goal: one golden long-task scenario comparing single-session context summarization against the loop, measuring completed-and-verified tasks, cost and false-completion rate.
5. Attach the skill to the `ai-agents` and `fullstack` action tags and update `docs/ai-os-action-tags.md`.
Each step is its own pull request. Do not create a new task store, orchestrator or evaluation system.
## 7. Evaluation questions
- Does the loop finish more of a large task set with verified acceptance than one long session?
- How often does a task get marked done without passing verification (target: zero)?
- What is the cost per verified task against the single-session baseline?
- Which tasks stall, and are they poorly specified or too large?


## Deferred implementation sequencing

The Higgsfield Supercomputer transcript-derived follow-up is intentionally scheduled behind the current PR queue, H0 evidence, and the H1–H3 Remote AI Hub vertical slice. It reuses W9/B7/R28, E6/H4, the existing Agent Runtime, Brain and evaluation contracts; it does not create a second harness, router, memory store or scheduler. See [Deferred Agent Harness Composition and Execution Plan](deferred-agent-harness-composition-plan.md) for prerequisites, phased delivery, acceptance gates, ownership and rollback requirements.
