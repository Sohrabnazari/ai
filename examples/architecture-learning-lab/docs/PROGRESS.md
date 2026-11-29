# Architecture Learning Lab — progress

Last updated: 2026-11-29

## Overall
- Delivery phases: 8.
- Current phase: 2 — Traditional Node.js monolith.
- Phases fully verified: 0/8. Phase 1 awaits domain-owner review; Phase 2 awaits CI and review.
- Primary architecture implementations verified against shared scenarios: 0/7. Phase 2 test suite is authored; CI result is pending.
- Shared behavioral scenarios: 16.
- Legacy codebases inspected: 0.
- Benchmark runs: 0. No performance values are estimated or invented.

## Phase board
| Phase | Scope | Status | Exit gate |
|---|---|---|---|
| 1 | Foundation, domain, OpenAPI, fixtures, scenarios | In review (PR #11) | Contract validation and owner approval |
| 2 | Traditional Node.js monolith | Implementation in PR | PostgreSQL migrations, API, typecheck, all shared scenarios, owner review |
| 3 | Layered and Hexagonal | Backlog | Both pass scenarios and dependency tests |
| 4 | CQRS | Backlog | Command/query separation and consistency tests |
| 5 | Event-driven | Backlog | Outbox, idempotency, retries, recovery |
| 6 | Modular monolith and combinations | Backlog | Module boundaries and combinations tested |
| 7 | Microservices | Backlog | Data ownership, saga, partial failures tested |
| 8 | PHP/Node.js legacy and evaluation | Backlog | Legacy exercises, benchmarks, charts, final report |

## Phase tickets
| Ticket | Size | Status | Scope |
|---|---:|---|---|
| LAB-001 | 2 | PR #11 | Target boundary and repository inspection |
| LAB-002 | 3 | PR #11 | Domain glossary, invariants, state machine, transaction semantics |
| LAB-003 | 3 | PR #11 | OpenAPI contract, fixtures, shared scenarios |
| LAB-004 | 5 | PR (Phase 2 branch) | Traditional Fastify/PostgreSQL monolith and integration suite |
| LAB-005 | 5 | Backlog | Layered implementation |
| LAB-006 | 5 | Backlog | Hexagonal implementation |
| LAB-007 | 5 | Backlog | CQRS/read model |
| LAB-008 | 5 | Backlog | Events/outbox/retries |
| LAB-009 | 5 | Backlog | Modular monolith and combinations |
| LAB-010 | 8 | Backlog | Microservices and saga |
| LAB-011 | 5 | Backlog | PHP legacy exercises |
| LAB-012 | 5 | Backlog | Node.js legacy exercises |
| LAB-013 | 3 | Backlog | Benchmarks/charts/report |
| **Total** | **59** | | |

PR status weight is 0.9. Weighted workflow progress = (2×0.9 + 3×0.9 + 3×0.9 + 5×0.9) / 59 = 11.7 / 59 = **19.8%**. This is ticket workflow progress, not verified implementation coverage.

## Verified implementation coverage
| Variant | Shared scenarios passing | Status |
|---|---:|---|
| Traditional monolith | Not yet verified / 16 authored | CI pending |
| Layered monolith | 0/16 | Not started |
| Hexagonal monolith | 0/16 | Not started |
| CQRS monolith | 0/16 | Not started |
| Event-driven monolith | 0/16 | Not started |
| Modular monolith | 0/16 | Not started |
| Microservices | 0/16 | Not started |

Combined patterns are evaluated in Phase 6 and do not inflate the seven primary implementation count.

## Evidence
- Phase 1 contract: 8 API paths, 16 scenarios, 3 deterministic products.
- Phase 2: migration, fixture seeder, Fastify API, PostgreSQL transactions, idempotency table, fake payment simulator, and integration tests added on the Phase 2 branch.
- CI is the verification authority. A code file or authored test does not count as a passing variant until the run succeeds and review gates pass.
- See PROGRESS-CHART.json for chart data. Verified phase completion remains 0% until phase exit gates are approved.
