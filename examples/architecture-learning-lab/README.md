# Architecture Learning Lab

Approved generic educational reference project. Reusable AI-kit assets stay in core/, providers/, packs/, and skills/; this sample is isolated under examples/.

## Purpose
Implement one Order Management System through several architectural forms with one domain contract, API contract, fixture set, and behavioral scenario suite.

## Eight phases
1. Foundation and domain contract — in review.
2. Traditional Node.js monolith — implementation in PR.
3. Layered and Hexagonal monoliths — planned.
4. CQRS monolith — planned.
5. Event-driven monolith — planned.
6. Modular monolith and combinations — planned.
7. Microservices — planned.
8. PHP/Node.js legacy analysis, refactoring, benchmarks, charts, and decision report — planned.

These are overlapping dimensions, not mutually exclusive choices. Monolith/microservices describe deployment; Layered/Hexagonal describe code/dependency organization; CQRS separates read/write models; Event-Driven describes communication.

## Stack
Node.js 24, TypeScript 5.9, Fastify 5, PostgreSQL 16, Zod 3, Vitest 3. Versions are pinned in package.json. The sample uses one process and one PostgreSQL database; no broker, Redis, external payment provider, or service mesh is introduced in Phase 2.

## Run locally
```bash
cd examples/architecture-learning-lab
cp .env.example .env
docker compose up -d postgres
corepack pnpm install
corepack pnpm db:migrate
corepack pnpm db:seed
corepack pnpm dev
```

Run checks in another terminal:
```bash
corepack pnpm typecheck
corepack pnpm test
```

## API
- `GET /health`
- `GET /products`
- `POST /orders` (requires `Idempotency-Key`)
- `GET /orders/:orderId`
- `POST /orders/:orderId/authorize-payment`
- `POST /orders/:orderId/capture-payment`
- `POST /orders/:orderId/cancel`
- `GET /reports/sales?from=...&to=...`

Fake provider controls (test/demo only):
- Authorization: default/success or `x-payment-outcome: decline`
- Capture: default/success or `x-payment-outcome: capture_failure`
A failed capture is stored as an idempotent response for that key; use a new key for a later retry.

## Architecture versions
- Phase 2: direct Fastify route-to-SQL monolith, one process/database, synchronous calls; CI typecheck and all 16 shared scenarios pass, owner review pending.
- Phase 3: refactor the same API/scenarios into Layered and Hexagonal structures.
- Phase 4+: add query models, outbox/events, module boundaries, and distributed services only when the roadmap reaches them.

## Validation
From repository root: `python3 examples/architecture-learning-lab/scripts/validate_contract.py`.
The Phase 2 integration suite uses PostgreSQL and exercises all 16 contract scenarios. CI is the source of truth for test/typecheck status; no local run is claimed by this PR.

## Rules
No real payment gateways, credentials, or customer data. Money uses integer minor units. Every variant passes the same scenarios. Characterization tests precede legacy refactoring. Benchmarks require raw data and environment metadata.
