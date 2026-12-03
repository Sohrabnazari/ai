# Application Platform Capability Catalog

**Status:** reusable engineering specification and distributable skill; documentation/template implementation only  
**Audience:** future implementation agents, architecture advisors, coordinators, reviewers and project maintainers

## 1. Purpose

Provide a reusable way for AI agents to understand and work across the languages, frameworks, messaging systems, containers, workflow platforms and engineering disciplines present in a target application.

The motivating capability set includes:

- Software systems engineering and systems design
- Go (Golang), PHP, JavaScript and TypeScript
- React, Next.js, AngularJS, Laravel, Yii2 and Phalcon
- Concurrent programming and distributed systems
- RabbitMQ and asynchronous messaging
- Docker and DevOps
- ProcessMaker plugin, connector and integration work

This catalog describes what the template should recognize and how agents should approach it. It does **not** claim that every technology is installed, available, actively maintained, or supported by a live runtime adapter in every project.

## 2. Current state and gap

Repository inspection found:

- The react-frontend-engineering skill already covers React/TypeScript architecture, state, performance, accessibility and testing.
- The architecture-learning-lab skill and pack teach architecture styles using TypeScript/Node.js, with separate PHP/Laravel and plain-PHP legacy exercises.
- The architecture lab already mentions RabbitMQ as an optional technology to introduce only when a learning phase needs it.
- The model/skill routing architecture already defines broad frontend, backend, data, infrastructure and system-architecture domains.
- The inspected skill/routing material does not yet provide one explicit catalog for Go, Yii2, Phalcon, AngularJS, ProcessMaker, RabbitMQ semantics and concurrency, nor a standard project stack profile that records evidence and validation commands.

The gap is not another agent orchestrator. It is a reusable, inspect-first capability layer that allows the existing skill router and specialist agents to load only the knowledge relevant to a repository.

## 3. Capability catalog

| Domain | Technologies / concepts | Intended support |
|---|---|---|
| Systems engineering | Requirements, quality attributes, constraints, architecture decisions, C4 views, failure analysis, capacity and operational readiness | Design, planning, review and verification |
| Go | Go modules/workspaces, packages, interfaces, errors, contexts, goroutines, channels, synchronization, profiling | Application implementation, testing and maintenance |
| PHP | Composer, PHP runtime/extensions, dependency management, error handling, testing and static analysis | Application implementation and legacy maintenance |
| PHP frameworks | Laravel, Yii2, Phalcon | Framework-aware implementation and version-specific legacy maintenance |
| JavaScript / TypeScript | Node.js, npm/pnpm/yarn, TypeScript compiler, module systems, async/event-loop behavior | Application implementation, build and test |
| Frontend frameworks | React, Next.js, AngularJS | Modern frontend engineering plus explicit legacy AngularJS maintenance |
| Messaging | RabbitMQ, AMQP exchanges, queues, bindings, acknowledgements, prefetch, retries and dead-letter queues | Broker integration, consumer/publisher design and failure testing |
| Concurrency | Goroutines, channels, locks, worker pools, async/event loop, process workers, cancellation and backpressure | Race prevention, throughput, resource control and deterministic tests |
| Distributed systems | Consistency, ownership, transactions, idempotency, outbox, retries, timeouts, ordering, sagas and partial failure | System design, implementation and operations |
| Containers | Docker, Docker Compose, image builds, runtime configuration, health checks and container security | Local development, CI and deployment preparation |
| DevOps | Linux, CI/CD, configuration, deployment, observability, incident response, rollback and release readiness | Operational design and bounded infrastructure changes |
| Workflow platforms | ProcessMaker processes, plugins, connectors, APIs and external integrations | Version-aware extension and integration work |

### Support classifications

Agents must distinguish these states:

- **Catalogued:** the reusable template documents the technology or discipline.
- **Detected:** repository evidence shows that the project uses it.
- **Configured:** required tools or services are present in the target environment.
- **Verified:** relevant commands/tests were executed successfully and evidence was recorded.
- **Unsupported / unknown:** evidence is missing, the required runtime is unavailable, or compatibility is not established.

A catalog entry is not proof of installation, proficiency, runtime compatibility or successful verification. Never promote a technology from catalogued to detected/configured/verified without evidence.

## 4. Language and framework handling

### Go

Inspect go.mod, go.work, go.sum, toolchain directives, build tags and existing CI before selecting commands. Preserve module boundaries and established package conventions.

Review error propagation, context cancellation, goroutine ownership, channel closure, synchronization, bounded worker pools and resource cleanup. Use the repository's existing checks; common candidates include go test ./..., go vet ./..., race-enabled tests and benchmarks when the project supports them. Do not add tools or run expensive race/benchmark suites without checking project conventions and scope.

### PHP

Inspect composer.json, composer.lock, PHP version declarations, required extensions, autoloading, framework configuration and existing test/static-analysis scripts.

Keep framework-specific conventions separate:

- **Laravel:** routes, controllers, middleware, policies, service boundaries, jobs, queues, events, migrations and transactions.
- **Yii2:** application/modules, controllers, models, behaviors, events, dependency injection, Active Record and console commands.
- **Phalcon:** installed extension and PHP ABI compatibility, dependency injection, services, controllers, models and framework-version-specific behavior.

Treat Yii2 and Phalcon repositories as potentially legacy until their versions, maintenance state and deployment environment are inspected. Do not translate one framework's conventions into another or upgrade PHP/framework/extensions as an incidental part of a feature.

### JavaScript and TypeScript

Inspect package.json, the lockfile, packageManager, Node version declarations, tsconfig, workspace configuration, build/test scripts and framework version.

Use the package manager selected by the repository, not personal preference. Preserve the existing React/Next.js engineering guidance. Treat AngularJS as a legacy-maintenance target: understand scopes, digest cycles, directives, services, dependency injection and existing test seams before changing behavior. Do not migrate AngularJS to a modern framework without an explicit migration scope and approved plan.

## 5. Messaging, concurrency and distributed systems

RabbitMQ is infrastructure, not a language or a guarantee of exactly-once processing. Before changing a message flow, inspect publishers, exchanges, queues, bindings, routing keys, consumer acknowledgement behavior, prefetch, retry/DLX configuration, persistence, deployment configuration and monitoring.

Design and test for:

- At-least-once delivery and duplicate messages
- Idempotent handlers and stable message identifiers
- Acknowledgement only after the required work is safely completed
- Bounded retries, backoff and dead-letter handling
- Poison messages and replay procedures
- Ordering requirements and partitioning limitations
- Publisher confirms and failure behavior where applicable
- Transactional outbox/inbox patterns when database and broker consistency matters
- Queue depth, consumer lag, redelivery and failure observability

Do not promise exactly-once delivery from broker configuration alone. Do not introduce RabbitMQ when an in-process queue or existing platform mechanism is sufficient.

Concurrency reviews must identify shared mutable state, ownership, cancellation, timeouts, backpressure, bounded resource use, shutdown behavior and race-test strategy. Distributed-system designs must document partial failures and recovery, not only the happy-path sequence.

## 6. Docker and DevOps

Inspect Dockerfiles, Compose files, CI workflows, deployment manifests, environment configuration and operational documentation before modifying infrastructure.

Review image provenance and pinning, multi-stage builds, non-root execution, minimal runtime images, health checks, signal handling, resource limits, persistent data, network exposure, secret injection and reproducible builds.

For CI/CD and operations, identify the actual pipeline, environment promotion rules, artifact provenance, observability signals, release gates, rollback path and who approves production actions. Do not add Kubernetes, Terraform, a new CI provider or a monitoring stack unless the target requires it and the change is approved.

## 7. ProcessMaker

Treat ProcessMaker as a version-sensitive workflow platform, not a generic PHP framework. Before implementation, identify the exact product generation/version, edition, deployment model, extension/plugin mechanism, API surface, authentication model and supported documentation.

Separate process modeling from custom plugin code and external integrations. Verify the compatibility of every extension point against the installed version. Do not assume a ProcessMaker 3 plugin is compatible with ProcessMaker 4 or later. Use synthetic process data in tests and never commit customer workflows, credentials or production exports.

If the version or extension contract cannot be established, stop at a documented integration proposal rather than generating speculative plugin code.

## 8. Integration with the existing AI-native platform

Reuse existing owners:

| Concern | Existing owner | Required behavior |
|---|---|---|
| Skill discovery and selection | registry/skills.json, Agent Intelligence and model/skill routing | Register the new skill; load it only when relevant |
| Frontend practices | react-frontend-engineering | Reuse it for React-specific work |
| Architecture learning and legacy exercises | architecture-learning-lab | Reuse it for architecture comparisons and PHP/Node legacy learning |
| Feature lifecycle and ticket ownership | Engineering OS and review-loop | Keep task state, dependencies, approvals and evidence canonical |
| Agent roles | Agent Intelligence | Assign existing roles by responsibility; do not create a role per language |
| Project-specific architecture and stack facts | Target repository / Project Brain | Keep discovered project details with that project |
| Provider execution | Existing provider adapters and AI Coding Hub | Do not bind the skill to one model/provider |

The new application-platform-engineering skill provides stack-aware inspection and cross-domain engineering guidance. It complements, rather than replaces, the React and architecture-learning skills.

## 9. Project platform profile

The distributable skill includes templates/project-platform-profile.yaml. A future agent may copy it into a target project only when the task needs a durable stack inventory and the project owner approves the location.

The profile records discovered languages, framework/runtime versions, messaging, containers, CI/CD, observability, commands, evidence paths and unknowns. It must contain no secrets, private user data or credentials. It is project-specific and must never be copied into this generic repository.

## 10. Implementation sequence

### Phase A — reusable catalog and skill

- Add this catalog and the distributable skill.
- Add the skill to registry/skills.json.
- Add a project platform profile template.
- Extend skill-routing domain vocabulary.
- Validate skill registry entries in CI.

### Phase B — project discovery and evidence

- Have an implementation agent inspect a target repository's manifests, source, CI, tests, containers and deployment docs.
- Generate a project profile from evidence, preserving unknown values.
- Resolve runtime/tool versions and exact validation commands.
- Review the profile with the project owner before using it for routing.

### Phase C — specialist depth where justified

- Add separate Go, PHP-framework, messaging, ProcessMaker or DevOps skills only when real tasks expose a gap in the shared skill.
- Keep each specialist skill small, version-aware and independently testable.
- Avoid one skill per library or an oversized agent catalog.

### Phase D — compatibility and evaluation

- Build sanitized golden tasks for each supported domain.
- Compare task correctness, tests, review acceptance, security findings, latency and cost.
- Record provider/runtime/tool versions and skill hashes.
- Promote capabilities only after reproducible evidence.

## 11. Risks and controls

| Risk | Control |
|---|---|
| Agents assume a listed technology exists | Require repository evidence and explicit capability states |
| Legacy framework guidance is stale | Inspect installed version and official version-specific docs |
| Too many skills consume context | Route by domain and load only relevant references |
| RabbitMQ retries create duplicate business effects | Require idempotency, bounded retry and failure tests |
| Concurrency bugs escape happy-path tests | Test cancellation, races, shutdown and resource limits |
| Docker/DevOps changes affect production | Require scoped plans, human approval and rollback |
| ProcessMaker APIs differ by version | Verify exact extension contract before implementation |
| Public template accumulates private project data | Keep project profiles, source code, logs and secrets in the owning project |

## 12. Acceptance criteria

- [ ] All technologies and disciplines in the capability catalog are represented.
- [ ] Each technology has a clear discovery method and engineering concerns.
- [ ] The skill instructs agents to inspect before implementation and preserve project conventions.
- [ ] The skill is registered and discoverable through the existing skill registry.
- [ ] A project profile template records evidence, versions, commands and unknowns without secrets.
- [ ] Skill registry validation checks every registered skill path and frontmatter.
- [ ] Existing React and architecture-learning skills remain canonical for their current scopes.
- [ ] Skill routing recognizes Go, PHP frameworks, AngularJS, RabbitMQ, ProcessMaker and concurrency.
- [ ] No project code, credentials, runtime installation or production changes are introduced.
- [ ] CI and independent review pass before the PR is considered verified.

## 13. Verification and rollback

Run the skill-registry validator, existing pack-manifest validator and platform contract validators. Review the diff for accidental project data, credentials, broad permission changes and duplicate skill ownership. Inspect the generated PR and CI results independently.

Rollback is limited to reverting the documentation, skill, registry, profile template, validator and CI changes in this feature branch. No target project or runtime state is modified by this specification.

**Current implementation status:** reusable documentation, skill and template assets are proposed in this branch. No Go/PHP/ProcessMaker runtime adapter, RabbitMQ deployment, Docker image, DevOps pipeline or application code has been implemented or tested by this document.
