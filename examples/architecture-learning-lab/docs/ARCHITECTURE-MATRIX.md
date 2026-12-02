# Architecture implementation matrix

These are overlapping dimensions, not mutually exclusive categories.

| Variant | Deployment | Organization / dependency | Read/write | Communication |
|---|---|---|---|---|
| A. Traditional monolith | One deployable | Simple route/controller/service/model | Shared model | Direct synchronous calls |
| B. Layered monolith | One deployable | Presentation → application → domain → infrastructure | Shared model | Direct layer calls |
| C. Hexagonal monolith | One deployable | Core with inbound/outbound ports and adapters | Shared model | Adapter invokes ports |
| D. CQRS monolith | One deployable | Layered or hexagonal boundaries | Command/query handlers and read model | Initially synchronous |
| E. Event-driven monolith | One deployable | Event handlers | Shared DB + outbox | In-process first; broker later |
| F. Modular monolith | One deployable | Explicit business modules/contracts | Module-owned tables/schemas | Module APIs + selected events |
| G. Combined patterns | One deployable | Hexagonal + CQRS; modular + events | Read model where justified | Events inside module boundaries |
| H. Microservices | Multiple deployables | Independently owned services/data | Service-owned stores | HTTP and asynchronous messaging |

## Sequence
- Phase 2: A baseline.
- Phase 3: B and C side by side.
- Phase 4: D, CQRS without distributed deployment.
- Phase 5: E, outbox/retry/idempotency.
- Phase 6: F and G, modularity and valid combinations.
- Phase 7: H, extract only justified module boundaries.

## Comparison gates
Same API contract, fixtures, scenarios, invariants, workload, dataset, runtime class, and hardware. Record diagrams, request sequence, change/failure exercises, operational burden, and measurements. Never claim a universal winner.
