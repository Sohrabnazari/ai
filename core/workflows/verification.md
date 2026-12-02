# Verification workflow

## Steps

1. Read the task acceptance criteria and project-specific commands.
2. Confirm the commands are appropriate for this repository and current change.
3. Run focused tests first, then relevant lint, type-check, integration, and build checks.
4. Capture each command exactly, its exit code, and concise output or failure details.
5. Map each acceptance criterion to observable evidence.
6. Record checks that were skipped or unavailable as `not_run`, with a reason.
7. Do not modify implementation while acting as a read-only verifier.

## Completion gate

A task is not verified when a required check failed or was not run. A passing command does not prove unrelated acceptance criteria. Report blockers explicitly and do not infer success.
