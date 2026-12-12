---
name: polyglot-application-engineering
description: Design, implement and verify software systems across Go, PHP, JavaScript/TypeScript, frameworks, systems design, RabbitMQ, concurrency, distributed systems, Docker, DevOps and ProcessMaker integrations. Use after technology discovery when an approved task spans application layers, languages, frameworks, messaging, containers, workflow platforms or operational concerns.
---

# Polyglot Application Engineering

Use this skill **after technology discovery** when an approved task requires engineering work across application layers, languages, frameworks, messaging, containers, workflow platforms or operational concerns.

This skill complements the existing technology-stack-discovery skill. Discovery owns repository inventory and evidence classification; this skill provides implementation and design guidance. Do not create a second technology registry or repeat the full inventory unless new repository evidence is needed for the current task.

When a durable stack inventory is useful, start from templates/project-platform-profile.yaml. Copy it into a target repository only with owner approval, populate it from inspected evidence, and keep it free of secrets and private exports.

## Required workflow

1. Read the target project's instructions, README, architecture/ADR documents and approved task scope.
2. Load technology-stack-discovery when available, or follow the canonical technology capability catalog. Confirm the relevant evidence against current manifests, source, tests, CI and deployment configuration.
3. Select only the applicable sections from references/capability-matrix.md. Do not load every technology playbook for a single-stack task.
4. State constraints, ownership boundaries, runtime/framework versions, data contracts, failure modes and operational requirements before proposing changes.
5. Design before implementation. Reuse existing architecture and framework conventions; document a material alternative with an ADR when required.
6. Implement incrementally within approved files and service boundaries. Do not install dependencies, upgrade runtimes, add brokers or change infrastructure solely because a capability appears in this skill.
7. Verify with the target repository's existing commands. Record exact commands, versions, exit codes and evidence. Use independent review for cross-service, security, concurrency and infrastructure changes.

## Capability areas

- **Go:** idiomatic packages/modules, error handling, context cancellation, goroutines, channels, synchronization, profiling and race-aware tests.
- **PHP:** Composer, runtime/extensions, Laravel, Yii2 and Phalcon, with framework-specific and legacy-safe conventions.
- **JavaScript/TypeScript:** Node.js, React, Next.js and AngularJS, including explicit legacy AngularJS maintenance boundaries.
- **Messaging:** RabbitMQ/AMQP publishers, consumers, acknowledgements, confirms, prefetch, retries, dead-lettering and idempotency.
- **Systems engineering and design:** requirements, quality attributes, architecture boundaries, data ownership, C4 views, ADRs, capacity, security and operational failure analysis.
- **Concurrency and distributed systems:** shared-state safety, cancellation, backpressure, consistency, partial failure, outbox/inbox, retries, timeouts, ordering and recovery.
- **Containers and DevOps:** Docker/Compose, image security, CI/CD, deployment, observability, incident response and rollback.
- **ProcessMaker:** version-specific processes, plugins, connectors and external integrations.

The detailed discovery evidence, engineering concerns and candidate checks are in references/capability-matrix.md.

## Engineering guardrails

- Follow the exact versions and package manager used by the project.
- Prefer existing scripts, dependencies, frameworks and operational tooling.
- Treat AngularJS, Yii2, Phalcon and ProcessMaker extension APIs as version-sensitive; inspect exact versions and supported interfaces.
- Treat RabbitMQ delivery as potentially duplicated or redelivered. Do not claim exactly-once business processing; require idempotent effects and failure tests.
- Treat concurrency, retries, cancellation, resource limits and shutdown as correctness requirements.
- Treat Docker and DevOps changes as operational changes with security, approval and rollback implications.
- Keep domain rules independent from transport, broker, framework and persistence details where the current architecture supports it.
- Never read or commit secrets, credentials, production data, customer exports or private machine state.
- Mark unavailable tools and unverified compatibility as unknown or not configured; never report them as passed.

## Existing agent responsibilities

Reuse Agent Intelligence roles; do not create one permanent agent per language:

- Architecture advisor: system design, trade-offs, constraints and ADRs.
- Repository analyst: evidence-backed stack and dependency mapping.
- Implementer: scoped language/framework changes.
- Test verifier: unit, integration, contract, concurrency and regression checks.
- DevOps/operations role: container, deployment, observability and recovery review.
- Independent reviewer: security, correctness, maintainability and scope.

Parallel implementation is allowed only with isolated worktrees and non-overlapping ownership files. Engineering OS remains the task/approval/evidence authority.

## Completion report

Report the detected technology evidence relevant to the task, design decisions, files and service boundaries changed, actual verification commands/results, unresolved compatibility questions, security/operational risks, rollback and remaining human approvals.

A catalog entry, generated code or successful compilation is not proof of production readiness.
