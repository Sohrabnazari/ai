# Supervised Claude task lifecycle

Map Claude roles onto the canonical shared workflow and ticket/evidence contracts.

| Stage | Claude capability | Gate |
|---|---|---|
| Intake/explore | architect or existing explorer | Scope and acceptance criteria understood |
| Plan | architect (Opus) | Human approves plan and file ownership |
| Implement | frontend/backend engineer (Sonnet) | Changes stay within approved files |
| Verify | test-engineer (Sonnet) | Real commands and exit codes recorded |
| Review | code-reviewer and security-reviewer (Opus) | Findings resolved or explicitly accepted |
| Document | documentation-writer (Haiku) | Docs describe implemented behavior only |
| Integrate | main session | Human approves commit/push/PR/merge |

## Boundaries
- Agents do not approve their own plan or integration.
- Read-only reviewers have no Edit or Write tools.
- Default permission mode remains active; no bypass or unattended mode.
- Protected Git and publishing actions require explicit approval.
- Evidence comes from executed commands, not agent assertions.
- Parallel tasks use disjoint file ownership and separate worktrees.
- Agent Teams remain opt-in and experimental.
