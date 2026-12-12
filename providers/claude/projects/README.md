# Using the kit in Claude Projects

[Claude Projects](https://code.claude.com/docs/en/claude-projects) run work as cloud threads started by a project coordinator. A thread loads less of a repository's Claude Code setup than a local session does, so a rule that only a hook or a permission enforces does not hold there. This page says what reaches a thread and how to fill the gaps.

## What a cloud thread loads from a repository

Source: the "What threads pick up from your repositories" table in the Projects docs (read 2026-12-12).

| In the repository | In a project cloud thread | What this kit does about it |
|---|---|---|
| `CLAUDE.md`, `.claude/CLAUDE.md`, `.claude/rules/` at the root | Loaded at start. Path-specific rules (`paths:` frontmatter) are not loaded at start | Every guardrail is written as an instruction in `CLAUDE.md` or `AGENTS.md`, not only as a hook. Keep rules a thread needs on every task out of path-scoped files |
| Skills, agents and commands under `.claude/` | Loaded | Nothing extra |
| `.claude/settings.json` hooks | Not run | Treat hooks as a local and Remote Control safety net. The rules they enforce are also written as instructions: the root `CLAUDE.md` Guardrails for this kit, and `AGENTS.md` (from `core/instructions/`) in a target |
| `.claude/settings.json` permissions | Not applied | The same two files state the deny rules for `.env`, secrets, force pushes and `git reset --hard`. Approvals happen in the thread |
| `.claude/settings.json` `env` | Not applied | Set variables on the project's cloud environment |
| `.mcp.json` | Not loaded | Connect the same servers as connectors on the claude.ai account |

Skills in the kit's top-level `skills/` folder are distributable sources, not `.claude/skills/`, so threads do not load them unless they are installed into a target or enabled on the claude.ai account.

## Project instructions

Project instructions (Project settings > General, up to 16,000 characters) reach every new thread. Repository rules stay in the repository's `CLAUDE.md`; the instructions carry what is about the project. Fill in the angle brackets.

For a project that maintains this kit:

```text
This project maintains the AI engineering kit in <owner>/<repo>: shared agent rules, provider adapters, packs, skills, the installer and the hub server.

- Follow the repository's CLAUDE.md. Its guardrails are the only guard in a cloud thread, because .claude/settings.json hooks and permissions do not run here.
- Branch from main and open one pull request per thread. Never push to main and never merge.
- Before calling work done, run python3 .claude/skills/validate-repo/scripts/ci_steps.py run --keep-going (and the hub commands in CLAUDE.md when hub/ changed) and list each command with its result in the pull request body.
- If a repository, secret, service or connector you need is missing, say exactly what is missing in your first message and stop. Do not mock or guess.
- Ask me first before running any provider CLI (claude, codex, gemini, cursor, grok), installing into a project outside this repository, deploying hub/, or changing CI workflows.
```

For a project whose repository was set up with `./copy-into.sh`:

```text
This project builds <what the product is> in <owner>/<repo>.

- Follow the repository's CLAUDE.md and AGENTS.md. Hooks and permissions in .claude/settings.json do not run in cloud threads, so their rules hold only as written there.
- Branch from <base branch> and open one draft pull request per thread, titled <convention>.
- Before calling work done, run <test, lint and type-check commands> and paste the summary lines in your final message.
- If you can't reach something you need, say exactly what is missing in your first message and stop.
- Don't merge, force-push or change CI configuration without asking me in the thread.
```

## Cloud environment

A thread's tools come from its cloud environment, not from `.claude/settings.json`. The Anthropic-hosted image already has Python 3, Node 22, pnpm, git, `gh` and PostgreSQL 16 (stopped by default), so the kit's Python suite needs no setup script. For `hub/` work:

- Start PostgreSQL in the thread (`service postgresql start`) and set `TEST_DATABASE_URL` on the environment for a disposable database. A setup script cannot leave the database running, because the environment cache keeps files, not processes.
- If the preinstalled pnpm differs from the pinned one, a setup script can run `corepack prepare pnpm@10.28.0 --activate || true`. Unverified in a live project environment.

Source: [Configure cloud environments](https://code.claude.com/docs/en/cloud-environments), sections "Installed tools", "Start services" and "Setup scripts".

## Memory

Project memory is the coordinator's notes about the project (decisions, pitfalls). Instructions about a repository belong in its `CLAUDE.md`, which every thread reads from its clone. When a correction applies to the repository for everyone, change `CLAUDE.md` in a pull request instead of only asking the project to remember it.
