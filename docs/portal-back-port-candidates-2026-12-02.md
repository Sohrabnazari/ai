# Back-port candidates from the core-banking portal (2026-12-02)

Checked against `main` at `1e14e05`. Pull request #151 is merged, so the software engineering plan, completion contract, review rounds, security auditor, scope guard, and push guard are already in the kit. Storybook 11 notes, the status line, and the hook self-test are on `main` too.

Each row below was checked with `git grep` on `main`. None is started.

| # | Candidate | Portal source | Kit today | Size | Value |
| --- | --- | --- | --- | --- | --- |
| 1 | Pre-commit secret scan: added lines only, never prints a value, allow marker, skips lockfiles and copied skills. Iranian banking checks (IBAN mod-97, Luhn card numbers, national ID) as an optional rule set | `tools/git/hooks/secret-scan.mjs` and its test | None. The `secret-scan` hits are unrelated storage config | Medium | High |
| 2 | Skill routing check: missing, long, or duplicate descriptions, and drift between adapter copies | `tools/ai/check-skill-routing.mjs` | None | Small | High |
| 3 | Worktree guard: the folder name must match the branch before an agent edits | `tools/ai/worktree-branch-guard.mjs` | None | Small | Medium |
| 4 | Path-scoped `.claude/rules/*.md` examples: code conventions, end-to-end tests, package scripts, frontend | `.claude/rules/` | One rule, `packs/review-loop/rules/claude-review-loop.md` | Small | Medium |
| 5 | Ignore `CLAUDE.local.md` in the installer's `.gitignore` additions | `.gitignore` | Not mentioned | Tiny | Low |
| 6 | Legacy skill module pattern: keep an old-version module, mark its description "legacy, use X", and route to the current one | `core-banking-next15` and `core-banking-next16` | Not documented | Tiny | Low |
| 7 | Beginner guides: Herdr (app with `hc`, and the terminal app) and tmux | `apps/docs-portal/content/ai/tools/herdr.md`, `tmux.md` | Herdr is only a version row in the upgrade docs. tmux appears only as agent-team notes in `packs/agentic-dev` | Small | Medium |
| 8 | Write out short forms in agent instructions on first use (end-to-end, pull request, continuous integration) | `expand` pass on the portal docs | Short forms are used throughout | Medium | Low |

## Suggested order

1. Rows 2 and 3: small, tested tools with no project-specific content.
2. Row 1: make the banking rules a separate rule file that a project turns on.
3. Rows 4, 5 and 6 together, as one installer and docs change.
4. Row 7, with the project-specific paths removed.
5. Row 8 only if the kit adopts the no-short-forms rule.

## Done in this branch

`claude-parallel-max`: the three-lane policy for read-only Haiku fan-out, writer workers, and opt-in agent teams, with two fan-out agents and the agent-team task gate. See [the policy](../packs/claude-parallel-max/policy.md).
