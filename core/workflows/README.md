# Shared workflows

Workflows are provider-neutral process definitions. Providers translate them into their own commands, agents, and interaction patterns.

| Workflow | Purpose |
| --- | --- |
| `brainstorm.md` | Clarify outcome, constraints, and unknowns |
| `planning.md` | Produce an approved plan and lock file ownership |
| `implementation.md` | Implement a scoped task safely |
| `tdd.md` | RED / GREEN / REFACTOR loop |
| `code-review.md` | Independent, read-only review |
| `verification.md` | Run checks and capture evidence |
| `branch-completion.md` | Review and finish a branch safely |

The workflow order is normally brainstorm → plan → implement → test → review → verify → document → branch completion. A small task may omit steps only when the reason is recorded. Security and ownership rules always apply.
