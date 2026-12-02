# Traditional Monolith — structure and trade-offs

The Phase 2 implementation is deliberately a traditional monolith: one Fastify process, one database, one deployment unit, and direct route-to-SQL calls.

```mermaid
flowchart TD
  Client[HTTP Client] --> Routes[Fastify Routes]
  Routes --> Validation[Zod Validation]
  Routes --> Tx[PostgreSQL Transaction]
  Tx --> Idem[Idempotency Keys]
  Tx --> Orders[(Orders and Order Lines)]
  Tx --> Stock[(Products and Inventory)]
  Tx --> Payments[(Fake Payment Attempts)]
  Routes --> Reports[Sales Query]
  Reports --> Orders
```

## What is coupled
- HTTP transport, validation, use-case orchestration, and persistence live in the same route module.
- SQL schema and business rules are directly visible in request handlers.
- The single deployment can use ordinary ACID transactions for inventory + order creation.

## Why start here
It provides the minimum working reference. Later architecture phases preserve API and behavior while moving responsibilities; this lets learners compare indirection, test seams, consistency, and operational complexity without changing the business problem.

## Trade-offs
| Strength | Cost |
|---|---|
| Simple local setup and deployment | Route module grows with features |
| ACID transaction across order and inventory | Database is a central coupling point |
| Straightforward debugging | Business logic is harder to reuse outside HTTP |
| No network hops between modules | Scaling/deploying one capability independently is difficult |
| Low operational overhead | Change isolation depends on code discipline |

## Exercises
1. Add a new order validation rule and observe the route's responsibilities.
2. Replace the database with a fake in a unit test; note how difficult the direct dependency makes this.
3. Trace an authorization decline and identify all writes in the same transaction.
4. Compare this structure with Phase 3's Layered and Hexagonal versions.
