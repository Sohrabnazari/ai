# Loop Contract

All files live in `loop/` of the target project and are versioned in git. No secrets.

## tasks.json

```json
{
  "version": 1,
  "tasks": [
    {
      "id": "T-001",
      "title": "Short imperative title",
      "depends_on": [],
      "owned_files": ["src/example/**"],
      "acceptance": [
        { "description": "Unit tests for example pass", "command": "npm test -- example" }
      ],
      "status": "todo",
      "attempts": 0,
      "evidence": []
    }
  ]
}
```

- `status`: `todo`, `in_progress`, `done`, `blocked`.
- `evidence` entries: `{ "command": "...", "exit_code": 0, "at": "ISO-8601", "commit": "<sha>" }`.
- Each acceptance item is a command with an expected exit code of 0, or a documented manual check that needs owner sign-off.
- Order tasks so each is independently verifiable; split any task that needs more than one iteration.

## config.json

```json
{
  "version": 1,
  "max_iterations": 30,
  "max_attempts_per_task": 3,
  "iteration_timeout_minutes": 30,
  "cost_cap_usd": 20,
  "allowed_commands": ["npm test", "npm run lint", "git commit"],
  "verification_commands": ["npm run lint", "npm test"],
  "branch": "loop/<name>",
  "stop_on": ["budget", "attempt_limit", "missing_verification", "out_of_scope_change"]
}
```

## progress.md

Append-only. One entry per iteration: date, task id, outcome (`done`/`failed`/`blocked`), files changed, commands run with exit codes, lessons for the next iteration.

## Anti-patterns

- Running several tasks in one session, or carrying conversation state between iterations.
- Marking `done` from a summary instead of command output.
- Tasks without runnable acceptance.
- Rewriting acceptance criteria to make a failing task pass.
- Letting the loop touch main, secrets or infrastructure without recorded approval.

## Validation

Schemas: `schemas/loop-tasks.schema.json`, `schemas/loop-config.schema.json`. Check a project's files with:

```bash
python3 tests/platform/validate_loop_files.py --tasks loop/tasks.json --config loop/config.json
```

The validator also enforces: unique ids, known and acyclic dependencies, `done` only with passing evidence (exit code 0) for every acceptance command and only after its dependencies are `done`, and a branch other than main/master. An acceptance item without `command` must set `"manual": true` and needs owner sign-off.

## Runner

`tools/loop_runner.py` runs the loop locally:

```bash
python3 tools/loop_runner.py --project /path/to/project --agent-cmd "claude -p" --approved
```

It starts one fresh agent process per iteration (prompt on stdin), runs each acceptance command itself and writes the evidence, ignoring the agent's own status claim. It stops on budget, attempt limit, missing or manual verification, unclean tree, edits outside `owned_files` or to `config.json`/`requirements.md`, or a wrong branch. It never pushes. `--dry-run` shows the next task only. It writes `loop/report.json`. `cost_cap_usd` is not measured by the runner; enforce it in the provider layer.
