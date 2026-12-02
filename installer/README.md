# Safe installer

The safe installer is a new explicit interface. The legacy `copy-into.sh` remains unchanged during migration.

```bash
python3 installer/manage.py plan /path/to/project review-loop
python3 installer/manage.py install /path/to/project review-loop
python3 installer/manage.py install /path/to/project review-loop --apply
python3 installer/manage.py status /path/to/project
python3 installer/manage.py rollback /path/to/project
```

The installer resolves dependencies recursively and installs dependencies before dependents. It stages reusable files under `.ai/vendor/packs/<pack-id>/` and records installed pack versions and SHA-256 ownership in `.ai/lock.json`.

## Safety guarantees

- Target must exist and cannot be the template repository.
- Destinations must be relative paths under `.ai/vendor/`; absolute paths, traversal, and symlinked managed paths are rejected.
- `create-if-missing` never replaces an existing file.
- `replace-if-unmodified` updates only files whose current hash matches the lockfile's last installed hash. Unowned and locally modified files are conflicts.
- A conflict aborts the whole operation before writes.
- Changed files are backed up under `.ai/backups/<UTC timestamp>/`.
- Content is staged through temporary files and atomically replaced.
- Apply failures attempt to restore touched files and the previous lockfile.
- `rollback` verifies the current lockfile, every installed file, and every backup before changing anything. If a developer changed a managed file after installation, rollback aborts without partially restoring the transaction.
- Rolling back a first installation removes the installer-created lockfile when no previous lockfile existed.

## Scope boundary

This phase stages versioned pack content under a dedicated vendor directory. It does not rewrite root `AGENTS.md`, `CLAUDE.md`, provider settings, MCP configuration, or other project-owned files. Native provider wiring, managed-block updates, structured JSON merges, and migration of the legacy installer require separate explicit strategies and regression tests. Existing `copy-into.sh` commands remain available.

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
python3 installer/bootstrap.py apply
python3 installer/bootstrap.py upgrade
```

- Linux: apt, dnf, apk, pacman, and zypper package managers for missing Git/curl/Python prerequisites. Claude Code's native installer is printed as a manual step; it is never piped into a shell by the tool.
- macOS: Homebrew can install missing Git/Python and the Claude Code cask.
- Windows: WinGet can install Git, Python 3.12, and the Anthropic Claude Code package.
- `plan` never mutates the host. `apply` is explicit and invokes only fixed argv arrays with `shell=False`; it stops after the first failed package-manager command.
- `upgrade` prints method-specific update commands for operator review; it never runs them. Use only the command matching the existing install method.
- No authentication, OAuth/session files, API keys, shell environment, MCP secrets, project settings, or private data are read or transferred.

Linux package actions are planned for root sessions only. When not root, the tool prints a manual administrator command; it never invokes `sudo` or elevates privileges. Real-machine smoke tests are still required for each supported platform.


## Safe project attachment (Phase 12 P5)

Inspect before applying:

```bash
python3 installer/attach.py plan /path/to/project --packs frontend review-loop
```

Install selected packs through the existing pack installer (it owns `.ai/vendor/` and its own lock/rollback):

```bash
python3 installer/manage.py install /path/to/project frontend review-loop --apply
```

Then attach pack-declared skills and project-local instruction/profile files:

```bash
python3 installer/attach.py apply /path/to/project --packs frontend review-loop
python3 installer/attach.py status /path/to/project
python3 installer/attach.py rollback /path/to/project
```

The attachment tool copies full skill directories into `.claude/skills/`, writes a hash-owned `.ai/project-profile.json` without authentication state, and creates root `AGENTS.md` and `CLAUDE.md` bridge files only when they do not exist. Existing project-owned files are never overwritten. Existing `.claude/settings.json`, `.claude/settings.local.json`, and `.mcp.json` are preserved and never merged implicitly.

Rollback is all-or-nothing: it verifies the attachment lock, current managed file hashes, and backup hashes before restoring. A developer edit after attachment blocks rollback rather than destroying that edit. Pack rollback remains the responsibility of `installer/manage.py rollback`.
