# Phase 12 — Portable Claude workstation and account entitlement discovery

Status: implementation branch. This phase makes the reusable AI engineering kit reproducible across developer machines while keeping authentication and private runtime state local.

## Objective

Reuse the same Claude Code setup on a new workstation, validate prerequisites, export/import a portable machine profile, and attach projects using the existing safe pack installer. The initial machine profile targets Claude Code, but P8 adds provider-neutral account entitlement evidence. It does not assume that the user has a Max/Ultra plan, that every provider is connected, or that a plan label guarantees model access.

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
| P7 | Usage-aware orchestration and recovery | In progress — PR #81 / parent branch | Checkpoint, authoritative usage gate, append-only recovery journal, and human-approved resume contracts; runtime pending |
| P8 | Account entitlement and premium-tier discovery | In progress — PR #93 | Local account evidence, plan/capability eligibility, privacy policy and CI; live discovery pending |
| P9 | Tier-aware entitlement decision evaluator | In progress — this branch | Deterministic local decision schema/evaluator, freshness gates, 22 tests and CI; Hub dispatch pending |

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

Phase 12 has 9 milestones: all 9 are in progress and 0 are accepted complete. P1–P4 have implementation artifacts; P5 has competing draft implementations in PRs #76/#78/#79; P6 has competing evidence implementations in PRs #77/#80; P7 recovery contracts are in PR #81; P8 account entitlement and tier-aware eligibility are in PR #93; P9 entitlement decision evaluation is in this branch. Live CLI evidence remains 0/5 until sessions, subagents, worktrees, cancellation, and structured output are exercised on the same installed CLI version and host. P7 runtime verification remains 0/5. P8 live account discovery/runtime integration remains unimplemented; P9 dispatch evaluation is local-only and Hub integration remains unimplemented.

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


## P8 — Account entitlement and premium-tier discovery

P8 extends Phase 12 beyond the portable Claude machine profile. It does not assume that every provider account is connected or that a paid plan exposes every model.

### Eight milestones

| ID | Milestone | State | Exit evidence |
|---|---|---|---|
| P1 | Machine profile contract | In progress — PR #57 | Versioned profile schema and preset |
| P2 | Machine detection and doctor | In progress — PR #57 | OS/runtime prerequisites |
| P3 | Credential-safe profile export/import | In progress — PR #57 | Integrity-checked, secret-free archive |
| P4 | Cross-platform bootstrap | In progress — PR #60 | Allowlisted package-manager actions |
| P5 | Safe project attachment/config projection | In progress — competing PRs #76/#78/#79 | One canonical implementation selected and tested |
| P6 | Claude runtime compatibility evidence | In progress — competing PRs #77/#80 | Runtime capability evidence |
| P7 | Usage-aware pause/resume and recovery | In progress — PR #81 | Authoritative usage gate and recovery contracts |
| **P8** | **Account entitlement and premium-tier discovery** | **In progress — this branch** | Account snapshot, privacy policy, eligibility rules, validator and CI |

### P8 delivery phases

| Sub-phase | Deliverable | State |
|---|---|---|
| 1 | Provider-neutral account/plan/entitlement schema | Added in this branch |
| 2 | Local-private account inventory and opaque aliases | Planned for Hub runtime |
| 3 | Provider-specific account/plan/capability discovery adapters | Planned; provider support must be verified |
| 4 | Entitlement-aware route eligibility and existing-subscription preference | Policy added in this branch |
| 5 | Synthetic fixtures, safety validator, regression tests and CI | Added in this branch; CI pending |
| 6 | Real account onboarding, stale-state refresh and live routing integration | Planned for Hub runtime |

**P8 progress: 0/6 accepted complete; 4/6 have staged artifacts in this branch (66.7% staged).** The Claude-specific tier catalog and guided local profile are included, but do not automatically inspect account state. Other provider adapters, local inventory management, and live Hub integration remain planned.

### Account selection rules

1. Inventory only accounts the operator has explicitly connected to the runtime.
2. Store only opaque local aliases; raw account identity remains in the provider's native credential store.
3. Record plan tier and evidence provenance separately from model/tool capability.
4. Before dispatch, require fresh authentication and a current runtime capability signal for the exact model/tool.
5. Use authoritative usage data when available. Unknown/stale usage goes to human review; never infer allowance from tokens or API-equivalent estimates.
6. Prefer an already connected eligible subscription account. Keep API billing separate and disabled unless explicitly approved.
7. Never pool quotas, switch identities to evade a limit, rotate accounts automatically, or upgrade a plan automatically.

### Account privacy and discovery boundary

No real account identity, plan tier, remaining allowance, or model-access snapshot is committed to this public repository. The checked-in account snapshots are synthetic fixtures only.

This P8 slice provides a provider-neutral inventory contract and a Claude Code plan-specific local recommendation tool. The operator records facts from supported provider surfaces; the tool does not log in, inspect browser profiles, read credential stores, or call private account APIs. ChatGPT, Grok, Cursor, and other provider-specific discovery adapters remain future runtime work.

The synthetic example in `tests/platform/fixtures/account-entitlement-snapshot.example.json` is test data only; it is not evidence that any real account has a Max plan or model entitlement.

### Runtime acceptance gates

- [ ] Enumerate only explicitly connected provider profiles without reading or exporting secrets.
- [ ] Discover plan tier with provenance and freshness; preserve unsupported plan data as unknown.
- [ ] Discover actual model/tool availability independently of plan tier.
- [ ] Distinguish subscription, API, managed-workspace and local billing.
- [ ] Pause or request human review on unknown/stale usage; no estimated quota.
- [ ] Verify no identity switching, quota pooling, automatic rotation, or silent API fallback.
- [ ] Run account-selection tests against synthetic and operator-approved local profiles.


The first provider-specific P8 implementation is a Claude Code local profile: `installer/account.py`, `schemas/claude-account-entitlement.schema.json`, `registry/claude-plan-entitlements.json`, and synthetic Max/Ultra/unknown fixtures. It supports local doctor, template, validate and recommend commands. It does not automatically log in or query account state. Other provider adapters remain planned.


## P9 — tier-aware entitlement decision evaluation

P9 reuses the P8 account snapshot, provider plan catalog, and usage policy. It adds a deterministic local decision evaluator for Claude subscription work. The evaluator never dispatches tasks, logs in, reads OAuth/session files, or switches accounts.

- Decision schema: schemas/account-entitlement-decision.schema.json
- Evaluator: tools/account_entitlement_decision.py
- Tests: tests/machine/test_account_entitlement_decision.py
- CI: .github/workflows/phase-12-account-entitlements.yml

The evaluator requires active/trial subscription status, verified authentication no older than 60 minutes, verified plan evidence no older than 7 days, exact model evidence no older than 24 hours, and authoritative usage no older than 15 minutes. Unknown/estimated usage requires human review; authoritative limit reached pauses. API and external-provider fallback are disabled. Premium tier selects a workload band only and does not raise the maximum concurrency of two.

Phase 12 now has 9/9 milestones in progress and 0/9 accepted complete. P9 has 5/6 artifact subphases staged (83.3%) and 0/1 live Hub integration verified. No real provider account has been queried by this branch.
