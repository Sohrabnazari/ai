# Toolchain compatibility and ownership matrix

This matrix records upstream-documented integration surfaces for the reviewed releases. It is not a guarantee that every feature works in every provider version. Validate the exact host build, installer effects and hook permissions during the pilot.

| Tool | Primary capability | Claude Code | Codex | Cursor | OpenCode | Gemini | Recommended status |
|---|---|---|---|---|---|---|---|
| Ponytail 5.3.3 | Minimal-change ruleset, advisory review/audit, optional hooks | Native plugin; skill-only fallback | Native plugin; review hooks explicitly | Rules adapter; verify hook support | Plugin adapter | Extension/AGENTS adapter | Optional skill-first pilot |
| Caveman 5.1.0 | Recoverable context compression; separate response skill | Native plugin/runtime wrapper | CLI/runtime profile | Verify exact host path | CLI/runtime profile | CLI/runtime profile | Isolated local-runtime pilot |
| ECC 2.2.3 | Agent harness, skills, hooks, workflow profiles | Native plugin / guided setup | Native marketplace plugin | Native files/adapters documented | Adapter documented | Verify | Selective adoption |
| RTK | CLI command-output filtering; optional pipelines/proxy | Global hook integration | Agent support documented | Agent support documented | Agent support documented | Verify host shell integration | Pilot first |
| Claude-Mem | Session capture, persistent observations, MCP search/context injection | Native plugin | Supported via installer/host integration | Supported integration | `--ide opencode` documented | Verify | Memory experiment |

## Ownership and overlap

| Capability | Primary owner in this platform | External tool fit | Rule |
|---|---|---|---|
| Engineering role definitions | Core / agent registry | ECC can provide reusable implementations | Keep role contract provider-neutral |
| Minimal-change engineering rules | Core instructions | Ponytail can reinforce the decision ladder | Core and project instructions win; do not duplicate the full prompt |
| Task state and dependencies | Engineering OS | External tools may reference task IDs | Never let plugin state become task authority |
| Run/session records | AI Coding Hub | Ponytail/Caveman may expose local usage metrics | Hub owns normalized run records |
| Terminal output reduction | RTK | Caveman can also reduce tool output | Benchmark separately; do not stack filters on the same command |
| Repeated input-context reduction | AI Coding Hub policy + provider/runtime adapter | Caveman local Engine | Preserve originals and recovery; verify actual provider-reported input usage |
| Advisory code review | Review Loop / independent verifier | Ponytail review/audit | Findings are advisory, not approval |
| Persistent observations | Global/Project Brain | Claude-Mem or ECC memory can be an adapter/source | Define scope, provenance, retention and promotion first |
| Model selection/routing | AI Coding Hub policy | Caveman optional model selection | Do not allow competing routers to override Hub policy |
| Tool permissions and hooks | Provider adapter + Hub policy | Ponytail, ECC, RTK and memory plugins add hooks | Review executable hooks and least privilege per host |

## Known caveats

- Ponytail's skill/prompt can improve minimal-change discipline but is not a context compressor. Its optional band/ledger is a separate local telemetry surface; do not make it a second usage authority.
- RTK reduces selected command output, not the entire model bill. Keep raw-output bypass and verify exit-code preservation.
- Caveman's response skill shortens output but does not compress input context. The local runtime does recoverable context/tool-output compression; local token estimates are inferred, not provider billing counters.
- Caveman's local runtime changes the agent's provider endpoint/configuration while wrapping it. Start with ephemeral `caveman wrap`, inspect host diffs and verify disable/rollback before persistent use.
- ECC is a broad harness. Importing all agents, skills and hooks increases maintenance and context overhead; start with a small approved subset.
- Claude-Mem runs a local worker and stores observations; optional cloud sync, images, team features and provider integrations require explicit privacy review.
- Host support is version-sensitive. Record the exact upstream release/commit and host versions in pilot evidence.

## Sources checked

- https://github.com/DietrichGebert/ponytail
- https://github.com/JuliusBrussee/caveman
- https://github.com/affaan-m/ECC
- https://github.com/rtk-ai/rtk
- https://github.com/thedotmack/claude-mem
