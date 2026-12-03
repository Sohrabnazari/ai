# Anthropic Agentic Engineering Guides: Repository Crosswalk and Implementation Contract

**Status:** documentation-only implementation specification  
**Snapshot:** 2026-12-02  
**Audience:** future AI implementation agents, engineering owner, architecture advisor and reviewers  
**Repository:** [Sohrabnazari/ai](https://github.com/Sohrabnazari/ai)

## 1. Purpose

This document translates Anthropic's agentic-coding, skills, agent-architecture and modernization guidance into actionable work for this repository.

It is a crosswalk and implementation contract, not a proposal for a new platform. The repository already has canonical owners for task state, orchestration, agent profiles, skills, provider routing, memory, automation, evaluation and modernization. Future implementation agents must extend those owners and their existing schemas.

The desired outcome is a reusable, provider-independent AI engineering system that:
- improves accepted engineering outcomes rather than maximizing agent count;
- teaches agents repeatable workflows through versioned, evaluated skills;
- selects the simplest sufficient execution pattern;
- scales adoption through proven project workflows and onboarding;
- modernizes applications through measured, behavior-preserving migration;
- keeps long-running automation bounded, observable and approval-aware;
- retains human authority over architecture decisions, permissions, merges, releases and deployments.

## 2. Executive decisions

| Topic | Decision for this repository |
|---|---|
| Skills | Treat skills as reusable procedures and domain expertise; use MCP for connectivity and tool execution |
| Skill format | Preserve portable SKILL.md conventions; keep richer compatibility/evaluation metadata in existing registries and contracts |
| Skill quality | Evaluate discovery, triggering, execution, output, security, composability, context footprint and runtime compatibility |
| Agent topology | Start with one agent plus skills; add sequential, parallel or supervisory agents only when task evidence justifies them |
| Orchestration | Engineering OS owns task lifecycle; AI Coding Hub owns run/dispatch/usage/audit; no second controller |
| Runtime | Claude Code, Codex, Grok and other supported runtimes remain replaceable adapters behind provider-neutral contracts |
| Adoption | Pilot one repository and a small set of recurring workflows before broad rollout |
| Modernization | Separate application-code modernization from AI-toolchain/environment upgrades |
| Long-running work | Reuse Hub task/run/checkpoint/recovery and event automation contracts; do not add another scheduler or task store |
| Verification | Objective checks and independent review determine acceptance; agent self-reported completion does not |
| Billing | Preserve subscription-first policy; API spending and provider changes require explicit approval |
| Safety | Bounded permissions, worktree isolation, audit evidence, cancellation, rollback and human approval at consequential boundaries |

## 3. Source guide set

### Four primary guides

| Anthropic resource | Useful contribution | Application here |
|---|---|---|
| [Scaling Agentic Coding Across Your Organization](https://claude.com/resources/guides/scaling-agentic-coding-across-your-organization) | Pilot adoption, internal champions, repository instructions, reusable commands, onboarding and workflow discovery | Add a measured adoption procedure to existing repository/project onboarding; do not copy the 20–50-person pilot size into a single-operator setup |
| [The Code Modernization Playbook](https://claude.com/resources/guides/the-code-modernization-playbook) | Legacy-system assessment, modernization options, proof of concept, migration sequencing and business-value framing | Add an application modernization workflow that reuses the existing migration, compatibility, test-impact and rollback standards |
| [The Complete Guide to Building Skills for Claude](https://claude.com/resources/guides/the-complete-guide-to-building-skills-for-claude) | Use-case-first design, progressive disclosure, standalone and MCP-enhanced skills, testing, iteration and distribution | Strengthen existing skill authoring and evaluation; do not create a second skill registry |
| [Building Effective AI Agents](https://claude.com/resources/guides/building-effective-ai-agents) | Single-agent, sequential, parallel, hierarchical and evaluator-optimizer patterns; architecture selection and observability | Make execution-pattern selection explicit and evidence-based; avoid defaulting every task to a multi-agent team |

### Supporting resources from the related discussions

- [Skills over MCP: tasks and more](https://claude.com/resources/articles/skills-over-mcp-tasks-and-more)
- [Building always-on agents](https://claude.com/resources/articles/building-always-on-agents)
- [Components of agent memory](https://www.anthropic.com/research/components-of-agent-memory)
- [Building effective agent automations](https://claude.dev/blog/building-effective-agent-automations/)
- [The AI-native SDLC playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook)
- [Code Review availability](https://claude.com/resources/articles/code-review-is-now-generally-available)
- [Solving code review at Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)
- [Agentic coding and CI test-impact analysis](https://claude.com/resources/articles/agentic-coding-is-straining-ci-heres-how-we-scaled-test-impact-analysis-at-anthropic)
- [Building verification loops with skills](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)
- [Building effective human-agent teams](https://claude.com/resources/articles/building-effective-human-agent-teams)
- [Preparing for AI-driven code modernization](https://claude.com/resources/articles/how-to-prepare-for-ai-driven-code-modernization-projects)
- [AI code migration](https://claude.com/resources/articles/ai-code-migration)
- [Maximizing Claude Code session value](https://claude.com/resources/articles/maximizing-the-value-of-your-claude-code-sessions)
- [Model selection](https://claude.dev/blog/which-claude-model-should-you-build-with/)

These sources are design inputs, not authority over this repository's contracts. Provider-specific product capabilities, model names, plan entitlements and API features must be checked against current official documentation and runtime evidence before implementation.

## 4. Repository audit and canonical owners

The following artifacts were inspected on the current main branch and relevant open PR branches during this change.

| Capability | Existing canonical artifact | What it already defines | Required treatment |
|---|---|---|---|
| Shared agent instructions | core/instructions/AGENTS.md | Cross-provider engineering rules and boundaries | Extend only for short, stable global rules |
| Control-plane ownership | docs/ai-native-engineering-control-plane.md | Brain, Engineering OS, Hub, worker, MCP and hook ownership | Keep as the authority map |
| Agent roles and compatibility | docs/agent-intelligence-architecture.md | Provider-independent profiles, workflow catalog, context and evaluation boundaries | Reuse; do not add a competing agent registry |
| Agent Intelligence delivery | docs/agent-intelligence-implementation-plan.md | W1–W8 registry, workflow, compatibility and evaluation milestones | Align future agent/skill work with these dependencies |
| Skill discovery and routing | docs/model-skill-routing-architecture.md | Separate skill selection from model routing; records considered/selected/loaded skills and reasons | Extend existing routing contracts only when a measured gap exists |
| Skill/model evaluation | docs/model-skill-routing-evaluation.md | Golden tasks, paired comparisons, repetitions and accepted-task metrics | Add skill-trigger and skill-quality cases to this evaluation owner |
| Existing skills | registry/skills.json and skills/ | Registered reusable skill packages, including review, feature, bug and evaluation workflows | Audit and improve existing skills before creating new ones |
| Agent-team patterns | docs/ai-native-automation-and-agent-team-patterns.md | Specialist roles, workflow patterns, team boundaries and acceptance guidance | Add pattern selection and rollout details here or through linked templates |
| Code review and verification | skills/supervised-code-review, skills/review-loop and hook playbooks | Read-only review, evidence, verification and lifecycle checks | Reuse; do not duplicate a code-review service |
| Memory and knowledge | Second Brain architecture, Claude memory integration and LLM Wiki guide | Scope, provenance, source preservation, retrieval and governed promotion | Do not create a second memory store or silently promote unverified claims |
| Event automation | docs/claude-code-event-driven-mcp-automation.md | Event-specific hooks/MCP, idempotency, failure handling and evidence | Reuse Hub/Engineering OS ownership for long-running work |
| Toolchain modernization | docs/ai-native-engineering-modernization-plan.md and docs/upgrade/ | Read-only inventory, compatibility, staged upgrades, rollback and validation | Keep distinct from application-code modernization |
| Integrated delivery | docs/ai-native-engineering-integrated-implementation-sequence.md | Cross-platform ownership and ordered adoption | Use as the cross-cutting implementation sequence |

The current skill registry contains 21 entries. This is an inventory count, not a quality or runtime-compatibility claim. A registered skill is not necessarily evaluated, installed, or proven across all providers.

### Related open work that must be reconciled

At the time of this snapshot, PRs #184–#195 contain overlapping or adjacent documentation work. In particular:
- #184 refines design-interview policy and reuse of registered skills.
- #185 maps memory into the engineering lifecycle.
- #189 defines context engineering across skills, memory, retrieval and code intelligence.
- #190 adds design-first workflow artifacts.
- #192 provides the integrated implementation sequence.
- #193 indexes recent discussion guides.
- #195 covers developer-workstation non-interference.

These are draft proposals until merged and validated. Re-fetch their current status, changed files and branch bases before implementation. Do not copy their unmerged content into a new parallel implementation or assume a draft branch is canonical.

## 5. Skills: authoring, composition and evaluation

### 5.1 Use-case-first design

Before creating or substantially changing a skill:
1. Identify two or three concrete recurring use cases.
2. Define explicit activation examples and non-activation examples.
3. Identify the user outcome and expected artifacts.
4. List the required tools, MCP capabilities, project context and permissions.
5. Define failure handling, verification and human approval boundaries.
6. Check whether an existing skill already covers the workflow.

A skill should solve a repeatable workflow, not merely restate a broad role description or duplicate AGENTS.md.

### 5.2 Progressive disclosure

Use the established skill-folder convention:
- Frontmatter: concise name and description that explain what the skill does and when it should activate.
- SKILL.md body: actionable procedure, decisions, constraints, failure handling and output contract.
- Supporting references: detailed standards and examples loaded only when needed.
- Scripts: deterministic helpers only when they materially improve reliability and are reviewed, tested and permission-bounded.
- Assets/templates: reusable files required to produce the result.

Keep global instructions short. Put long procedures in skills and detailed supporting material in references. Do not load every reference into every agent context.

### 5.3 Skills and MCP are complementary

- MCP supplies connectivity, tools, resources and current external data.
- Skills supply the workflow knowledge that explains when and how to use those capabilities.
- Hooks provide event-triggered lifecycle behavior and deterministic checks.
- The Hub/Engineering OS owns durable task/run state and approval policy.

Do not turn every skill into an MCP server. Do not assume that installing an MCP server automatically runs its tools. Discover exact server tool names and schemas before configuring an integration.

### 5.4 Compatibility and metadata

Keep the portable SKILL.md frontmatter compatible with the target runtime. Do not require custom frontmatter fields that a provider may ignore.

Store richer platform metadata in the existing Agent Intelligence/skill registry contracts where supported:
- stable skill ID and version/hash;
- owner and source/provenance;
- supported runtimes and observed compatibility;
- required tools and capability dependencies;
- input/output contract;
- risk and permission classification;
- related skills and conflict/precedence rules;
- evaluation suite/version and latest evidence;
- context footprint and known limitations.

A provider's advertised skill support is not proof that the skill behaves identically in every runtime. Validate the exact runtime/version and tool environment.

### 5.5 Skill evaluation suite

Extend the existing evaluation framework rather than adding another harness. Each evaluated skill should have:

| Test class | Required evidence |
|---|---|
| Positive activation | Intended task wording activates the skill |
| Paraphrased activation | Equivalent natural-language requests still activate it |
| Negative activation | Unrelated requests do not activate it |
| Manual invocation | Explicit invocation works where the runtime supports it |
| Functional execution | Procedure produces the expected artifacts and decisions |
| Output contract | Required fields, evidence and status are present |
| Tool integration | Required MCP/CLI tools are discovered and invoked with valid schemas |
| Failure handling | Missing tools, denied permissions, timeouts and malformed results remain visible |
| Composability | Skill works alongside relevant skills without conflicting instructions |
| Context efficiency | Metadata and loaded references stay within a measured budget |
| Portability | Runtime-specific differences are recorded and tested rather than assumed away |
| Security | No secret access, scope expansion or unapproved side effects |

Record under-triggering, over-triggering, functional defects, tool failures, human corrections and regressions. Use the existing golden-task protocol and comparable task inputs. Do not claim a skill is production-ready from a successful authoring review alone.

## 6. Agent architecture and execution-pattern selection

### 6.1 Default to the simplest sufficient pattern

| Pattern | Use when | Required controls |
|---|---|---|
| Single agent with skills | One coherent task, one domain, limited scope and clear verification | Bounded tools, acceptance criteria and evidence |
| Sequential workflow | Stages have dependencies or require explicit review gates | Typed handoffs, stage outputs, retry/return paths |
| Parallel workers | Subtasks are independent and have disjoint write ownership | Separate worktrees, file ownership, dependency DAG, integration owner |
| Hierarchical supervisor | Scope is uncertain, spans domains or needs dynamic decomposition and synthesis | Deterministic controller, bounded delegation, budgets, cancellation and traceability |
| Evaluator-optimizer | A measurable quality rubric benefits from iterative generation and critique | Maximum iteration count, independent criteria and stop condition |

A skill-equipped single agent may be more reliable and cheaper than introducing additional agents. Parallelism is justified only when the work can be separated safely or independent perspectives materially improve assurance.

Do not adopt decentralized swarms as the default engineering pattern. They complicate ownership, conflict resolution, auditability and stopping conditions. Keep the existing coordinator-led task DAG and deterministic policy boundaries.

### 6.2 Agent contract

Every delegated task must reuse the existing task/evidence contract and identify:
- objective and parent task;
- repository and base revision;
- acceptance criteria and non-goals;
- allowed paths and file owner;
- dependencies and handoff inputs;
- permitted tools and data scope;
- runtime eligibility, budget, timeout and retry limits;
- expected output schema and evidence artifacts;
- prohibited actions and required approvals;
- verification and independent-review requirements.

Agent role and provider/model identity remain separate. A role does not imply a particular model, plan entitlement, quota or capability.

### 6.3 Observability

Record task/run/attempt correlation, parent-child relationships, selected skill versions, runtime/model evidence, tool calls, state transitions, retries, cancellations, approvals, verification outcomes and artifact references through the existing Hub and Engineering OS contracts.

A transcript or dashboard is not the canonical task state. Avoid storing secrets, raw credentials or unnecessary prompt/tool payloads in telemetry.

## 7. Scaling adoption across projects and teams

Anthropic's organization-wide rollout guidance should be adapted to this repository's current single-operator and multi-project reality. Do not copy enterprise pilot sizes or assume a large team exists.

### 7.1 Pilot sequence

1. Select one representative repository with a working local build/test path.
2. Identify a small number of repeated, low-risk workflows such as repository exploration, bug investigation, feature implementation, code review and release readiness.
3. Inspect the repository's existing AGENTS.md, CLAUDE.md, project instructions, scripts, tests and permissions.
4. Install only the required reviewed pack/skills and preserve existing settings.
5. Run the workflows under supervision and capture baseline evidence.
6. Fix unclear instructions, skill triggers, missing test commands and integration friction.
7. Promote only workflows that meet acceptance and safety criteria.
8. Reuse the proven templates in the next repository; keep project-specific architecture and secrets in that project.

### 7.2 Onboarding and shared practice

Provide a repository onboarding checklist that covers:
- repository identity, default branch and clean/dirty state;
- architecture, key modules, domain terms and ADRs;
- package manager, supported commands and test targets;
- coding, security, accessibility and review standards;
- project-specific instructions and skill precedence;
- tool/MCP availability and permissions;
- worktree and branch rules;
- acceptance evidence and escalation path.

Treat instruction and skill changes as version-controlled engineering changes. Use PR review and regression tests when repository conventions or architecture change.

### 7.3 Adoption metrics

Measure accepted outcomes, not agent activity or generated lines:
- first-pass and final acceptance rates;
- acceptance-criteria coverage;
- escaped defects and regression rate;
- human review/rework time;
- cycle time and time-to-first-valid-result;
- retry, escalation and cancellation rates;
- cost/usage per accepted task, with billing mode and evidence;
- skill activation precision/recall and correction rate;
- context footprint and tool-call overhead;
- CI duration, job volume and test-selection effectiveness.

Compare like-for-like tasks and repository revisions. Report sample size, median, p90, failure cases and limitations. Do not infer productivity from token counts or agent count.

## 8. Application-code modernization

This capability is distinct from the existing AI-toolchain modernization plan. Toolchain upgrades (CLI, MCP, plugins, hooks, language servers, package managers) remain governed by docs/ai-native-engineering-modernization-plan.md and docs/upgrade/. Application-code modernization uses the same safety principles but requires behavior and business-rule preservation.

### 8.1 Required workflow

1. **Inventory:** map modules, runtime dependencies, APIs, data flows, integrations, build/test commands and operational constraints.
2. **Characterize behavior:** identify business invariants, implicit rules, edge cases, data precision, ordering, time zones, localization and externally observable behavior.
3. **Baseline:** capture current outputs, representative fixtures, performance, reliability, security findings and test gaps.
4. **Options:** compare refactoring, framework/runtime upgrade, modularization, strangler migration, service extraction or replacement. Record why the least disruptive option is or is not sufficient.
5. **Proof of concept:** select one representative bounded component and demonstrate behavioral equivalence against the legacy implementation.
6. **Migration waves:** split work into independently reviewable modules with dependency order, owner files, compatibility requirements and rollback.
7. **Verification:** use characterization tests, contract tests, differential tests, data reconciliation and risk-based regression. Use parallel run/shadow comparison when the system and data sensitivity permit it.
8. **Promotion:** require independent review and human approval before traffic, data or production cutover changes.
9. **Retirement:** decommission legacy paths only after an explicit acceptance window, evidence review, backup and rollback decision.
10. **Knowledge capture:** update project architecture, ADRs, migration patterns and tests through the existing governed Brain/Project Brain lifecycle.

### 8.2 Modernization controls

- Never infer undocumented business behavior from code shape alone; ask the domain owner when behavior is ambiguous.
- Do not change public APIs, schemas, persisted data formats or production configuration without explicit approval.
- Keep old and new implementations comparable until parity is established.
- Preserve data lineage and reversible migration steps.
- Define stop conditions and rollback before each migration wave.
- Separate mechanical refactoring from intentional behavior changes.
- Avoid large-bang rewrites unless a reviewed business case and migration plan justify them.
- Do not copy Anthropic's illustrative timelines, coverage percentages or ROI claims as universal targets.

### 8.3 Modernization deliverables

Each modernization initiative should produce:
- current-state assessment and architecture/dependency map;
- business-rule and compatibility inventory;
- baseline metrics and characterization tests;
- target-state options and approved ADR;
- wave plan, dependency graph and file ownership;
- migration scripts and data reconciliation plan where applicable;
- test-impact and regression evidence;
- rollout, rollback and legacy-retirement criteria;
- final report with verified benefits and remaining risks.

## 9. Always-on agents and long-running automation

Use the existing AI Coding Hub, Engineering OS, event inbox, checkpoint/recovery and event-driven hook contracts. An always-on agent is a bounded task execution mode, not a new independent source of truth.

Required controls:
- explicit trigger source: event, schedule or operator request;
- deduplication and idempotency key;
- task scope, repository, allowed paths and tool permissions;
- concurrency, budget, runtime and wall-clock limits;
- checkpoint and recovery behavior;
- cancellation and stale-task handling;
- failure visibility and human escalation;
- immutable run/attempt evidence;
- approval before external writes, pushes, merges, releases, deployments or destructive operations.

Start with read-only repository monitoring or CI triage. Do not give background agents unrestricted shell access or treat hooks as the security boundary. A scheduled trigger does not grant authorization.

## 10. CI and test-impact strategy

Reuse the existing modernization and test-impact guidance and the repository's actual build graph. For Nx projects, use the inspected Nx project graph and affected targets; for other repositories, use their established dependency/test mapping.

Recommended sequence:
1. detect the changed files and base revision;
2. map changes to affected modules, public contracts and risk areas;
3. select deterministic targeted checks;
4. run integration and E2E tests for affected behavior;
5. run broader regression according to risk and release policy;
6. record selected tests, skipped tests, reasons, results and duration;
7. periodically compare selected tests with full-suite runs to measure missed-impact risk.

AI may help classify ambiguous changes, but deterministic dependency data and explicit risk rules must constrain selection. A green selected test set is not proof that unselected behavior is unaffected. Never report a CI pass when no jobs ran.

## 11. Implementation sequence for future agents

This sequence is subordinate to the current platform roadmap and open PR reconciliation. It is not a new phase-numbering system.

| Order | Work package | Reuse | Exit condition |
|---:|---|---|---|
| 0 | Re-audit main, instructions, registries, schemas, tests, branches, open/closed PRs and current CI | Conversation-to-repository preflight; PRs #184–#195 | No duplicate work; canonical base and owner identified |
| 1 | Skill inventory and gap analysis | registry/skills.json, skill packages, Agent Intelligence and model-skill routing | Each existing skill has an owner, purpose, trigger, runtime caveats and test status |
| 2 | Skill evaluation expansion | R30 model/skill evaluation and A63 Agent Intelligence evaluation | Positive, paraphrased, negative, functional, security and portability cases exist for selected pilot skills |
| 3 | Agent pattern selection | Agent Intelligence profiles, workflow catalog, task DAG and control-plane contracts | Tasks select single/sequential/parallel/supervisory patterns with explicit rationale and constraints |
| 4 | Repository adoption pilot | Installer, packs, instructions, review-loop and project onboarding | One repository completes repeatable workflows with measured acceptance and no settings/permission regression |
| 5 | Application modernization pilot | Modernization plan, task/evidence contracts, test-impact and rollback guidance | One bounded proof of concept demonstrates behavior parity and reversible migration |
| 6 | Bounded always-on pilot | Hub event/task/run/checkpoint/recovery and MCP automation | Read-only or synthetic task proves deduplication, timeout, cancellation, audit and human escalation |
| 7 | Evidence-based rollout | Existing metrics, routing and evaluation contracts | Expansion is approved only after comparable results show net engineering benefit |

Do not start a later work package merely because its documentation exists. Check its dependencies, current PR status, runtime evidence and human approvals first.

## 12. Acceptance criteria

A future implementation is acceptable only when:
- existing canonical documents, schemas, registries and PRs were inspected first;
- no duplicate orchestrator, task database, scheduler, agent registry, skill registry, memory store or provider router was created;
- provider/model identity, agent role, skill selection, plan entitlement, usage and concurrency remain separate;
- selected skills have positive and negative activation tests plus functional and security tests;
- execution pattern selection is justified by task complexity and measurable benefit;
- parallel work has isolated worktrees and non-overlapping file ownership;
- modernization preserves characterized behavior and includes rollback;
- always-on work is bounded, idempotent, cancellable and auditable;
- CI/test-impact claims include actual commands, jobs and results;
- independent verification covers acceptance criteria;
- no secrets, private account data or project-specific source code are added to this public repository;
- external, destructive, paid, merge, release and deployment actions remain approval-gated;
- documentation distinguishes proposed, specified, implemented, tested, verified and deployed states.

## 13. Risks and failure handling

| Risk | Required mitigation |
|---|---|
| Skill sprawl and overlapping triggers | Inventory first; negative-trigger tests; owner and deprecation policy |
| Provider-specific assumptions | Runtime/version compatibility evidence; provider-neutral contracts |
| Multi-agent coordination overhead | Single-agent baseline; task-pattern selection; budget and concurrency caps |
| Shared-file conflicts | Worktree isolation, owner_files and integration gate |
| False completion claims | Independent verifier and evidence-backed state transition |
| Legacy behavior regression | Characterization/differential tests, staged waves and rollback |
| Background runaway work | Idempotency, deadlines, cancellation, budgets and human escalation |
| CI cost growth | Deterministic test-impact selection, periodic full-suite comparison |
| Sensitive data leakage | Scope filtering, redaction, private runtime storage and least privilege |
| Stale or conflicting knowledge | Source provenance, freshness, trust state and governed promotion |

Rollback means reverting the scoped branch/PR or migration wave, restoring the last verified configuration/data backup, and re-running the baseline checks. Do not delete the legacy path or source data until the owner accepts the migration.

## 14. Benefits and measurement

| Capability | Expected engineering benefit | Evidence |
|---|---|---|
| Better skills | More consistent execution with less repeated prompting and lower context overhead | Activation accuracy, task acceptance, context size, corrections |
| Pattern selection | Lower coordination overhead while retaining specialization for complex work | Cost/time per accepted task, integration conflicts, quality |
| Adoption playbook | Repeatable setup across repositories and reduced onboarding friction | Setup time, workflow reuse, policy/test compliance |
| Modernization workflow | Safer incremental changes and preserved business behavior | Differential test results, defects, rollback rate, performance and maintenance metrics |
| Always-on automation | Faster detection and triage without uncontrolled autonomy | Detection latency, duplicate rate, false positives, recovery and approval audit |
| Test-impact analysis | Shorter feedback loops without hiding regressions | CI duration, selected-test precision/recall, missed regressions |

No productivity, cost, accuracy or runtime improvement is claimed by this documentation change. Establish baselines and measure a controlled pilot.

## 15. Rollback and change management

This PR is documentation-only. Revert the documentation commit or PR if the crosswalk conflicts with the canonical architecture. For later runtime changes, use the existing owner-specific rollback contracts; do not treat documentation rollback as a substitute for application/data rollback.

Update this guide when canonical contracts, provider capabilities or accepted implementation evidence change. Preserve the audit date and distinguish new evidence from prior proposals.

## 16. References

### Canonical repository documents
- [AI Native Engineering Control Plane](ai-native-engineering-control-plane.md)
- [Agent Intelligence architecture](agent-intelligence-architecture.md) and [implementation plan](agent-intelligence-implementation-plan.md)
- [Model and skill routing architecture](model-skill-routing-architecture.md) and [evaluation protocol](model-skill-routing-evaluation.md)
- [AI-Native Automation and Agent-Team Patterns](ai-native-automation-and-agent-team-patterns.md)
- [AI Native Software Engineering modernization plan](ai-native-engineering-modernization-plan.md)
- [Claude Code event-driven MCP automation](claude-code-event-driven-mcp-automation.md)
- [Claude Code memory and Second Brain integration](claude-code-memory-and-second-brain-integration.md)
- [Integrated implementation sequence](ai-native-engineering-integrated-implementation-sequence.md)
- [Discussion-to-implementation map](ai-native-discussion-to-implementation-map.md)

### External guide set
- [Scaling Agentic Coding Across Your Organization](https://claude.com/resources/guides/scaling-agentic-coding-across-your-organization)
- [The Code Modernization Playbook](https://claude.com/resources/guides/the-code-modernization-playbook)
- [The Complete Guide to Building Skills for Claude](https://claude.com/resources/guides/the-complete-guide-to-building-skills-for-claude)
- [Building Effective AI Agents](https://claude.com/resources/guides/building-effective-ai-agents)
