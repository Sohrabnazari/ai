# Engineering principles

These principles apply across languages, frameworks, and providers.

## Correctness before speed

- Establish the intended behavior and acceptance criteria before implementation.
- Inspect the existing code and follow established local conventions unless there is a concrete reason to change them.
- Prefer the smallest complete change that solves the stated problem.
- Do not invent requirements, APIs, environment variables, or successful test results.
- State assumptions and unresolved questions explicitly.

## Design and maintainability

- Prefer clear, cohesive modules with explicit responsibilities.
- Avoid speculative abstractions, unnecessary dependencies, and premature generalization.
- Keep public interfaces and data contracts deliberate and documented.
- Preserve backward compatibility unless a breaking change is requested and planned.
- Make errors actionable; do not silently swallow failures.

## Performance

- Measure or identify the relevant bottleneck before optimizing.
- Avoid unnecessary work, network calls, rerenders, allocations, and bundle growth.
- Consider runtime, build-time, memory, and operational costs where relevant.
- Report material performance trade-offs and how they were assessed.

## Change discipline

- Read the affected code and its callers before editing.
- Keep changes within the task's declared file ownership.
- Do not mix unrelated refactors with feature or bug-fix work.
- Update tests and documentation when behavior or contracts change.
- Report changed files, commands run, outcomes, and remaining risks.
