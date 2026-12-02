# Claude parallel max: sub-agent fan-out and agent teams

This pack gets the most finished work out of one Claude subscription by running many agents at once where that is safe. It adds:

- a three-lane policy ([policy.md](policy.md)): read-only fan-out, writer workers, and opt-in agent teams (the "swarm")
- two read-only Haiku agents for fan-out: `fanout-explorer` and `fanout-reviewer`
- `team-task-gate.py`, a hook for agent teams that rejects tasks without a ticket ID and blocks completion when the scope guard fails
- an example settings file that turns agent teams on, for a person to copy by hand

It does not raise the writer limits. Those stay in [the Opus and Haiku parallel workflow](../../docs/claude-opus-haiku-parallel-workflow.md) and the Phase 13 capacity check. Peer teams supervised from T3 are in the [agentic-dev pack](../agentic-dev/sessions.md).

**Every agent draws on the same plan usage.** More agents finish sooner but use the same allowance. Check `/usage` before you scale up.

## Install

```bash
python3 installer/manage.py plan /path/to/project claude-parallel-max --provider claude
python3 installer/manage.py install /path/to/project claude-parallel-max --provider claude --apply
```

The installer writes the documents to `.ai/vendor/packs/claude-parallel-max/` and adds the two agents to `.claude/agents/` only when they do not exist. It never changes `.claude/settings.json`. To turn agent teams on, copy the keys you want from `settings/agent-teams.settings.example.json` yourself, and copy `hooks/team-task-gate.py` to `.claude/hooks/`.

## Check

```bash
python3 tests/packs/validate.py
python3 -m unittest tests/packs/test_team_task_gate.py -v
```

In Claude Code: `/agents` lists the two agents, `/usage` shows the share used by sub-agents and teammates, and `/workflows` shows workflow runs.
