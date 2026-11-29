# Test-driven development workflow

Use this workflow when the repository has an appropriate test runner and the behavior can be tested.

## RED

- Write the smallest test that captures one acceptance criterion or reproduces the bug.
- Run it.
- Confirm it fails for the intended reason, not because of setup or syntax errors.

## GREEN

- Implement the smallest production change that makes the test pass.
- Run the focused test again.
- Do not weaken the test or broaden production behavior unnecessarily.

## REFACTOR

- Improve names, structure, and duplication without changing observable behavior.
- Re-run the focused test and relevant neighboring tests.

## Boundaries

- Do not fabricate a RED result if the test was not run.
- If a test cannot be written first, record why and use an alternative verification strategy.
- Do not change unrelated code merely to make the test suite green.
