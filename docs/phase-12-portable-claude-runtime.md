# Phase 12 — Portable Claude Max machine kit

Status: implementation branch. This phase makes the reusable AI engineering kit reproducible across developer machines while keeping authentication and private runtime state local.

## Objective

Reuse the same Claude Code setup on a new workstation, validate prerequisites, export/import a portable machine profile, and attach projects using the existing safe pack installer. The execution target is Claude Code authenticated locally with a Claude Max subscription. The profile does not assume API access, quota pooling, cross-account switching, or transferable subscription credentials.

This repository remains the distribution plane. The running AI Coding Hub, remote worker service, database, dashboard backend, and secret store remain separate runtime products.

## Design decisions

1. Claude Code is the only active model runtime in this profile.
2. Claude subscription authentication is completed interactively on each machine. OAuth/session files, API keys, browser state, SSH keys, shell environment, and provider secrets are never exported.
3. Agent roles are independent of model identifiers. Every role inherits model selection from local Claude Code settings; the kit does not force Sonnet/Opus/Haiku assignments.
4. Subagents are enabled; Agent Teams remain opt-in until tested against the installed CLI version.
5. Two concurrent sessions are a conservative local default, not a promise that subscription limits will accept two concurrent sessions.
6. Existing skills, MCP definitions, AGENTS.md, CLAUDE.md, provider settings, project templates and worktree conventions retain their current ownership layers.
7. Machine profiles are portable preferences, not a backup of a developer home directory or runtime state.

## Seven milestones

| ID | Milestone | State | Deliverable / exit gate |
|---|---|---|---|
| P1 | Machine profile contract | In progress | Versioned schema and Claude Max profile; secret-bearing fields rejected |
| P2 | Machine detection and doctor | In progress | OS/architecture/runtime discovery; missing-prerequisite report; no credential inspection |
| P3 | Portable profile export/import | In progress | Integrity-checked archive; safe import; no secrets; overwrite refused unless explicit |
| P4 | Cross-platform bootstrap | In progress | Idempotent Linux/macOS/Windows install/upgrade planner with dry-run, explicit apply, package-manager gates and state backups |
| P5 | Project attachment and config projection | Planned | Attach selected packs/skills and project-local config without overwriting native settings |
| P6 | Claude runtime adapter evidence | Planned | Pinned CLI capability matrix for sessions, subagents, worktrees, cancellation and structured output |
| P7 | Usage-aware orchestration and recovery | Planned | Bounded concurrency, resumable attempts, usage-limit pause behavior and audit evidence |

## Implemented in this branch

- schemas/machine-profile.schema.json: machine profile contract.
- profiles/claude-max.json: portable Claude-only profile with local interactive authentication.
- installer/machine.py: detect, doctor, export and import commands.
- tests/machine/test_machine.py: profile, archive integrity, secret rejection, unsafe member and overwrite tests.
- installer/bootstrap.py: cross-platform Git/Claude Code prerequisite planning, native/Homebrew/WinGet install and upgrade paths, explicit apply gate, and local method/version state with timestamped backups.
- tests/machine/test_bootstrap.py: dry-run, OS routing, system-package permission, idempotency, method discovery, state backup, and symlink refusal tests.
- CI runs the machine-profile regression suite.

The doctor reports whether Git and Claude Code executables are available. It deliberately does not inspect authentication; users authenticate locally with Claude Code. Import stores only the profile under the user's XDG configuration directory and never invokes a login flow.

## Install and migrate

From a fresh checkout, inspect the bootstrap plan before applying it:

```bash
python3 installer/bootstrap.py plan
python3 installer/bootstrap.py install
# Add --apply to execute. Add --allow-system-packages only when Git is missing
# and you explicitly approve package-manager changes.
python3 installer/bootstrap.py install --apply
python3 installer/bootstrap.py install --apply --allow-system-packages
python3 installer/bootstrap.py upgrade --apply
python3 installer/machine.py detect
python3 installer/machine.py doctor
claude
# Complete Claude Code's interactive login locally when prompted.
```

Export a portable profile:

```bash
python3 installer/machine.py export --output ./claude-max-portable.tar.gz
```

On another machine, clone/pin this repository, then import:

```bash
python3 installer/machine.py import ./claude-max-portable.tar.gz
python3 installer/machine.py doctor
claude
```

The import default is ~/.config/ai-dev-kit/profiles (or $XDG_CONFIG_HOME/ai-dev-kit/profiles). It refuses to overwrite an existing profile unless --overwrite is explicitly passed; replacement preserves a timestamped backup. Provider login must be completed separately on each machine.

Project integration continues to use the safe installer:

```bash
python3 installer/manage.py plan /absolute/path/to/project frontend review-loop
python3 installer/manage.py install /absolute/path/to/project frontend review-loop
python3 installer/manage.py install /absolute/path/to/project frontend review-loop --apply
```

Review dry-run output first. The machine profile does not install MCP servers, change global Claude settings, or grant agent permissions.

## Security boundaries

- Never export Claude OAuth/session state, API keys, browser cookies, environment variables, .env files, SSH keys, MCP credentials, or private Brain data.
- The bundle contains exactly two regular files: manifest.json and profile.json.
- The manifest records a SHA-256 digest and size; import verifies both before writing.
- Import rejects extra members, links, oversized files and malformed bundles without extracting archive paths.
- Existing local profiles are not overwritten by default.
- Bootstrap is dry-run by default; --apply is required for installation or upgrade.
- Git installation requires a second explicit --allow-system-packages flag. Linux package-manager elevation is visible in the plan; macOS Homebrew and Windows WinGet are explicit, user-selected installation methods.
- The official Claude native installer is downloaded to a temporary file before execution on Linux/macOS; the Windows PowerShell installer uses Anthropic's documented endpoint. No installer script is stored in the repository.
- Bootstrap never edits shell startup files, global Claude settings, MCP configuration, project files, or authentication state.
- The bootstrap state file records only installer method, executable path, version, and timestamp. Existing state is backed up before replacement; installed binaries are managed by their package manager and are not rolled back by this tool.
- The profile uses a strict field allowlist; secret-like keys and known credential token patterns are rejected.
- Authentication and provider quota are not inspected or represented as portable state.
- Project configuration remains project-owned; global settings are never modified by this tool.

## Progress reporting

Phase 12 has 7 milestones: 4 are in progress (P1–P4) and 3 are planned (P5–P7). The in-progress slices remain open until CI, review, and real-machine evidence pass. Project attachment, live Claude runtime adapter, remote orchestration service, and dashboard integration are not claimed complete.

Contract delivery and runtime evidence are separate. Actual Claude login, model availability, quota behavior and end-to-end multi-agent execution require verification on a real machine.
