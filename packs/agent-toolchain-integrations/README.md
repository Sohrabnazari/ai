# AI coding toolchain integrations

A provider-neutral integration and evaluation pack for four external projects:

- [Everything Claude Code (ECC)](https://github.com/affaan-m/ECC) — reusable agent harness, skills, hooks, workflow profiles, and provider adapters.
- [RTK](https://github.com/rtk-ai/rtk) — command-output filtering and optional pipelines/proxy.
- [Caveman](https://github.com/JuliusBrussee/caveman) — agent response/context reduction, command/file compression, model selection, and reusable execution blocks.
- [Claude-Mem](https://github.com/thedotmack/claude-mem) — persistent coding-session observations, search, and context injection.

This pack is an integration guide and compatibility contract. It does not vendor, fork, install, or execute third-party code.

## Architecture placement

| Concern | Owner | Integration role |
|---|---|---|
| Shared engineering rules and role contracts | Core | Single provider-neutral source of truth |
| Reusable agent harness and workflow components | ECC, selectively adopted | Optional execution/workflow layer; do not copy its entire catalog |
| Agent teams and work decomposition | Multi-agent Orchestration pack + Engineering OS | Team topology, ownership, evidence and benchmark policy |
| CLI output filtering | RTK | Reduce repetitive terminal output before it enters model context |
| Broader context/response compression and model selection | Caveman | Optional optimization layer; benchmark independently from RTK |
| Persistent session memory | Global/Project Brain is canonical; Claude-Mem is optional | Capture and retrieve session observations under explicit scope and retention |
| Durable tasks, dependencies, approvals and evidence | Engineering OS | Sole source of truth for task lifecycle |
| Provider sessions, model routing, budgets and run attempts | AI Coding Hub | Runtime orchestration and audit |
| Project-specific context | Target project's .ai/ and Project Brain | Never promote to global knowledge without review |

## Recommended adoption

1. **ECC — adopt selectively.** Start with role/workflow components that fill gaps in the current core. Compare existing agents, skills and hooks before importing equivalents. Do not install the entire catalog.
2. **RTK — first optimization pilot.** Test command-output filtering against real project commands. Keep raw-output bypass available and verify exit-code preservation.
3. **Caveman — controlled second pilot.** Evaluate one capability at a time. It overlaps with RTK for some output/context reduction and can introduce model-routing behavior; do not enable overlapping filters or automatic model selection without a separate evaluation.
4. **Claude-Mem — memory experiment, not canonical Brain.** Test capture/retrieval quality and data controls. Do not run it as a second authoritative memory store alongside ECC memory and Global/Project Brain until ownership, deduplication, retention and promotion are defined.

Initial order:

    ECC selective workflow baseline
        -> RTK command-output pilot
        -> Caveman isolated compression comparison
        -> Claude-Mem scoped memory comparison
        -> Evidence review and keep/configure/remove decision

This is an evaluation order, not a hard runtime dependency chain.

## Install and safety notes

The commands below are upstream-documented entry points, not commands executed by this pack. Review the upstream release, installer diff, permissions and destination paths before running them. Prefer exact version pins and record resolved versions in the target project's .ai configuration.

### ECC

Current upstream README documents ECC Universal 2.2.3 guided setup:

    pnpm dlx ecc-universal@2.2.3 setup

For multi-harness setup:

    pnpm dlx ecc-universal@2.2.3 install --guided

The wizard configures selected native integrations. Choose only the harnesses actually used, inspect hook profiles, and avoid stacking a full manual Claude configuration on top of the native plugin. For Codex, ECC documents:

    codex plugin marketplace add affaan-m/ECC
    codex plugin add ecc@ecc
    codex plugin list --json

Treat plugin hooks as executable code. Review and explicitly trust them before enabling.

### RTK

After installing RTK from an official distribution channel:

    rtk --version
    rtk init -g
    rtk gain

Do not silently install a global shell hook from this repository. Check the official installation guide for the current platform-specific method. Keep rtk bypass available for raw output and compare filtered output with the original when debugging.

The open-source CLI and optional RTK Proxy have different licensing boundaries. The upstream README identifies the CLI as Apache-2.0 and the proxy as BUSL-1.1. Do not treat the optional proxy as part of the same license or install scope.

### Caveman

The current upstream README documents this CLI entry point:

    pnpm dlx @caveman-ai/cli@latest
    caveman status

Resolve and pin the actual package version before using it in a reproducible project setup. The current installer enables multiple capabilities; inspect each enabled feature and turn off capabilities not included in the evaluation. Do not enable automatic model selection as a default routing policy until quality, cost and privacy are measured.

Caveman's own documentation warns that compression results vary by task and that token savings are not equivalent to total cost savings. Preserve exact code, commands, paths, error messages and test evidence.

### Claude-Mem

For T3 Code, the current upstream README documents:

    pnpm dlx claude-mem install --ide t3code

For other supported hosts, use the upstream installation guide and the correct --ide target. Restart the host and verify capture, retrieval, removal and data location.

Before enabling:
- Review local worker, hooks, observer-model and MCP behavior.
- Inspect screenshot/media retention; upstream currently documents screenshot retention as enabled by default.
- Keep cloud sync and team sharing off unless explicitly approved.
- Use documented privacy controls, but do not treat text tags as a substitute for secret scanning and filesystem permissions.
- Define whether memory is local, project-scoped, personal or shared.
- Do not automatically promote observations into Global Brain or another project.

## Non-goals

- No upstream code is copied into this repository.
- No global user settings, shell hooks, provider plugins, MCP servers or background workers are installed.
- No model/provider credentials are stored.
- No task database or memory source of truth is created here.
- No claim that any tool improves accepted-task cost or quality until the benchmark is run.

## Verification

Run from the repository root:

    python3 tests/packs/validate.py
    python3 tests/toolchain/validate.py

Then use the compatibility matrix and adoption roadmap to plan a project-local pilot.
