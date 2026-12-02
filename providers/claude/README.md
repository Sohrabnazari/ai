# Claude Code

`instructions/CLAUDE.md` imports the shared project instructions using `@AGENTS.md`. Keep Claude-specific instructions below that import; do not duplicate the shared policy.

`settings/` contains the user/project examples, ignore file, existing safety hooks, and the optional `advanced-control.settings.json` strict profile. These examples are not automatically merged by `copy-into.sh`.

The user example keeps the builder on `sonnet`, the advisor on `opus`, and sub-agents on `haiku`. Output uses `bashOutputMaxChars` at 128000. The advanced profile documents stricter sandbox, permission, compaction, and timeout controls; review its trade-offs before applying it.

The opt-in 14-stage Claude execution pipeline is in [pipeline/README.md](pipeline/README.md). It has its own state machine and hook example and does not replace the shared workflow or review-loop pack.

Pack model ids live in `packs/frontend/settings.json`, not in this folder.
