# Gemini CLI

Gemini CLI's default context filename is `GEMINI.md`. The project settings example configures `context.fileName` as an array containing both `AGENTS.md` and `GEMINI.md`, so shared instructions and Gemini-specific notes are both loaded.

## Configuration boundaries

- `instructions/GEMINI.md` is a short human-readable pointer and can contain Gemini-specific guidance.
- `.gemini/settings.json` is project-scoped and overrides user settings.
- Merge this JSON fragment with existing settings; do not replace a project's settings file.
- Keep the order and all existing context filenames when merging.

## Verify

Run `/memory show` in Gemini CLI to inspect loaded context. After editing context files, run `/memory reload`.

See [the provider compatibility matrix](../../docs/provider-compatibility.md).
