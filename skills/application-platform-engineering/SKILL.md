---
name: application-platform-engineering
description: Inspect and engineer polyglot application platforms across Go, PHP, JavaScript/TypeScript, frontend and backend frameworks, messaging, concurrency, Docker, DevOps, distributed systems and workflow integrations.
---

# Application Platform Engineering

Use this skill when a task crosses application layers or involves a language, framework, messaging system, container platform, workflow engine or operational concern beyond a single frontend feature.

This skill is provider-neutral. It does not install runtimes, choose a new architecture by default, or replace project-specific instructions.

## Required workflow

1. **Inspect first.** Read project instructions, README, architecture/ADR documents, manifests, lockfiles, source entrypoints, tests, CI, Docker/deployment files and Git status.
2. **Discover the actual stack.** Use repository evidence, not a resume, job title, directory name or this catalog. Record exact language/framework/runtime versions, package managers, service dependencies and available commands.
3. **Preserve unknowns.** If a version, plugin contract, broker topology or deployment behavior cannot be established, mark it unknown and ask before making assumptions.
4. **Load only relevant references.** Use references/capability-matrix.md to select the technology sections needed for the task. Reuse react-frontend-engineering for React-specific work and architecture-learning-lab for architecture comparisons/legacy exercises.
5. **Design before changing.** State the problem, constraints, data ownership, failure modes, API/message contracts, migration approach, test strategy and rollback. Use existing architecture unless evidence justifies a change.
6. **Bound implementation.** Follow the approved file scope and project conventions. Do not introduce dependencies, brokers, containers, framework upgrades or new infrastructure without a concrete need and approval.
7. **Verify independently.** Run the repository's actual checks, record commands and exit codes, review the diff, and ask for independent review on consequential cross-service or infrastructure changes.

## Stack discovery

Inspect only relevant files:

- Go: go.mod, go.work, go.sum, Go source, build tags and CI.
- PHP: composer.json, composer.lock, PHP version/extension declarations, framework config and test/static-analysis config.
- JavaScript/TypeScript: package.json, lockfiles, packageManager, Node version, tsconfig, workspace and framework config.
- RabbitMQ: broker config, Compose/deployment files, exchange/queue/binding declarations, publishers, consumers and monitoring.
- Docker: Dockerfiles, Compose files, image references, build scripts and deployment manifests.
- ProcessMaker: installed product/version, extension/plugin manifests, process definitions, API contracts and version-specific docs.
- DevOps: CI workflows, deployment scripts, infrastructure configuration, observability and runbooks.

If a stack profile is useful, start from templates/project-platform-profile.yaml. Copy it into the target project only with owner approval. Keep it project-scoped and free of secrets.

## Engineering rules

- Follow the exact runtime and framework versions already used by the project.
- Prefer the existing package manager, formatter, linter, test runner and CI scripts.
- Do not assume a framework migration is part of ordinary maintenance.
- Keep business rules independent from transport, broker, framework and persistence details where the current architecture supports it.
- Treat concurrency, retries, cancellation, idempotency and shutdown as correctness concerns.
- Treat distributed calls and message delivery as fallible; design timeouts, partial-failure handling and observable recovery.
- Treat Docker and DevOps changes as operational changes with security, deployment and rollback implications.
- Treat ProcessMaker plugin APIs as version-specific. Do not generate extension code until the installed version and supported extension contract are verified.
- Do not claim a capability is installed, compatible or verified without direct evidence.
- Never read or commit secrets, production data, private exports or credentials.

## Role coordination

Use existing Agent Intelligence roles rather than creating one agent per technology:

- Architecture advisor: requirements, system design, trade-offs and ADRs.
- Repository analyst: stack discovery and evidence-backed dependency maps.
- Implementer: scoped language/framework changes.
- Test verifier: unit, integration, contract, concurrency and regression checks.
- Operations monitor / DevOps specialist: deployment, container and observability review.
- Independent reviewer: security, correctness, maintainability and scope review.

Parallel work is allowed only when ownership files and service boundaries do not overlap. The coordinator owns dependency ordering and integration; task state remains with Engineering OS.

## Required completion report

Report:

1. Detected stack and evidence paths.
2. Unknown or unsupported capabilities.
3. Architecture decisions and alternatives considered.
4. Files changed and service boundaries affected.
5. Actual validation commands and results.
6. Security, migration, deployment and rollback risks.
7. Remaining work and human approvals required.

A plan, generated code or successful compilation alone is not proof of production readiness.
