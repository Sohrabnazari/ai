# Deferred Agent Harness Composition and Execution Plan

**Status:** future implementation plan; deliberately deferred behind current repository and Remote AI Hub priorities  
**Source:** supplied Higgsfield Supercomputer video transcript  
**Owner:** Agent Intelligence, AI Coding Hub, Engineering OS and Global Brain owners  
**Repository boundary:** this repository contains reusable contracts, skills, schemas, fixtures and validation. Runtime services belong in the separate AI Coding Hub/runtime repository.

## 1. Decision

Adopt the transferable engineering patterns from the video, but do not build a second agent platform or a creative-specific orchestrator.

The useful abstraction is:

1. **Model:** provider/model intelligence selected by capability, policy, availability and measured usage.
2. **Harness:** task execution, skill composition, typed tools, approvals, retries, budgets and verification.
3. **Context:** authorized project/global knowledge, instructions, task evidence and connected sources.

These are logical boundaries within the existing platform, not three mandatory deployable services.

Most of the architecture is already represented by the Agent Harness Engineering specification, Agent Intelligence, model/skill routing, Second Brain, Engineering OS and Remote AI Hub plans. This plan records the remaining implementation order and gates. It does not create new canonical task, memory, skill, model-routing or workflow stores.

## 2. Why this is deferred

The video is useful architectural validation, but it does not outrank the current platform delivery dependencies.

Do not start this workstream until the higher-priority work below is reviewed and completed to its own acceptance criteria:

1. Reconcile the currently open repository PR queue. Review each PR's scope, dependencies, CI and overlap; merge only through the normal authorized review process. In particular, reconcile the current skill inventory, routing, capability coverage, reference-navigation, Opus efficiency and Ponytail assessment work rather than creating competing copies.
2. Complete H0 technical spikes with real evidence:
   - H0-01: provider CLI execution and authentication/usage-mode compatibility.
   - H0-02: isolated worker and persistent Git workspace lifecycle, including adversarial boundary tests.
   - H0-03: deployment, identity, network and secrets decisions with owner approval.
3. Complete the first Remote AI Hub vertical slice in its own runtime repository:
   - H1: authenticated control plane, durable task/run state and audit.
   - H2: isolated worker/workspace lifecycle and artifact evidence.
   - H3: first evidence-backed provider adapter, credential isolation and usage attribution.
4. Stabilize the prerequisite contracts already planned in the integrated roadmap: Brain provenance/ingestion and project isolation, Engineering OS task/ownership state, Agent Intelligence profiles/context/provider compatibility, and model/skill routing.

A document, schema, fixture, passing offline validator, open PR or Docker hello-world test is not evidence that these runtime gates have passed. Use the current [integrated platform roadmap](platform-roadmap.md), [Remote AI Hub implementation plan](remote-ai-hub-implementation-plan.md), [H0 implementation plans](h0-implementation-plans/README.md), [Agent Intelligence implementation plan](agent-intelligence-implementation-plan.md), and [model/skill routing plan](model-skill-routing-implementation-plan.md) as the authorities.

## 3. Existing work to extend, not duplicate

| Video-derived concept | Existing owner/artifact | Future action |
|---|---|---|
| Model + harness + context separation | [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md), [Agent Harness Engineering](agent-harness-engineering.md) | Keep as conceptual architecture; do not create another platform layer |
| Task-to-skill selection | Agent Intelligence W9, B7 skill registry, R28 skill discovery | Complete the existing capability resolver and routing contracts |
| Provider/model selection | Phase 11 routing R26–R29 and H3 provider gateway | Consume evidence-backed capabilities; do not infer availability from plan names |
| Context connectors and memory | Project/Global Brain, SBC ingestion/retrieval, context compiler | Reuse authorized adapters and provenance; no second memory database |
| Preview and action approval | Engineering OS E6, Hub H4, action-bound approval contract | Add a deterministic execution preview bound to the exact action payload |
| Retry and recovery | Agent Runtime, workflow contract, loop harness | Add typed failure outcomes and bounded, idempotent recovery to existing run attempts |
| Cost/credit transparency | Hub usage events, account/entitlement policy, R29 | Distinguish estimates, account allowance, provider-reported usage and actual charges |
| Generated output evaluation | Agent evaluation A63/W7, routing R30, existing benchmark harness | Add domain-specific quality rubrics only where a measured gap exists |
| Creative workflow specialization | Existing media-production and motion-design packs | Keep optional and separate from core software-engineering defaults |

## 4. Deferred delivery sequence

The phases below are a proposed ordering, not a claim that work has started. They should become Engineering OS tasks only after the prerequisites are accepted.

### D0 — Prerequisite exit review

**When:** after the current PR queue and H0–H3 priorities above.

Actions:
- Reconcile merged, open, draft, superseded and blocked PRs against the roadmap.
- Confirm H0-01/02/03 evidence and owner decisions.
- Confirm H1/H2/H3 runtime ownership and the first end-to-end vertical slice.
- Confirm W2/W6/B7/R26–R29 dependencies and the canonical schema versions.
- Record unresolved blockers; do not silently mark dependencies complete.

Exit criteria:
- Each prerequisite has a canonical artifact, owner, state and evidence link.
- No unresolved overlapping PR or competing source of truth remains.
- Runtime and contract completion are reported separately.

### D1 — Evidence-backed capability and skill composition

**Reuse:** Agent Intelligence W9, B7, R28, technology capability catalog and existing skill registry.

Implement in the runtime after the relevant contracts are accepted:
1. Classify the task's required and optional capabilities.
2. Inspect target-project manifests, lockfiles, instructions, source and validation configuration.
3. Resolve evidence states (detected, declared, used, configured, tested, runtime-verified, candidate, unknown).
4. Filter skills by task trigger, project scope, version constraints, provider/runtime support, dependencies and allowed tools.
5. Produce a versioned selection manifest with selected, rejected and unavailable capabilities plus reasons.
6. Load only the selected skill body and necessary references; avoid loading every skill into every agent.
7. Never install a skill, dependency, language server, plugin or provider integration merely because the catalog lists it.

Exit criteria:
- Golden fixtures select the expected skills for representative frontend, backend, testing, security and DevOps tasks.
- Unsupported and unknown capabilities are explicit; no silent substitution.
- Scope, version, dependency and tool-availability checks are deterministic.
- Skill selection and actual skill loading are separately recorded.
- No project manifest is modified by discovery.

### D2 — Execution preview and action-bound approval

**Reuse:** Engineering OS E6, Hub H4, existing approval schema and runtime tool policy.

Before a consequential operation, generate a preview containing:
- task/run and workspace identifiers, base revision and policy version;
- resolved provider/model/runtime and the reason it is eligible;
- selected skills and their versions;
- intended tools, commands and permission scopes;
- planned file scope and expected artifacts;
- estimated token/time/resource usage, with estimation source and uncertainty;
- external side effects, risk classification and rollback/recovery notes.

Approval must bind to a canonical hash of the exact action payload, including relevant revision and policy. If any material input changes, invalidate the approval and request a new decision. Estimates must never be presented as confirmed subscription allowance or actual spend.

Exit criteria:
- Preview is deterministic for the same task/context/policy snapshot.
- Approval is denied if the payload hash, workspace revision, scope or policy changes.
- No push, PR publication, merge, release, deployment, permission expansion or destructive operation occurs without its required approval.
- The model cannot approve its own proposed action.

### D3 — Typed failure classification and bounded recovery

**Reuse:** Agent Runtime contract, workflow contract, loop harness, provider adapter errors and Hub RunAttempt state.

Normalize failures into a stable, versioned taxonomy:
- transient provider/service failure;
- rate limit or quota exhaustion;
- invalid input/schema;
- policy or permission denial;
- missing capability/dependency;
- timeout/cancellation;
- workspace or Git conflict;
- verification/acceptance failure;
- budget limit;
- unknown/unclassified failure.

For each class define retryability, retry budget, backoff source, idempotency requirement, recovery handler, escalation behavior and terminal state. Preserve each attempt and its evidence. Never retry permission denials, invalid requests or destructive side effects blindly. Unknown failures should preserve diagnostics and escalate rather than loop.

Exit criteria:
- Synthetic fixtures cover every failure class and retry decision.
- Retries create immutable attempt records and respect total task budgets.
- Side-effecting operations require idempotency keys or explicit reconciliation.
- Cancellation and exhausted budgets stop dispatch.
- Recovery never broadens permissions or changes task acceptance criteria.

### D4 — Context and connector composition

**Reuse:** Context compiler, Project/Global Brain, SBC retrieval contract, connector policy and provenance schema.

Implement only after authorization and runtime identity are stable:
- Resolve the project and user scope from authenticated identity, never from model-supplied workspace claims.
- Retrieve only relevant, authorized context; include source IDs, trust state, freshness, content hash and inclusion reason.
- Treat connected services as scoped data adapters, not as unrestricted agent access.
- Keep raw source, durable reviewed knowledge, session history and derived indexes separate.
- Keep dynamic operational facts live when stale cached memory would be unsafe.
- Require review before promoting generated observations into canonical Brain knowledge.

Exit criteria:
- Cross-project/private-scope leakage tests remain zero.
- Every material context item has provenance and a scope.
- Connector credentials remain outside model context and task workspaces.
- Revocation, deletion, stale-source and connector-outage behavior are tested.

### D5 — Evaluation, observability and policy governance

**Reuse:** A63/W7, R29–R32, R30, Hub audit/usage events and existing benchmark infrastructure.

Measure:
- skill-selection precision/recall and unsupported-capability detection;
- task completion with independent acceptance evidence;
- false completion and policy-denial rates;
- retry/recovery success and duplicate side effects;
- context relevance, provenance coverage and scope leakage;
- estimated versus actual usage, cost and latency;
- approval invalidation and unauthorized-action rejection.

Run paired baselines against the current workflow. Use synthetic or sanitized fixtures in this public repository; real prompts, traces, account snapshots and private project data stay in private systems. Adaptive routing or automatic policy promotion remains shadow-only until benchmark thresholds, human review and rollback are established.

Exit criteria:
- Reproducible golden evaluations with versioned task, model, skill, policy and runtime metadata.
- No zero-evidence claims or fabricated cost/quality numbers.
- Scope leakage target is zero; critical approval and permission regressions block release.
- Policy changes are versioned, reviewed, reversible and observable.

### D6 — Optional domain-specific harness profiles

Only after the general harness is reliable, consider specialized profiles such as media generation, design production or documentation publishing.

For creative/media tasks, preserve the useful sequence from the video (brief → source/product analysis → script/storyboard → preview → human approval → generation → quality review → final asset), but keep it in an optional capability pack. Do not add image/video providers, paid credits or creative UI dependencies to the core software-engineering template.

Exit criteria:
- The profile is independently installable and does not change default coding workflows.
- Provider/model support and costs are evidence-backed.
- Generated assets have explicit review criteria and human sign-off where brand/legal accuracy matters.
- Failure and regeneration loops are bounded.

## 5. Dependency and priority graph

```mermaid
flowchart TD
  Q[Current PR queue and roadmap reconciliation] --> H0[H0-01/02/03 evidence and decisions]
  H0 --> HUB[H1-H3 control plane, worker and provider vertical slice]
  HUB --> BASE[Stabilize Brain, Engineering OS, Agent Intelligence and routing contracts]
  BASE --> D1[D1 Capability and skill composition]
  D1 --> D2[D2 Preview and action-bound approval]
  D2 --> D3[D3 Failure taxonomy and recovery]
  BASE --> D4[D4 Authorized context and connectors]
  D2 --> D5[D5 Evaluation and governance]
  D3 --> D5
  D4 --> D5
  D5 --> D6[D6 Optional domain-specific profiles]
```

D1 and D4 may be designed independently after their prerequisites, but runtime integration must use the same authenticated task, project, workspace and run identities. D2 precedes any consequential automated execution. D5 is the release gate for broader autonomy. D6 is optional and must not delay core engineering reliability.

## 6. Implementation ownership

| Concern | Owner |
|---|---|
| Task lifecycle, dependencies, acceptance and approval decisions | Engineering OS |
| Run attempts, provider dispatch, budgets, tool policy and audit | AI Coding Hub |
| Tool execution, isolation, cancellation and artifact capture | Worker/runtime |
| Skill metadata, versions, dependencies and reusable content | Global Brain / template repository |
| Project stack evidence and project-specific conventions | Project repository / Project Brain |
| Canonical memory, provenance, retrieval and promotion | Second Brain Core |
| Independent verification and benchmark evidence | Verifier/evaluation system |
| Provider-specific settings and projections | Provider adapters |

No component may create a competing source of truth. The public `ai` repository must not absorb Hub server code, private Brain data, credentials, real provider account snapshots or production traces.

## 7. Risks and controls

| Risk | Control |
|---|---|
| Duplicate orchestrator or memory store | Extend existing owners/contracts; reject parallel databases and schedulers |
| Skill overload and context bloat | Metadata shortlist, progressive disclosure and measured context budgets |
| False claims of language/provider support | Evidence states and version-pinned runtime probes |
| Approval becomes stale after plan changes | Bind approval to immutable action payload and revision hash |
| Infinite retry or duplicate external side effects | Typed errors, bounded attempts, idempotency and escalation |
| Cost estimates mistaken for entitlement | Separate estimate, allowance, reported usage and charge fields |
| Cross-project context leakage | Authenticate scope before retrieval and test adversarially |
| Creative workflow distracts from engineering | Optional pack after core evaluation gates |
| Documentation mistaken for implementation | Separate contract, runtime, test and deployment states |

## 8. Rollback and failure handling

- Keep capability resolution and adaptive routing in report-only/shadow mode before enforcement.
- Feature-flag new skill selection and preview UI; retain the previous deterministic workflow.
- On retrieval or connector failure, fail closed for sensitive scopes and fall back only to explicitly approved local project instructions.
- On provider failure, preserve the attempt and use only a policy-approved fallback; do not rotate accounts or billing modes automatically.
- On failed verification, keep the task incomplete and retain the workspace/artifacts for investigation.
- On approval mismatch, cancel the pending action and require a new approval.
- Disable a faulty skill/profile by registry version without deleting historical run evidence.
- Never auto-merge, deploy or delete task workspaces as part of rollback.

## 9. Definition of ready and done

**Ready to schedule only when:**
- D0 prerequisites are accepted with evidence.
- The relevant W9/B7/R28, E6/H4, runtime and evaluation contracts have stable reviewed versions.
- Each task has one owner, non-overlapping file scope, dependencies and acceptance criteria.
- Runtime work is assigned to the Hub repository, not this template repository.

**Done only when:**
- Contract/schema and fixture validation pass.
- Runtime behavior is implemented in its owning repository and tested against pinned versions.
- Independent security and code review pass.
- Failure, cancellation, recovery and rollback paths are tested.
- Usage and performance claims are backed by recorded measurements.
- Human approval gates remain enforced.
- The integrated roadmap records contract and runtime evidence separately.

Until those conditions are met, this document is a deferred plan—not an implementation commitment or a claim of completion.
