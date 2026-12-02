# Provider integrations

This directory contains provider-specific adapters for the shared engineering core. It does not contain project-specific application configuration.

| Provider | Shared instruction loading | Provider-specific configuration | Integration status |
| --- | --- | --- | --- |
| Claude Code | `CLAUDE.md` imports root `AGENTS.md` | `.claude/settings.json`, agents, skills, hooks | Import bridge and reviewed settings examples |
| Codex | Native hierarchical `AGENTS.md` discovery | Trusted-project `.codex/config.toml`, agents, hooks | Native instruction support; no Codex project config generated |
| Cursor | Native root/nested `AGENTS.md`; optional MDC rules | `.cursor/rules/*.mdc`, `.cursor/agents/` | Shared rule pointer and workflow rule |
| Gemini CLI | `GEMINI.md` by default; configurable `context.fileName` | `.gemini/settings.json` | Loads both shared and Gemini-specific context |
| Grok Build | Native `AGENTS.md` discovery | `.grok/config.toml`, rules, agents, hooks | Shared instruction discovery and workflow pointer |

See [provider compatibility](../docs/provider-compatibility.md) for native loading behavior, constraints, and verification.

## Design rules

1. Shared engineering policy lives in `core/`; provider files explain how a provider loads it.
2. Do not copy Claude settings into Codex, Cursor, Gemini, or Grok.
3. Do not treat model names or role aliases as provider identities.
4. User-level settings are examples only. Never install them automatically into a user's home directory.
5. Project settings are opt-in and must preserve existing target-project configuration.
6. A provider capability is not implemented merely because it appears in a manifest. The manifest must match a real file or documented native behavior.
7. Validate every configuration example against the provider's current format before the installer starts managing it.
