---
name: review-loop
description: Run a ticket from plan through evidence, with a separate read-only reviewer and verifier. Use after implementation, when a ticket needs review before done, or when choosing Claude, ChatGPT, or Grok roles.
---

# Review loop

Read `tickets/software-engineering-plan.md`, `tickets/PROJECT.md`, the ticket, and `providers/` for the tool you are running. The source files live in `packs/review-loop/` of `Sohrabnazari/ai`. `copy-into.sh /path review-loop` plants them.

Write the completion contract on the ticket before implement: each acceptance criterion and the evidence that proves it. The builder edits. A different read-only pass reviews, in rounds: fix findings at confidence 75 or above, verify, and review again, at most three rounds before a person decides. A read-only security auditor also reviews high-risk changes. A different read-only pass runs the checks and returns exit codes. The advisor sees the evidence file before the ticket is `done`.

| Provider | Builder | Advisor | Explore, review, verify |
| --- | --- | --- | --- |
| Claude | sonnet | opus | haiku |
| ChatGPT in Cursor | Terra | Sol | Luna |
| Grok | grok | grok, fresh read-only pass | grok, fresh read-only pass |

Write `tickets/<id>.evidence.json` from `tickets/evidence.template.json` before status becomes `review`. Copy exit codes from the verifier. A sentence from the builder is not evidence.

Do not set `done` from `implement`. Required commands must exit 0, the evidence file must exist, and the advisor must have seen it.

Two tickets run together only when their `owner_files` lists do not overlap. A linked worktree opens the agent in that directory. A normal clone uses `claude --worktree <branch>`.
