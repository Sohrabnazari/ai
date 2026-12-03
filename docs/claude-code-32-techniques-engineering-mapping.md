# Claude Code: 32 workflow techniques mapped to AI-native engineering

**Status:** documentation-only implementation specification  
**Source:** user-supplied video subtitles, lines 2–584  
**Snapshot:** 2026-12-03  
**Audience:** engineering owner, architecture advisor, AI Coding Hub / Engineering OS implementers, provider-adapter authors, and future implementation agents

## 1. Purpose

This document translates the video's 32 Claude Code techniques into the existing AI Native Software Engineering architecture. It is a source-to-platform crosswalk and adoption specification, not a second Claude Code playbook, orchestrator, task store, context system, agent registry, scheduler, permission engine, or runtime.

The video is useful as a practical checklist, but it is a product-specific walkthrough. Some claims are version-sensitive, some are personal workflow preferences, and some are only heuristics. Future agents must verify the installed Claude Code version and current official documentation before implementing product-specific behavior.

The subtitle appears to transcribe **Claude Code** as “Cloudcode” and **CLAUDE.md** as “cloud.md”. This document normalizes those names where the intended reference is clear. It does not treat the transcript as authoritative product documentation.

## 2. Executive decision

Adopt the engineering principles, not every literal tip:

1. Build a small, reliable project context entrypoint and link to deeper documents instead of loading everything into every session.
2. Keep context task-scoped, inspectable, and recoverable across compaction or session changes.
3. Design and clarify before implementation; convert approved plans into bounded tasks with acceptance criteria.
4. Use specialist agents only when their responsibilities and write scopes are explicit.
5. Isolate concurrent writers with one Git worktree per implementation task.
6. Make verification part of the task plan, and require evidence from tools rather than confidence claims.
7. Use browser and screenshot feedback as evidence for UI changes, not as a substitute for functional and accessibility tests.
8. Select the least expensive verified model/runtime that can meet the task's quality and risk requirements.
9. Keep automation event-driven, narrow, observable, cancellable, and governed by existing policy.
10. Preserve human approval for pushes, PR publication where policy requires it, merges, releases, deployments, permission expansion, and destructive operations.

**Do not create a new platform subsystem from these tips.** The repository already has canonical owners for instructions, skills, task state, context, worktrees, routing, permissions, hooks, verification, and evidence.

## 3. Source-to-platform crosswalk

The table preserves all 32 techniques from the subtitle. “Existing owner” points to the repository capability that should be reused. “Disposition” describes whether the technique is adopted as a principle, optional provider UX, or rejected as a universal rule.

| # | Video technique | Engineering interpretation | Existing owner / reuse | Disposition |
|---:|---|---|---|---|
| 1 | Run `/init` on each project | Discover repository structure, commands, conventions, architecture and important entrypoints; create or refresh a concise project context index | Project instructions, Project Brain, project bootstrap and [context operating model](ai-native-context-engineering-operating-model.md) | Adopt the discovery principle. Never overwrite existing owner-authored instructions without review |
| 2 | Configure a status line | Surface model/runtime, context pressure, session/task identity and observable usage signals | Claude provider settings; [Claude efficiency architecture](claude-ultra-efficiency-architecture.md); Hub observability | Optional provider UX. Do not treat estimates as authoritative billing or quota |
| 3 | Use voice input | Provide an optional input modality for dictation and accessibility | Provider/client UX | Optional. Not a core engineering capability or reason to add an integration dependency |
| 4 | Keep context small | Retrieve only task-relevant, authorized, fresh context and current code references | [Context engineering operating model](ai-native-context-engineering-operating-model.md) | Adopt as a platform invariant |
| 5 | Inspect `/context` for token bloat | Attribute context to instructions, skills, tools, MCP definitions, files and conversation history | Context compiler, provider telemetry and Claude efficiency workstream | Adopt context diagnostics; report what is measurable and mark unavailable fields |
| 6 | Compact around 60%; clear between tasks | Use task boundaries and explicit handoffs; compact only when useful information can be preserved | Engineering OS task packets, session handoff and provider session lifecycle | Do not hardcode 60%. Do not clear an active task without a durable checkpoint |
| 7 | Start in plan mode | Separate read/research/design from write execution | [Design-first playbook](design-first-ai-native-engineering-playbook.md), Engineering OS planning and approval contracts | Adopt. Planning mode is a provider control, not the platform's only authorization boundary |
| 8 | Treat Claude like a junior developer; ask it to reason through problems | Use an advisor to expose assumptions, alternatives, trade-offs and failure modes | Advisor role and design-first workflow | Adopt the challenge-and-explain pattern; human owns architecture decisions |
| 9 | Make the agent ask questions until highly confident | Resolve material ambiguity before writing code | Adaptive design interview policy and task planning | Adopt targeted clarification. A “95% confidence” self-report is not a measurable acceptance criterion |
| 10 | Add self-checks to the to-do list | Put tests, builds, browser checks, screenshots and evidence capture into task acceptance | Engineering OS verification/evidence contracts; review-loop pack | Adopt. Completion requires actual results and exit codes |
| 11 | Delegate parallel sub-agents | Split independent research, tests and implementation into bounded tasks | Agent Intelligence, Engineering OS task DAG, Hub orchestration | Adopt only for dependency-ready tasks with explicit ownership |
| 12 | Create reusable skills | Encode recurring procedures as versioned, reviewed, progressively loaded skills | `skills/`, `registry/skills.json`, pack manifests | Adopt; skills do not own permissions, task state or memory |
| 13 | Use Haiku for simple sub-agent work | Route bounded work to the least expensive eligible model that passes quality and capability gates | Cost-aware routing, provider entitlement and evaluation contracts | Adopt model-tier optimization; never hardcode Haiku as a provider-neutral requirement |
| 14 | Refresh `CLAUDE.md` after discoveries | Promote stable, verified project conventions and gotchas into the right canonical document | Project Brain, ADRs, context engineering and reviewed knowledge promotion | Adopt with review and scope controls; do not turn session observations into unreviewed permanent rules |
| 15 | Keep `CLAUDE.md` short and route to other files | Use a compact entrypoint with links to skills, ADRs, architecture, commands and task-specific references | Project instructions and progressive context loading | Adopt. A fixed 150–200 line limit is a heuristic, not a universal threshold |
| 16 | Interrupt early when the agent goes off track | Detect scope drift, stop wasted work, restate constraints and return to the approved plan | Task scope guard, owner-file contract and session controls | Adopt; preserve partial work and report what was changed before redirection |
| 17 | Challenge weak outputs and ask for alternatives | Use structured critique and bounded revision cycles | Independent review, advisor role, quality rubric | Adopt with measurable findings; do not use subjective “try harder” loops without acceptance criteria |
| 18 | Use rewind for quick undo | Recover from a bad conversational turn or supported checkpoint | Provider-native session controls plus Git history/worktrees | Optional provider UX. Git remains the source of truth for code rollback |
| 19 | Use hooks for notifications | Notify the operator when an agent finishes, fails, needs input or awaits approval | [Claude automation and hooks playbook](claude-code-automation-and-hooks-playbook.md), event-driven hook guidance | Adopt narrow notifications; avoid noisy or sensitive payloads |
| 20 | Use screenshots for visual self-check | Capture UI state, inspect layout and attach reproducible visual evidence to a task | Frontend pack, Playwright/Chrome DevTools and evidence artifacts | Adopt for UI tasks. Screenshot checks complement, not replace, functional/accessibility tests |
| 21 | Use Chrome DevTools for interaction checks | Exercise real app flows, inspect console/network/runtime errors and verify behavior in a controlled browser | Frontend pack and existing browser tooling | Adopt within approved test environments and test identities; do not automate production accounts or bypass access controls |
| 22 | Use inspiration sites/screenshots to guide UI | Extract design patterns and translate them into the project's own design system | Frontend workflow and design-system constraints | Adopt inspiration, not wholesale copying. Respect copyright, licenses, trademarks and project accessibility/design requirements |
| 23 | Run parallel sessions with Git worktrees | Give each concurrent writer an isolated checkout and branch | Review-loop pack, workspace manager and [Opus/Haiku workflow](claude-opus-haiku-parallel-workflow.md) | Adopt. Worktree isolation prevents ordinary file collisions but is not a security sandbox |
| 24 | Prefer direct API endpoints over MCP in some cases | Choose the narrowest integration surface that meets the task, based on tool scope, context cost, latency and security | Hub integration policy and [event-driven MCP automation](claude-code-event-driven-mcp-automation.md) | Conditional. MCP is not inherently worse; compare actual schemas, permissions, token cost and maintenance |
| 25 | Use recurring `/loop` tasks | Schedule bounded polling or maintenance with explicit cadence, expiry, cancellation and alert thresholds | Existing Hub scheduler/task contracts and provider-native scheduled tasks | Adopt only for idempotent, low-risk monitoring; no second scheduler |
| 26 | Host long-running sessions on a VPS | Run durable remote work only when identity, workspace, network, secrets, retention and recovery are controlled | Remote AI Hub architecture and worker isolation workstream | Conditional. Remote hosting is not automatically safer or always-on; require runtime evidence |
| 27 | Remotely control a local session from a phone/browser | Separate control channel from execution location and preserve local source/workspace boundaries | Provider remote-control adapters and workstation non-interference guidance | Optional provider capability; verify version, authentication, session visibility, reconnect and data flow |
| 28 | Use CLI tools for natural-language SQL/data analytics | Let an agent formulate bounded queries against approved read-only data tools | Scoped tool integration and data-access policy | Conditional. Require read-only identity, query limits, row/column filtering, audit, cost controls and sensitive-data minimization |
| 29 | Use extended/ultra thinking for difficult problems | Allocate deeper reasoning to high-impact architecture/debugging tasks | Task risk/complexity classification and model-routing policy | Adopt selectively. Product labels and budgets are version-specific; do not route every task to maximum reasoning |
| 30 | Configure explicit allow/deny permissions | Grant least privilege and make destructive or external actions require approval | Shared security instructions, provider permission projection, Hub policy | Adopt. Deny rules and deterministic policy take precedence; prompts are not security controls |
| 31 | Use communicating agent teams | Coordinate several specialists around shared task state and explicit handoffs | Agent-team contracts, Agent Intelligence and Hub orchestration | Optional for genuinely interdependent work; higher coordination/cost must be benchmarked |
| 32 | Use version-specific documentation retrieval (Context7) | Retrieve authoritative documentation for the exact framework/library version before implementation | Frontend MCP template, Context7 integration and technology capability catalog | Adopt as a retrieval capability where available; pin/record source version and verify against package lock/config |

## 4. Recommended operating workflow

This is the provider-neutral workflow. Claude Code commands and UI features are adapters, not the canonical lifecycle.

### Stage A — Project and task discovery

1. Identify the repository, current branch/worktree, base revision and working-tree state.
2. Read project instructions and the shared engineering instructions.
3. Inspect the package manager, scripts, architecture, relevant modules, tests and existing implementation.
4. Retrieve only the relevant project context, ADRs, skills and current-version documentation.
5. Record uncertainty, missing inputs, constraints and any conflict between instructions.
6. Ask the human only for decisions that materially affect product intent, architecture, security, cost or acceptance.

**Output:** a bounded task packet with goal, scope, constraints, assumptions, dependencies, owner files, acceptance criteria and verification commands.

### Stage B — Design and delegation

1. Use a read-only planning phase for material changes.
2. Define interfaces, invariants, data contracts, error behavior and migration/rollback needs.
3. Break work into dependency-aware tasks.
4. Assign one owner and one write scope per implementation task.
5. Use separate worktrees for concurrent writers; do not parallelize overlapping file ownership.
6. Select model/runtime by verified capability, task risk, quality evidence, current entitlement and budget.
7. Obtain required human approval before implementation when the plan changes protected architecture, permissions, data schema or production behavior.

**Output:** an approved plan and task DAG. Agent confidence scores may inform questions but never replace explicit acceptance criteria or approvals.

### Stage C — Incremental implementation

1. Implement the smallest useful vertical slice.
2. Follow existing project conventions and use current version-specific documentation.
3. Run targeted tests and static checks close to the change.
4. Stop early when implementation diverges from approved scope.
5. Record changed paths, commit SHA, tool/runtime version and any deviations.
6. Keep context compact; persist a task checkpoint before compaction, session reset or handoff.

**Output:** a reviewable change with a traceable implementation record.

### Stage D — Independent verification

The implementation agent must not be the only verifier.

For UI work, where applicable:

- Run unit/component tests and type/lint/build checks.
- Launch the application in a controlled local or preview environment.
- Exercise critical user flows with the approved browser automation tool.
- Inspect console errors and relevant network failures.
- Capture screenshots at agreed viewports/states.
- Compare the result against the approved design reference and project design system.
- Run accessibility checks and keyboard interaction checks.
- Store screenshot/report references with task evidence.

For backend/data work, where applicable:

- Run unit/integration/contract tests.
- Validate schema, migrations and rollback behavior.
- Exercise API and authorization boundaries.
- Use read-only credentials and bounded queries for analytics.
- Record query limits, data scope and audit evidence.

For all work:

- Record exact commands, exit codes, test reports, artifact references and unresolved limitations.
- A screenshot, model self-assessment or “95% confident” statement is not proof that acceptance criteria passed.
- A failed or unavailable check remains failed, blocked or not run; never convert it into success.

**Output:** independent verification report and evidence bundle.

### Stage E — Review, publication and learning

1. Run a fresh read-only review against the diff and task acceptance criteria.
2. Fix findings using bounded follow-up tasks.
3. Re-run affected verification after each meaningful fix.
4. Prepare the PR with scope, motivation, architecture impact, risks, evidence, validation and remaining work.
5. Require human approval for publication/merge/release/deployment according to repository policy.
6. Propose verified, reusable discoveries for Project Brain or Global Brain promotion; preserve source and revision provenance.
7. Update canonical instructions only when a stable rule genuinely belongs there.

**Output:** review-ready PR and a traceable record of accepted/rejected learning.

## 5. Context and session lifecycle policy

The video recommends compacting around 60% context usage and clearing between tasks. Treat this as a personal heuristic, not a platform-wide setting.

The platform should instead implement the following:

- **Task boundary:** use a new task/session context when the objective materially changes.
- **Compaction boundary:** compact when context becomes noisy or approaches a provider-specific threshold, after writing a durable checkpoint.
- **Checkpoint contents:** task ID, objective, approved decisions, base SHA, branch/worktree, changed files, completed checks and exit codes, blockers, pending approvals, next action, and source references.
- **Preservation:** retain exact identifiers, commands, API/schema decisions, acceptance criteria and unresolved risks.
- **Freshness:** re-read current code and task state after resume; a checkpoint is not proof that the checkout has not changed.
- **Context diagnostics:** expose estimated context usage and attribution when the provider supports it. Clearly distinguish estimates from authoritative provider billing/quota data.
- **No blind clearing:** never clear a session with uncommitted changes or unrecorded task decisions.

The canonical context compiler and Engineering OS task packet remain authoritative. Do not create a separate session-memory database for this workflow.

## 6. Agent topology and parallelism

Use a small hierarchy rather than maximizing agent count:

| Role | Responsibility | Permission profile |
|---|---|---|
| Human owner | Product intent, risk acceptance and consequential approvals | Human account; explicit approval actions |
| Advisor / architect | Challenge requirements, identify trade-offs, approve design recommendation | Read-only by default; no publication |
| Coordinator | Task decomposition, dependencies, owner-file allocation, integration and handoff | Task orchestration; no implicit privilege escalation |
| Specialist worker | One bounded implementation/research task | Scoped worktree and task-specific tools |
| Independent reviewer | Inspect diff, requirements and risk | Read-only |
| Verifier | Run required checks and capture evidence | Test/build tools; no authority to self-approve |
| Security reviewer | Review threat model, secrets, permissions and trust boundaries | Read-only plus approved security tooling |

Parallelism rules:

- Start with a small number of writers and raise concurrency only with evidence.
- One active writer per worktree.
- Two tasks may run concurrently only when their write scopes and shared side effects do not conflict.
- Read-only research/test agents may fan out when useful, but their results must be deduplicated and source-backed.
- Agent teams are justified only when coordination between specialists is a real requirement; otherwise independent subagents are simpler and cheaper.
- Every worker reports task ID, model/runtime/version, worktree, branch, base SHA, changed files, commit SHA, commands, exit codes, artifacts and blockers.
- A worktree is an isolation mechanism for Git changes, not a substitute for OS/container sandboxing.

Do not hardcode one model for every role. Reuse the current provider-neutral routing, entitlement and evaluation policies.

## 7. Tool integration and automation controls

### MCP versus direct APIs

Choose based on measured fit, not a blanket rule.

| Criterion | Direct API/CLI | MCP |
|---|---|---|
| Narrow fixed operation | Often simpler | May expose more capability than required |
| Discoverable multi-tool capability | Requires custom wrapper | Often convenient |
| Context overhead | Depends on wrapper and response | Depends on advertised tool schemas and results |
| Authorization | Must be explicitly scoped in client/service | Must still be enforced outside MCP |
| Audit and retries | Must be implemented or reused | Must be implemented or reused |
| Maintenance | API/CLI version and auth lifecycle | Server/tool version, auth and compatibility lifecycle |

A direct API does not become safe merely because it has fewer tokens. An MCP tool does not become safe merely because it is structured. Use existing Hub policy, least privilege, timeouts, idempotency, audit and failure reporting.

### Hooks, notifications and loops

- Use hooks for narrow lifecycle events, fast checks, context refresh and notifications.
- Avoid full repository scans or expensive model calls after every edit.
- Coalesce parallel tool events when the provider supports a batch event.
- Make handlers idempotent, bounded, observable and safe to retry.
- Notifications should disclose only the minimum task/session metadata needed.
- Recurring loops must have an owner, purpose, interval, expiry, stop condition, cancellation path, budget and failure alert.
- Do not use a provider-native loop as a replacement for durable Engineering OS scheduling.
- A notification or loop cannot approve a PR, deployment or permission change.

### Browser and remote execution

- Browser automation must use an approved local/preview environment and a dedicated test identity.
- Do not automate production user accounts, bypass CAPTCHA/access controls, or extract data outside the authorized test scope.
- Remote sessions require authenticated access, workspace isolation, egress controls, secret isolation, audit, cancellation, retention and crash recovery.
- Verify product availability and behavior against the installed version and account. A video demonstration is not runtime compatibility evidence.

## 8. Implementation plan for future agents

This document intentionally does not authorize implementation of a new runtime. Future work should be selected only after inspecting the current main branch, active PRs, roadmap and runtime evidence.

| Phase | Work | Reuse | Acceptance criteria |
|---|---|---|---|
| P0 — Capability/version verification | Verify current Claude Code commands, hook events, status-line support, browser/remote-control capabilities and Context7 behavior against installed versions and official docs | Provider compatibility and runtime preflight | Versioned capability matrix with source URL, checked date, account/runtime scope and unsupported claims marked |
| P1 — Context diagnostics and handoff | Ensure task-scoped context attribution, checkpoint, compaction/resume and context freshness are measurable | Context compiler, C14 efficiency work, Engineering OS task packet | Golden tasks resume with correct decisions, identifiers, branch/base SHA and no unauthorized context; context metrics labelled as estimates where appropriate |
| P2 — Visual verification evidence | Define screenshot/browser artifacts as optional UI acceptance evidence and integrate them with existing verification contracts | Frontend pack, Playwright/Chrome DevTools, evidence pipeline | A sample UI task records viewport, URL/environment, screenshot artifact, browser/test result, console errors and accessibility result; no screenshot-only acceptance |
| P3 — Operator feedback | Provide optional status line and completion/approval/failure notifications | Existing Claude settings/hooks and Hub run events | Notifications are actionable, low-noise, privacy-safe and do not change task state or permissions |
| P4 — Narrow tool adapters | Evaluate direct API/CLI wrappers versus existing MCP tools for one real use case | Hub tool policy, existing MCP integrations | Tool schema, auth scope, token/context cost, latency, idempotency, error behavior and audit are compared; no duplicate integration framework |
| P5 — Controlled recurring operations | Apply recurring checks to CI/PR/deployment monitoring only when durable owner/schedule/cancellation exists | Engineering OS and Hub scheduler contracts | Idempotent bounded checks, expiry, cancellation, failure alerting, cost limits and audit tested |
| P6 — Outcome benchmark | Compare single agent, subagent fan-out and agent-team modes on equivalent golden tasks | Existing Agent Intelligence evaluation and routing contracts | Report acceptance rate, rework, escaped defects, wall time, cost/usage, conflict rate, policy denials and sample size |

### Dependencies and risks

- P1 depends on the existing context compiler, task checkpoint and session lifecycle contracts.
- P2 depends on existing browser tooling and evidence artifact ownership; do not add another browser controller.
- P3 depends on provider hook compatibility and existing run events.
- P4 depends on tool-policy and credential boundaries.
- P5 depends on durable task/scheduler ownership and idempotency.
- P6 depends on comparable golden tasks and trustworthy runtime/usage evidence.

Principal risks are provider-version drift, stale documentation, context metrics mistaken for billing, excessive agent fan-out, worktree conflicts, prompt-injection through retrieved documentation, browser access to real user data, overly broad CLI credentials, notification leakage, and recurring jobs that outlive their purpose.

## 9. Acceptance criteria for this specification

- [x] All 32 video techniques are mapped to a platform owner and disposition.
- [x] Existing repository capabilities are identified for reuse.
- [x] Provider-specific behavior is separated from provider-neutral architecture.
- [x] Context, parallelism, verification, security, automation and human-approval requirements are explicit.
- [x] Proposed phases have dependencies and testable acceptance criteria.
- [x] The document does not claim that runtime features are deployed or verified.
- [ ] Future implementation agent validates current product/version behavior before implementing provider-specific details.
- [ ] Any resulting runtime work has independent tests, evidence, review and owner approval.

## 10. Repository references

- [Design-first AI-native engineering playbook](design-first-ai-native-engineering-playbook.md)
- [AI-native context engineering operating model](ai-native-context-engineering-operating-model.md)
- [Claude Code automation and hooks playbook](claude-code-automation-and-hooks-playbook.md)
- [Claude Code event-driven MCP automation](claude-code-event-driven-mcp-automation.md)
- [Claude Ultra efficiency architecture](claude-ultra-efficiency-architecture.md)
- [Opus-led / Haiku-worker workflow](claude-opus-haiku-parallel-workflow.md)
- [AI-native automation and agent-team patterns](ai-native-automation-and-agent-team-patterns.md)
- [Third-party Claude Code capability adoption](third-party-claude-code-capability-adoption.md)
- [Integrated AI-native engineering implementation sequence](ai-native-engineering-integrated-implementation-sequence.md)

---

**Source limitation:** the only source supplied for this analysis was the subtitle text. The original video URL, speaker identity, demonstrations, and visual material were not supplied. Any statement about what the video demonstrated is limited to the subtitle; current product behavior must be independently checked before implementation.
