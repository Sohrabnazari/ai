---
name: claude-parallel-max
description: Run as much Claude Code work in parallel as is safe on one subscription. Use when fanning out read-only Haiku sub-agents, scheduling writer workers, or leading an opt-in agent team (swarm). Keeps writer caps and usage checks.
---

# Claude parallel max

Policy: `.ai/vendor/packs/claude-parallel-max/policy.md`. Read it before starting more than three agents.

## Steps

1. Run `/usage`. If the session or weekly bar is high, stay in lane 1 with fewer agents.
2. Split the work. Read-only questions go to lane 1. Each file-writing ticket goes to lane 2 with disjoint `owner_files`. Use lane 3 only when the teammates need to talk to each other.
3. Lane 1: start one `fanout-explorer` or `fanout-reviewer` per area in a single message, so they run at once. Give each one question and ask for `path:line` evidence.
4. Lane 2: follow the writer-worker rules. Do not raise the writer cap.
5. Lane 3: confirm `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` is set, name 3 to 5 teammates, and give each task a subject starting with its ticket ID, such as `[TICKET-12]`.
6. For a large read-only sweep, ask for a workflow with `ultracode` and a small slice first.
7. Check what the agents report before you build on it. Run the final build and tests once, from the lead.
8. Run `/usage` again and note the share used by sub-agents and teammates.

## Never

- Raise writer concurrency without the Phase 13 capacity check.
- Give two writers the same file, lockfile, migration, or generated output.
- Run any agent with `bypassPermissions`, `dontAsk`, or `auto`.
- Let a builder approve its own work.
