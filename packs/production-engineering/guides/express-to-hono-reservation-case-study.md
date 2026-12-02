# Reference case study: reservation API migration from Express to Hono

> This is a planning/reference artifact based on the supplied Reservation App Master Plan. It is not evidence of the legacy application's actual behavior. Replace every assumption with source-backed findings when the Express modules are provided.

## 1. Objective

Migrate an existing Express application incrementally to Hono on Node.js while preserving supported behavior. Improve separation of concerns, testability, API documentation, and maintainability without rewriting the application all at once.

The target is a REST JSON API with OpenAPI documentation and validation. Organize code by feature and explicit use cases rather than global MVC folders. Keep domain and application logic independent of Hono and database libraries.

## 2. Decisions and open questions

| Area | Current decision | Confidence / next action |
|---|---|---|
| Runtime | Node.js | Confirmed planning decision; Bun is not an application requirement |
| HTTP framework | Hono | Confirmed planning decision |
| API style | REST JSON + OpenAPI | Confirmed planning decision; define compatibility from old routes |
| Architecture | Feature modules + use cases + repository ports | Confirmed target direction |
| Migration | Incremental, one legacy module at a time | Confirmed target direction |
| Database | Undecided | Inspect existing models, relationships, queries, indexes, transactions, and deployment constraints |
| ORM | Undecided | PostgreSQL + Drizzle and PostgreSQL + Prisma are candidates, not approved choices |
| Business behavior | Not verified | Original `reservation-plan.md` and Express source were not available when this baseline was written |

Do not select a database/ORM or design destructive schema migrations until the legacy persistence model and transaction requirements have been inventoried.

## 3. Target request flow

```text
HTTP request
  -> Hono route + schema validation
  -> application use case
  -> domain entity / value object / policy
  -> application repository or service port
  -> infrastructure adapter (database / external service)
  -> response mapping
```

The inner policy layers must not import Hono, Express, Prisma, Drizzle, or database clients.

## 4. Suggested feature structure

```text
src/
  app/
    create-app.ts
    middleware.ts
    error-handler.ts
    openapi.ts
  config/
    env.ts
  shared/
    errors/
    http/
    validation/
    logging/
    types/
  modules/
    reservations/
      domain/
        reservation.ts
        reservation-period.ts
        reservation-status.ts
        reservation-errors.ts
      application/
        use-cases/
          create-reservation.ts
          get-reservation.ts
          list-reservations.ts
          check-availability.ts
          cancel-reservation.ts
          reschedule-reservation.ts
        ports/
          reservation-repository.ts
          availability-port.ts
          transaction-manager.ts
        dto/
      infrastructure/
        persistence/
          reservation-mapper.ts
          sql-reservation-repository.ts
        services/
      presentation/
        reservation-routes.ts
        reservation-schemas.ts
    users/
    resources/
    availability/
    payments/
    notifications/
  server.ts
```

This is a starting point, not a mandate to create empty folders. Add a module only when the source code and business responsibilities justify it. Keep cross-cutting shared code small.

## 5. Responsibility boundaries

- **Presentation:** Hono route definitions, path/query/body validation, HTTP status mapping, response serialization, OpenAPI metadata. No direct database writes.
- **Application:** explicit use cases, orchestration, authorization coordination, repository/service ports, transaction boundaries, input/output DTOs.
- **Domain:** reservation concepts, time-period validity, status transitions, cancellation/rescheduling invariants, domain errors. No framework or persistence dependencies.
- **Infrastructure:** database/ORM implementations, persistence mapping, external notifications/payment adapters, transaction implementation.
- **Composition root:** instantiate adapters and use cases, then inject them into routes. With Hono this can be ordinary TypeScript factories; a DI container is not required.

## 6. Candidate reservation capabilities to verify

These are inventory prompts, not claims that the old application supports every feature.

- Create a reservation.
- Retrieve a reservation.
- List reservations with existing filters, sorting, and pagination.
- Check availability for a resource and time range.
- Detect overlapping reservations.
- Cancel a reservation.
- Update or reschedule when currently supported.
- Enforce customer ownership, staff, and administrator permissions.
- Preserve status history, audit timestamps, and side effects.

For every capability, capture the old route, method, authentication requirement, request schema, response schema, status codes, side effects, database queries, and error behavior before writing the replacement.

## 7. Reservation rules requiring source verification

1. What is the canonical resource being booked?
2. Are reservations scoped to a user, organization, tenant, staff member, or resource?
3. Which statuses block availability?
4. Are intervals half-open `[start, end)`, closed, or defined another way?
5. Are buffers, setup times, capacity limits, recurring bookings, or timezone rules present?
6. Who may create, view, cancel, or reschedule?
7. Which state transitions are legal, and can staff/admin override them?
8. Which payment, notification, audit, or external-service side effects occur?
9. What transaction isolation, unique/exclusion constraints, or locking behavior currently prevents double booking?

A simple overlap formula is useful only after interval semantics are confirmed. For half-open intervals, two periods overlap when `existing.start < requested.end && existing.end > requested.start`. An application-level availability check alone is not safe against concurrent requests. Enforce the invariant atomically using the selected database's supported constraint/transaction/locking mechanism.

## 8. API and error contract

Every public endpoint should document:

- Typed path, query, and body validation.
- Authentication and authorization requirements.
- Success response schemas and status codes.
- Error response schemas and stable application error codes.
- Correlation/request identifiers where useful.
- OpenAPI operation metadata and compatibility expectations.

Expected error categories include validation, authentication, authorization, not found, reservation conflict, invalid state transition, rate limit (if applicable), and infrastructure failure. Map application errors to HTTP responses at the presentation boundary; do not make domain code throw HTTP exceptions.

## 9. Incremental module migration loop

For each legacy Express module:

1. Inventory routes, controllers, services, models, middleware, dependencies, and external side effects.
2. Capture current behavior and public API compatibility requirements.
3. Separate confirmed rules from assumptions and undocumented behavior.
4. Identify feature boundaries and shared dependencies.
5. Define use cases, domain concepts, and repository/service ports.
6. Implement adapters and thin Hono routes.
7. Add domain, use-case, repository integration, HTTP, and contract tests.
8. Compare old/new behavior and run regression checks.
9. Update business requirements, workflow docs, and migration record.
10. Mark the module migrated only when acceptance evidence exists.

Do not delete the Express implementation until the replacement is verified and the cutover/rollback strategy is approved.

## 10. Eight delivery phases

The status below measures the reference plan artifacts, not the implementation of the reservation application.

| Phase | Scope | Exit criteria | Current status |
|---|---|---|---|
| 1 | Repository and architecture alignment | Repository boundaries and existing engineering pack inspected | Complete |
| 2 | Architecture fundamentals | Layering, use cases, repositories, DI, DDD-lite, SOLID, Hono/Nest trade-offs documented | Complete |
| 3 | Migration blueprint | Target structure, API/testing strategy, migration template, and baseline roadmap documented | Complete |
| 4 | Legacy source inventory | Express routes, models, middleware, queries, and behavior catalogued from real source | Blocked: source not supplied |
| 5 | Domain and persistence design | Verified business rules, aggregates/value objects, transaction requirements, database/ORM decision recorded | Blocked by Phase 4 |
| 6 | Hono foundation | Node/Hono app, env/config, middleware, errors, validation, OpenAPI, testable app factory | Planned |
| 7 | Incremental feature migration | Each supported module migrated with regression evidence | Planned |
| 8 | Hardening and release | AuthZ, concurrency, API compatibility, tests, docs, cutover and rollback accepted | Planned |

**Reference-plan progress: 3/8 phases complete (37.5%).** Two phases are blocked by missing legacy source; three remain planned. **Reservation application code migrated: 0%.** No implementation is claimed by this documentation change.

The progress figure uses equal phase weights and the explicit status values in `roadmaps/reservation-express-to-hono.json`. It is not an effort estimate.

## 11. Database decision gate

After Phase 4, compare the candidate persistence choices against actual evidence:

- Existing schema shape and relationship complexity.
- Query patterns, filtering, pagination, reporting, and raw SQL requirements.
- Transaction scope and isolation requirements for availability/double-booking prevention.
- Migration tooling, deployment, rollback, and operational familiarity.
- Type-safety, generated types, and maintainability.
- Test setup and compatibility with the existing database.

PostgreSQL with Drizzle and PostgreSQL with Prisma remain candidates only. Do not migrate the schema merely to match a preferred ORM.

## 12. Acceptance criteria

- Every migrated feature has documented legacy behavior and regression coverage.
- Hono routes remain thin and do not contain business policy or direct ORM calls.
- Domain/application logic can be tested without Hono or a live database.
- Repository implementations are behind application-facing ports.
- Reservation overlap and state-transition rules have unit and concurrency/integration coverage.
- Authentication and authorization are tested for owner/staff/admin roles that actually exist.
- OpenAPI documents public endpoints and matches runtime validation.
- Database transactions and constraints preserve invariants under concurrent requests.
- The Hono app can be tested without opening a production server port.
- Express is removed only after all supported modules are migrated and cutover is approved.

## 13. Not included in this baseline

- A guessed database schema or ORM selection.
- A new business rule presented as legacy behavior.
- A rewrite of all modules in one release.
- A claim that Hono, NestJS, or DDD automatically guarantees good architecture.
- A production deployment or data migration.
