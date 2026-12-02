# Evidence contract

Evidence is a record of what was actually changed and verified. It is not a narrative assertion that work is complete.

## Required information

- Task ID, agent role, provider, and model when known.
- Concise summary and changed file paths with change type.
- Git branch and commit when a commit exists; otherwise state that no commit was created.
- Each required check: exact command, status (`passed`, `failed`, or `not_run`), exit code when executed, and a concise result.
- Acceptance criteria mapped to concrete evidence.
- Remaining issues, skipped checks, and known risks.

## Integrity rules

- Copy exit codes from the actual process result.
- Do not report a check as passed if it was not run.
- A missing command is not a pass; record `not_run` and why.
- Do not include secrets, tokens, private user data, or production records.
- Evidence is written by the designated verifier/orchestrator, not invented by the builder.
- A task is not done while a required check is failed or not run, or while required advisor review is outstanding.
