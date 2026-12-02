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

## Verify

Start Claude Code from the target project and confirm the shared AGENTS.md content is loaded. Inspect `/permissions` and review hooks before enabling project settings.

See [the provider compatibility matrix](../../docs/provider-compatibility.md).

The user example keeps the builder on `sonnet`, the advisor on `opus`, and sub-agents on `haiku`. Output uses `bashOutputMaxChars` at 128000, the official cap. Compaction stays on the model default window. There is no pip hook.

Pack model ids live in `packs/frontend/settings.json`, not in this folder.
