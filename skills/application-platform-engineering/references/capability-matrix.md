# Application Platform Capability Matrix

This reference is loaded selectively by the application-platform-engineering skill. The presence of a row means the template has guidance for the domain; it does not mean the target repository uses it.

| Capability | Discovery evidence | Review focus | Candidate verification (only if configured) |
|---|---|---|---|
| Go | go.mod, go.work, go.sum, Go source and CI | Package/module boundaries, interfaces, errors, contexts, goroutines, channels, synchronization, shutdown and profiling | go test ./..., go vet ./..., race tests and benchmarks |
| PHP | composer.json, composer.lock, PHP version/extensions, framework config | Runtime compatibility, Composer constraints, autoloading, error handling, transactions and framework conventions | Existing Composer scripts, PHPUnit/Pest, PHPStan/Psalm, formatter |
| Laravel | artisan, bootstrap/, routes/, migrations, config and Composer packages | Middleware, policies, service boundaries, jobs, queues, events, migrations and transactions | Existing Artisan, test, static-analysis and Pint/PHP-CS-Fixer scripts |
| Yii2 | Yii packages, config/, modules, controllers, models and console config | Yii version, DI, behaviors, events, Active Record, transactions and legacy conventions | Existing PHPUnit and project-specific console/test scripts |
| Phalcon | Composer metadata, extension declarations, PHP runtime and Phalcon config | Framework and PHP ABI compatibility, DI, services, controllers, models and deployment support | Runtime extension check and existing test/static-analysis scripts |
| JavaScript / TypeScript | package.json, lockfile, packageManager, Node version, tsconfig | Runtime compatibility, module boundaries, async behavior, build/test scripts and type safety | Existing package scripts for lint, type-check, test and build |
| React / Next.js | React/Next dependencies, app/router config, source and tests | Component ownership, server/client boundaries, state, data fetching, rendering, accessibility and performance | Existing lint, type-check, unit, integration, E2E and build scripts |
| AngularJS | AngularJS dependency, module bootstrap, controllers, directives, services and tests | Scope/digest lifecycle, dependency injection, watchers, directives, async behavior and safe legacy boundaries | Existing unit/E2E scripts and focused regression tests |
| RabbitMQ | Broker config, Compose/deployment files, exchanges, queues, bindings, producers and consumers | Acknowledgements, confirms, prefetch, redelivery, idempotency, retry/DLX, ordering, outbox and queue observability | Integration tests with disposable broker, duplicate/retry/poison-message scenarios |
| Concurrency | Goroutines/channels, async/event-loop code, workers, locks and shared state | Ownership, races, cancellation, backpressure, bounded pools, deadlocks, timeouts and shutdown | Race detector or concurrency tests supported by the language/runtime |
| Distributed systems | Service topology, API/message contracts, data ownership, deployment and runbooks | Partial failure, consistency, transactions, retries, timeouts, idempotency, sagas and observability | Contract/integration tests, fault injection and recovery exercises |
| Docker | Dockerfiles, Compose, image references, build and deployment config | Image provenance, pinning, non-root user, minimal layers, secrets, health checks, signals and resource limits | Existing image build, lint, scan and Compose smoke-test commands |
| DevOps | CI workflows, deployment scripts, infrastructure config, monitoring and runbooks | Artifact provenance, environment promotion, secrets, access, observability, rollback and approvals | Existing CI checks, deployment dry-runs and documented smoke tests |
| ProcessMaker | Product/version metadata, plugin/extension files, process definitions and API contracts | Product generation, supported extension points, plugin lifecycle, auth, connector contracts and upgrade compatibility | Version-specific vendor validation and isolated integration tests |

## Framework-specific caution

- AngularJS, Yii2 and Phalcon may appear in legacy applications. Maintain them safely before proposing replacement.
- Laravel, React, Next.js and Go still require exact version discovery; do not assume current/latest APIs.
- Phalcon compatibility can depend on the PHP runtime and installed extension/ABI.
- ProcessMaker plugin and extension APIs differ by product generation. Verify the exact installed version and official extension contract before coding.
- RabbitMQ provides broker delivery guarantees, not exactly-once business processing. Consumers must tolerate redelivery and duplicate effects.
- Docker Compose is useful for local reproducibility; it is not a production architecture decision by itself.

## Validation rule

Use project-defined commands first. Candidate commands above are examples, not a mandate to add tooling. Record each command, environment, exit code and evidence path. A missing command is not_configured, not passed.
