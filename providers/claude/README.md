# Claude Code

`instructions/CLAUDE.md` imports the shared project instructions using `@AGENTS.md`. Keep Claude-specific instructions below that import; do not duplicate the shared policy.

Current Claude Code versions also support AGENTS.md through built-in project-instruction support; availability depends on version and plugin settings. The import remains a compatibility bridge.

## Configuration boundaries

- Project settings, hooks, and permissions belong under `.claude/`.
- Agent definitions belong under `.claude/agents/`.
- Skill definitions belong under `.claude/skills/`.
- `settings/user.settings.json` is an example for a user's home configuration. It is not safe to install automatically.
- `settings/project.settings.json` is an opt-in example. Review permissions, sandbox paths, hooks, and environment values before using it.
- Do not silently change a user's existing settings or permissions.

The current pack installer may merge selected Claude settings keys. It does not install the user settings example.

## Supervised autonomy profile

The opt-in [supervised profile](profiles/supervised/README.md) adds conservative global/project settings examples, seven specialist agents, a metadata-only audit hook, and a mapping onto the shared ticket/evidence workflow. It does not replace existing settings examples or add a second installer/state store.

Run `python3 tests/providers/validate_claude_supervised.py` from the repository root to validate static contracts. A live Claude Code smoke test is still required before claiming runtime compatibility.

## Verify

Start Claude Code from the target project and confirm the shared AGENTS.md content is loaded. Inspect `/permissions`, `/agents`, and `/hooks`; review hooks before enabling project settings.

See [the provider compatibility matrix](../../docs/provider-compatibility.md).
