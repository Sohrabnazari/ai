# AI templates and skills

This folder is a generic kit. Copy it into another project when you want to test it there. It does not contain a folder per product. `copy-into.sh` generates the ticket files in the project you pass.

The session model is Sonnet. The advisor is Opus. Sub-agents are Haiku. ChatGPT uses Terra, Sol, and Luna. Grok uses `grok` for every role, with review in a fresh read-only pass. `applications` in the agent config is a default list. Replace it from the target repo.

## Structure

Four layers. A change in one layer does not replace another. The rules are in [ARCHITECTURE.md](ARCHITECTURE.md).

```text
README.md                         this file
ARCHITECTURE.md                   ownership rules; read this before moving files
copy-into.sh                      wrapper; the script is installer/copy-into.sh
core/instructions/AGENTS.md       shared rules, one copy
providers/claude/                 Claude settings, hook, CLAUDE.md pointer
providers/codex/                  Codex reads AGENTS.md; no config file in this kit
providers/cursor/                 Cursor rules, including the Terra / Sol / Luna workflow
providers/gemini/                 Gemini settings and GEMINI.md
providers/grok/                   Grok workflow and the rules pointer
packs/frontend/                   frontend pack
packs/review-loop/                review-loop pack; declares a dependency on frontend
skills/                           skills for npx skills add; not copied into every pack
installer/                        copy-into.sh and the ownership notes
registry/                         pack, provider, and skill index
```

Running the review-loop on a target generates this inside that project. These paths are not product folders in this repo:

```text
<target>/
  .claude/agents/ticket-explorer.md
  .claude/agents/ticket-worker.md
  .claude/agents/ticket-reviewer.md
  .claude/agents/ticket-test-runner.md
  .claude/skills/review-loop/SKILL.md
  .claude/settings.json
  .cursor/agents/read-only-explorer.md
  .cursor/agents/module-worker.md
  .cursor/agents/code-reviewer.md
  .cursor/agents/verifier.md
  .cursor/rules/review-loop.mdc
  providers/claude.md
  providers/chatgpt.md
  providers/grok.md
  prompts/orchestrator.md
  prompts/ticket-worker.md
  tickets/software-engineering-plan.md
  tickets/BOARD.md
  tickets/PROJECT.md
  tickets/TICKET.template.md
  tickets/evidence.template.json
  tickets/evidence.template.md
  tickets/<id>.evidence.json    written per ticket, from the verifier
  AGENTS.md                 shared rules, created only when the target has none
  CLAUDE.md                 starts with @AGENTS.md
  GEMINI.md
  GROK.md                   pointer only; Grok loads AGENTS.md itself
  .gemini/settings.json     context file is AGENTS.md
  .cursor/rules/agents-md.mdc
  .grok/rules/agents-md.md  pointer only
```

The frontend command also writes `ai.config.json` (checks on, only when missing), `ai.config.quiet.json` (checks off), `.mcp.json` (only when missing), and the frontend skill.

## Apply

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

The first command is the frontend kit. The second is the review loop. Re-running either one does not duplicate the Claude or agents blocks, and it does not replace an existing `AGENTS.md`. The review-loop command does not replace an existing `ai.config.json` or `.mcp.json`.

After `review-loop`, fill `tickets/PROJECT.md` from that checkout:

- Use `pnpm` when `packageManager` starts with `pnpm`. Otherwise use `npm`.
- `test` becomes `<pm> test`. No `test` script leaves the test command empty.
- `lint` becomes `<pm> run lint`.
- `type-check` or `type:check` becomes `<pm> run <that script>`. With neither, and TypeScript installed, use `<pm> exec tsc --noEmit`.
- When `nx.json` exists, run Nx through those package scripts.
- A `github.com` remote uses `gh pr create`. Any other host keeps an empty command, and the ticket stores the title and body.
- The default branch is the branch `origin/HEAD` points at.
- A linked worktree opens the agent in that directory. A normal clone uses `claude --worktree <branch>`.

## Install by action tag

Pick what you are doing and install the matching packs: `python3 installer/manage.py plan /path/to/project @fullstack @ai-os-core` (list tags with `manage.py tags`). Tags cover web frontend and design, backend, fullstack, AI agents, data/ML, DevOps, video editing, short-form social, personal brand and learning, with honest gaps. See [docs/ai-os-action-tags.md](docs/ai-os-action-tags.md).

## Workflow

Brainstorm, write the plan, implement, test-driven development, review, one worktree per ticket, then finish the branch.

1. Brainstorm the outcome. Read `tickets/software-engineering-plan.md`.
2. Write the plan. Lock `owner_files`. The advisor sees it before implementation.
3. Implement on that ticket's branch, only inside `owner_files`.
4. When the repo has a test runner: failing test, then the change, then the refactor.
5. Read-only review. Fix findings at confidence 75 or above.
6. Run the commands in `tickets/PROJECT.md`. Write `tickets/<id>.evidence.json` from the exit codes.
7. Open the pull request. `done` waits for the advisor and for required commands that exited 0.

Two tickets run together only when their file lists do not overlap. The builder does not set `done`.

| Role | Claude | ChatGPT | Grok |
| --- | --- | --- | --- |
| Builder | sonnet | Terra | grok |
| Advisor | opus | Sol | grok, fresh read-only pass |
| Explore, review, verify | haiku | Luna | grok, fresh read-only pass |

Claude ids in `packs/frontend/settings.json` are `sonnet`, `opus`, and `haiku`, with `CLAUDE_CODE_SUBAGENT_MODEL=haiku` and `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`. Cursor and Grok do not read `advisorModel`.

## Settings for later

`providers/claude/settings/user.settings.json` is the user-scope example. `providers/claude/settings/project.settings.json` is the monorepo example. `copy-into.sh` does not merge those permission files.

The user example allows routine git, Nx, npm, yarn, pnpm, Biome, and Docker commands. It asks before `git push` and `docker push`. `providers/claude/settings/hooks/block-destructive.sh` exits 2 for `rm -rf`, `git push --force`, `git reset --hard`, and `sudo`. The Cursor workflow and the Grok workflow use the same bans. They do not read `.env`, `secrets/`, `~/.aws`, or `~/.ssh`.

Telemetry in the Claude example: `DISABLE_TELEMETRY`, `DISABLE_ERROR_REPORTING`, `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, `SUPERPOWERS_DISABLE_TELEMETRY`.

## Install a skill

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
npx skills add Sohrabnazari/ai --skill backend-stack-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill application-platform-architecture -y -a claude-code
npx skills add Sohrabnazari/ai --skill technology-stack-discovery -y -a claude-code
npx skills add Sohrabnazari/ai --skill performance-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill hono-bun-microservices -y -a claude-code
npx skills add Sohrabnazari/ai --skill authentication-authorization-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill capability-builder -y -a claude-code
npx skills add Sohrabnazari/ai --skill english-coach -y -a claude-code
npx skills add Sohrabnazari/ai --skill ambition-driven-engineering -y -a claude-code
```

`Sohrabnazari/ai` is the short form of https://github.com/Sohrabnazari/ai. Add `--copy` to copy files instead of symlinking them. The skill install does not plant agents or tickets. `copy-into.sh` does that.

Additional task-specific skills, including real-time/SSE, NestJS, Hono/Bun, polyglot, Python, Java, authentication, and Laravel performance guidance, are listed in `install-later.md`. Superpowers is not installed. In Claude Code, user scope, then restart:

```text
/plugin install superpowers@claude-plugins-official
```

Or `/plugin marketplace add obra/superpowers-marketplace` and `/plugin install superpowers@superpowers-marketplace`. Its skills cover brainstorming, writing plans, test-driven development, sub-agents, git worktrees, and code review. That is the same order as the workflow above.

| File | Role |
| --- | --- |
| `skills/frontend-workflow/template/ai.config.example.json` | Checks on. The no-storybook example is the same file. |
| `skills/frontend-workflow/template/ai.config.json` | Checks off. Copied as `ai.config.quiet.json`. |
| `skills/frontend-workflow/template/mcp.json` | Docs, graphify, Playwright, Chrome DevTools, Next DevTools, Ant Design, Context7, and breaking-changes. No `nx-mcp` server. |
| `packs/frontend/claude.settings.json` | Nx plugin and the `/tmp/.nx` sandbox. Applied only when the target has `nx.json`. |
| `packs/frontend/worktrees.md` | One checkout per ticket. |
| `packs/review-loop/software-engineering-plan.md` | The ten engineering steps, the completion contract, and the review rounds, copied to `tickets/software-engineering-plan.md` when the project has no plan yet. |
| `packs/review-loop/tickets/BOARD.md` | Status weights. Progress is `sum(size × weight) / sum(size)`. |

## AI Native Software Engineering platform

- [AI-generated content provenance and human verification](docs/ai-content-provenance-and-human-verification.md)

The target system connects five independently owned planes: Global Brain, per-project Brains, Engineering OS, AI Coding Hub, and isolated remote workers. This repository remains the reusable distribution plane for contracts, templates, skills, provider adapters, capability packs, and safe installation.

- [TypeScript service stack: Bun, Hono, Next.js, PostgreSQL, Redis and observability](packs/production-engineering/guides/typescript-service-stack.md)
- [Effect-TS contract-first service architecture](packs/production-engineering/guides/effect-typescript-contract-first-stack.md) — optional typed-contract profile for API, RPC, MCP, CLI, AI and long-running operations; not a mandatory platform stack.
- [Design-first AI-native engineering playbook](docs/design-first-ai-native-engineering-playbook.md)
- [Ambition-driven agent execution](docs/ambition-driven-agent-execution.md) — outcome-first altitude, professional depth, cross-disciplinary range, and independent verification.
- [Action-tagged cross-domain AI OS composition](docs/action-tag-driven-ai-os-composition.md) — extensible action tags, AI-callable execution contracts, specialist bot teams, portable provider adapters and cross-domain project/workspace workflows.
- [Claude Code: 32 workflow techniques mapped to AI-native engineering](docs/claude-code-32-techniques-engineering-mapping.md)
- [Skills and plugins catalog](docs/skills-and-plugins-catalog.md)
- [LLM Wiki: governed knowledge compounding](docs/llm-wiki-knowledge-compounding.md)
- [GraphRAG for the Global and Project Brain](docs/ai-native-graphrag-architecture.md)
- [Claude Code event-driven MCP automation](docs/claude-code-event-driven-mcp-automation.md)
- [AI-native discussion-to-implementation map](docs/ai-native-discussion-to-implementation-map.md)
- [Decision Models and Agentic Operating-System Patterns](docs/decision-models-and-agentic-os-patterns.md) — bounded decision-model use cases, ARMS ownership, evaluation-first rollout and future-agent priorities.
- [Agent harness engineering](docs/agent-harness-engineering.md)
- [Claude Code memory systems and Second Brain integration](docs/claude-code-memory-and-second-brain-integration.md)
- [GraphRAG Brain retrieval architecture](docs/graphrag-brain-retrieval.md)
- [AI-native GraphRAG architecture](docs/ai-native-graphrag-architecture.md)
- [Cost-aware multi-provider agent routing](docs/cost-aware-multi-provider-agent-routing.md)
- [Subscription-first AI-native operations runbook](docs/subscription-first-ai-native-operations-runbook.md)
- [Supervised local agent execution worker](docs/supervised-local-agent-execution-worker.md)
- [Local-first companion and developer-workstation non-interference](docs/ai-native-local-first-companion-and-observability.md)
- [Herdr multi-agent terminal workspace](docs/herdr-multi-agent-terminal-workspace.md)
- [Integrated platform blueprint](docs/platform-integration-blueprint.md)
- [End-to-end roadmap and delivery chart](docs/platform-roadmap.md)
- [Platform data model and ownership](docs/platform-data-model.md)
- [Implementation boundaries](docs/platform-implementation-boundaries.md)
- [Machine-readable roadmap](registry/platform-roadmap.json)
- [Brain taxonomy and scope policy](docs/brain-taxonomy.md)
- [GraphRAG for the Global Brain and Project Brains](docs/graphrag-brain-retrieval.md)
- [Canonical task state machine](docs/task-state-machine.md)

The integrated roadmap tracks 39 milestones: 1 merged, 6 represented by open stacked draft PRs, 8 in progress, and 24 planned across the template, Brain, Engineering OS, Hub, and Agent Intelligence tracks. These are milestone counts, not effort-weighted completion percentages. CI validates roadmap and contract fixtures with `python3 tests/platform/validate_roadmap.py`, `python3 tests/platform/validate_contracts.py`, and `python3 tests/platform/validate_agent_intelligence.py`.

The remote AI hub is a separate runtime product. It consumes pinned versions of this kit; keep its server code, secrets, databases, and worker images out of this repository. See [remote hub architecture](docs/remote-ai-hub-architecture.md), [implementation plan](docs/remote-ai-hub-implementation-plan.md), and [provider execution matrix](docs/provider-execution-matrix.md).


## Phase 9 — Brain ingestion, concurrency, and Hub preflight

The next implementation slice adds immutable, scope-aware Brain ingestion contracts (B3), Engineering OS ownership leases and conflict rules (E3), and a reproducible H0 provider/worker experiment protocol. These are contracts and validators, not running services. See [B3 ingestion](docs/brain-ingestion-contract.md), [E3 ownership](docs/engineering-ownership-contract.md), and [H0 validation](docs/h0-validation-plan.md).

The platform roadmap currently tracks 31 milestones: 1 merged, 6 represented by open stacked draft PRs, 7 active on implementation branches, and 17 planned. Phase 9 moves B3, E3, and H0 into active contract implementation; it does not count unexecuted provider experiments as completed.


## Phase 9 — Brain ingestion, concurrency, and Hub preflight

The next implementation slice adds immutable, scope-aware Brain ingestion contracts (B3), Engineering OS ownership leases and conflict rules (E3), and a reproducible H0 provider/worker experiment protocol. These are contracts and validators, not running services. See [B3 ingestion](docs/brain-ingestion-contract.md), [E3 ownership](docs/engineering-ownership-contract.md), and [H0 validation](docs/h0-validation-plan.md).

The platform roadmap currently tracks 31 milestones: 1 merged, 6 represented by open stacked draft PRs, 7 active on implementation branches, and 17 planned. Phase 9 moves B3, E3, and H0 into active contract implementation; it does not count unexecuted provider experiments as completed.


## Phase 10 — Agent Intelligence & Compatibility

Phase 10 adds a provider-independent agent registry, instruction/pattern governance, context compilation, workflow catalog, compatibility evidence, and evaluation plan. The seven prompt-research repositories are metadata-only research sources; they are not runtime dependencies and their prompt contents are not vendored.

- [Agent Intelligence architecture](docs/agent-intelligence-architecture.md)
- [Research governance and trust policy](docs/agent-prompt-research-governance.md)
- [Phase 10 implementation plan](docs/agent-intelligence-implementation-plan.md)
- [Research source registry](registry/agent-research-sources.json)

Phase 10 contains 8 milestones (A1–A8). A1 is in progress with the source catalog, governance policy, schemas, and CI validator. A2–A8 remain planned. Contract/documentation progress is tracked separately from runtime/evaluation evidence.


## Phase 11 — Claude Subscription Orchestration & Efficiency

The Claude-only execution profile routes tasks across runtime-verified Haiku, Sonnet, and Opus capabilities using task complexity, risk, scope, uncertainty, autonomy, and existing skill matches. It adds evidence-based escalation, bounded concurrency, independent verification, usage telemetry, and policy evaluation. This phase does not use API billing or external model providers.

- [Phase 11 architecture](docs/claude-subscription-orchestration-architecture.md)
- [Claude Ultra engineering efficiency and Opus 5.5 guidance](docs/claude-ultra-efficiency-architecture.md)
- [Claude Ultra efficiency implementation plan](docs/claude-ultra-efficiency-implementation-plan.md)
- [Context-efficient parallel agent execution plan](docs/context-parallel-efficiency-adoption-plan.md)
- [Phase 11 implementation plan and progress](docs/claude-subscription-orchestration-plan.md)
- [Routing policy](registry/claude-routing-policy.json)
- [Runtime capability example](registry/claude-runtime-capabilities.example.json)

Phase 11 contains 7 milestones (C1–C7). This branch represents all 7 contract areas; runtime evidence remains 0/7 until the Claude Code adapter, orchestrator, and usage source are implemented and tested. See the [Phase 11 roadmap and chart](docs/platform-roadmap.md#phase-11--claude-subscription-orchestration--efficiency).

The integrated roadmap tracks 46 milestones across Phases 1–11: 31 platform milestones, 8 Phase 10 Agent Intelligence milestones, and 7 Phase 11 Claude orchestration milestones. Contract delivery and runtime evidence are reported separately.


## Phase 12 — Portable Claude Max machine kit

Phase 12 makes the Claude Code setup reusable across machines without transferring credentials or copying a developer's home directory. It adds a versioned machine profile, host diagnostics and integrity-checked profile export/import. Authentication is completed locally on every machine.

- Implementation plan and progress: docs/phase-12-portable-claude-runtime.md
- Machine profile schema: schemas/machine-profile.schema.json
- Portable Claude Max profile: profiles/claude-max.json

```bash
python3 installer/machine.py detect
python3 installer/machine.py doctor
python3 installer/machine.py export --output ./claude-max-portable.tar.gz
python3 installer/machine.py import ./claude-max-portable.tar.gz
```

The profile is portable configuration only. It does not transfer Claude authentication, OAuth/session files, API keys, shell variables, MCP secrets, SSH keys, project source, or private Brain data. Use the existing installer/manage.py to attach capability packs to a target project after reviewing its dry-run plan.

Phase 12 tracks 7 milestones: P1–P7 are in progress; none is accepted complete. P5 has competing draft implementations in PRs #76/#78/#79; P6 has competing evidence implementations in PRs #77/#80. This branch stacks on P6 variant #77 and adds P7 recovery contracts; consolidate the competing P5/P6 drafts before merge.


### Phase 12 P4 — cross-platform bootstrap

Inspect the machine and review the generated plan before applying package-manager actions:

```bash
python3 installer/bootstrap.py detect
python3 installer/bootstrap.py plan
python3 installer/bootstrap.py apply
python3 installer/bootstrap.py upgrade
```

The bootstrap supports Linux package managers (apt, dnf, apk, pacman, zypper), Homebrew on macOS, and WinGet on Windows. It only executes fixed argument arrays through the detected package manager after the explicit `apply` command. It does not use shell execution, download-and-execute scripts, inspect Claude authentication, or transfer credentials. The `upgrade` subcommand prints Homebrew, WinGet, or native-installer update commands without executing them. On Linux, the official native Claude Code installer is shown as a manual step rather than piped into a shell by this tool. See [Phase 12 plan](docs/phase-12-portable-claude-runtime.md#seven-milestones).

P4 is now **in progress**; Phase 12 has 4/7 milestones in progress and 3/7 planned. Package-manager success on a real macOS/Windows/Linux host remains a separate smoke-test requirement.


### Phase 12 P6 — Claude Code runtime compatibility

The capability matrix separates CLI documentation/flag support from real runtime evidence. It records the exact CLI version and host, then tracks sessions, subagents, worktrees, cancellation, and schema-validated structured output.

\`\`\`bash
python3 tools/claude_cli_compatibility.py init
python3 tools/claude_cli_compatibility.py report ~/.local/share/ai-dev-kit/runtime-evidence/claude-code-capabilities.json
\`\`\`

See [P6 test scenarios and evidence rules](docs/phase-12-runtime-compatibility.md). Existing [PR #61 Haiku preflight](https://github.com/Sohrabnazari/ai/pull/61) is reused for its bounded JSON smoke test; this matrix adds the remaining capability evidence. The committed example is intentionally unverified (0/5).


### Phase 12 P7 — Usage-aware orchestration and recovery

P7 adds versioned run checkpoints, an authoritative subscription-usage gate, and an append-only recovery event contract. It reuses Phase 11 usage events and P6 runtime capability evidence; it does not add a runtime scheduler or store credentials/session IDs.

~~~bash
python3 tools/claude_recovery_contracts.py
python3 tests/machine/test_claude_recovery_contracts.py
~~~

Phase 12 now has 7/7 milestones in progress and 0/7 accepted complete. P7 contract artifacts are present; live pause/resume and runtime recovery remain unverified.


## Phase 12 P8 — Account entitlement discovery

P8 adds an offline-first, sanitized Claude account entitlement snapshot. It distinguishes first-party subscription authentication from API/third-party access, records plan tier and per-feature evidence, and keeps unknown/conditional features disabled until verified. It never reads credentials or infers quota. See [P8 guide](docs/phase-12-account-entitlement-discovery.md), [schema](schemas/claude-account-entitlement.schema.json), and the deliberately unverified [example](registry/claude-account-entitlement.example.json).

Validate: `python3 tools/claude_entitlements.py registry/claude-account-entitlement-snapshot.example.json` and `python3 tests/machine/test_claude_entitlements.py`.

## Claude Code MCP v2 runtime readiness

The Claude Code 2.1.321 baseline uses the MCP TypeScript SDK 2.0 client runtime and negotiates the MCP 2026-07-28 protocol revision with compatible servers. The compatibility matrix, existing eight-server template inventory, legacy fallback policy, and five-phase adoption plan are in [Claude Code MCP v2 readiness](docs/claude-code-mcp-v2-readiness.md).

Validate the registry against the current MCP template:

~~~bash
python3 tools/validate_claude_mcp_compatibility.py
python3 tests/machine/test_claude_mcp_compatibility.py
~~~

No live server protocol negotiation is claimed. Keep server versions pinned before team-wide rollout, keep secrets out of shared configuration, and do not enable global legacy negotiation.

The follow-up [MCP server skills and extensions adoption specification](docs/mcp-server-skills-and-extensions-adoption.md) defines safe use of server-provided skills, long-running Tasks, MRTR elicitation, provenance, permission boundaries, and staged rollout. It extends the existing architecture; it does not add another skill registry or task store.

## AI Native Engineering Control Plane

The integrated implementation guide connects the existing Global Brain, Project Brains, Engineering OS, AI Coding Hub, workers, provider adapters and Claude Code capabilities without creating duplicate state owners. It also maps the five Second Brain maturity levels and the Idea-to-MVP delivery lifecycle.

- [AI Native Engineering Control Plane](docs/ai-native-engineering-control-plane.md)
- [Read-only modernization and upgrade plan](docs/ai-native-engineering-modernization-plan.md)
- [Machine-readable ownership and phase map](registry/ai-native-control-plane-integration.json)
- [Integration schema](schemas/ai-native-control-plane-integration.schema.json)

Validate the integration contracts:

~~~bash
python3 tools/validate_ai_native_control_plane.py
python3 tests/platform/test_ai_native_control_plane.py
~~~


## Design-first AI Native engineering

The design-first playbook turns the engineering principles into a repeatable workflow. The discussion map connects the recent AI-native engineering discussions to existing architecture owners and implementation steps, including the Software Agency workspace, stage-gated delivery and agent-team requirements.

- [Design-first AI Native engineering playbook](docs/design-first-ai-native-engineering-playbook.md)
- [Autonomous Research for AI-Native Software Engineering](docs/auto-research-engineering.md)
- [AI-Native Automation and Agent-Team Patterns](docs/ai-native-automation-and-agent-team-patterns.md)
- [Discussion-to-implementation map](docs/ai-native-discussion-to-implementation-map.md)
- [Unified multi-agent conversation orchestration](docs/unified-multi-agent-conversation-orchestration.md)
- [T3 Code multi-provider orchestration boundary](docs/t3-code-multi-provider-orchestration-boundary.md)
- [Agent architecture and safe operations](docs/ai-native-agent-architecture-and-safe-operations.md)
- [Supervised local agent execution worker](docs/supervised-local-agent-execution-worker.md)
- [AI-native agent architecture and safe operations](docs/ai-native-agent-architecture-and-safe-operations.md)


The [AI-Native Automation and Agent-Team Patterns](docs/ai-native-automation-and-agent-team-patterns.md) guide connects Dify workflows, AIDA-derived specialist roles, Personal Visibility agency packs, runtime evaluation and event-driven hooks into one implementation sequence. It reuses existing platform authorities and does not introduce another orchestrator or task store.

## Integrated implementation guide

- [AI-Native Engineering: Integrated Implementation Sequence](docs/ai-native-engineering-integrated-implementation-sequence.md) — unified adoption order for control plane, agents, routing, memory, retrieval, hooks and verification.
- [Anthropic Agentic Engineering Practices](docs/anthropic-agentic-engineering-practices.md) — source crosswalk and implementation contract for skills, agent patterns, adoption, modernization and bounded automation.


## Backend and database engineering

- [Laravel database performance](docs/backend-engineering/laravel-database-performance.md) — numeric video metadata, deterministic resolution/duration sorting, independent short/long result limits, index design, query-plan verification, and safe migration/backfill guidance.
- Installable skill: `npx skills add Sohrabnazari/ai --skill laravel-database-performance -y -a claude-code`.


## Gaming YouTube content strategy

Install the specialist gaming ideation, title, thumbnail and script skill alongside the existing short-form and video-editing capabilities:

```bash
npx skills add Sohrabnazari/ai --skill gaming-content-strategy -y -a claude-code
```

The `@short-form-social` action tag includes this skill. Research snapshots and limitations: [gaming content patterns](packs/media-shorts/gaming-content-patterns.md).
