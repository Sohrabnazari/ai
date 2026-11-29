# Code review workflow

## Reviewer mode

Review is independent and read-only. The reviewer does not edit files, commit, or change task status.

## Review sequence

1. Read the task and acceptance criteria.
2. Inspect the base branch and full diff, including untracked files where supported.
3. Trace changed behavior into callers, data boundaries, and failure paths.
4. Check correctness, security, compatibility, performance, accessibility where relevant, tests, and documentation.
5. Report only actionable findings with evidence.

## Finding format

Each finding includes:

- Severity: critical, high, medium, or low
- File and line/range
- Concrete failure scenario
- Why it violates an acceptance criterion or engineering requirement
- Suggested direction for correction

Do not report style preferences as defects. Do not claim a review is complete if the full diff was not inspected. The implementation agent addresses findings; the reviewer remains read-only.
