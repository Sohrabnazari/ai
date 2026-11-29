---
name: architecture-learning-lab
description: Teach and compare software architectures by building the same application in monolith, layered, hexagonal, CQRS, event-driven, modular-monolith, and microservices forms; analyze and safely refactor legacy PHP and Node.js backends.
---

# Architecture Learning Lab

Use this skill when the user wants to learn architecture through a working sample, compare architectural styles, or understand/refactor an older PHP or Node.js backend.

## First read

1. Read target README, architecture docs, package manifests, test configuration, CI, and Git status.
2. Read the installed Architecture Learning Lab pack and its templates when available.
3. Read review-loop instructions and use its ticket/evidence workflow.
4. If target project or path is not named, ask one direct question before generating or editing application code.

This skill is a workflow, not permission to modify arbitrary repositories. Do not install dependencies, run migrations, access secrets, or execute untrusted scripts without approval.

## Architecture teaching model

Explain that the concepts occupy different dimensions:
- Monolith and microservices describe deployment topology.
- Layered describes code organization.
- Hexagonal describes dependency direction and ports/adapters.
- CQRS separates command and query models.
- Event-driven describes communication through events.
- Modular monolith describes strong internal module boundaries within one deployable unit.

Show valid combinations. Do not present the list as mutually exclusive choices.

## Default reference project

Use an Order Management System with Users, Products, Inventory, Orders, simulated Payments, fake Notifications, and Reporting. Keep one domain contract and shared behavioral scenarios across all versions.

The primary implementation is TypeScript/Node.js. Include PHP/Laravel and plain-PHP legacy examples and refactoring exercises. Do not assume the user's old code is available; inspect only repositories the user explicitly identifies.

## Eight-stage learning path

1. Foundation and domain contract.
2. Traditional monolith baseline.
3. Layered and Hexagonal implementations.
4. CQRS.
5. Event-driven architecture.
6. Modular monolith and pattern combinations.
7. Microservices.
8. PHP/Node.js legacy refactoring and reproducible evaluation.

Detailed exit criteria are in docs/architecture-learning-lab-plan.md and the installed pack ROADMAP template.

## Execution protocol

### A. Establish the target

- Confirm whether the lab belongs in a new repository or a directory inside an existing project.
- Inspect Git status and never overwrite uncommitted user work.
- Record target base commit and allowed paths.
- Create the lab as a separate, clearly named project area; do not mix generated sample app into the generic AI kit.

### B. Lock the domain before architecture

- Fill the PRD and domain contract.
- Specify order state transitions, inventory reservation/release, payment simulation, money representation, idempotency, transaction boundaries, and reporting consistency.
- Create shared fixtures and behavior scenarios.
- Do not let individual architecture versions silently change business behavior.

### C. Implement one version at a time

- Start with the simplest complete monolith.
- Preserve tests and API contract while implementing the next architecture.
- Use TDD and review-loop gates.
- Keep variants independently understandable; share contracts, fixtures, and tests, not internal domain implementations.
- Introduce RabbitMQ, Redis, separate databases, or distributed deployment only when a phase needs them.
- Implement modular monolith before microservices.
- Use deterministic fake payment and notification adapters; never connect real payment systems.

### D. Teach as you implement

For every version, produce a diagram, folder tree, request/command/query/event flow, explanation, tests, failure exercise, ADR, trade-off comparison, and a worked change request. Explain both why the design works and where it becomes costly.

### E. Legacy PHP/Node.js analysis

- Analyze routes, controllers, services, models, SQL, transactions, jobs, events, and external side effects.
- Cite actual file paths and line numbers.
- Add characterization tests before refactoring.
- Propose a small migration with explicit file allowlist and rollback plan.
- Preserve behavior unless the user approves a behavior change.
- Stop if requested change crosses approved scope.

### F. Evidence and progress

- Use review-loop ticket statuses and evidence files.
- Calculate roadmap progress from ticket size and status weights, not agent estimates.
- Report separately: roadmap progress, architecture variants passing all gates, legacy exercises completed, and benchmark coverage.
- Store raw benchmark data with environment metadata; generate charts only from actual data.
- Mark missing checks as not run, never as passed.

## Required final report

- Architecture matrix and diagrams.
- Shared behavioral test results.
- Per-version trade-offs and failure modes.
- PHP and Node.js legacy findings with evidence.
- Reproducible benchmark results and charts.
- Recommendation for when to use each approach.
- Remaining risks and next learning exercises.
