# ADR-0001: Shared domain contract and consistency baseline

- Status: Proposed for Phase 1 review
- Date: 2026-11-29

## Context
Architecture comparisons are invalid if each implementation changes business behavior. The lab needs one fixed domain and explicit transaction/consistency semantics.

## Decision
1. Use Products, Inventory, Orders, fake Payments, fake Notifications, and Reporting.
2. Use USD only in demo fixtures; money is integer minor units.
3. Create order, snapshot lines, and reserve inventory in one transaction.
4. Require idempotency keys for every mutation.
5. Use the order state machine in DOMAIN.md.
6. Keep payment and notification adapters deterministic and fake.
7. Start with one PostgreSQL DB and synchronous calls.
8. Use one OpenAPI contract and shared scenarios for every architecture.
9. Introduce brokers, Redis, separate stores, and distributed deployment only when a phase needs them.

## Consequences
Benefits: behavioral parity, comparable trade-offs, explicit failure semantics.
Costs: distributed variants need intermediate states and compensations absent from the monolith. The demo is intentionally narrower than production commerce.

## Alternatives
- Separate domain per architecture: rejected; comparison would be weak.
- Microservices first: rejected; distributed overhead hides the baseline.
- Real payment integration: rejected; credentials and nondeterministic behavior add no learning value.
