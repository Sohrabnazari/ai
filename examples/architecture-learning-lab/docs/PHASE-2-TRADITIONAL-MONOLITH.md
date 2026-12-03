# Phase 2 — Traditional Node.js Monolith

## Goal
Build the smallest complete working application against the Phase 1 domain/API contract before introducing layers, ports, CQRS, events, or service boundaries.

## Runtime
- Node.js 26+
- TypeScript, Fastify, PostgreSQL, Zod, Vitest
- One process, one deployable application, one PostgreSQL database
- Synchronous request handling and direct SQL from route handlers
- Deterministic fake payment outcomes via `x-payment-outcome`; no external payment adapter

## Request path
```text
HTTP request
  -> Fastify route + Zod validation
  -> PostgreSQL transaction
  -> idempotency row lock
  -> domain checks / SQL writes
  -> response DTO
```

The intentionally direct route-to-SQL design is the baseline. Phase 3 will refactor the same behavior into Layered and Hexagonal structures so the extra indirection is visible and measurable.

## Local run
```bash
cd examples/architecture-learning-lab
cp .env.example .env
docker compose up -d postgres
corepack pnpm install
corepack pnpm db:migrate
corepack pnpm db:seed
corepack pnpm dev
```

Run checks:
```bash
corepack pnpm typecheck
corepack pnpm test
```

## API
- `GET /health`
- `GET /products`
- `POST /orders` (Idempotency-Key required)
- `GET /orders/:orderId`
- `POST /orders/:orderId/authorize-payment`
- `POST /orders/:orderId/capture-payment`
- `POST /orders/:orderId/cancel`
- `GET /reports/sales?from=...&to=...`

Fake payment outcomes:
- Authorization: default/success or `x-payment-outcome: decline`
- Capture: default/success or `x-payment-outcome: capture_failure`

## Persistence and safety
- PostgreSQL transactions protect order creation, stock reservations, payment transitions, and idempotency.
- Inventory rows are locked in stable product-ID order before availability checks.
- Product name/SKU/price are snapshotted into order lines.
- Idempotency keys are persisted with a request hash and original response.
- Capture failure is retryable and keeps stock reserved.
- No real payment credentials, customer records, or external notification services are used.

## Known Phase 2 limitations
- No authentication/authorization, multi-tenant isolation, taxes, shipping, refunds, reservation expiry, or multiple currencies per order.
- Error outcomes from fake provider are controlled by a test header.
- Sales report currently groups by day and currency; it is not a finance ledger.
- The integration suite is run against PostgreSQL in CI; local test execution requires the Compose database.
- No benchmark is claimed until repeatable load tests and environment metadata are added in a later phase.
