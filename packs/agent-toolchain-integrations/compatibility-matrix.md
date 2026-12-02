# Toolchain compatibility and ownership matrix

This matrix records integration surfaces documented by upstream repositories as inspected for this change. It is not a guarantee that every feature works in every provider version. Validate the exact host build and plugin/hook permissions during the pilot.

| Tool | Primary capability | Claude Code | Codex | Cursor | OpenCode | T3 Code | Recommended status |
|---|---|---|---|---|---|---|---|
| ECC | Agent harness, skills, hooks, workflow profiles | Native plugin / guided setup | Native marketplace plugin | Native files/adapters documented | Adapter documented | Not asserted here | Selective adoption |
| RTK | CLI command-output filtering; optional pipelines/proxy | Global hook integration | Agent support documented | Agent support documented | Agent support documented | Verify host shell integration | Pilot first |
| Caveman | Response/context compression, CLI integrations, optional model selection | Plugin/CLI integration | CLI integration documented | Supported agent list; verify current host | CLI integration documented | Verify explicitly | Optional controlled pilot |
| Claude-Mem | Session capture, persistent observations, MCP search/context injection | Native plugin | Supported via installer/host integration | Supported integration | --ide opencode documented | --ide t3code documented | Memory experiment |

## Ownership and overlap

| Capability | Primary owner in this platform | External tool fit | Rule |
|---|---|---|---|
| Engineering role definitions | Core / agent registry | ECC can provide reusable implementations | Keep role contract provider-neutral |
| Task state and dependencies | Engineering OS | ECC or Claude-Mem may reference task IDs | Never let session memory become task authority |
| Run/session records | AI Coding Hub | Tools may expose session metadata | Hub owns normalized run records |
| Terminal output reduction | RTK | Caveman can also reduce some tool output | Benchmark separately; do not stack filters on the same command |
| Agent response compression | Caveman | ECC prompts can already request concise output | Preserve semantics and exact payloads |
| Persistent observations | Global/Project Brain | Claude-Mem or ECC memory can be an adapter/source | Define scope, provenance, retention and promotion first |
| Model selection/routing | AI Coding Hub policy | Caveman Auto may route model/effort | Do not allow competing routers to override Hub policy |
| Tool permissions and hooks | Provider adapter + Hub policy | ECC, RTK and memory plugins add hooks | Review executable hooks and least privilege per host |

## Known caveats

- ECC is a broad harness. Importing all agents, skills and hooks increases maintenance and context overhead; start with a small approved subset.
- RTK compresses command output, not the entire model bill. Its own README estimates token counts from bytes and distinguishes output reduction from total cost.
- Caveman now describes multiple capabilities beyond terse responses, including file/output compression, model selection and reusable code-mode blocks. Treat each as a separately controlled feature.
- Claude-Mem runs a local worker and stores observations; optional cloud sync, images, team features and provider integrations require explicit privacy review.
- Host support is version-sensitive. The matrix says verify where upstream documentation does not provide a sufficiently precise compatibility contract.

## Sources checked

- https://github.com/affaan-m/ECC
- https://github.com/rtk-ai/rtk
- https://github.com/JuliusBrussee/caveman
- https://github.com/thedotmack/claude-mem

Record the upstream commit/release and host versions in pilot evidence before making a production compatibility claim.
