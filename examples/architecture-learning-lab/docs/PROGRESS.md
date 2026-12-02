# Architecture Learning Lab — progress

Last updated: 2026-11-29

## Overall
- Delivery phases: 8.
- Current phase: 1 — Foundation and domain contract.
- Phases fully verified: 0/8.
- Primary architecture implementations passing shared scenarios: 0/7.
- Legacy codebases inspected: 0.
- Benchmark runs: 0.
- Phase 1 artifacts are in PR review; CI and owner approval are required before verification.

## Phase board
| Phase | Scope | Status | Exit gate |
|---|---|---|---|
| 1 | Foundation, domain, OpenAPI, fixtures, scenarios | In review | Contract validation passes; owner approves decisions |
| 2 | Traditional Node.js monolith | Backlog | API, persistence, shared scenarios pass |
| 3 | Layered and Hexagonal | Backlog | Both pass scenarios and dependency tests |
| 4 | CQRS | Backlog | Command/query separation and consistency tests pass |
| 5 | Event-driven | Backlog | Outbox, idempotency, retries, recovery pass |
| 6 | Modular monolith and combinations | Backlog | Module boundaries and combinations tested |
| 7 | Microservices | Backlog | Data ownership, saga, partial failures tested |
| 8 | PHP/Node.js legacy and evaluation | Backlog | Legacy exercises, benchmarks, charts, final report |

## Phase 1 tickets
| Ticket | Size | Status | Scope |
|---|---:|---|---|
| LAB-001 | 2 | PR | Confirm target boundary and inspect repository |
| LAB-002 | 3 | PR | Domain glossary, invariants, state machine, transaction semantics |
| LAB-003 | 3 | PR | OpenAPI contract, fixtures, shared scenarios |

PR status weight is 0.9. Phase 1 is not complete until approval and required evidence.

## Ticket-weighted roadmap progress
| Ticket | Size | Status | Weight |
|---|---:|---|---:|
| LAB-001 | 2 | PR | 0.90 |
| LAB-002 | 3 | PR | 0.90 |
| LAB-003 | 3 | PR | 0.90 |
| LAB-004 | 5 | Backlog | 0.00 |
| LAB-005 | 5 | Backlog | 0.00 |
| LAB-006 | 5 | Backlog | 0.00 |
| LAB-007 | 5 | Backlog | 0.00 |
| LAB-008 | 5 | Backlog | 0.00 |
| LAB-009 | 5 | Backlog | 0.00 |
| LAB-010 | 8 | Backlog | 0.00 |
| LAB-011 | 5 | Backlog | 0.00 |
| LAB-012 | 5 | Backlog | 0.00 |
| LAB-013 | 3 | Backlog | 0.00 |
| **Total** | **59** | | |

Weighted progress = sum(size × status weight) / total size = 7.2 / 59 = **12.2%**. This is workflow progress, not runnable architecture coverage.

## Verified implementation coverage
| Variant | Shared scenarios passing | Status |
|---|---:|---|
| Traditional monolith | 0/16 | Not started |
| Layered monolith | 0/16 | Not started |
| Hexagonal monolith | 0/16 | Not started |
| CQRS monolith | 0/16 | Not started |
| Event-driven monolith | 0/16 | Not started |
| Modular monolith | 0/16 | Not started |
| Microservices | 0/16 | Not started |

Combined patterns are evaluated in Phase 6 and do not inflate the seven primary implementation count.

See PROGRESS-CHART.json. All eight verified phase completion values are currently 0%. Ticket workflow progress (12.2%) and verified phase completion (0/8) are separate metrics.
