# NestJS + BullMQ background processing

**Status:** reusable implementation specification for future agents; not an implemented application or production-verified reference.  
**Scope:** TypeScript/Node.js, NestJS, BullMQ, Redis, durable database-backed batch processing.  
**Example domain:** an operator submits a fixed amount to block for each account in an uploaded spreadsheet. The pattern also applies to other consequential batch operations after domain-specific review.

## 1. Purpose and architecture

Use a queue when a request fans out into independent, potentially slow operations and should not keep an HTTP request open until every item finishes.

The API accepts and validates the input, creates a durable batch, and enqueues work. A Nest-managed worker consumes jobs and delegates business behavior to an injected application service. Each item is isolated so one business rejection does not stop unrelated items.

```text
Operator
  |
  v
NestJS Controller -- multipart form + DTO
  |
  v
Batch Submission Service
  |  parse / validate / deduplicate
  |  persist batch + items
  v
BullMQ Producer ---- Redis
                         |
                         v
                   NestJS Processor
                         |
                         v
                Injectable Use Case
                         |
                         v
             Repository / DB transaction
                  |             |
             Account state   Audit / ledger
                  |
                  v
          Durable item outcome
                  |
                  v
          Batch status / report API
```

**Ownership:** the database is authoritative for batch state, account balances, blocked amounts, ledger/audit entries and final reports. Redis/BullMQ is the delivery and execution mechanism. Queue state is operational telemetry, not the business source of truth.

## 2. Responsibilities and module boundaries

A practical NestJS feature can be organized as:

```text
src/
  account-blocking/
    account-blocking.module.ts
    presentation/
      account-blocking.controller.ts
      dto/submit-blocking.dto.ts
    application/
      submit-blocking-batch.service.ts
      process-account-blocking.service.ts
      ports/
        account.repository.ts
        blocking-batch.repository.ts
    infrastructure/
      excel/
        spreadsheet.parser.ts
      persistence/
        account.repository.sql.ts
        blocking-batch.repository.sql.ts
    queue/
      account-blocking.queue.ts
      account-blocking.processor.ts
```

Adapt the folders to existing project conventions; do not create layers just to match this diagram.

| Component | Responsibility | Must not do |
|---|---|---|
| Controller | Validate transport input, accept upload, call submission service, return batch ID | Parse business rules or block money |
| Spreadsheet parser | Convert workbook rows into validated typed records | Access database or enqueue jobs |
| Submission service | Create batch, persist item rows, enqueue work, coordinate submission state | Execute every account operation inline |
| Processor | Validate job envelope, call injected use case, report unexpected failures | Contain account-blocking business policy |
| Application service/use case | Apply business rules and coordinate ports/transaction | Construct concrete infrastructure dependencies |
| Repository/transaction adapter | Execute atomic persistence operations | Decide HTTP responses or queue retry policy |
| Status/report service | Read durable batch and item outcomes | Treat Redis job retention as the report database |

## 3. NestJS integration and dependency injection

Prefer the official Nest integration package `@nestjs/bullmq` when compatible with the target's NestJS and BullMQ versions.

- Configure Redis through `BullModule.forRootAsync()` and the project's configuration module.
- Register the queue through `BullModule.registerQueue()`.
- Inject the producer using `@InjectQueue()`.
- Implement a processor with `@Processor()` and `WorkerHost`.
- Inject the application service through the processor constructor.
- Use Nest lifecycle management for worker startup and shutdown.
- Run workers in a separately deployed Nest application context when independent scaling or isolation is required; do not bypass Nest DI to achieve this.

Illustrative shape (verify exact imports and APIs against installed versions):

```ts
@Injectable()
export class ProcessAccountBlockingService {
  constructor(
    private readonly accounts: AccountRepository,
    private readonly batches: BlockingBatchRepository,
  ) {}

  async execute(input: ProcessAccountBlockingInput): Promise<BlockingOutcome> {
    // Load the immutable batch instruction from durable storage.
    // Apply the operation in one database transaction.
    // Return a terminal business outcome or throw a retryable error.
  }
}

@Processor(ACCOUNT_BLOCKING_QUEUE)
export class AccountBlockingProcessor extends WorkerHost {
  constructor(
    private readonly processAccountBlocking: ProcessAccountBlockingService,
  ) {
    super();
  }

  async process(job: Job<ProcessAccountBlockingJob>): Promise<BlockingOutcome> {
    return this.processAccountBlocking.execute(job.data);
  }
}
```

The processor is intentionally thin. Do not write `new ProcessAccountBlockingService(...)` or `new Worker(...)` inside a Nest application when Nest's queue integration and DI lifecycle are available. A standalone BullMQ worker is a valid alternative only when it has an explicit composition root that constructs and wires all dependencies; it must not pretend to be Nest-managed.

## 4. Job contract and durable state

Keep queue payloads small and versionable. Prefer identifiers to copied user data:

```ts
export interface ProcessAccountBlockingJob {
  schemaVersion: 1;
  batchId: string;
  itemId: string;
  operationId: string; // stable idempotency key
}
```

The worker loads the authoritative account identifier, amount, currency and instruction from the persisted batch item. Do not trust an amount copied from a mutable request or job payload as the sole source of truth. Do not put uploaded files, ORM objects, credentials, or unnecessary names in Redis job data.

Suggested durable records:

- **BlockingBatch:** ID, requested amount, currency, operator/audit identity, source-file digest/reference, status, created/started/completed timestamps, totals.
- **BlockingBatchItem:** ID, batch ID, account ID, stable operation ID, status, attempts, outcome code, safe error details, processed timestamp.
- **Account ledger/audit entry:** account, operation ID, amount, currency, before/after values where policy permits, action, timestamp and actor/source.

Enforce a unique constraint on `(batch_id, account_id)` or the domain's chosen deduplication key, and a unique constraint on the operation ID in the ledger. Store only the minimum necessary personal data; names from Excel are display/reference data, not account identity authority.

Suggested item states:

| State | Meaning | Queue behavior |
|---|---|---|
| queued | Durable item is ready for processing | Eligible for enqueue |
| processing | Worker claimed the item | Recover stale claims safely |
| blocked | Financial operation committed | Terminal success |
| insufficient_funds | Balance did not meet the required amount | Terminal business outcome; no retry |
| account_not_found | Account does not exist or cannot be resolved | Terminal outcome unless domain policy says otherwise |
| failed | Unexpected terminal failure after policy-defined handling | Visible for investigation |
| retry_pending | Transient infrastructure failure will be retried | Retry under bounded policy |

Keep batch state separate from individual item state. A batch may be `completed_with_skips` when every item reached a terminal outcome but some accounts had insufficient funds.

## 5. Financial correctness: atomicity and idempotency

A read-then-check-then-write sequence is unsafe under concurrent requests. Another transaction can change the balance between the read and update.

Use a database transaction and an atomic conditional update or a correctly scoped row lock. For a relational database, the core operation can be expressed as:

```sql
UPDATE accounts
SET available_balance = available_balance - :amount,
    blocked_balance = blocked_balance + :amount
WHERE id = :account_id
  AND currency = :currency
  AND available_balance >= :amount
RETURNING id, available_balance, blocked_balance;
```

In the same transaction:

1. Claim/check the stable operation ID and return the existing outcome if already processed.
2. Verify the account and instruction.
3. Perform the conditional balance update.
4. If updated, insert the ledger/audit record with the same unique operation ID.
5. Persist the item outcome as `blocked`.
6. If no row was updated, distinguish missing account/currency mismatch from insufficient funds according to domain policy, and persist the terminal outcome.
7. Commit all related writes together.

Use integer minor units or a decimal library and a database numeric type. Never use JavaScript `number` floating-point arithmetic as the canonical representation of money. Define currency, scale, rounding and maximum amount rules explicitly.

A retry after a worker crash must not block twice. The database uniqueness constraint and transaction—not a Redis check alone—must enforce this.

## 6. Spreadsheet intake and API design

The upload endpoint should:

- Require an authorized operator and the relevant approval for the financial operation.
- Validate the DTO amount, currency, positive range, precision and policy limits.
- Enforce file size and accepted file format at the multipart boundary.
- Validate workbook structure, expected worksheet, exact headers, row count and account ID format.
- Preserve account IDs as strings where leading zeroes or non-numeric identifiers are possible.
- Reject or explicitly deduplicate duplicate account rows; record the chosen rule.
- Reject malformed rows before enqueueing or persist them as explicit validation outcomes—choose one documented policy.
- Avoid trusting a spreadsheet display name to identify an account.
- Avoid logging workbook contents, names, account IDs or balances.

Return `202 Accepted` with a durable `batchId`, not a synchronous list of completed operations. Provide endpoints or equivalent interfaces to retrieve batch summary, per-item outcomes, and a downloadable report under the same authorization boundary.

For large uploads, stream or stage the file safely rather than loading an unbounded workbook into memory. Apply explicit maximum rows, upload size, parsing time and queue admission limits.

## 7. Enqueueing, retries and concurrency

Use `Queue.addBulk()` for efficient fan-out after durable batch/item records exist. Give each job a stable job ID derived from the item/operation identity so duplicate submission is detected operationally as well as by database idempotency.

A transactional outbox may be needed if the application cannot tolerate a database commit succeeding while Redis enqueueing fails. Do not add an outbox automatically: decide based on required delivery guarantees and implement a reconciler if durable items can remain unqueued.

Configure explicitly:

- bounded worker concurrency based on database capacity and downstream limits;
- a small, finite attempts count;
- exponential backoff with jitter where supported by the installed version;
- retention/cleanup for completed and failed jobs;
- queue-level rate limits if downstream systems require them;
- graceful shutdown and stalled-job recovery;
- dead-letter or operator-review handling for exhausted infrastructure failures.

**Retry classification:**

- Insufficient funds, invalid input and account-not-found are business outcomes; return and persist them without throwing for retry.
- Redis timeouts, temporary database connectivity errors and transient network failures may be retried.
- Unknown exceptions should fail visibly and be investigated; do not convert every error into a successful skipped result.
- Retries are safe only when the application operation is idempotent.

## 8. Progress, observability and reporting

Persist counters and outcomes in the database. Expose total, queued, processing, blocked, insufficient, missing and failed counts. Calculate progress from durable item states, not only BullMQ's in-memory counters.

Record structured operational events with batch ID, item ID, operation ID, job ID, attempt and outcome code. Redact or omit personal and financial values from routine logs. Restrict report access to authorized operators and apply retention rules to uploaded source files and exports.

Alert on stalled jobs, repeated infrastructure failures, growing queue age, batches with items left non-terminal, Redis/database outages and reconciliation mismatches.

## 9. Testing and independent verification

Minimum test matrix:

| Test | Expected evidence |
|---|---|
| Valid account with sufficient funds | One block, one ledger entry, terminal `blocked` |
| Insufficient balance | No balance mutation, durable `insufficient_funds` outcome |
| Missing account | Explicit terminal result; no silent omission |
| Duplicate spreadsheet row | Deterministic reject/dedupe behavior |
| Duplicate job delivery | Exactly one financial effect |
| Concurrent block requests | Balance never becomes negative; invariants hold |
| Failure between update and ledger write | Transaction rolls back both |
| Worker crash after commit, before acknowledgement | Retry returns existing outcome; no second block |
| Redis unavailable during enqueue | Batch remains discoverable and recoverable |
| Database temporarily unavailable | Bounded retry; no false business success |
| Malformed/oversized workbook | Rejected within configured limits |
| Unauthorized submission/report access | Denied and audited |

Use unit tests for parsing and application policy, repository integration tests against the real database engine, and queue integration tests against an isolated Redis instance. A mocked repository alone cannot prove transaction isolation or concurrent balance correctness.

Capture exact commands, tool versions, exit codes and test reports. Obtain an independent review of transaction/idempotency behavior and a security review of upload/report authorization.

## 10. Implementation phases for future agents

| Phase | Scope | Exit criteria |
|---|---|---|
| P0 — Discovery | Inspect project instructions, versions, schema, account model, balance semantics, approval policy and deployment topology | Evidence-backed inventory; unknowns recorded |
| P1 — Domain and persistence design | Define batch/item states, money representation, ledger, uniqueness and transaction semantics | Reviewed data model and ADR |
| P2 — Intake and batch submission | DTO, upload validation, parser, durable batch/items, duplicate policy | Unit and API tests; no enqueue of invalid instructions |
| P3 — Queue and worker | Nest BullMQ configuration, producer, processor, DI, bounded concurrency and retry classification | Queue integration tests; no manually constructed services |
| P4 — Atomic business operation | Conditional balance update, ledger/audit and idempotency | Concurrency and crash/retry tests pass |
| P5 — Reporting and operations | Durable progress, result export, logs, alerts and reconciliation | Authorized status/report flow and operational runbook |
| P6 — Independent verification and rollout | Code/security review, load test, failure injection, rollback and operator approval | All acceptance evidence reviewed; production rollout explicitly authorized |

## 11. Acceptance criteria

- The API does not wait for the entire batch to finish.
- Every accepted input row has one durable, traceable item outcome.
- One user's business rejection does not stop other valid items.
- Insufficient-funds items are persisted and reported; they do not mutate balances or retry.
- A financial effect is applied at most once per operation ID, including after redelivery or worker crash.
- Concurrent operations cannot violate balance invariants.
- Batch progress and final reports survive Redis job cleanup and process restarts.
- NestJS dependency injection owns service construction and worker lifecycle.
- Tests cover transaction rollback, concurrency, idempotency, retry classification and queue/database outages.
- Security, audit, retention, operator approval and rollback requirements are documented and reviewed.

## 12. Boundaries and non-goals

This guide does not select an ORM, database, Redis hosting model, Excel library, deployment platform or exact package version for every project. Those choices must be discovered and verified in the target repository. It does not implement a banking application, authorize a real account block, or claim production readiness.

Do not copy account data, private application code, credentials, real financial records or production configuration into this generic AI template repository.
