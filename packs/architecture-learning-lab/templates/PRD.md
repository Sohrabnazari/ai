# Architecture Learning Lab — Product Requirements

## Mission

Learn software architecture by implementing one consistent application through multiple architectures, then recognize and incrementally refactor the same concepts in legacy PHP and Node.js systems.

## Learner outcomes

- Explain deployment, code-organization, dependency, data-model, and communication architecture.
- Trace a request, command, query, and event.
- Identify trade-offs and failure modes.
- Recognize patterns in PHP/Laravel and Node.js/Express code.
- Refactor safely with characterization tests.
- Choose the least complex architecture that satisfies requirements.

## Reference application

Order Management System.

Use cases:
- Create and inspect products.
- Maintain inventory.
- Create an order with one or more lines.
- Reserve inventory.
- Simulate payment authorization and capture.
- Cancel an eligible order and release inventory once.
- View order details and sales summaries.
- Simulate notifications.

## Non-functional learning requirements

- Reproducible local setup.
- Automated unit, integration, and contract tests.
- Deterministic fake payment and notification adapters.
- Explicit transaction and consistency semantics.
- Architecture and sequence diagrams.
- Reproducible benchmark scripts and raw results.
- No production credentials or customer data.

## Constraints

- Keep the same business invariants across versions.
- TypeScript/Node.js is the primary reference implementation.
- PHP examples demonstrate plain PHP and Laravel legacy patterns.
- Introduce external infrastructure only when it teaches a specific concept.
- Microservices follow modular-monolith boundary exercises.
- Generated source code belongs in the target repository, not the AI template repository.

## Acceptance criteria

- Domain contract is agreed before implementation.
- Each architecture variant passes shared behavioral scenarios.
- Each variant has diagrams, tests, explanation, trade-offs, and a change exercise.
- Legacy refactors preserve behavior and include before/after evidence.
- Benchmarks record environment, raw samples, and limitations.
