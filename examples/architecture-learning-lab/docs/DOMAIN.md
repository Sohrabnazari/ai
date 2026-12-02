# Domain Contract — Order Management System

Status: Phase 1 candidate, ready for owner review.

## Scope
Products, inventory, customer orders, deterministic fake payment authorization/capture/void, fake notifications, and sales reporting. Authentication is represented by customerId initially. Taxes, discounts, shipping, refunds after capture, multi-warehouse stock, reservation expiry, and real providers are out of scope.

## Money and quantity
- USD is used only in deterministic demo fixtures.
- Store money as integer minor units (1299 = $12.99); never use floating point.
- Store ISO currency code; do not mix currencies in one order.
- Quantities are positive integers.

## Entities
- Product: id, SKU, name, currency, unitPriceMinor, active.
- InventoryItem: productId, onHand, reserved; available = onHand - reserved.
- Order: id, customerId, status, currency, totalMinor, immutable line snapshots, idempotency key, timestamps.
- OrderLine: productId, SKU/name snapshot, unitPriceMinor snapshot, quantity, lineTotalMinor.
- Payment: id, orderId, status, amountMinor, currency; simulator only.

## State machine
| Current | Command | Next | Effect |
|---|---|---|---|
| — | CreateOrder | PENDING_PAYMENT | Atomically reserve all line quantities |
| PENDING_PAYMENT | Authorize succeeds | PAYMENT_AUTHORIZED | Record fake authorization |
| PENDING_PAYMENT | Authorize declines | PAYMENT_FAILED | Release reservation exactly once |
| PENDING_PAYMENT | Cancel | CANCELLED | Release reservation exactly once |
| PAYMENT_AUTHORIZED | Capture succeeds | PAID | Record fake capture |
| PAYMENT_AUTHORIZED | Capture fails | PAYMENT_AUTHORIZED | Keep reservation; record retryable failure |
| PAYMENT_AUTHORIZED | Cancel | CANCELLED | Void fake authorization and release once |

Terminal states: PAID, PAYMENT_FAILED, CANCELLED. Invalid transitions return 409 ORDER_STATE_CONFLICT. Paid orders cannot be cancelled in this scope. Failed/cancelled orders cannot be authorized or captured.

## Invariants
1. Orders contain at least one line; every quantity is positive.
2. One currency per order.
3. Product price/name/SKU are snapshotted at creation.
4. Inactive products cannot be ordered.
5. Available inventory never becomes negative.
6. Order creation, snapshots, and all reservations are atomic in the monolith.
7. If any line cannot be reserved, no order or partial reservation remains.
8. Authorization failure releases stock exactly once; cancellation releases at most once.
9. Failed/cancelled orders cannot become paid.
10. Same idempotency key + same payload cannot duplicate effects; same key + different payload returns 409 IDEMPOTENCY_KEY_REUSED.
11. Sales reports aggregate PAID orders only.

## Idempotency and consistency
Every mutation requires Idempotency-Key, scoped by customer and operation. Persist normalized request hash and original result. Same key/payload returns original result; different payload returns 409. In the monolith, key record and mutation commit atomically.
- Create order + line snapshots + reservations: one DB transaction.
- Persist simulator outcomes with state transitions.
- Persist reservation state to prevent double release.
- Phase 2 uses one PostgreSQL DB and synchronous calls.
- CQRS may share one DB initially; read freshness must be explicit.
- Event-driven uses transactional outbox before external publication.
- Microservices document intermediate states and compensations; never share tables for integration.

## Error contract
| HTTP | Code | Meaning |
|---:|---|---|
| 400 | VALIDATION_ERROR | Invalid body/quantity |
| 404 | PRODUCT_NOT_FOUND / ORDER_NOT_FOUND | Missing or invisible resource |
| 409 | PRODUCT_INACTIVE | Cannot order inactive product |
| 409 | INSUFFICIENT_STOCK | Insufficient available inventory |
| 409 | ORDER_STATE_CONFLICT | Invalid transition |
| 409 | IDEMPOTENCY_KEY_REUSED | Key reused with different payload |
| 422 | PAYMENT_DECLINED | Fake authorization decline |
| 500 | INTERNAL_ERROR | Unexpected error; never expose stack trace |

Deferred features require a domain-contract revision and shared scenario updates.
