# Claude + Grok execution workflow

## Lifecycle

`intake → explore → plan → approve-scope → implement → verify → independent-review → advisor-review → human-approval → merge`

The shared review-loop ticket and evidence contracts remain canonical. This pack only assigns provider responsibilities and adds subscription-specific controls.

## Task routing

| Task class | Primary | Escalation |
| --- | --- | --- |
| Repository reconnaissance | Grok, read-only | Claude when architecture or ownership is unclear |
| Requirements and design | Claude | Human for product decisions |
| Small, bounded implementation | Grok | Claude if blocked twice or scope changes |
| Tests and routine fixes | Grok | Claude for systemic failures |
| Cross-module refactor | Claude plans; Grok implements bounded slices | Human approval before broad edits |
| Security-sensitive changes | Claude plans and reviews; Grok may not access secrets | Human review required |
| Final review | Claude, read-only over diff and evidence | Human decides |
| Merge/release | Human | Never delegated |

## Task contract additions

Each task must include:
- `id`, `goal`, `non_goals`, `acceptance_criteria`.
- `owner_files`: exact paths the worker may modify.
- `read_files`: optional paths permitted for context.
- `blocked_by` and dependency IDs.
- `autonomy_mode`.
- `provider_assignment` (`claude` or `grok`).
- `verification_commands` sourced from the target project, never guessed.
- `approval_gates`.
- `evidence_path`.

The worker must stop if the task requires files outside `owner_files`, credentials, an unapproved dependency, a schema migration, or a production action.

## Concurrency

Start with one Grok implementation worker. Increase to two concurrent implementation tasks only when:
- the tasks have disjoint `owner_files`;
- the subscription client supports the requested sessions;
- repository tests and resource usage remain stable;
- no rate-limit or usage warning is active.

Do not assume that a subscription includes unlimited parallel sessions. On capacity errors, queue work and preserve resumable task state.

## Completion evidence

The verifier records exact commands, exit codes, timestamps, changed paths, commit SHA, acceptance-criterion evidence and unresolved findings. Missing checks are `not_run`; they cannot be reported as passed.

Claude's final review must inspect the diff and evidence. A worker's self-reported success is not sufficient.
