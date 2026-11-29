# Testing standards

## Before testing

- Inspect the project's package manager, scripts, test configuration, and existing test conventions.
- Identify the behavior and acceptance criteria each test is intended to prove.
- Choose the narrowest useful test first, then run broader relevant checks.
- Do not invent a test command when the repository has no corresponding runner or script.

## Test-driven changes

When a suitable test runner exists and the change is testable:

1. Add or update a test that demonstrates the expected behavior and fails for the current implementation.
2. Run it and confirm the failure is relevant to the intended behavior.
3. Implement the smallest change that makes it pass.
4. Run the test again.
5. Refactor without changing behavior, then rerun relevant tests.

For bugs, prefer a regression test that fails before the fix.

## Test quality

- Test observable behavior, edge cases, invalid input, and failure handling.
- Keep tests deterministic and independent.
- Avoid network services and real credentials unless explicitly required and safely provisioned.
- Do not weaken assertions, skip failing tests, or alter production behavior solely to satisfy a test.
- Update snapshots only after reviewing the actual change.

## Reporting

For each check, report the exact command, exit code, and outcome. Distinguish passed, failed, skipped, and not run. A test that was not run is not a pass.
