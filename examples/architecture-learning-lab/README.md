# Architecture Learning Lab

Approved generic educational reference project. Reusable AI-kit assets stay in core/, providers/, packs/, and skills/; this sample is isolated under examples/.

## Purpose
Implement one Order Management System through several architectural forms with one domain contract, API contract, fixture set, and behavioral scenario suite.

## Eight phases
1. Foundation and domain contract.
2. Traditional Node.js monolith.
3. Layered and Hexagonal monoliths.
4. CQRS monolith.
5. Event-driven monolith.
6. Modular monolith and combinations.
7. Microservices.
8. PHP/Node.js legacy analysis, refactoring, benchmarks, charts, and decision report.

These are overlapping dimensions, not mutually exclusive choices. Monolith/microservices describe deployment; Layered/Hexagonal describe code/dependency organization; CQRS separates read/write models; Event-Driven describes communication.

## Stack direction
TypeScript + Node.js, Fastify, PostgreSQL, Vitest, OpenAPI 3.1. Pin versions in Phase 2. Add Redis/RabbitMQ/observability only when a phase needs them. PHP track uses plain PHP and Laravel examples in Phase 8.

## Validate
From repository root: `python3 examples/architecture-learning-lab/scripts/validate_contract.py`

## Rules
No real payment gateways, credentials, or customer data. Money uses integer minor units. Every variant passes the same scenarios. Characterization tests precede legacy refactoring. Benchmarks require raw data and environment metadata. Phase 2 starts only after Phase 1 review.
