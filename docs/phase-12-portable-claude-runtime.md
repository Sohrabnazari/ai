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
| P4 | Cross-platform bootstrap | In progress | OS/package-manager detection, dry-run plan, allowlisted argv-only package installs, and explicit manual native-installer steps |
| P5 | Project attachment and config projection | In progress | Explicit project-local skill/agent/rule projection, conflict-checked JSON merge, ownership hashes and backups |
| P6 | Claude runtime adapter evidence | Planned | Pinned CLI capability matrix for sessions, subagents, worktrees, cancellation and structured output |
| P7 | Usage-aware orchestration and recovery | Planned | Bounded concurrency, resumable attempts, usage-limit pause behavior and audit evidence |

## Implemented in this branch

- schemas/machine-profile.schema.json: machine profile contract.
- profiles/claude-max.json: portable Claude-only profile with local interactive authentication.
- installer/machine.py: detect, doctor, export and import commands.
- tests/machine/test_machine.py: profile, archive integrity, secret rejection, unsafe member and overwrite tests.
- CI runs the machine-profile regression suite.
- P4 adds `installer/bootstrap.py` with `detect`, `plan`, explicit `apply`, and read-only `upgrade` guidance plus cross-platform safety tests.

The doctor reports whether Git and Claude Code executables are available. It deliberately does not inspect authentication; users authenticate locally with Claude Code. Import stores only the profile under the user's XDG configuration directory and never invokes a login flow.

## Install and migrate

From a fresh checkout:

```bash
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

## P5 — project attachment and Claude configuration projection

The existing safe installer remains the only pack stager. First stage the selected pack dependencies with `installer/manage.py`; then use `installer/attach.py` to project the Claude-specific subset into a project checkout:

```bash
python3 installer/manage.py plan /path/to/project frontend review-loop
python3 installer/manage.py install /path/to/project frontend review-loop --apply
python3 installer/attach.py plan /path/to/project frontend review-loop
python3 installer/attach.py apply /path/to/project frontend review-loop --yes
python3 installer/attach.py status /path/to/project
```

P5 projects only `.claude/skills/<skill>/SKILL.md`, top-level pack agents into `.claude/agents/`, pack instructions into `.claude/rules/`, and the selected packs' JSON settings into `.claude/settings.json`. The settings merge preserves unrelated keys, appends unique array entries, and refuses conflicting scalar values. `--no-settings` skips the JSON projection. Existing unowned files with different content and previously managed files whose hashes drifted are conflicts, not overwrite targets.

The ownership ledger is `.ai/project-attachments.json`; file backups are stored under `.ai/backups/project-attachments/`. `installer/attach.py status` reports drift. Pack staging and project projection are separate explicit operations so the existing safe installer remains the source of truth for pack ownership. For safety, any post-attachment edit to the managed `.claude/settings.json` currently blocks a subsequent re-attach until reviewed; unrelated keys are preserved during the initial merge, but the tool does not try to infer ownership of later manual edits.

The tool does not write user-scope `~/.claude` settings, MCP credentials, root `CLAUDE.md` or `AGENTS.md`, project source, `.env`, or private Brain content. It does not scan or attach a private project automatically.

## Security boundaries

- Never export Claude OAuth/session state, API keys, browser cookies, environment variables, .env files, SSH keys, MCP credentials, or private Brain data.
- The bundle contains exactly two regular files: manifest.json and profile.json.
- The manifest records a SHA-256 digest and size; import verifies both before writing.
- Import rejects extra members, links, oversized files and malformed bundles without extracting archive paths.
- Existing local profiles are not overwritten by default.
- The profile uses a strict field allowlist; secret-like keys and known credential token patterns are rejected.
- Authentication and provider quota are not inspected or represented as portable state.
- Project configuration remains project-owned; global settings are never modified by this tool.

## Progress reporting

Phase 12 has 7 milestones: 5 are in progress and 2 are planned. The initial implementation slices are present but remain open until CI and review pass. The bootstrap plan and allowlisted package-manager actions are implemented in the stacked P4 PR; update commands are printed for operator review and never executed automatically. P5 project-local projection is implemented on this branch. Real-machine and real-project verification remain pending. Project attachment tooling is staged for review; no private project was attached. Live Claude runtime adapter, remote orchestration service, and dashboard integration are not claimed complete.

Contract delivery and runtime evidence are separate. Actual Claude login, model availability, quota behavior and end-to-end multi-agent execution require verification on a real machine.
