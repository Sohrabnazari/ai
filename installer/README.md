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


## Portable workstation bootstrap (Phase 12 / P4)

The machine bootstrap is separate from the project pack installer:

```bash
python3 installer/bootstrap.py plan
python3 installer/bootstrap.py install                 # dry-run
python3 installer/bootstrap.py install --apply          # install Claude Code
python3 installer/bootstrap.py install --apply --allow-system-packages  # also install missing Git
python3 installer/bootstrap.py upgrade --apply
```

- Every mutating operation is dry-run unless `--apply` is present.
- Git package installation additionally requires `--allow-system-packages`; Linux elevation is explicit in the printed plan.
- Claude Code uses Anthropic's native installer by default (Linux/macOS/Windows), with optional macOS Homebrew and Windows WinGet methods.
- Upgrades use the recorded method in the local `~/.config/ai-dev-kit/bootstrap.json` state file. If the installation origin is unknown, pass `--method` explicitly.
- The state file contains only method, executable path, version, and timestamp. Existing state is backed up before replacement. The tool does not back up or roll back application binaries.
- No authentication, shell profile, global Claude settings, MCP config, or project files are read or changed.

Official install references: [Claude Code setup](https://code.claude.com/docs/en/setup) and [Anthropic installer FAQ](https://support.claude.com/en/articles/14554922-claude-code-user-faq).
