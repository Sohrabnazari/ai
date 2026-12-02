# Architecture Learning Lab — Roadmap

Use one ticket per bounded implementation change. Lock owner_files before parallel execution and use review-loop evidence requirements.

| Phase | Name | Status | Exit evidence |
|---|---|---|---|
| 1 | Foundation and domain contract | planned | PRD, invariants, state machine, API contract, fixtures |
| 2 | Traditional monolith | planned | Working Node.js baseline and shared tests |
| 3 | Layered and Hexagonal | planned | Two variants, dependency tests, shared tests |
| 4 | CQRS | planned | Commands, queries, read model, consistency tests |
| 5 | Event-driven | planned | Events, outbox, idempotency, retry/failure tests |
| 6 | Modular monolith and combinations | planned | Module boundaries and combined-pattern comparison |
| 7 | Microservices | planned | Service/data ownership, gateway, saga, failure tests |
| 8 | PHP/Node.js legacy and evaluation | planned | Refactoring exercises, raw benchmarks, charts, decision report |

## Progress rules

- Roadmap progress is size-weighted using review-loop status weights.
- Architecture implementation coverage counts only variants whose code, shared scenarios, docs, and review evidence pass.
- Keep design readiness, implementation progress, and verified coverage as separate metrics.
- A diagram or plan does not count as a working implementation.
