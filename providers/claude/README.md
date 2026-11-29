# Claude

`instructions/CLAUDE.md` shows the import line `@AGENTS.md`. Shared rules stay in `core/instructions/AGENTS.md`.

`settings/` is the later example: user settings, project settings, `claudeignore`, and `hooks/block-destructive.sh`. `copy-into.sh` does not merge `user.settings.json` or `project.settings.json`.

The user example keeps the builder on `sonnet`, the advisor on `opus`, and sub-agents on `haiku`. Output uses `bashOutputMaxChars` at 128000, the official cap. Compaction stays on the model default window. There is no pip hook.

Pack model ids live in `packs/frontend/settings.json`, not in this folder.
