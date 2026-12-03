# Polyglot Application Engineering Capability Matrix

Use only the sections relevant to the discovered project stack. The canonical technology-stack-discovery catalog owns evidence states and repository inventory; this file supplies engineering guidance after the relevant technology is identified.

| Capability | Repository/runtime evidence | Engineering concerns | Candidate verification when configured |
|---|---|---|---|
| Go | go.mod, go.work, go.sum, Go source, build tags and CI | Module/package boundaries, interfaces, errors, contexts, goroutines, channels, synchronization, shutdown and profiling | Existing go test, go vet, race-test and benchmark targets |
| PHP | composer.json, composer.lock, PHP version/extensions, framework config | Runtime compatibility, Composer constraints, autoloading, error handling, transactions and framework conventions | Existing Composer scripts, PHPUnit/Pest, PHPStan/Psalm and formatter |
| Laravel | artisan, bootstrap, routes, migrations, config and Composer packages | Middleware, policies, service boundaries, jobs, queues, events, migrations and transaction boundaries | Existing Artisan, test, static-analysis and Pint/PHP-CS-Fixer scripts |
| Yii2 | Yii packages, config, modules, controllers, models and console config | Exact Yii version, dependency injection, behaviors, events, Active Record, transactions and legacy conventions | Existing PHPUnit and project-specific console/test scripts |
| Phalcon | Composer metadata, extension declarations, PHP runtime and Phalcon config | Framework/PHP ABI compatibility, extension availability, DI, services, controllers, models and deployment support | Runtime extension check and existing test/static-analysis scripts |
| JavaScript / TypeScript | package.json, lockfile, packageManager, Node version, tsconfig and workspace config | Runtime compatibility, module boundaries, async behavior, build/test scripts and type safety | Existing package scripts for lint, type-check, test and build |
| React / Next.js | React/Next dependencies, app/router config, source and tests | Component ownership, server/client boundaries, state, data fetching, rendering, accessibility and performance | Existing lint, type-check, unit, integration, E2E and build scripts |
| AngularJS | AngularJS dependency, module bootstrap, controllers, directives, services and tests | Scope/digest lifecycle, dependency injection, watchers, directives, async behavior and safe legacy boundaries | Existing unit/E2E scripts and focused regression tests |
| RabbitMQ | Broker config, Compose/deployment files, exchanges, queues, bindings, producers and consumers | Acknowledgements, confirms, prefetch, redelivery, idempotency, retry/DLX, ordering, outbox and queue observability | Disposable-broker integration tests for duplicate, retry and poison-message scenarios |
| Concurrency | Goroutines/channels, async/event-loop code, workers, locks and shared state | Ownership, races, cancellation, backpressure, bounded pools, deadlocks, timeouts and shutdown | Runtime-supported race detector and deterministic concurrency tests |
| Systems engineering / design | Requirements, quality attributes, constraints, ADRs, C4 views, data ownership and operational context | Explicit trade-offs, bounded contexts, consistency, capacity, security, failure modes and maintainability | Reviewed ADRs, architecture diagrams, acceptance scenarios and risk/operability review |
| Distributed systems | Service topology, API/message contracts, data ownership, deployment and runbooks | Partial failure, consistency, transactions, retries, timeouts, idempotency, sagas and observability | Contract/integration tests, fault injection and recovery exercises |
| Docker | Dockerfiles, Compose, image references, build and deployment config | Image provenance/pinning, non-root user, minimal layers, secrets, health checks, signals and resource limits | Existing image build, lint, scan and Compose smoke-test commands |
| DevOps | CI workflows, deployment scripts, infrastructure config, monitoring and runbooks | Artifact provenance, environment promotion, secrets, access, observability, rollback and approvals | Existing CI checks, deployment dry-runs and documented smoke tests |
| ProcessMaker | Product/version metadata, plugin/extension files, process definitions and API contracts | Product generation, supported extension points, plugin lifecycle, auth, connector contracts and upgrade compatibility | Version-specific vendor validation and isolated integration tests |

## Language and framework rules

### Go

Inspect the module/workspace and toolchain version first. Keep package boundaries explicit, propagate errors, pass contexts through cancellable operations, bound goroutine lifetimes and define channel ownership/closure. Review shared state and synchronization. Use the project's own checks; do not introduce a new linter or benchmark suite without need.

### PHP, Laravel, Yii2 and Phalcon

Inspect PHP version, required extensions, Composer constraints and the installed framework version. Keep framework idioms separate. Laravel jobs/events/queues, Yii2 behaviors/modules and Phalcon extension/DI conventions are not interchangeable. Treat Yii2 and Phalcon as potentially legacy until the target is inspected. Do not upgrade PHP or native extensions as an incidental feature change.

### React, Next.js and AngularJS

Reuse the dedicated React engineering skill for React-specific implementation. Verify Next.js version and routing/rendering mode. Treat AngularJS as a legacy 1.x framework, not modern Angular: inspect scopes, digest cycles, directives, services and test seams before changing it. A migration requires an explicit plan and approval.

## Systems engineering and design

Before selecting an architecture, establish functional requirements, quality attributes, constraints, stakeholders, data sensitivity and operational ownership. Turn vague qualities such as availability or performance into observable scenarios with a workload, threshold and failure context.

Define bounded contexts, data ownership, consistency needs, integration contracts and deployment constraints. Compare a small number of viable options, including a modular monolith where appropriate, and explain complexity, failure modes, operational cost and migration risk. Use C4 context/container/component views and ADRs when they materially clarify decisions.

For each important flow, describe normal behavior, timeouts, retries, partial failure, recovery, security boundaries and observability. Convert the design into acceptance criteria and verification scenarios before implementation. Do not introduce microservices or infrastructure solely to demonstrate a pattern.

## RabbitMQ and messaging

Before changing a message flow, inspect publishers, exchanges, queues, bindings, routing keys, acknowledgement behavior, prefetch, persistence, retry/DLX configuration and monitoring.

Design for at-least-once delivery, duplicate messages, stable message IDs, idempotent consumers, bounded retry/backoff, poison-message handling, replay, ordering limits, publisher confirms where relevant, and queue-depth/redelivery observability. Use transactional outbox/inbox patterns when database and broker consistency requires them. Do not promise exactly-once effects from broker settings alone. Do not add RabbitMQ when an existing queue or in-process mechanism is sufficient.

## Concurrency and distributed systems

Identify ownership of mutable state, cancellation, timeouts, backpressure, bounded resources, deadlocks, shutdown and recovery. Document consistency expectations, transaction boundaries, partial failures and retry safety. Do not retry non-idempotent side effects blindly. Add fault-injection or recovery tests when the change affects cross-service behavior.

## Docker and DevOps

Inspect Dockerfiles, Compose, CI, deployment manifests and runbooks. Review image pinning/provenance, multi-stage builds, non-root execution, health checks, signals, resource limits, network exposure, secret injection and reproducibility. For CI/CD, identify environment promotion, artifact provenance, release gates, observability, rollback and approval owners. Do not add Kubernetes, Terraform or a new CI provider unless the target requires it.

## ProcessMaker

Treat ProcessMaker as a version-sensitive workflow platform, not a generic PHP framework. Establish product generation/version, edition, deployment model, plugin/extension mechanism, API surface and authentication model before implementation. Do not assume a ProcessMaker 3 plugin is compatible with ProcessMaker 4 or later. If the extension contract cannot be verified, stop at a documented integration proposal rather than generating speculative plugin code.

## Validation rule

Project-defined commands take precedence. Candidate commands are examples, not a mandate to add tools. Record command, environment, exit code and evidence path. A missing command is not_configured, not passed.
