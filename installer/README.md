# Safe installer

The safe installer is a new explicit interface. The legacy `copy-into.sh` remains unchanged during migration.

```bash
python3 installer/manage.py plan /path/to/project review-loop
python3 installer/manage.py install /path/to/project review-loop
python3 installer/manage.py install /path/to/project review-loop --apply
python3 installer/manage.py attach /path/to/project frontend review-loop --provider claude
python3 installer/manage.py attach /path/to/project frontend review-loop --provider claude --apply
python3 installer/manage.py status /path/to/project
python3 installer/manage.py rollback /path/to/project
```

The installer resolves dependencies recursively and installs dependencies before dependents. It stages reusable files under `.ai/vendor/packs/<pack-id>/` and records installed pack versions and SHA-256 ownership in `.ai/lock.json`.

## Safety guarantees

- Target must exist and cannot be the template repository.
- Pack destinations must be relative paths under `.ai/vendor/`; provider projections are separately allowlisted to `.claude/agents/` and `.claude/settings.json`.
- Absolute paths, traversal, backslash/drive paths, and symlinked managed paths are rejected.
- `create-if-missing` never replaces an existing file.
- `replace-if-unmodified` updates only files whose current hash matches the lockfile's last installed hash. Unowned and locally modified files are conflicts.
- A conflict aborts the whole operation before writes.
- Changed files are backed up under `.ai/backups/<UTC timestamp>/`.
- Content is staged through temporary files and atomically replaced.
- Apply failures attempt to restore touched files and the previous lockfile.
- `rollback` verifies the current lockfile, every installed file, and every backup before changing anything. If a developer changed a managed file after installation, rollback aborts without partially restoring the transaction.
- Rolling back a first installation removes the installer-created lockfile when no previous lockfile existed.

## Scope boundary

The default `install` command stages versioned pack content under `.ai/vendor/` and does not touch native provider files. The explicit `attach --provider claude` command may create declared agent files under `.claude/agents/` and merge only the `hooks` key from declared settings fragments. It never changes model selection, permissions, sandbox, MCP configuration, root `AGENTS.md`, root `CLAUDE.md`, or project-specific instructions. Existing unowned agent files are skipped; an existing unowned `.claude/settings.json` is preserved and reported for manual merge. A previously managed settings file must match its lockfile hash before merge. Skills CLI commands are printed for review and are not executed by the installer. Existing `copy-into.sh` commands remain available.

## Validation

```bash
python3 tests/providers/validate.py
python3 tests/packs/validate.py
python3 tests/installer/test_manage.py
```

 
See docs/phase-12-portable-claude-runtime.md for machine detection and credential-safe profile export/import. Machine profile management is separate from project pack installation.


## Cross-platform machine bootstrap (Phase 12 P4)

The bootstrap is separate from profile import and project pack installation:

```bash
python3 installer/bootstrap.py detect
python3 installer/bootstrap.py plan
# Review all package-manager actions and manual steps.
python3 installer/bootstrap.py apply --yes
python3 installer/bootstrap.py upgrade
```

- Linux: apt, dnf, apk, pacman, and zypper package managers for missing Git/curl/Python prerequisites. Claude Code's native installer is printed as a manual step; it is never piped into a shell by the tool.
- macOS: Homebrew can install missing Git/Python and the Claude Code cask.
- Windows: WinGet can install Git, Python 3.12, and the Anthropic Claude Code package.
- `plan` never mutates the host. `apply` is explicit and invokes only fixed argv arrays with `shell=False`; it stops after the first failed package-manager command.
- `upgrade` prints method-specific update commands for operator review; it never runs them. Use only the command matching the existing install method.
- No authentication, OAuth/session files, API keys, shell environment, MCP secrets, project settings, or private data are read or transferred.

Linux package actions are planned for root sessions only. When not root, the tool prints a manual administrator command; it never invokes `sudo` or elevates privileges. Real-machine smoke tests are still required for each supported platform.


## Safe project attachment and Claude projection (Phase 12 P5)

The attach command is a dry-run unless `--apply` is present:

```bash
python3 installer/manage.py attach /absolute/path/to/project frontend review-loop --provider claude
python3 installer/manage.py attach /absolute/path/to/project frontend review-loop --provider claude --apply
python3 installer/manage.py status /absolute/path/to/project
python3 installer/manage.py rollback /absolute/path/to/project
```

- Dependencies are resolved using the existing pack graph; no separate installer or lockfile is created.
- Claude agents are projected only to manifest-declared `.claude/agents/` paths with `create-if-missing` semantics.
- The only settings key eligible for projection is `hooks`, and projected hook commands are restricted to static single-quoted `echo` reminders. Existing settings not owned by this installer are preserved and reported; existing managed settings must match their recorded SHA-256 before merging.
- Project settings, model choice, permissions, sandbox, marketplace/plugin enablement, and MCP configuration are not modified.
- Skill dependencies are surfaced as `npx skills add` commands for manual review. The installer does not execute npm/npx.
- All created/updated files share the same transaction backup and rollback preflight, including files under `.claude/`.

## Project attachment tools

Two separate tools exist; they were once both named `attach.py`:

- `installer/attach.py` attaches selected kit skills and a Claude instruction bridge (`AGENTS.md`/`CLAUDE.md`) from a machine profile. Validation: `python3 tests/machine/test_attach.py`.
- `installer/project_attach.py` projects staged pack skills, agents, rules and a conflict-checked `.claude/settings.json` merge into a project (`plan`, `apply --yes`, `status`). Packs must already be staged in `.ai/vendor/packs/` by `manage.py`. Validation: `python3 tests/machine/test_project_attach.py`.
