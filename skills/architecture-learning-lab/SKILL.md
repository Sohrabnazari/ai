---
name: architecture-learning-lab
description: Teach and compare software architectures by building the same application in monolith, layered, hexagonal, CQRS, event-driven, modular-monolith, and microservices forms; analyze and safely refactor legacy PHP and Node.js backends. Use when learning or comparing architecture styles through the reference project, or when understanding or refactoring an older PHP or Node.js backend.
---

# Architecture Learning Lab

Use this skill to learn architecture through a working sample, compare architectural styles, or understand/refactor older PHP and Node.js backends.

## First read

1. Read target README, architecture docs, manifests, tests, CI, and Git status.
2. Read the architecture-learning-lab pack and templates.
3. Read review-loop instructions and use its ticket/evidence workflow.
4. In this repository, the approved sample target is `examples/architecture-learning-lab/`. In another checkout, ask for target path confirmation before generating code.

Do not install dependencies, run migrations, access secrets, or execute untrusted scripts without approval.

## Architecture dimensions

- Monolith/microservices: deployment topology.
- Layered: code organization.
- Hexagonal: dependency direction and ports/adapters.
- CQRS: command/query model separation.
- Event-driven: communication through events.
- Modular monolith: explicit internal business boundaries in one deployment.

Show valid combinations; never present these as mutually exclusive options.

## Reference project

Use the Order Management System under examples/architecture-learning-lab/. It contains Products, Inventory, Orders, simulated Payments, fake Notifications, and Reporting. Keep one domain contract and shared behavioral scenarios.

Primary implementation: TypeScript/Node.js. PHP/Laravel and plain-PHP legacy examples/refactoring exercises are a separate track. Inspect only repositories explicitly identified by the user and accessible to the connected environment.

## Eight phases

1. Foundation and domain contract.
2. Traditional monolith.
3. Layered and Hexagonal.
4. CQRS.
5. Event-driven.
6. Modular monolith and combinations.
7. Microservices.
8. PHP/Node.js legacy and reproducible evaluation.

## Execution

Lock the domain contract before implementation. Start with the simplest complete monolith. Preserve API contract and shared scenarios across versions. Use TDD and review-loop gates. Share contracts/fixtures/tests, not internal implementations. Introduce brokers, Redis, separate databases, or distributed deployment only when a phase needs them. Implement modular monolith before microservices. Use deterministic fake payment/notification adapters only.

For every version create diagrams, folder tree, request/command/query/event flow, tests, failure exercise, ADR, trade-off comparison, and a worked change request.

## Legacy analysis

Trace routes, controllers, services, models, SQL, transactions, jobs, events, and side effects. Cite paths/lines. Add characterization tests before refactoring. Propose small changes with explicit file allowlist and rollback. Preserve behavior. Stop if access or evidence is insufficient.

## Progress and evidence

Use review-loop ticket statuses and evidence. Calculate roadmap progress using ticket size × status weight. Separately report variants passing all gates, legacy exercises, and benchmark coverage. Store raw benchmark data and environment metadata; charts must be derived from real data. Missing checks are not_run, never passed.
