---
name: review-loop
description: Run a ticket from plan through evidence, with a separate read-only reviewer and verifier. Use after implementation, when a ticket needs review before done, or when choosing Claude, ChatGPT, or Grok roles.
---

# Review loop

Read `tickets/SE-PLAN.md`, `tickets/PROJECT.md`, the ticket, and `providers/` for the tool you are running. The source files live in `templates/review-loop/` of `Sohrabnazari/ai`. `copy-into.sh /path review-loop` plants them.

The builder edits. A different read-only pass reviews. A different read-only pass runs the checks and returns exit codes. The advisor sees the evidence file before the ticket is `done`.

| Provider | Builder | Advisor | Explore, review, verify |
| --- | --- | --- | --- |
| Claude | sonnet | opus | haiku |
| ChatGPT in Cursor | Terra | Sol | Luna |
| Grok | grok | grok, fresh read-only pass | grok, fresh read-only pass |

Write `tickets/<id>.evidence.json` from `tickets/evidence.template.json` before status becomes `review`. Copy exit codes from the verifier. A sentence from the builder is not evidence.

Do not set `done` from `implement`. Required commands must exit 0, the evidence file must exist, and the advisor must have seen it.

Two tickets run together only when their `owner_files` lists do not overlap. A linked worktree opens the agent in that directory. A normal clone uses `claude --worktree <branch>`.
