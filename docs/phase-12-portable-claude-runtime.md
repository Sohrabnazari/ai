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
| P5 | Project attachment and config projection | In progress | Safe skill installation, shared instruction bridge, profile projection, and native-config preservation with hash-owned rollback |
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

Phase 12 has 7 milestones: 6 are in progress and 1 is planned. The initial implementation slices are present but remain open until CI and review pass. The bootstrap plan and allowlisted package-manager actions are implemented; update commands are printed for operator review and never executed automatically. Real-machine installation verification remains pending. Live Claude runtime adapter, remote orchestration service, and dashboard integration are not claimed complete.

Contract delivery and runtime evidence are separate. Actual Claude login, model availability, quota behavior and end-to-end multi-agent execution require verification on a real machine.


## Phase 12 P5 — safe project attachment

Use the attachment planner to inspect the target before changing it:

```bash
python3 installer/attach.py plan /absolute/path/to/project --packs frontend review-loop
python3 installer/manage.py install /absolute/path/to/project frontend review-loop --apply
python3 installer/attach.py apply /absolute/path/to/project --packs frontend review-loop
python3 installer/attach.py status /absolute/path/to/project
python3 installer/attach.py rollback /absolute/path/to/project
```

Packs remain installed by the existing dependency-aware `installer/manage.py`; `attach.py` reports the pack plan and installs the pack-declared skills plus project instruction/profile projection. It does not duplicate the pack installer.

- Copies selected skills into `.claude/skills/` with hash ownership, backups, atomic writes, and rollback.
- Creates root `AGENTS.md` and a `CLAUDE.md` `@AGENTS.md` bridge only when absent. Existing files are preserved.
- Projects the non-secret Claude Max profile into `.ai/project-profile.json`; authentication fields and session state are excluded.
- Never modifies existing `.claude/settings.json`, `.claude/settings.local.json`, or `.mcp.json`.
- Conflicts, symlinks, unowned skill paths, and post-install edits block writes or rollback rather than being overwritten.

P5 is in progress until CI and real-project smoke tests pass. This project-attachment utility does not install MCP servers, run a login flow, or grant permissions.


## Phase 12 P6 — Claude runtime compatibility evidence

Reuse the existing Claude Code Haiku preflight harness from [PR #61](https://github.com/Sohrabnazari/ai/pull/61) rather than adding a duplicate smoke runner. This P6 stack adds a versioned capability snapshot and a sanitized importer for that harness's evidence. The preflight command itself is available on PR #61's branch until that PR is merged.

- Snapshot schema: **schemas/claude-runtime-compatibility.schema.json**
- Unverified example: **registry/claude-runtime-compatibility.example.json**
- Evidence importer: **installer/runtime.py**
- Offline validator and synthetic fixture: **tests/platform/validate_claude_runtime_compatibility.py**

The existing bounded Haiku smoke can verify model selection, headless JSON, a bounded edit, structured output and (if returned) a session identifier. It does not verify subagents, worktree isolation, cancellation, resume, or permission-denial behavior. Those remain not_run until separate live tests are recorded. The importer never copies raw prompts, output, environment variables, session identifiers, or credentials.

P6 remains in progress until the required live scenarios pass on a pinned CLI version. See the [P6 compatibility and evidence plan](phase-12-claude-runtime-compatibility.md).


## Phase 12 P6 — Claude runtime compatibility evidence

Reuse the existing Claude Code Haiku preflight harness from PR #61 rather than adding a duplicate smoke runner. This P6 stack adds a versioned capability snapshot and a sanitized importer for that harness's evidence. The preflight command itself is available on PR #61's branch until that PR is merged.

- Snapshot schema: schemas/claude-runtime-compatibility.schema.json
- Unverified example: registry/claude-runtime-compatibility.example.json
- Evidence importer: installer/runtime.py
- Offline validator and synthetic fixture: tests/platform/validate_claude_runtime_compatibility.py

The existing bounded Haiku smoke can verify model selection by requested alias, headless JSON, a bounded edit, structured output and (if returned) a session identifier. It does not verify subagents, worktree isolation, cancellation, resume, or permission-denial behavior. Those remain not_run until separate live tests are recorded. The importer never copies raw prompts, output, environment variables, session identifiers, or credentials.

P6 remains in progress until the required live scenarios pass on a pinned CLI version. See the P6 compatibility and evidence plan at docs/phase-12-claude-runtime-compatibility.md.
