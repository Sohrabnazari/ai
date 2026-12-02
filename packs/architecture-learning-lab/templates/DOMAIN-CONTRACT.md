# Order Management System — Domain Contract

Status: draft. Resolve every TBD before implementation.

## Aggregate candidates

- Order: order identity, customer reference, line snapshots, totals, state, idempotency reference.
- Inventory item: product reference, on-hand quantity, reserved quantity.
- Product: SKU, name, active state, price in integer minor units.

## Invariants

1. Order has one or more lines.
2. Quantity is a positive integer.
3. Money uses integer minor units and one agreed currency.
4. Order-line unit price is snapshotted at creation.
5. Inactive products cannot be ordered.
6. Available inventory cannot become negative.
7. Failed payment cannot result in a paid order.
8. Cancelled orders cannot be paid.
9. A reservation is released at most once.
10. Repeated command delivery with the same idempotency key does not duplicate effects.

## Order state machine

Complete the state machine and permitted transitions before implementation.

| Current state | Command | Next state | Side effects |
|---|---|---|---|
| TBD | CreateOrder | TBD | Validate products and reserve inventory |
| TBD | AuthorizePayment | TBD | Simulated payment result |
| TBD | CancelOrder | TBD | Release reservation once |
| TBD | CapturePayment | TBD | Simulated capture |

## Transaction boundaries

Document which invariants must be atomic in each architecture. For distributed variants, explicitly document temporary states and compensating actions.

## Error contract

Define stable error codes for invalid input, inactive product, insufficient stock, invalid state transition, payment failure, duplicate request, and unavailable dependency.

## Open decisions

- Currency and minor-unit scale:
- Tax/discount policy:
- Inventory reservation expiry:
- Payment simulator outcomes:
- Cancellation policy:
- Order state machine:
- Read-model freshness target:
