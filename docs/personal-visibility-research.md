# Phase 10 research: AI employee and agent-team references

Research snapshot: 2026-11-29. Repository READMEs and license files were inspected. README feature descriptions are not independent runtime validation; re-check upstream status and permissions before adoption.

| Reference | Verified direction | Patterns worth adapting | Limits |
|---|---|---|---|
| [GitHub ai-employees topic](https://github.com/topics/ai-employees) | Discovery index for AI employee projects | Find alternatives and compare implementations | Not a curated quality or security review |
| [markfulton/ai-employees](https://github.com/markfulton/ai-employees) | Eight role-based employees, scheduled routines, multiple agent hosts, and a social-media employee; MIT | Role ownership, recurring routines, briefs, correction/learning loop, local-first execution | A role folder does not guarantee reliable social access; inspect each routine and platform permission |
| [zeenie-ai/OpenCompany](https://github.com/zeenie-ai/OpenCompany) | Desktop AI employee OS with orchestrator, task delegation, browser/apps, starter Social Media Helper, and approval-oriented ground rules; MIT | Employee runtime, task handoffs, observable workspace, configurable tools, approval-first sending | Larger runtime product, not a lightweight capability pack; integrations depend on configuration |
| [github/squad](https://github.com/github/squad) | Human-led persistent agent teams, separate member contexts, shared decisions, parallel work, and review; MIT | Persistent specialist contexts, inspectable memory, coordination, human accountability | Primarily a coding-team framework, not social publishing or analytics |
| [Heuresis/YouTube-Agency](https://github.com/Heuresis/YouTube-Agency) | Five-layer pattern: spine, reference, agents, skills, runtime adapters | Separate policy/knowledge/roles/procedures/adapters | Separate Heuresis Source License has restrictions; do not copy its files or prompts without a license review |

## Design decisions

1. Extend the existing capability-pack and safe-installer system. Do not create a parallel agent framework.
2. Keep roles provider-neutral. A role definition is not a running process; the host supplies sessions, tools, persistence, and permissions.
3. Keep recurring routines separate from role definitions.
4. Keep task state in Engineering OS. This pack supplies reusable task templates, not a second task database.
5. Keep account data, drafts, contact history, tokens, and analytics exports outside this public repository.
6. Use a thin, optional adapter for an authorized analytics/publishing provider. Metricool is a candidate for analytics and scheduling, not an assumed connection or pack dependency.
7. Bind every external write approval to exact content, account, action, and schedule.

## License and reuse

The inspected upstream READMEs identify MIT for AI Employees, OpenCompany, and Squad. This Phase 10 pack documents patterns and links; it does not copy their source files. Preserve notices if substantial code is reused later.

YouTube-Agency uses a separate source license with restrictions. No files, prompts, role text, or skill content are copied into this pack. Confirm the current license before any direct reuse.
