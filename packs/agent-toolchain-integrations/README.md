# AI coding toolchain integrations

A provider-neutral integration and evaluation pack for five external projects:

- [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC) — selectively reusable agent harness, skills, hooks and workflow profiles.
- [RTK](https://github.com/rtk-ai/rtk) — terminal command-output filtering.
- [Caveman](https://github.com/JuliusBrussee/caveman) — optional recoverable context/tool-output compression runtime and separate concise-response skill.
- [Ponytail](https://github.com/DietrichGebert/ponytail) — minimal-change engineering discipline, advisory review/audit skills and optional lifecycle hooks.
- [Claude-Mem](https://github.com/thedotmack/claude-mem) — persistent coding-session observations, search and context injection.

This pack is an integration guide and compatibility contract. It does not vendor, fork, install or execute third-party code.

## Architecture placement

| Concern | Owner | Integration role |
|---|---|---|
| Shared engineering rules and role contracts | Core | Single provider-neutral source of truth |
| Minimal-change engineering discipline | Core instructions; Ponytail as optional reinforcement | Do not let an external prompt override repository/project policy |
| Advisory review and codebase audit | Review Loop remains authoritative; Ponytail can add findings | Advisory output never replaces independent verification |
| Agent teams and work decomposition | Multi-agent Orchestration pack + Engineering OS | Team topology, ownership, evidence and benchmark policy |
| CLI output filtering | RTK | Reduce repetitive terminal output before it enters model context |
| Recoverable context/tool-output compression | Caveman | Compress selected model inputs while retaining local recovery of originals |
| Model selection/routing | AI Coding Hub | External auto-selection must not override Hub routing policy |
| Persistent session memory | Global/Project Brain is canonical; Claude-Mem is optional | Capture and retrieve observations under explicit scope and retention |
| Durable tasks, dependencies, approvals and evidence | Engineering OS | Sole source of truth for task lifecycle |
| Provider sessions, model routing, budgets and run attempts | AI Coding Hub | Runtime orchestration and audit |
| Project-specific context | Target project's .ai/ and Project Brain | Never promote to global knowledge without review |

## Recommended adoption

1. **Ponytail — optional engineering-discipline pilot.** Prefer skill-only first. Its minimal-change ladder complements inspect-before-change and reuse-first engineering. Keep Core instructions authoritative and retain independent Review Loop verification.
2. **RTK — first output-filter pilot.** Test command-output filtering against real project commands. Keep raw-output bypass available and verify exit-code preservation.
3. **Caveman — isolated context-compression pilot.** Prefer the local runtime when the goal is reducing repeated input context/tool payloads. Its response-style skill is a separate path and does not compress input context. Start with one host and one feature; do not stack it with RTK on the same command output.
4. **ECC — selective workflow reuse.** Import only components that fill demonstrated gaps; do not install the whole catalog.
5. **Claude-Mem — memory experiment, not canonical Brain.** Test capture/retrieval quality and data controls before considering it alongside Global/Project Brain.

This is an evaluation order, not a hard runtime dependency chain. Install and evaluate one change at a time so results can be attributed.

## Install and safety notes

Commands below are upstream-documented entry points, not commands executed by this pack. Review the exact release, installer diff, permissions and destination paths before running them. Pin versions for reproducible pilots.

### Ponytail 5.3.3

Ponytail is an MIT-licensed portable engineering ruleset/skill/plugin. It encourages the smallest complete change after inspecting the relevant code and tracing the real flow. It preserves security, data-loss handling, accessibility and tests for non-trivial logic.

For a skill-only trial, install the upstream skill without enabling the full plugin lifecycle:

```bash
npx skills add DietrichGebert/ponytail --skill ponytail -y -a claude-code
```

For the full Claude Code plugin (commands, lifecycle hooks and optional band UI), use two separate interactive prompts only after source review:

```text
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

For Codex, follow the upstream plugin install and explicitly review/trust its lifecycle hooks.

Pilot guardrails:

- Keep `core/instructions/AGENTS.md`, project instructions and architecture authoritative.
- Treat `/ponytail-review` and `/ponytail-audit` as advisory, not approval or independent verification.
- Keep the optional task ledger and task-name transmission disabled initially; leave webhook URL/token empty.
- Do not import historical session JSONL files during the initial pilot.
- Do not use upstream benchmark percentages as expected savings; reproduce a matched local evaluation.
- Verify that disabling/uninstalling Ponytail restores the prior workflow and does not block ordinary local development.

### RTK

After installing RTK from an official distribution channel:

```bash
rtk --version
rtk init -g
rtk gain
```

Do not silently install a global shell hook from this repository. Check the official installation guide for the current platform-specific method. Keep RTK bypass available for raw output and compare filtered output with the original when debugging.

The open-source CLI and optional RTK Proxy have different licensing boundaries. The upstream README identifies the CLI as Apache-2.0 and the proxy as BUSL-1.1.

### Caveman 5.1.0

Caveman has two independent adoption paths:

- **Response skill:** makes replies shorter. It does not compress input context, files, tool results or model thinking. Its instructions also consume input tokens.
- **Local runtime:** wraps a supported coding agent and compresses selected repeated context/tool payloads. Before emitting a lossy representation, the Engine stores the original locally for recovery. If parsing, storage or size checks fail, it passes the original through.

For this setup, the runtime is the relevant experiment when the goal is reducing input-context usage. The local runtime requires Node.js 22.13 or later and does not require a Caveman account.

Pinned CLI installation:

```bash
npm install -g @caveman-ai/cli@5.1.0
caveman setup --install
caveman setup
```

Use a one-session wrapper before persistent integration:

```bash
caveman wrap --off claude
caveman wrap claude
caveman status
```

`caveman wrap claude` is the ephemeral wrapper; `caveman claude` persistently enables the native integration. Do not start with the persistent path. Confirm the direct pass-through baseline, inspect the host configuration diff, and test recovery before enabling compression.

Caveman stores recoverable originals locally (CCR) and its local token counts are inferred estimates, not provider billing counters. Keep the local data directory private, review retention/deletion controls, and do not send private Brain content or secrets to a hosted gateway. Do not enable automatic model selection; AI Coding Hub remains the routing authority.

### ECC

Current upstream README documents ECC Universal 2.2.3 guided setup:

```bash
pnpm dlx ecc-universal@2.2.3 setup
```

Choose only the harnesses actually used, inspect hook profiles, and avoid stacking a full manual configuration on top of a native plugin. Treat plugin hooks as executable code and explicitly review/trust them.

### Claude-Mem

For T3 Code, the current upstream README documents:

```bash
pnpm dlx claude-mem install --ide t3code
```

For other supported hosts, use the upstream installation guide and correct `--ide` target. Before enabling, review local worker, hooks, observer-model and MCP behavior; screenshot/media retention; cloud sync; scope; retention and deletion. Do not automatically promote observations into Global Brain or another project.

## Non-goals

- No upstream code is copied into this repository.
- No global user settings, shell hooks, provider plugins, MCP servers or background workers are installed by the pack.
- No model/provider credentials are stored.
- No task database or memory source of truth is created here.
- No claim that any tool improves accepted-task cost or quality until matched benchmarks are run.

## Verification

Run from the repository root:

```bash
python3 tests/packs/validate.py
python3 tests/toolchain/validate.py
```

Then use the compatibility matrix and adoption roadmap to plan a project-local pilot.
