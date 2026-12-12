# Working on this repository

This file is for sessions that change **this kit**. It is not the template installed into target projects; that one is `providers/claude/instructions/CLAUDE.md`.

## Guardrails (read first)

- This repo is a generic, public kit. Never add customer data, private Brain data, secrets, tokens or product-named directories (ARCHITECTURE.md "Repository rules").
- One source of truth per rule. Shared agent rules live only in `core/instructions/AGENTS.md`; provider files point to core and never copy it.
- Never push to `main`. Work on a branch and open a pull request. The PreToolUse hook blocks force pushes, `git reset --hard`, `rm -rf`, `sudo` and pushes to protected branches.
- Do not install into a live project or copy the repo into a target unless the user names the target and approves it.
- `hub/` is built ahead of the H0 gate: do not deploy it, and do not mark H-milestones done without reviewed H0 evidence.
- Provider runs (claude, codex, gemini, cursor, grok) spend the user's quota. Run one only after the user approves that provider.

@CONTEXT.md

## Where things go

| Change | Path | Also update |
|---|---|---|
| Shared agent rule | `core/instructions/` | nothing else copies it |
| Provider loading or settings | `providers/<provider>/` | `registry/providers.json` if the manifest changes |
| Installable capability | `packs/<pack>/` with `manifest.json` | `registry/packs.json` |
| Distributable skill | `skills/<id>/SKILL.md` | `registry/skills.json` (id must equal frontmatter `name`) |
| Roadmap state | `registry/platform-roadmap.json` | `docs/platform-roadmap.md` |
| Hub server code | `hub/` (own package, own CI) | `hub/README.md` tables |
| Design or crosswalk doc | `docs/<topic>.md` | link it from the doc that owns the area |

Read ARCHITECTURE.md before moving files between layers.

## Commands

- Python suite (what `validate.yml` runs, about 45 s): `python3 .claude/skills/validate-repo/scripts/ci_steps.py run --keep-going`
- One area: add `--match <text>`, for example `--match skill` or `--match h0`.
- Hub (`cd hub`): `corepack pnpm@10.28.0 install --frozen-lockfile`, then `run lint`, `run type-check`, `test`, `run build`, and `node scripts/check-contracts.mjs`. DB tests need `TEST_DATABASE_URL` pointing at a disposable Postgres 16.
- Python tools use the standard library only. Do not add pip dependencies.

## Definition of done

A change is done when the CI steps that cover it pass locally, the registry entries above are updated, and the PR body lists the exact commands you ran with their result. A sentence from the implementer is not evidence. For non-trivial diffs, run the `fresh-reviewer` agent on the diff before opening the PR.

## Working style

- Before a non-trivial change, state the goal, constraints, and the check that proves it is done (the `prompt-contract` skill). Ask when a missing detail changes correctness.
- Prefer extending an existing doc, pack or schema over adding a new one. Search `docs/` first; most topics already have an owner.
- Mark unverified product claims (versions, flags, model ids) as unverified and cite the source you checked.
- When the context is compacted, keep the goal and done-check, the list of changed files, and every command run with its result.
- A new skill's `description` says what it does and when to use it; `tests/skills/validate_registry.py` rejects one without a "Use when ..." sentence.
