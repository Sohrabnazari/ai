# ANSE-UPGRADE-001 validation checklist

Status: proposed. Run these after each component upgrade in the [upgrade plan](upgrade-plan.md), and after any rollback. Record the date, the version and the result for each item.

An upgrade passes only when every item for that component passes. Stop at the first failure.

## Every component

| # | Check | Pass condition |
| --- | --- | --- |
| 1 | Version | `<tool> --version` prints the target version, and `type -a <tool>` lists one entry |
| 2 | Starts | The tool starts and exits without a configuration error |
| 3 | Configuration loads | The tool reads its existing settings. No key is reported as unknown or removed |

## Claude Code

| # | Check | Pass condition |
| --- | --- | --- |
| 4 | Health | `claude doctor` reports no errors |
| 5 | Skills | The skills used day to day are listed and one is invoked |
| 6 | Hooks | The `Stop` hook still runs. In a repository installed from this kit, a destructive command such as `sudo true` is blocked by the project hook |
| 7 | Permissions | A command outside the allow list asks for approval |
| 8 | Worktree | A task in a disposable worktree edits a file and leaves the main checkout untouched |
| 9 | Subagent models | A subagent runs on the model its definition names |
| 10 | MCP | Each configured server connects. Record the protocol revision it negotiates |

## Codex CLI

| # | Check | Pass condition |
| --- | --- | --- |
| 11 | Health | `codex doctor` reports no errors |
| 12 | Instructions | The instructions file is picked up |
| 13 | Sandbox | A write outside the workspace is refused |
| 14 | Non-interactive run | One short read-only task completes |

## OpenCode

| # | Check | Pass condition |
| --- | --- | --- |
| 15 | Data | Existing sessions are still listed after the upgrade |
| 16 | Configuration | `opencode.jsonc` loads and the configured provider answers one short prompt |
| 17 | MCP | Each configured server connects |
| 18 | T3 Code | The T3 Code desktop app and `t3` connect to this OpenCode version, and a short task runs through it |

## Cursor Agent

| # | Check | Pass condition |
| --- | --- | --- |
| 19 | Identity | `cursor-agent --version` shows the Cursor build, and plain `agent` is not used in any script |
| 20 | Rules and MCP | Rules load and each configured server connects |

## Runtimes

| # | Check | Pass condition |
| --- | --- | --- |
| 21 | pnpm | `pnpm --version` matches, and `pnpm install --frozen-lockfile` works in one workspace |
| 22 | Node.js | A project's test command passes on the chosen line |

## This repository

| # | Check | Pass condition |
| --- | --- | --- |
| 23 | Installer | `./copy-into.sh <temp dir>` and `./copy-into.sh <temp dir> review-loop` succeed, and a second run changes nothing |
| 24 | Validators | `tests/providers/validate.py`, `tests/packs/validate.py`, `tests/platform/validate_roadmap.py` and the installer unit tests pass |

## Acceptance

The plan is done when every item passes for every upgraded component, the rollback plan has been read once end to end, and the [inventory](environment-inventory.md) and [matrix](compatibility-matrix.md) are regenerated with the new versions.
