# Phase 3 — Adapter spike workbench

## Scope and repository boundary

This repository is the reusable distribution plane, not the AI Coding Hub runtime. Phase 3 therefore adds safe local spike tools, adapter preflight checks, and reproducible contracts. It does not install upstream applications, start remote agents, store credentials, or claim a production integration.

The Hub remains responsible for execution policy, budgets, task/run records, and audit. Engineering OS remains the source of truth for task state, write ownership, approvals, and evidence.

## Spike status

| Candidate | Local artifact in this phase | Runtime evidence | State |
|---|---|---|---|
| Loop Engineering | Read-only repository health report | Not run against a production repository; no scheduler/PR API integration | Tool implemented; runtime pilot pending |
| Open SWE / Robin | Sandbox prerequisite preflight and bounded task/event contract reuse | No sandbox started; isolation, GitHub scopes, and provider execution unverified | Preflight implemented; runtime pilot blocked |
| Agent Squad | Deterministic keyword-routing baseline for comparison | Agent Squad package/model comparison not run | Baseline implemented; comparative run pending |
| Ruflo | Read-only project integration-surface and Node toolchain inventory | Ruflo not installed or invoked; hooks/MCP permissions not tested | Preflight implemented; sandbox review pending |

The four local spike artifacts are implemented. **Zero of four upstream runtimes have been validated.** Phase 3 remains in progress until the relevant upstream experiments produce evidence.

## 1. Loop Engineering — report-only loop

Run from the target repository:

\`\`\`bash
python3 .ai/vendor/packs/multi-agent-orchestration/tools/loop_report.py --repo . --format json
\`\`\`

The tool reports branch, commit, working-tree changes, staged/unstaged diff checks, and diff statistics. It uses Git read commands only and writes JSON to stdout. It does not call GitHub/Jira, schedule itself, modify files, create commits, push, or invoke an agent.

**Next runtime gate:** pin the Loop Engineering revision and provider CLI, run against a disposable repository, capture execution cost and false-positive/false-negative rates, and keep all actions report-only.

## 2. Open SWE / Robin — sandbox preflight

Run on the intended disposable worker host:

\`\`\`bash
python3 .ai/vendor/packs/multi-agent-orchestration/tools/open_swe_preflight.py --repo .
\`\`\`

The preflight detects Git and Docker/Podman executable availability. It deliberately does not read credential values, contact a provider, start a container, or claim isolation. A detected container binary is not proof of a secure sandbox.

**Next runtime gate:** pin the Robin commit and sandbox image; use a disposable repository and task-scoped GitHub installation; deny host home, SSH, cloud credentials, Docker socket, and unrestricted egress; verify writable-path confinement, cancellation, cleanup, and artifact return. The documented managed runtime dependency must be resolved before choosing deployment.

## 3. Agent Squad — deterministic baseline

Run a baseline classification:

\`\`\`bash
python3 .ai/vendor/packs/multi-agent-orchestration/tools/agent_squad_baseline.py --task "Review the authentication flow"
\`\`\`

The tool emits a deterministic route, matched rules, and an explicit human-confirmation requirement. It does not dispatch agents or call an LLM.

**Next comparison gate:** use the same labeled task set for this baseline and a pinned Agent Squad classifier. Record route accuracy, abstention/misroute rate, latency, token/API cost, and context duplication. Do not add Agent Squad if the baseline is sufficient.

## 4. Ruflo — host-surface preflight

Run in a disposable project:

\`\`\`bash
python3 .ai/vendor/packs/multi-agent-orchestration/tools/ruflo_preflight.py --repo .
\`\`\`

The tool checks whether Node/npm/npx executables exist and whether selected project-level agent/MCP configuration paths exist. It does not parse settings, invoke npx, install Ruflo, enable hooks, or read global user configuration.

**Next sandbox gate:** pin Ruflo and all dependencies; use a disposable account/repository; inventory every hook and MCP permission; verify install/uninstall and rollback; confirm no duplicate Brain, task, usage, or audit store is introduced.

## Validation

Run:

\`\`\`bash
python3 tests/platform/test_orchestration_spikes.py
python3 tests/platform/validate_orchestration_integrations.py
python3 tests/packs/validate.py
\`\`\`

Tests use temporary repositories and fake executables. They do not contact upstream services or validate runtime isolation.

## Phase exit criteria

Phase 3 cannot be marked complete until:

1. Each selected candidate has a pinned revision and repeatable environment.
2. Security boundaries and least-privilege credentials are reviewed.
3. At least one successful and one failure-path run are captured per selected adapter.
4. Raw run records include duration, costs/tokens where available, exit status, artifacts, and human intervention.
5. A human reviews the evidence and explicitly selects Phase 4 pilot candidates.

No provider credentials, API tokens, SSH keys, private Brain data, or user-level provider settings belong in this repository.
