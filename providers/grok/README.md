# Grok Build

Grok Build discovers project instructions from the documented AGENTS.md filename family, including `AGENTS.md`. It also supports Markdown project rules under `.grok/rules/`.

## Configuration boundaries

- Keep shared instructions in the target root `AGENTS.md`.
- `rules/agents-md.md` is a Grok-specific pointer to that shared file.
- `instructions/workflow.md` contains Grok-specific workflow guidance.
- `instructions/GROK.md` is a human-readable pointer, not a native instruction entrypoint.
- Project settings belong in `.grok/config.toml`; project configuration supports a narrower set of options than user configuration.
- Use `grok inspect` to see the loaded rules and instructions.

See [the provider compatibility matrix](../../docs/provider-compatibility.md).
