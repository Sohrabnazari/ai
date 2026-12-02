# Review-loop plan

Status: the templates in this folder implement this plan. `copy-into.sh` has not been run on a live checkout.

The kit lives in `/home/sadad/Workstation/Brain/AI`. Git remote is `git@github.com:Sohrabnazari/ai.git`, branch `main`, commit `9a74d50`. `Brain/Planning` and `Brain/Project` are personal notes. This plan does not read them, write them, or use them as the task board.

The public install source stays https://github.com/Sohrabnazari/ai. The name of this second template is `review-loop`. That name replaces the XBRL board title. There is no XBRL project in this folder.

## What this folder is

`AI/` is the reusable kit. A code checkout under `Brain/Code/<project>` stays the source of truth for that product. Agents edit code only in that checkout, one worktree or branch per ticket. Plans, task templates, evidence templates, and provider roles are files in this folder. `copy-into.sh` is how a later run plants them into a named checkout. This plan does not run that copy.

Current tree on `main`:

- `packs/frontend/` is the Claude frontend kit: Sonnet session, Opus advisor, Haiku `ticket-explorer`, `ticket-test-runner`, and `ticket-reviewer`.
- `skills/frontend-workflow/SKILL.md` is the only file `npx skills add Sohrabnazari/ai` installs today.
- `copy-into.sh` is what writes agents, tickets, configs, and `CLAUDE.md` into a project.
- Ticket statuses already defined: `backlog → explore → plan → implement → test → review → document → pr → done`.
- Two tickets run together only when `owner_files` do not overlap.

`applications` in the four `ai.config` files is `deposit-portal` and `loc-portal`. That list stays until a project changes it.

## Two templates in this folder

Leave the frontend kit in place. Add `review-loop` beside it. Those trees now live at `packs/frontend/` and `packs/review-loop/`. The sketch below is the original file list, not a second copy.

```text
AI/
  packs/frontend/                   # Claude frontend kit
  skills/frontend-workflow/
  packs/review-loop/                # review-loop kit
    agents/claude/
    agents/cursor/
    providers/claude.md
    providers/chatgpt.md
    providers/grok.md
    prompts/orchestrator.md
    prompts/ticket-worker.md
    rules/AGENTS.md
    rules/review-loop.mdc
    software-engineering-plan.md
    tickets/BOARD.md
    tickets/TICKET.template.md
    tickets/PROJECT.md
    tickets/evidence.template.json
    settings.claude.json
  skills/review-loop/SKILL.md
  skills/review-loop/template/      # the files the skill install must ship
```

`copy-into.sh` keeps today's behavior when called with one path. A second argument selects the template:

```bash
./copy-into.sh /absolute/path/to/the/project
./copy-into.sh /absolute/path/to/the/project review-loop
```

The default remains the frontend kit. `review-loop` does not overwrite an existing `ai.config.json` or `.mcp.json`.

## Providers

One role table. ChatGPT names are Luna, Terra, and Sol (the request spelled the middle one tera). Grok is one family: the same model may build and review, and the review still runs in a fresh read-only context. Cursor and Grok do not read Claude's `advisorModel` key. Each provider file names the role, the model id, and the file that tool actually reads.

| Role | Claude | ChatGPT (GPT-5.6 in Cursor) | Grok |
| --- | --- | --- | --- |
| Builder, the session that edits | sonnet | terra | grok |
| Advisor, before the plan is locked and before done | opus | sol | grok |
| Explore, review, and verify | haiku | luna | grok, fresh read-only context |

Claude ids stay the ones in `packs/frontend/settings.json`: `model` sonnet, `advisorModel` opus, `CLAUDE_CODE_SUBAGENT_MODEL=haiku`, `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`.

## Agents the review-loop copy writes

Claude, into `.claude/agents/`:

- `ticket-explorer.md`. Read-only. Haiku. `permissionMode: plan`. Returns paths, lines, and constraints.
- `ticket-reviewer.md`. Read-only. Haiku. `permissionMode: plan`. Reports file, line, what breaks, and confidence from 0 to 100. The parent fixes items at 75 or above. The base branch is the ticket `base` field, then the default branch in `tickets/PROJECT.md`.
- `ticket-test-runner.md`. Haiku. Runs in the current checkout. Does not edit. Reports the command, the exit code, and each failure.

Cursor, into `.cursor/agents/`. These follow the portal worktree agents already in use (`read-only-explorer`, `module-worker`) and add the two review roles. The template text stays generic. It does not say "core banking portal".

- `read-only-explorer.md`. `readonly: true`. Returns paths and conclusions.
- `module-worker.md`. Edits only the files named on the ticket. Runs the checks in `tickets/PROJECT.md`. Reports changed files, results, and blockers. Does not commit.
- `code-reviewer.md`. `readonly: true`. Same report shape as `ticket-reviewer`.
- `verifier.md`. `readonly: true`. Runs the commands in `tickets/PROJECT.md`. Does not edit. Writes the exit codes the evidence file must copy.

Rules:

- `AGENTS.md` and `.cursor/rules/review-loop.mdc` with `alwaysApply: true`. After a non-trivial edit the session calls the reviewer, applies the findings at 75 or above, calls the verifier, and only then asks to move the ticket.
- `settings.claude.json` adds a Stop hook whose command is a reminder to run that loop. The hook does not mark a ticket done.

## Software-engineering steps

`packs/review-loop/software-engineering-plan.md` is the phase list copied into a project as `tickets/software-engineering-plan.md` only when that file is missing. The steps are the work order. Each step links to the ticket ids that carry it. Commands stay blank until someone fills `tickets/PROJECT.md` from that checkout.

1. Requirements. Outcome and constraints, taken from the repo's docs and the current code.
2. Explore. `ticket-explorer` or `read-only-explorer` names the files.
3. Plan. Acceptance criteria, size points, priority, category, and `owner_files`. Advisor reviews this before implement.
4. Implement. One ticket, one branch, only `owner_files`. Failing test first when the repo already has a test runner.
5. Verify. Lint, typecheck, test, and build, using only the commands recorded in `tickets/PROJECT.md`.
6. Review. Read-only reviewer on the diff. Parent fixes items at 75 or above.
7. Evidence. Write `tickets/<id>.evidence.json` from the verifier's exit codes and the commit. A sentence from the builder is not evidence.
8. Document. Update the docs this behavior makes wrong, or record that behavior did not change.
9. Pull request. Commit on the ticket branch. Open the PR with the command in `tickets/PROJECT.md`. Advisor sees the evidence before `done`.

`tickets/PROJECT.md` is filled from the checkout, not from a product name baked into this folder:

- Package manager is `pnpm` when `packageManager` starts with `pnpm`, otherwise `npm`.
- `test`, `lint`, and `type-check` or `type:check` become the matching script commands. With neither typecheck script, and TypeScript installed, the command is `<pm> exec tsc --noEmit`.
- When `nx.json` exists, those commands go through the package scripts.
- A `github.com` remote uses `gh pr create`. Any other host keeps an empty command and the ticket stores the title and body.
- The default branch is the branch `origin/HEAD` points at.
- A checkout that is already a linked worktree opens the agent in that directory. A normal clone starts each independent ticket with `claude --worktree <branch>`.

Filling the software engineering plan and the tickets happens in the checkout passed to `copy-into.sh`. The first pass reads that repo's `package.json`, docs, and current diff. This kit does not store a folder per product.

## Jira-like ticket

`tickets/TICKET.template.md` frontmatter:

- `id`, `title`, `category`, `priority`, `size`
- `status`, `branch`, `base`
- `owner_files`, `blocked_by`, `depends_on`
- `evidence` path

Categories are a field, not a folder: Frontend, Backend, Database, DevOps, Security, Quality, QA, Tooling, Contract, Infrastructure, Planning, Process, Full stack, External dependencies, Parser. A project uses the ones that match its code.

Status values:

| Status | Meaning | Kanban column | Weight |
| --- | --- | --- | --- |
| backlog | Not planned | To do | 0 |
| todo | Ready, files do not overlap an in-progress ticket | To do | 0 |
| explore | Explorer is reading | In progress | 0.25 |
| plan | Plan written, waiting on the advisor | In progress | 0.25 |
| implement | Builder is editing | In progress | 0.5 |
| test | Verifier is running | In progress | 0.5 |
| review | Evidence file exists, reviewer has reported | In review | 0.9 |
| document | Docs updated or skipped on purpose | In review | 0.9 |
| pr | Branch pushed, PR opened | In review | 0.9 |
| blocked | Waiting on a dependency or a person | In progress | unchanged |
| done | Advisor has seen evidence, required commands exited 0 | Done | 1 |

A ticket cannot move from `implement` to `done`. The path is evidence, then review, then the advisor, then `done`. The builder does not set `done`.

`tickets/BOARD.md` is one row per ticket: id, title, status, category, size, branch, owner files, blocked by. Progress for a board is the size-weighted sum:

`sum(size × weight) / sum(size)`.

Category progress uses the same formula on the rows of that category. Agent-reported percent is not a weight. The weight comes from the status table.

## Evidence

`tickets/evidence.template.json` is copied to `tickets/<id>.evidence.json` before status can become `review`. Fields:

- `task_id`, `agent`, `provider`, `model`, `summary`
- `changes`: file path and `added` or `modified`
- `git.branch`, `git.commit`
- `verification`: `lint`, `typecheck`, `test`, `build`, each `passed`, `failed`, or `not_run`, plus the exit code
- `acceptance_criteria`: id, `passed` or `failed`, and one evidence line
- `remaining_issues`

The session copies exit codes from the verifier output and the commit from git. Missing required commands stay `not_run` and block `done`.

## Frontend kit fixes in the same change

These are already wrong on `9a74d50`. Fix them in this folder while adding `review-loop`.

- Put the config files next to `skills/frontend-workflow/` so `npx skills add` ships them. Point `copy-into.sh` at that directory so there is one copy. `SKILL.md` says agents, tickets, and `CLAUDE.md` still come from `copy-into.sh`.
- One config story. The project's `ai.config.json` starts as the checks-on example. `ai.config.quiet.json` is checks off. `CLAUDE.frontend.md` uses those names.
- README states that `applications` is `deposit-portal` and `loc-portal` until the project changes it.

## Out of scope

- No copy into a live checkout.
- No edits to personal notes, and no copy into a live checkout until you name the path.
- No `claude.settings.local.json`.
- No dashboard app, database, queue, or orchestrator service. The board is `tickets/BOARD.md`.
- Third-party skills in `install-later.md` stay listed and uninstalled.

## Check

From a temp directory:

1. `npx skills add Sohrabnazari/ai --list` shows `frontend-workflow` and `review-loop`.
2. `./copy-into.sh /tmp/fe` still writes checks-on `ai.config.json`, checks-off `ai.config.quiet.json`, Haiku forced in `.claude/settings.json`, and an `.mcp.json` with no `nx-mcp` server.
3. `./copy-into.sh /tmp/loop review-loop` writes the Claude agents, the four Cursor agents, `tickets/software-engineering-plan.md`, `tickets/BOARD.md`, `tickets/PROJECT.md`, and `tickets/evidence.template.json`.
4. Cursor explorer, reviewer, and verifier are `readonly: true`. The worker is not.
5. Both temp directories are removed after the check.
