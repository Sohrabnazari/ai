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

The integrated roadmap tracks 47 milestones across the template, Brain, Engineering OS, Remote Hub, Agent Intelligence, and provider-routing tracks: 1 merged, 6 in open draft PRs, 9 in progress, and 31 planned. Counts describe milestone state, not effort-weighted completion.

The remote AI hub is a separate runtime product. It consumes pinned versions of this kit; keep its server code, secrets, databases, and worker images out of this repository. See [remote hub architecture](docs/remote-ai-hub-architecture.md), [implementation plan](docs/remote-ai-hub-implementation-plan.md), and [provider execution matrix](docs/provider-execution-matrix.md).


## Phase 9 — Brain ingestion, concurrency, and Hub preflight

The next implementation slice adds immutable, scope-aware Brain ingestion contracts (B3), Engineering OS ownership leases and conflict rules (E3), and a reproducible H0 provider/worker experiment protocol. These are contracts and validators, not running services. See [B3 ingestion](docs/brain-ingestion-contract.md), [E3 ownership](docs/engineering-ownership-contract.md), and [H0 validation](docs/h0-validation-plan.md).

The platform roadmap tracks 47 milestones: 1 merged, 6 represented by open stacked draft PRs, 9 in progress, and 31 planned. Phase 11 adds the provider-routing workstream; counts are milestone states, not effort-weighted progress.


## Phase 9 — Brain ingestion, concurrency, and Hub preflight

The next implementation slice adds immutable, scope-aware Brain ingestion contracts (B3), Engineering OS ownership leases and conflict rules (E3), and a reproducible H0 provider/worker experiment protocol. These are contracts and validators, not running services. See [B3 ingestion](docs/brain-ingestion-contract.md), [E3 ownership](docs/engineering-ownership-contract.md), and [H0 validation](docs/h0-validation-plan.md).

The platform roadmap tracks 47 milestones: 1 merged, 6 represented by open stacked draft PRs, 9 in progress, and 31 planned. Phase 11 adds the provider-routing workstream; counts are milestone states, not effort-weighted progress.


## Phase 10 — Agent Intelligence & Compatibility

Phase 10 adds a provider-independent agent registry, instruction/pattern governance, context compilation, workflow catalog, compatibility evidence, and evaluation plan. The seven prompt-research repositories are metadata-only research sources; they are not runtime dependencies and their prompt contents are not vendored.

- [Agent Intelligence architecture](docs/agent-intelligence-architecture.md)
- [Research governance and trust policy](docs/agent-prompt-research-governance.md)
- [Phase 10 implementation plan](docs/agent-intelligence-implementation-plan.md)
- [Research source registry](registry/agent-research-sources.json)

Phase 10 contains 8 milestones (A1–A8). A1 is in progress with the source catalog, governance policy, schemas, and CI validator. A2–A8 remain planned. Contract/documentation progress is tracked separately from runtime/evaluation evidence.


## Phase 11 — Adaptive Provider Routing & Cross-Provider Handoff

Phase 11 adds provider-independent task routing, subscription-aware budgets, provider adapter contracts, and checkpointed cross-provider handoff. Claude Code native subscription authentication is the only enabled provider in the initial policy; Codex, Gemini, Grok, and Cursor remain registered but disabled until compatibility evidence, authentication, and explicit budget approval exist.

- [Provider routing architecture](docs/provider-routing-architecture.md)
- [Eight-stage implementation plan and progress](docs/provider-routing-implementation-plan.md)
- [Provider adapter schema](schemas/provider-adapter.schema.json)
- [Routing policy registry](registry/provider-routing.json)

Phase 11 has 8 stages: 0 complete, 1 in progress (R1 contract foundation), and 7 planned. Runtime provider routing and handoff execution remain unimplemented; this repository change supplies contracts and CI validation only.


## Phase 11 workstream reconciliation

Several open draft PRs cover overlapping Claude subscription routing, model/skill routing, usage accounting, provider handoff, and orchestration contracts. Review their dependencies and shared schema ownership before starting another implementation:
- [Phase 11 workstream reconciliation](docs/phase-11-workstream-reconciliation.md)
- [Machine-readable workstream registry](registry/phase-11-workstreams.json)

The coordination registry is a snapshot, not a merge-status source. Draft PR artifacts are not counted as merged, and runtime implementation remains in the separate AI Coding Hub repository.


## Provider account entitlement inventory

Phase 11 R3 follow-up: a private, evidence-backed inventory for available provider accounts, subscription/API billing mode, plan tier, authentication, model capabilities and usage confidence. Reuses PR #50 routing, PR #29 symbolic account slots, PR #26 usage accounting and PR #81's fail-closed unknown-usage gate.

- [Provider account entitlement guide](docs/provider-account-entitlement-inventory.md)
- [Inventory schema](schemas/provider-account-inventory.schema.json)
- [Synthetic inventory example](registry/provider-account-inventory.example.json)
- [Offline inventory CLI](tools/provider_account_inventory.py)

The populated inventory belongs in the operator's private config directory, not this repository. The initial CLI does not log in, inspect credentials, scrape provider websites, or claim real account tiers. Provider-specific read-only probes remain a later phase.


### Phase 11 R3 — Codex account preflight

The provider account inventory now has an opt-in, read-only Codex CLI authentication probe. It checks the documented Codex login-status command but never infers ChatGPT plan tier, model access, or quota from a successful login.

~~~bash
python3 tools/codex_account_preflight.py
python3 tools/codex_account_preflight.py --output ~/.config/ai-native/codex-auth-observation.json
~~~

The output is redacted and local-private (0600). Unknown CLI output stays unknown. Copy the sanitized account record into the private provider inventory only after review. See [R3 account inventory](docs/provider-account-entitlement-inventory.md).
