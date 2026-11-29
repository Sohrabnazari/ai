# ChatGPT

Cursor exposes the GPT-5.6 family as three models. The product name of the middle one is Terra.

| Role | Model |
| --- | --- |
| Builder, the session that edits | Terra |
| Advisor, before the plan is locked and before done | Sol |
| Explore, review, and verify | Luna |

Cursor does not read Claude's `advisorModel`. Pick the model in the Cursor model picker. The agent files under `.cursor/agents/` use `model: inherit`, so a Terra session builds and a Luna session reviews.

Agent files:

- `.cursor/agents/read-only-explorer.md` explores. Read-only.
- `.cursor/agents/module-worker.md` edits only `owner_files`.
- `.cursor/agents/code-reviewer.md` reviews. Read-only.
- `.cursor/agents/verifier.md` runs the checks. Read-only.

The always-on rule is `.cursor/rules/review-loop.mdc`. The same workflow for Terra, Sol, and Luna is `providers/cursor/rules/workflow.mdc`. That file is a Cursor rule, not a Codex config. The shared steps are in `CONTEXT.md`.
