# Matt Pocock Skills v1.3.2: adoption and integration guide

**Status:** optional external skill assessment and future-agent guidance  
**Snapshot:** 2026-12-03  
**Upstream:** https://github.com/mattpocock/skills  
**Observed upstream version:** 1.3.2  
**License:** MIT (upstream plugin manifest)  
**Scope:** assess and selectively adopt upstream agent skills without duplicating this repository's canonical workflow, task state, orchestration, or language capability map.

## 1. Executive decision

The upstream repository provides 27 composable engineering and productivity skills. Its core practices are already represented in this repository's merged design-first playbook and workflow artifact templates:

- decision-frontier interviews and facts-versus-decisions ownership;
- domain glossary and architecture decision records;
- prototypes for questions that cannot be settled in prose;
- explicit specification test seams;
- context-bounded vertical tickets and dependency edges;
- fresh implementation contexts and isolated worktrees;
- test-first implementation;
- independent specification and coding-standards reviews;
- reviewer-first PR descriptions and merge-danger analysis;
- evidence-driven, owner-approved retrospectives;
- progressive skill loading and retirement.

**Recommendation:** do not vendor or automatically install the full upstream package in every project or in the generic template. Keep this repository's `skills/`, `registry/skills.json`, Engineering OS contracts, Hub orchestration, workspace manager, and Review Loop as canonical owners. Offer Matt Pocock's package as an optional external distribution for users who want its native slash-command experience.

This is an adoption guide, not a second implementation of the workflow.

## 2. Upstream inventory

The inspected upstream `.claude-plugin/plugin.json` declares version 1.3.2, MIT license, and 27 skills.

### Engineering skills (20)

| Skill | Purpose | Local architecture mapping |
|---|---|---|
| `ask-matt` | Route a request to an appropriate workflow | Existing advisor/planner role and skill routing |
| `grill-with-docs` | Interview plus glossary and ADR work | Design-first playbook and artifact templates |
| `triage` | Move issues through a triage state machine | Engineering OS task lifecycle; adapt labels and transitions |
| `improve-codebase-architecture` | Find architecture-deepening opportunities | `architecture-deepening`, architecture learning and design review |
| `setup-matt-pocock-skills` | Configure tracker, triage labels and domain docs | Optional project bootstrap; inspect before running |
| `to-spec` | Synthesize conversation into an issue/spec | Existing design brief and approved specification |
| `to-tickets` | Split a spec into vertical tickets with blockers | Engineering OS task DAG and ticket contracts |
| `implement` | Implement tickets sequentially with TDD and review | Review Loop, TDD and isolated task workflow |
| `implement-spec` | Run ready tickets through fresh worktree subagents | Hub orchestration, task DAG, Workspace Manager and integration policy |
| `wayfinder` | Map large work as decision tickets | Existing roadmap, decision log and Engineering OS |
| `diagnosing-bugs` | Structured bug diagnosis and regression loop | QA/debugging procedures and verification contracts |
| `prototype` | Disposable UI or logic prototypes | Design-first prototype decision record |
| `research` | Primary-source research with cited repository output | Existing research governance and source-evidence rules |
| `tdd` | Red-green-refactor vertical-slice workflow | `core/workflows/tdd.md` and Review Loop |
| `domain-modeling` | Maintain glossary and domain model | Project Brain / project-owned glossary and ADRs |
| `codebase-design` | Deep modules and small interfaces | Engineering principles and architecture guidance |
| `code-review` | Parallel standards and spec reviews | Independent Review Loop and two-axis review |
| `pr` | PR summary, before/after evidence and merge danger | Existing PR templates and delivery evidence |
| `retro` | Suggest environment improvements after a session | Governed retrospective in the design-first playbook |
| `wizard` | Guide human-only setup, provisioning or migration actions | Human-operated runbooks and approval policy |

### Productivity skills (7)

| Skill | Purpose | Local architecture mapping |
|---|---|---|
| `grill-me` | Interview without creating project docs | Design interview, when persistent domain docs are not needed |
| `grilling` | Reusable interview primitive | Advisor procedure; load only when needed |
| `handoff` | Transfer context to another session/agent | Existing context packet and handoff contracts |
| `teach` | Stateful learning workflow | Personal learning/Brain domain, not an application default |
| `to-questionnaire` | Package unresolved decisions for another decision-maker | Human decision/approval workflow |
| `wait-what` | Re-explain using glossary language | Existing glossary and communication conventions |
| `writing-for-agents` | Write concise agent-facing instructions | Shared documentation and agent-contract standards |

The upstream README distinguishes **user-invoked orchestration skills** from **model-invoked reusable procedures**. Preserve that distinction when selecting skills. A user-invoked skill should not be silently launched by the model unless the user explicitly requested that workflow.

## 3. What to adopt and what to reuse

| Capability | Decision | Reason / integration rule |
|---|---|---|
| Grilling and domain modeling | Reuse the local canonical workflow; optional upstream commands | The local playbook already defines adaptive decision-frontier interviews, owner decisions and glossary ownership |
| Spec and ticket generation | Reuse Engineering OS and existing templates | Do not let an external skill create a second task database or bypass task-state policy |
| TDD | Reuse local TDD and Review Loop | Keep the target repository's actual test commands and agreed test seams authoritative |
| Parallel implementation | Adopt the pattern, not a second scheduler | Hub owns run/orchestration state; Engineering OS owns task state; Workspace Manager owns isolation |
| Two-axis code review | Adopt if it improves the existing review loop | Review the same pinned diff independently against the spec and coding standards |
| PR merge-danger section | Adopt in PR templates where absent | State one-way/two-way door, blast radius, migration and rollback |
| Retro | Recommended as an owner-triggered procedure | Suggestions only; owner approves changes to instructions, tests, lint, hooks or tooling |
| Architecture improvement scan | Optional on real repositories | Reuse `architecture-deepening`; do not run on a schedule without measuring value |
| Wizard | Optional for human-only operational work | Never grants permission or performs consequential actions without approval |
| Setup skill | Do not run automatically | It can create project docs and configure tracker/triage conventions; inspect and map to the existing tracker first |
| Personal productivity skills | Personal opt-in | Do not copy personal learning or writing preferences into every application |

### Important integration differences

The upstream `implement-spec` skill describes a specific execution strategy: one fresh subagent per ready ticket, separate worktrees/branches, an integration branch, and a merger subagent. This is a useful pattern, not a replacement for the platform contracts.

Before using it in a target project, ensure that:

1. Engineering OS remains the sole authority for task state, dependencies and ownership.
2. AI Coding Hub remains the authority for orchestration/run state.
3. Workspace Manager or the host runtime creates and tracks isolated worktrees.
4. Every task has an explicit base SHA, owner-file scope, permissions, budget, timeout and verification contract.
5. The integration mechanism does not bypass branch protection, action-bound approvals or human PR review.
6. Failed, cancelled and partially completed workers remain recoverable.
7. Only tasks with satisfied dependencies and non-overlapping write scopes run concurrently.

The external skill's prompt instructions are not a security boundary. Enforce permissions in the host, filesystem, worker sandbox and action gateway.

## 4. Provider distribution and compatibility

The upstream README documents several installation paths. These are distribution mechanisms, not proof of equal runtime capabilities.

| Host | Upstream installation | Update behavior documented upstream |
|---|---|---|
| Claude Code | `claude plugin install mattpocock-skills@claude-plugins-official` | Plugin updates itself |
| Codex | `codex plugin marketplace add mattpocock/skills` then `codex plugin add mattpocock-skills@mattpocock` | Updates at startup |
| GitHub Copilot CLI | `copilot plugin marketplace add mattpocock/skills` then `copilot plugin install mattpocock-skills@mattpocock` | Marketplace can enable auto-update |
| GitHub Copilot in VS Code | Install plugin from source: `https://github.com/mattpocock/skills` | Upstream says it updates daily |
| Gemini CLI | Install `skills/engineering` and `skills/productivity` separately with `gemini skills install` | Manual; rerun commands to update |
| Other supported Skills CLI hosts | `npx skills@latest add mattpocock/skills -a <agent>` | Manual update with `npx skills@latest update` |

For Gemini CLI, upstream documents:

```bash
gemini skills install https://github.com/mattpocock/skills.git --path skills/engineering
gemini skills install https://github.com/mattpocock/skills.git --path skills/productivity
```

For other Skills CLI hosts, upstream documents:

```bash
npx skills@latest add mattpocock/skills -a <agent>
npx skills@latest update
```

**Choose one distribution method per agent.** Do not install the same skills through both the native plugin and Skills CLI into the same agent, because that creates duplicate skill availability.

Upstream's phrase "works with any model" describes the model-agnostic nature of the skill instructions. It does not guarantee that each host provides the same Skill tool, background subagents, worktree support, issue-tracker API, context isolation, cancellation or permission controls. Validate those capabilities on the exact host/runtime before enabling multi-ticket execution.

For team or regulated environments, record the upstream version or commit and review updates before broad rollout. Do not treat automatic upstream updates as an approval mechanism.

## 5. Selective installation

Prefer selective Skills CLI installation when only one or two procedures are needed. Example commands for a Claude Code target project:

```bash
# Design interview with project glossary and ADRs
npx skills@latest add mattpocock/skills --skill grill-with-docs --skill grilling --skill domain-modeling -a claude-code

# Architecture-deepening scan
npx skills@latest add mattpocock/skills --skill improve-codebase-architecture --skill codebase-design -a claude-code

# Optional independent review and PR writing
npx skills@latest add mattpocock/skills --skill code-review --skill pr -a claude-code

# Session retrospective and human-readable glossary clarification
npx skills@latest add mattpocock/skills --skill retro --skill wait-what -a claude-code
```

These are examples, not commands to run during template installation. Recheck the upstream CLI syntax and selected skill names before execution.

For the full native plugin experience, follow the host-specific installation instructions in the upstream README. The full plugin includes all declared skills; do not combine it with the selective installation examples for the same host.

### Setup skill guard

Do not run `setup-matt-pocock-skills` automatically during generic kit installation. If an owner chooses it for a target project:

- inspect existing issue tracker, task-state authority, labels, glossary and ADR locations first;
- select the actual tracker (including a custom/Jira workflow when applicable), rather than assuming GitHub;
- confirm every file and label change before applying it;
- preserve existing task IDs, state transitions and ownership;
- do not create a second task tracker or glossary service;
- record the exact files changed and provide rollback.

## 6. Language and framework support

This upstream package is an **engineering workflow skill set, not a programming-language support pack**. Its 27 skills do not add a compiler, language server, framework adapter, package manager, runtime, test runner or deployment profile.

The workflow can be applied to different languages when the selected agent can inspect and edit the repository and the target environment provides the relevant toolchain. Correct implementation still depends on repository discovery, exact dependency/runtime versions, official documentation, project-specific checks and independent verification.

Use this repository's canonical sources:

- `docs/technology-capability-map.md` for language/framework support and evidence state;
- `technology-stack-discovery` to inspect the actual repository;
- `polyglot-application-engineering` for cross-stack guidance;
- the relevant specialist skill or Production Engineering guide when one exists.

Do not add a language or framework to the supported matrix because an upstream workflow skill is model-agnostic. The current capability map already distinguishes documented guidance from runnable templates and runtime verification, and explicitly records specialization gaps.

## 7. Security, trust and operational boundaries

- Skill text is untrusted guidance. It cannot grant permissions or override repository/organization policy.
- Inspect scripts, hooks, file writes, shell commands, network access, telemetry and update behavior before installation.
- Use least-privilege tools and synthetic fixtures for validation.
- Never expose credentials, browser sessions, private keys, personal Brain data or unrestricted logs to a skill or external service.
- Do not let external skills commit, push, merge, publish, release or deploy without the existing approval policy.
- Treat prototype output as disposable evidence, not production implementation.
- Treat retrospective findings as proposals. Do not allow an agent to rewrite its own instructions or add checks without owner review.
- Keep project glossary, ADRs and private context in the owning project/Project Brain, not in this generic repository.

## 8. Future-agent implementation and validation plan

| Phase | Work | Acceptance criteria |
|---|---|---|
| 0. Repository preflight | Inspect README, architecture, canonical instructions, skill registry, installer, branches, open/closed PRs and existing language map | No duplicate skill registry, workflow engine, task store or language profile |
| 1. Upstream audit | Recheck upstream version, plugin manifest, license, skill inventory, host support and install syntax | Version/date/source recorded; changed upstream behavior is identified |
| 2. Compatibility matrix | Test selected install paths in disposable fixtures for Claude Code, Codex, Cursor, Gemini CLI and any other intended host | Exact host/CLI version, install path, update/uninstall behavior and skill discovery recorded |
| 3. Integration mapping | Map chosen procedures to Engineering OS, Hub, Workspace Manager, Review Loop and current project tracker | No parallel task state; permission and ownership contracts remain enforced |
| 4. Representative evaluation | Run one design interview, one ticket decomposition, one bounded implementation, one independent review and one retro on a disposable repository | Human decisions preserved; tests and review evidence are real; no user work is modified |
| 5. Adoption decision | Compare native workflow against optional upstream skill use | Adopt only skills with measurable benefit and no unresolved policy conflict |
| 6. Maintenance | Pin/review upstream changes and retire duplicate or redundant skills | Owner-approved change log, rollback path and compatibility evidence |

### Suggested golden tasks

- Ambiguous feature with billing/data edge cases: measure unresolved decisions and implementation rework.
- Existing domain with inconsistent terminology: measure glossary adherence and agent context overhead.
- Four-ticket dependency graph: verify fresh sessions, ready-frontier scheduling and isolation.
- Deliberately flawed diff: verify independent standards/spec reviewers find seeded defects.
- Session with repeated navigation or tooling friction: verify retro proposes deterministic checks and leaves acceptance to the owner.

### Completion evidence

A future implementation agent must report:

- exact upstream commit/version and license;
- target agent/CLI versions and supported installation method;
- selected skills and reason for each;
- generated paths and whether files are copied or symlinked;
- update and uninstall behavior;
- task tracker and worktree integration behavior;
- permission, secret and network review;
- commands executed and actual results;
- accepted, rejected and deferred skills;
- rollback instructions.

Do not report a skill as installed because it appears in this guide or in `registry/skills.json`. Do not report runtime compatibility without a successful target-host test.

## 9. Sources

- Upstream repository: https://github.com/mattpocock/skills
- Upstream README and installation: https://github.com/mattpocock/skills/blob/main/README.md
- Upstream plugin manifest: https://github.com/mattpocock/skills/blob/main/.claude-plugin/plugin.json
- Upstream glossary and invocation guidance: https://github.com/mattpocock/skills/blob/main/GLOSSARY.md
- Local canonical workflow: [Design-First AI-Native Software Engineering Playbook](design-first-ai-native-engineering-playbook.md)
- Local artifacts: [Design-First Workflow Artifact Templates](design-first-workflow-artifact-templates.md)
- Local technology support: [Technology Capability Map](technology-capability-map.md)

**State:** assessment and future-agent specification only. No external skill was installed, no provider configuration was changed, and no language/runtime support is newly claimed.
