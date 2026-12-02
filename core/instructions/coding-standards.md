# Coding standards

These are cross-project defaults. A target project's formatter, linter, style guide, and established patterns take precedence when they do not conflict with security or correctness.

## General

- Use descriptive names and straightforward control flow.
- Keep functions and modules focused; extract helpers when they clarify a real responsibility.
- Prefer explicit types and validated boundaries over unchecked casts and implicit assumptions.
- Handle nullability, empty collections, invalid input, and failure paths deliberately.
- Avoid duplicated logic when a shared abstraction is clearly simpler than maintaining copies.
- Do not add comments that merely restate code. Explain non-obvious intent and constraints.

## Dependencies and interfaces

- Prefer existing dependencies and platform capabilities.
- Add a dependency only when its value, maintenance status, license, and security impact are understood.
- Validate external input at system boundaries.
- Keep secrets, transport details, and persistence concerns out of unrelated domain logic.
- Treat generated code as generated; change its source rather than hand-editing output where possible.

## Repository conventions

- Inspect formatter, linter, type checker, test runner, package manager, and scripts before choosing commands.
- Do not introduce a second tool for a job the repository already handles.
- Follow the repository's naming, file placement, import, and error-handling conventions.
- Do not reformat unrelated files.
