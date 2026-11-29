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

## Eight milestones

| ID | Milestone | State | Deliverable / exit gate |
|---|---|---|---|
| P1 | Machine profile contract | In progress | Versioned schema and Claude Max profile; secret-bearing fields rejected |
| P2 | Machine detection and doctor | In progress | OS/architecture/runtime discovery; missing-prerequisite report; no credential inspection |
| P3 | Portable profile export/import | In progress | Integrity-checked archive; safe import; no secrets; overwrite refused unless explicit |
| P4 | Cross-platform bootstrap | In progress | OS/package-manager detection, dry-run plan, allowlisted argv-only package installs, and explicit manual native-installer steps |
| P5 | Project attachment and config projection | In progress — PRs #76/#78/#79 | Competing attachment/config-projection drafts; select one canonical implementation before merge |
| P6 | Claude runtime adapter evidence | In progress — PRs #77/#80 | Competing compatibility-evidence drafts; this P7 branch stacks on #77; live runs pending |
| P7 | Usage-aware orchestration and recovery | In progress — PR #81 | Checkpoint, authoritative usage gate, append-only recovery journal, and human-approved resume contracts; runtime pending |\n| P8 | Account entitlement and premium-tier discovery | In progress — this PR | Privacy-safe account snapshots, verified plan/capability evidence, account pinning, and fail-closed evaluation; live adapter pending |

## Implemented in this branch

- schemas/machine-profile.schema.json: machine profile contract.
- profiles/claude-max.json: portable Claude-only profile with local interactive authentication.
- installer/machine.py: detect, doctor, export and import commands.
- tests/machine/test_machine.py: profile, archive integrity, secret rejection, unsafe member and overwrite tests.
- CI runs the machine-profile regression suite.
- P4 adds `installer/bootstrap.py` with `detect`, `plan`, explicit `apply`, and read-only `upgrade` guidance plus cross-platform safety tests.
- P6 adds `schemas/claude-cli-compatibility-evidence.schema.json`, `tools/claude_cli_compatibility.py`, the unverified registry example, a runbook, and regression tests.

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

Phase 12 has 8 milestones: P1–P8 are in progress and 0 are accepted complete. P1–P4 have implementation artifacts; P5 has competing draft implementations in PRs #76/#78/#79; P6 has competing evidence implementations in PRs #77/#80; P7 adds usage-aware checkpoint and recovery contracts in this branch. Live CLI evidence remains 0/5 until sessions, subagents, worktrees, cancellation, and structured output are exercised on the same installed CLI version and host. P7 runtime verification remains 0/5. P8 live account discovery remains 0 providers verified; synthetic fixtures do not count as real account evidence. P8 live account discovery remains 0 providers verified; synthetic fixtures do not count as real account evidence.

Contract delivery and runtime evidence are separate. Actual Claude login, model availability, quota behavior and end-to-end multi-agent execution require verification on a real machine.


## P6 runtime compatibility evidence

See [P6 runbook](phase-12-runtime-compatibility.md), [evidence schema](../schemas/claude-cli-compatibility-evidence.schema.json), and [unverified example](../registry/claude-cli-compatibility.example.json).

The matrix captures five capabilities. It does not run paid model tasks in CI. The local \`init\` command reads only \`claude --version\`; the operator runs each test in a disposable repository and records a SHA-256 digest of a sanitized evidence file. The committed example remains 0/5 verified.


## P7 — Usage-aware orchestration and recovery

See [P7 pause/resume and recovery contracts](phase-12-recovery-and-pause-resume.md). P7 reuses the existing Phase 11 usage-event schema and P6 capability evidence. It adds checkpoint, usage-gate, and append-only recovery-event schemas, a policy registry, synthetic fixtures, a standard-library validator, and regression tests.

- Maximum concurrent Claude sessions: 2.
- Maximum retries per run: 2; each retry requires a classified failure and changed corrective action.
- Continue requires authoritative, available account-usage evidence. Unknown or unavailable usage requires human review.
- Token counts and API-equivalent estimates never stand in for subscription allowance.
- No API-key fallback, external-provider fallback, subscription identity switching, or automatic resume after a limit.
- Same-session resume requires P6 session capability evidence marked passed and a local-private session reference digest; raw session IDs are prohibited.
- Every resume requires human approval and checkpoint/workspace revalidation.

P7 contract artifacts: phases 1–4 complete (4/6, 66.7%); phase 5 validation pending CI; phase 6 runtime planned. Runtime verification: 0/5 scenarios. The runtime scheduler, encrypted checkpoint store, and live pause/resume tests remain future work.
\n\n## P8 — Account entitlement and premium-tier discovery\n\nSee [P8 account entitlement discovery](phase-12-account-entitlement-discovery.md). P8 adds a provider-neutral snapshot schema, explicit plan and per-capability evidence, opaque local account references, account selection pinning, freshness checks, a fail-closed evaluator, synthetic fixtures, and regression tests. It does not inspect provider credentials or account pages.\n\nA verified premium tier is descriptive evidence only; it does not automatically unlock every model or feature. Each capability must be independently verified and the runtime adapter must pass compatibility checks. Unknown plan or capability data stays unknown. Real account snapshots belong in private local runtime storage, never the public repository.\n\nP8 contract delivery: 4/6 sub-phases complete (66.7%), 1/6 in progress pending CI, 1/6 planned for live runtime adapter and private storage. Real account discovery: 0 providers verified.\n