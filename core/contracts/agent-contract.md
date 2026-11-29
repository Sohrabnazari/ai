# Agent contract

Three roles. The model id depends on the tool.

| Role | Claude | ChatGPT in Cursor | Grok |
| --- | --- | --- | --- |
| Builder | sonnet | Terra | grok |
| Advisor | opus | Sol | grok, fresh read-only pass |
| Explore, review, verify | haiku | Luna | grok, fresh read-only pass |

Terra, Sol, and Luna are roles. They are not providers. Cursor does not read Claude's `advisorModel`. Codex reads `AGENTS.md` and has no model picker names in this kit.
