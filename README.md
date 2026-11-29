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
  tickets/SE-PLAN.md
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

## Workflow

Brainstorm, write the plan, implement, test-driven development, review, one worktree per ticket, then finish the branch.

1. Brainstorm the outcome. Read `tickets/SE-PLAN.md`.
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
```

`Sohrabnazari/ai` is the short form of https://github.com/Sohrabnazari/ai. Add `--copy` to copy files instead of symlinking them. The skill install does not plant agents or tickets. `copy-into.sh` does that.

Other skills, and Superpowers, are in `install-later.md`. Superpowers is not installed. In Claude Code, user scope, then restart:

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
| `packs/review-loop/se-plan.md` | The nine engineering steps copied to `tickets/SE-PLAN.md` when that file is missing. |
| `packs/review-loop/tickets/BOARD.md` | Status weights. Progress is `sum(size × weight) / sum(size)`. |

## AI Native Software Engineering platform

The target system connects five independently owned planes: Global Brain, per-project Brains, Engineering OS, AI Coding Hub, and isolated remote workers. This repository remains the reusable distribution plane for contracts, templates, skills, provider adapters, capability packs, and safe installation.

- [Integrated platform blueprint](docs/platform-integration-blueprint.md)
- [End-to-end roadmap and delivery chart](docs/platform-roadmap.md)
- [Platform data model and ownership](docs/platform-data-model.md)
- [Implementation boundaries](docs/platform-implementation-boundaries.md)
- [Machine-readable roadmap](registry/platform-roadmap.json)
- [Brain taxonomy and scope policy](docs/brain-taxonomy.md)
- [Canonical task state machine](docs/task-state-machine.md)

The roadmap tracks 31 milestones: 1 merged foundation, 6 open draft PRs (Phases 2–7), 4 in-progress contracts (B1, B2, E1, E2) on the current implementation branch, and 20 planned milestones. CI validates roadmap and contract fixtures with `python3 tests/platform/validate_roadmap.py` and `python3 tests/platform/validate_contracts.py`.

The remote AI hub is a separate runtime product. It consumes pinned versions of this kit; keep its server code, secrets, databases, and worker images out of this repository. See [remote hub architecture](docs/remote-ai-hub-architecture.md), [implementation plan](docs/remote-ai-hub-implementation-plan.md), and [provider execution matrix](docs/provider-execution-matrix.md).


## Phase 9 — Brain ingestion, concurrency, and Hub preflight

The next implementation slice adds immutable, scope-aware Brain ingestion contracts (B3), Engineering OS ownership leases and conflict rules (E3), and a reproducible H0 provider/worker experiment protocol. These are contracts and validators, not running services. See [B3 ingestion](docs/brain-ingestion-contract.md), [E3 ownership](docs/engineering-ownership-contract.md), and [H0 validation](docs/h0-validation-plan.md).

The platform roadmap currently tracks 31 milestones: 1 merged, 6 represented by open stacked draft PRs, 7 active on implementation branches, and 17 planned. Phase 9 moves B3, E3, and H0 into active contract implementation; it does not count unexecuted provider experiments as completed.


## Phase 9 — Brain ingestion, concurrency, and Hub preflight

The next implementation slice adds immutable, scope-aware Brain ingestion contracts (B3), Engineering OS ownership leases and conflict rules (E3), and a reproducible H0 provider/worker experiment protocol. These are contracts and validators, not running services. See [B3 ingestion](docs/brain-ingestion-contract.md), [E3 ownership](docs/engineering-ownership-contract.md), and [H0 validation](docs/h0-validation-plan.md).

The platform roadmap currently tracks 31 milestones: 1 merged, 6 represented by open stacked draft PRs, 7 active on implementation branches, and 17 planned. Phase 9 moves B3, E3, and H0 into active contract implementation; it does not count unexecuted provider experiments as completed.


## Brain agent workforce, learning, and content

- [Brain Agent Workforce architecture](docs/brain-agent-workforce-architecture.md)
- [Agent role registry](registry/brain-agent-workforce.json)
- [Durable Brain workflows](registry/brain-workflows.json)
- [Learning journey schema](schemas/learning-journey.schema.json)
- [Content brief schema](schemas/content-brief.schema.json)

Phase 10 adds reusable contracts for specialist agent roles, research-to-knowledge ingestion, goal-to-learning journeys, and knowledge-to-content production. These are validated definitions and fixtures, not a deployed Brain runtime or automatic publishing service. See the Phase 10 section in [the platform roadmap](docs/platform-roadmap.md) and the [machine-readable roadmap](registry/platform-roadmap.json).

## Phase 11 — Personal AI Toolchain Integration

- [Integration architecture and rollout](docs/personal-ai-toolchain-integration.md)
- [Sanitized example profile](registry/personal-ai-toolchain-profile.example.json)
- [Profile schema](schemas/personal-ai-toolchain-profile.schema.json)

Phase 11 connects existing local provider settings, skills, MCP servers, instructions, agent definitions, and worktrees to the platform through a normalized, auditable profile. The example is limited to Claude Code and Grok, with two isolated Claude account slots and one Grok slot. Cursor remains an IDE; Codex configuration is preserved as inactive legacy input. The profile contains no credentials and marks provider authentication/concurrency as unprobed.

The Phase 11 plan has six contract milestones (T11–T16). The profile/schema, configuration precedence, skill selection, MCP policy, provider-slot routing, and autonomy/worktree policies are represented in this branch. Live CLI probes, adapter execution, remote scheduling, and dashboard/runtime integration remain future work.


### Phase 11.7 — Account entitlement preflight

- [Account entitlement preflight guide](docs/account-entitlement-preflight.md)
- [Sanitized account registry example](registry/account-entitlements.example.json)
- [Account entitlement schemas](schemas/account-entitlement.schema.json)

The preflight records provider authentication transport separately from a manually verified plan tier and actual remaining usage. Its optional Claude probe uses the documented read-only `claude auth status --json` command, retains only the allowlisted auth method, and detects API-key/custom-endpoint environment overrides without storing their values. Unknown plans keep paid capabilities unverified; API billing, account rotation, quota pooling, and automatic fallback remain disabled.

The five-step workstream has two implementation phases represented in this branch (2/5, 40% by phase count). No local account has been probed and no provider runtime entitlement has been verified by this PR.
