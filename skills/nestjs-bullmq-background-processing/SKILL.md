---
name: nestjs-bullmq-background-processing
description: Design, implement, secure, and verify NestJS background jobs with BullMQ and Redis, including dependency injection, queue producers, workers, retries, idempotency, batch processing, and durable result tracking. Use when a NestJS project uses BullMQ and Redis for asynchronous jobs, batch workflows, scheduled work or independently scaled workers.
---

# NestJS + BullMQ background processing

Use this skill when a TypeScript/Node.js project uses NestJS and BullMQ/Redis for asynchronous jobs, batch workflows, scheduled work, or independently scaled workers.

## Read first

1. Read target-project `AGENTS.md`, README, architecture decisions, package manifest and lockfile.
2. Inspect the installed NestJS, `@nestjs/bullmq`, BullMQ, Redis client, database and ORM versions. Verify APIs against version-matched official documentation.
3. Read `docs/backend-engineering/nestjs-bullmq-batch-processing.md` from this kit when available.
4. Reuse `packs/production-engineering/guides/backend-architecture-fundamentals.md` and the existing Backend Developer role.

## Required workflow

1. **Inspect:** establish the existing Nest module structure, queue configuration, Redis topology, persistence layer, transaction support, worker deployment and test commands.
2. **Design:** define the job contract, state transitions, idempotency key, retry classification, concurrency limits, ownership and operational visibility before implementation.
3. **Separate responsibilities:** keep controllers transport-focused; put application behavior in injectable use cases/services; keep persistence and Redis adapters behind focused dependencies.
4. **Use Nest dependency injection:** prefer `@nestjs/bullmq` with `BullModule`, `@InjectQueue`, `@Processor`, and `WorkerHost` when compatible with the installed version. Inject application services into processors. Do not manually instantiate services with `new Service()` or create unmanaged BullMQ workers inside a Nest application.
5. **Keep jobs small:** enqueue identifiers and immutable operation references, not ORM entities, credentials, uploaded files, or unnecessary personal data. Resolve authoritative business inputs from durable storage.
6. **Make effects idempotent:** assume at-least-once delivery. Enforce uniqueness in the database and make repeated processing return the already-recorded outcome rather than repeating a side effect.
7. **Use transactions:** commit the business change, ledger/audit record, and durable item status consistently. Use atomic conditional SQL or appropriate row locks for contested resources.
8. **Classify outcomes:** expected business outcomes (for example insufficient funds) are completed results, not retryable exceptions. Retry only transient infrastructure failures; propagate unexpected failures.
9. **Bound execution:** set explicit concurrency, attempts, backoff, job retention, queue limits and shutdown behavior. Avoid unbounded fan-out and unbounded `Promise.all`.
10. **Verify:** test duplicate delivery, worker crashes, retries, concurrency races, Redis interruption, database rollback, malformed input, partial batch completion and recovery.
11. **Review:** obtain independent code and security review. Require human approval for consequential financial operations, destructive migrations, production configuration changes, deployment and merge.

## Non-negotiable rules

- PostgreSQL or the project's authoritative database owns business state; Redis/BullMQ is execution infrastructure, not the financial ledger or durable report store.
- Use integer minor units or a well-defined decimal type for money. Never use JavaScript floating-point arithmetic as the canonical money representation.
- Never rely on a balance read followed by an unguarded update. Enforce sufficient funds atomically in the transaction.
- Every externally consequential job must have a stable idempotency key and a database uniqueness constraint.
- Persist batch, item, outcome and audit state so reports survive Redis cleanup, restarts and job retention.
- Do not retry deterministic validation errors, missing accounts, insufficient funds, or other terminal business outcomes.
- Do not log account identifiers, names, balances, uploaded row contents or other sensitive data unless the approved audit policy explicitly requires a protected record.
- Validate upload size, file type/content, worksheet, headers, row count, identifiers and duplicate rows before enqueueing.
- Keep the API responsive: return a batch identifier and expose durable status/progress endpoints rather than waiting for all jobs.
- Do not assume Redis persistence or BullMQ job retention replaces database durability.
- Do not introduce an outbox, saga, CQRS, event sourcing, or a second scheduler unless the consistency or scale requirements justify it.

## Expected deliverables

For implementation tasks, produce:

- stack/version and architecture inventory;
- queue/job contract and state-transition model;
- batch and item persistence design;
- transaction and idempotency strategy;
- producer, processor and injectable application service;
- retry, concurrency, retention and operational configuration;
- unit, integration, concurrency and failure-recovery tests;
- exact commands, exit codes and evidence;
- independent review findings, risks and rollback plan.

For planning-only tasks, produce the design and implementation tickets. Explicitly mark runtime implementation and production verification as not started.
