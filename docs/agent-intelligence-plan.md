# Phase 10 — Agent Intelligence, Delegation, and Context Governance

Status: contract and reusable-pack implementation on a review branch. This phase defines portable agent profiles and delegated workflows for the AI Native Software Engineering platform. It does not implement the AI Coding Hub runtime.

## Why this phase exists

AIDA's useful idea is organizational: a coordinator delegates bounded work to specialists, every role has explicit anti-jobs, and humans approve consequential transitions. We adopt those patterns without copying a vendor-specific bot platform or creating dozens of permanent agents.

The repository already defines basic roles in the shared agent contract, task lifecycle in Engineering OS, ownership leases in Phase 9, and provider-specific instruction loading. Phase 10 adds the machine-readable layer that connects them.

## Ownership boundaries

| Concern | Canonical owner | Phase 10 contribution |
|---|---|---|
| Agent identity, reusable role profiles, policy recipes | Global Brain / versioned template repository | JSON profiles, schemas, registry, reusable pack |
| Project-specific instructions and source context | Project repository / Project Brain | Context-manifest contract and compiler rules |
| Task state, dependencies, owner files, plan/action approvals | Engineering OS | Referenced, never duplicated |
| Sessions, provider/model routing, retries, budgets, usage | AI Coding Hub | Runtime compatibility and evidence contracts only |
| Filesystem, process, network, secret enforcement | Isolated worker / host policy | Explicit permission contract; no prompt-only security claims |
| Provider instruction syntax | Provider adapters | Compatibility matrix; no new provider runtime is claimed |

The existing Engineering OS task state machine remains authoritative. A workflow DAG may order steps but may not create or mutate a competing task lifecycle. Phase 9 E3 ownership claims remain authoritative for parallel write scopes.

## Architecture

~~~mermaid
flowchart TD
  HUMAN[Developer / Approver] --> OS[Engineering OS]
  OS --> COORD[Coordinator]
  COORD --> DAG[Delegation workflow DAG]
  DAG --> EXP[Analyst / Architect]
  DAG --> BUILD[Scoped implementation worker]
  DAG --> VERIFY[Test verifier]
  DAG --> REVIEW[Independent reviewer]
  COORD --> CTX[Context compiler]
  CTX --> GLOBAL[Global Brain]
  CTX --> PROJECT[Project Brain]
  CTX --> REPO[Repository snapshot]
  DAG --> HUB[AI Coding Hub runtime]
  HUB --> ADAPTERS[Provider runtime adapters]
  HUB --> WORKERS[Isolated workers]
  REVIEW --> APPROVAL[Action-bound approval]
  APPROVAL --> OS
~~~

The diagram is a logical contract. The compiler, scheduler, runtime adapters, worker manager, and approval API are not implemented in this template repository.

## Included artifacts

- schemas/agent-definition.schema.json: provider-neutral identity, responsibilities, anti-jobs, permissions, runtime compatibility, context budget, output contract, and approvals.
- schemas/agent-context.schema.json: reference-based, hash-addressed context package with scope, sensitivity, trust state, inclusion decisions, and token budget.
- schemas/agent-workflow.schema.json: dependency-aware DAG with per-step agent, write scope, outputs, retry limit, and approval gate.
- registry/agents.json, registry/agent-workflows.json, registry/agent-runtime-compatibility.json, registry/agent-metrics.json, and registry/agent-evaluations.json: machine-readable catalogs.
- schemas/agent-evaluation.schema.json and a contract-only evaluation fixture distinguish schema validation from live runtime quality.
- packs/agent-intelligence/: seven generic role profiles, feature-delivery workflow, anti-job and approval policies, context compilation guidance, and authoring templates.
- tests/platform/validate_agent_intelligence.py: standard-library validation for profile schemas, permissions, workflow dependencies, context isolation, and runtime declarations.

## Agent roles

| Profile | Responsibility | Default write access |
|---|---|---|
| Engineering Coordinator | Decompose, delegate, collect results, escalate | None |
| Architecture Advisor | Challenge plans and design decisions | None |
| Repository Analyst | Map code, dependencies, conventions, evidence | None |
| Implementation Worker | Implement approved work in exact owner files | Task-owned files only |
| Test Verifier | Run declared checks and capture real evidence | None to implementation |
| Independent Reviewer | Fresh read-only review of complete diff | None |
| Operations Monitor | Observe usage, latency, retries, cost, and failures | None |

These are reusable profiles, not seven always-running processes. The orchestrator instantiates only the roles required by a workflow. AIDA's CMO maps to the Engineering Coordinator; its chief-of-staff/monitoring concept maps to Operations Monitor. Specialized content roles are created as profiles only when the workflow needs them.

## Anti-jobs and enforcement

Every profile must specify both responsibilities and anti-jobs. The minimum restrictions are:

- No writes outside the Engineering OS owner_files claim.
- No task-state mutation outside Engineering OS.
- No push, merge, release, deployment, or production access without separate action-bound approval.
- No secret access by default.
- No cross-project or private-personal context without an explicit grant.
- No fabricated evidence or self-approval.
- Reviewers and advisors remain independent and read-only.

Prompts are not a security boundary. The Hub/worker host must enforce tool, filesystem, process, network, and secret restrictions. Profiles cannot grant more access than the user, task policy, or host allows.

## Context compilation

The compiler produces a bounded manifest, not a copy of the entire Brain. It loads task and base revision, profile policy, global engineering rules, the matching Project Brain, repository instructions, and only the files/evidence needed for the step. Every included section carries source reference, scope, sensitivity, trust state, content hash, and inclusion reason.

Cross-project, private-personal, credential, and untrusted raw-export scopes are excluded by default. Token estimates and actual provider usage are recorded separately. Provider adapters receive the same canonical manifest and project it into provider-specific formats.

## Delegation and workflow semantics

The included feature-delivery workflow is:

1. Coordinator normalizes the outcome and acceptance criteria.
2. Repository Analyst maps relevant source, APIs, tests, and constraints.
3. Architecture Advisor prepares the implementation plan and owner-file scope.
4. Human approves the plan.
5. Implementation Worker changes only the approved owner files.
6. Test Verifier runs declared checks and records exit codes.
7. Independent Reviewer inspects the complete diff.
8. Coordinator prepares a handoff; publication/merge/deployment remains action-bound and human-approved.

The workflow is a DAG. Dependencies must be acyclic and every step must reference a registered profile. Parallel writers require disjoint active E3 ownership claims. Retries create new immutable run attempts and must respect the workflow's maximum-attempt policy.

## Runtime compatibility

The runtime matrix distinguishes documented instruction loading from actual orchestration capability. Claude, Codex, Cursor, Gemini, and Grok have documented instruction projections in this repository. Their ability to spawn agents, enforce granular tools, resume sessions, or report usage must be verified against the deployed runtime version.

OpenCode is listed as planned_unverified. No OpenCode adapter or runtime compatibility test is claimed by this phase.

## Phase 10 delivery plan

Eight subphases are tracked. The current branch adds the reusable contract artifacts for all eight; runtime execution remains future work.

| Subphase | Deliverable | Contract artifact | Runtime status |
|---|---|---|---|
| A1 | Agent definition schema and registry | Added | Not implemented |
| A2 | Specialist profiles, anti-jobs, permission policy | Added | Host enforcement not implemented |
| A3 | Context manifest and compilation policy | Added | Retrieval/compiler not implemented |
| A4 | Delegation DAG and workflow contract | Added | Scheduler not implemented |
| A5 | Provider/runtime compatibility matrix | Added | Adapter smoke tests not run |
| A6 | Engineering OS approval integration | Specified | Approval API not implemented |
| A7 | Usage, audit, and operational metrics | Specified | Runtime telemetry not implemented |
| A8 | Evaluation and reusable profile/workflow templates | Templates and validation added | Evaluation runner not implemented |

### Progress

~~~mermaid
xychart-beta
  title "Phase 10 contract artifact coverage"
  x-axis ["A1 Registry", "A2 Roles", "A3 Context", "A4 DAG", "A5 Runtime", "A6 Approval", "A7 Metrics", "A8 Templates"]
  y-axis "Contract artifacts (%)" 0 --> 100
  bar [100, 100, 100, 100, 100, 100, 100, 100]
~~~

~~~mermaid
xychart-beta
  title "Phase 10 runtime verification"
  x-axis ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"]
  y-axis "Runtime implementation / verification (%)" 0 --> 100
  bar [0, 0, 0, 0, 0, 0, 0, 0]
~~~

- Contract artifacts: 8/8 (100%) on this branch, subject to CI and owner review.
- Live runtime implementation/verification: 0/8 (0%).
- Owner review and merge: pending.
- No overall phase-completion percentage is claimed; contract delivery is not runtime completion.

## Acceptance criteria

- All agent profiles validate against Draft 2020-12 schema and have non-empty responsibilities and anti-jobs.
- Review, advisor, coordinator, analyst, verifier, and operations profiles cannot write implementation files.
- Implementer write access is restricted to task-owned files; push and merge remain false for every example profile.
- No example profile receives secret access.
- Every workflow step references a registered agent; dependencies are valid and acyclic.
- Implementation requires prior human plan approval; external handoff requires action-bound human approval.
- Context fixtures reject confidential/restricted inclusion and over-budget context.
- OpenCode remains explicitly unverified until real runtime tests pass.
- CI validates the new schemas, profiles, workflow, context fixture, and pack manifest.
- No runtime service, private Brain data, credentials, or project source is added here.

## Next implementation boundary

After review, runtime work should be implemented in the separate AI Coding Hub / Engineering OS repositories: context retrieval adapter, durable DAG scheduler, provider adapters, worker-side enforcement, action-bound approval API, usage/audit ingestion, and evaluation runner. This template repository should continue to publish only reusable contracts, profiles, examples, and pack templates.
