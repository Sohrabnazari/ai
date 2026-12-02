# Provider compatibility

Last reviewed: 2026-11-29

This page records how each supported coding provider loads shared instructions and where its own configuration belongs. Native behavior is version-sensitive; verify against the linked official documentation when updating an adapter.

## Compatibility matrix

| Provider | Shared instruction entrypoint | Native loading | Provider-specific configuration | Verification |
| --- | --- | --- | --- | --- |
| Claude Code | Root `AGENTS.md`, imported by `CLAUDE.md` | Loads CLAUDE.md; current versions can also load AGENTS.md through built-in instruction support | `.claude/settings.json`, agents, skills, hooks | Confirm loaded instructions; inspect `/permissions` |
| Codex | Root and nested `AGENTS.md` | Native hierarchical discovery with override files | Trusted-project `.codex/config.toml`, agents, hooks | Ask Codex to summarize loaded instructions |
| Cursor | Root/nested `AGENTS.md`; optional `.cursor/rules/*.mdc` | Native AGENTS.md and project rules | `.cursor/agents/`, `.cursor/rules/` | Inspect Cursor rules and test an Agent session |
| Gemini CLI | `AGENTS.md` and `GEMINI.md` | Default `GEMINI.md`; custom filename list supported | `.gemini/settings.json` | `/memory show`, `/memory reload` |
| Grok Build | Root/nested `AGENTS.md` | Native project-rule discovery, requires trusted folder | `.grok/config.toml`, rules, agents, hooks | `grok inspect` |

## Claude Code

- Keep shared policy in the target root `AGENTS.md`.
- `CLAUDE.md` is the Claude-specific entrypoint and imports shared instructions with `@AGENTS.md`.
- Current Claude Code versions also support AGENTS.md through built-in project-instruction support; availability depends on version and plugin settings. The import remains a compatibility path.
- Keep Claude-only settings, permissions, hooks, and agent definitions under `.claude/`.
- Treat `providers/claude/settings/user.settings.json` as a user-level example, not project configuration. Never install it automatically.
- Project settings examples require review because permissions, sandboxing, hooks, and environment values affect execution.

Official references: [memory and imports](https://code.claude.com/docs/en/memory), [settings](https://code.claude.com/docs/en/settings), [subagents](https://code.claude.com/docs/en/sub-agents), [hooks](https://code.claude.com/docs/en/hooks).

## Codex

- Codex reads `AGENTS.md` natively, with hierarchical project instructions and override files.
- Keep shared rules in `AGENTS.md`; do not create a duplicate Codex copy.
- Project-scoped `.codex/config.toml` is loaded only for trusted projects. Keep user-level model providers, authentication, and machine-specific settings out of project packs.
- Codex supports subagent configuration and hooks, but this repository does not yet generate Codex-specific agents or hooks.
- Cursor `.mdc` files are not Codex configuration.

Official references: [AGENTS.md](https://developers.openai.com/codex/guides/agents-md), [advanced configuration](https://developers.openai.com/codex/config-advanced), [subagents](https://developers.openai.com/codex/subagents).

## Cursor

- Cursor supports root and nested `AGENTS.md` files as a simple project-instruction mechanism.
- Structured project rules live in `.cursor/rules/` and use `.mdc` files with frontmatter.
- Project subagents live in `.cursor/agents/`.
- Use the shared `AGENTS.md` for cross-provider instructions; use MDC only for Cursor-specific invocation or scoped behavior.
- Model picker selections are not portable configuration and should not be encoded as universal model identifiers.

Official references: [rules](https://cursor.com/docs/rules), [subagents](https://cursor.com/docs/subagents).

## Gemini CLI

- Gemini CLI defaults to `GEMINI.md` context files.
- Its `context.fileName` setting can select a custom name or a list of names. The provider example loads both `AGENTS.md` and `GEMINI.md`.
- `.gemini/settings.json` is project-scoped and overrides user settings. Merge existing JSON settings; do not replace them.
- Use `/memory show` to inspect loaded context and `/memory reload` after edits.

Official references: [GEMINI.md context](https://geminicli.com/docs/cli/gemini-md/), [settings](https://geminicli.com/docs/cli/settings/).

## Grok Build

- Grok Build discovers the AGENTS.md filename family, including `AGENTS.md`, and loads rules from `.grok/rules/*.md`.
- Project configuration belongs in `.grok/config.toml`; project configuration is narrower than user-level configuration.
- `GROK.md` is a human-readable pointer only; it is not in the documented native instruction filename list.
- Project instruction loading requires the repository folder to be trusted.
- Use `grok inspect` to confirm which rules and instructions were loaded.

Official references: [project rules](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/12-project-rules.md), [subagents](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/16-subagents.md).

## Provider-neutral role contract

The role vocabulary is defined in [the agent contract](../core/contracts/agent-contract.md):

- Builder: implements approved tasks.
- Advisor: challenges plans and evidence.
- Explorer: maps code and risks.
- Reviewer: independently reviews changes, read-only.
- Verifier: runs checks and records real results.
- Orchestrator: coordinates ownership and task order.

Roles are not providers or model IDs. Terra, Sol, and Luna remain aliases used by the Cursor workflow only. Provider-specific model selection stays in provider configuration and user runtime settings.

## Scope of this phase

This phase documents native instruction loading, establishes provider manifests, and provides provider-specific reference files. It does not yet make the installer create or merge every provider's native configuration, nor does it claim that every role is implemented for every provider. Those require pack-level work and installer ownership rules.
