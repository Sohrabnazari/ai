---
description: Record work on the task ledger (start ID [step text] | step TEXT | done ID | clear | status)
argument-hint: start U1 draft schemas | step TEXT | done U1 | sub start U1 Explore map schemas | sub done ID | clear | status
allowed-tools: Bash(python3 tools/ai/task_ledger.py *)
disable-model-invocation: true
---
Update the task ledger from the arguments: $ARGUMENTS

Run exactly one Bash command, and nothing else:

- `start ID` or `start ID step text` becomes `python3 tools/ai/task_ledger.py start ID --step "step text"` (leave out `--step` when there is no step text).
- `step TEXT` becomes `python3 tools/ai/task_ledger.py step "TEXT"`.
- `done ID` becomes `python3 tools/ai/task_ledger.py done ID`.
- `sub start TASK AGENT TEXT` becomes `python3 tools/ai/task_ledger.py subtask start TASK AGENT "TEXT"` (TASK is a milestone ID or `unassigned`).
- `sub done ID` becomes `python3 tools/ai/task_ledger.py subtask done ID`.
- `clear` becomes `python3 tools/ai/task_ledger.py clear`.
- `status` becomes `python3 tools/ai/task_ledger.py status --json`.

If the arguments match none of these, say so and do not run anything. Pass the milestone ID and text as separate quoted arguments; never put them in a shell expression. Then report the line the tool prints.
