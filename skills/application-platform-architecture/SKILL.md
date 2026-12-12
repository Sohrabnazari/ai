---
name: application-platform-architecture
description: Turn product ideas and feature inventories into evidence-based application architectures by composing reusable domain capabilities, selecting existing engineering skills, defining module/service boundaries, and producing phased implementation plans. Use when the user describes a new application, a broad feature inventory, a reusable backend platform or BaaS idea, or asks how several products should share backend capabilities.
---

# Application Platform Architecture

Use this skill when a user describes a new application, a broad feature inventory, a reusable backend platform, a microservices/BaaS idea, or asks how several products should share backend capabilities.

This skill owns **product-to-architecture composition**. It does not own technology detection, language-specific implementation, application code generation, template installation, task orchestration, or production deployment.

## Canonical sources and skill ownership

Read the current versions of:

1. `docs/application-capability-catalog.md` — domain capabilities and application archetypes.
2. `docs/application-technology-support-matrix.md` — repository evidence and stack support.
3. `docs/application-platform-implementation-plan.md` — maturity, implementation gates and remaining work.
4. `docs/technology-capability-map.md` and `docs/frontend-engineering/technology-capability-catalog.md` — skill routing and technology evidence.
5. The target repository's instructions, README, architecture/ADRs, manifests, lockfiles, tests, CI and deployment files.

Delegate to existing specialist skills rather than copying their rules:

- `technology-stack-discovery`: inspect stack and classify evidence.
- `polyglot-application-engineering`: language/framework, messaging, concurrency, distributed systems and DevOps implementation guidance.
- `backend-stack-engineering`, `hono-bun-microservices`: relevant Node/Bun backend stack guidance.
- `authentication-authorization-engineering`: identity, sessions, tokens and authorization.
- `subscription-orchestration`: subscription lifecycle and entitlements.
- `nestjs-bullmq-background-processing`: NestJS background processing.
- `react-frontend-engineering`, `realtime-frontend-engineering`: frontend and browser real-time work.
- `performance-engineering`: workload design and performance verification.
- `media-production`: media processing workflows.
- `architecture-learning-lab`: compare or learn architecture styles using its reference project.
- `review-loop` and Production Engineering roles: implementation, independent review and evidence.

Do not create a second technology registry, skill router, agent team, task ledger, project generator, or installer.

## Required workflow

### 1. Understand the product

- Identify users, actors, primary journeys, business outcomes, constraints and explicit non-goals.
- Separate MVP requirements from later capabilities.
- Normalize repeated or synonymous feature names.
- Distinguish product features, business capabilities, technical patterns, infrastructure choices and test tools.
- Ask one focused clarification only when a missing fact changes the architecture materially.

### 2. Select an application archetype

Choose one or more archetypes from the capability catalog, such as SaaS, commerce, marketplace, booking, content, community, learning, collaboration, media, travel, or internal business operations.

Explain which requirements justify each archetype. Do not select a large platform architecture merely because the user supplied a long idea list.

### 3. Compose domain capabilities

For each required capability, record:

- Stable capability name and purpose.
- Main use cases and business invariants.
- Owning bounded context and responsible team/agent.
- Required and optional dependencies.
- Data owned and data it must not own.
- Consumers and integration contract.
- MVP, later, or explicitly excluded status.

Reuse one capability for overlapping features. Examples: blog/CMS/comments/likes belong to content and community; carts/orders/inventory/coupons belong to commerce; chat/support/presence belong to communication and real-time collaboration; job boards/classifieds/rentals share listings and marketplace concerns.

### 4. Choose deployment boundaries

Default to a **modular monolith** with explicit internal modules. Do not create a microservice per feature or per table.

Recommend an independently deployed service only when supported by a measurable need such as independent scaling, release cadence, team ownership, security/data isolation, fault containment, regulatory boundary, or distinct runtime requirements.

For every proposed service, specify:

- Bounded context, owner and non-goals.
- API/event contracts and compatibility/versioning.
- Data ownership and consistency model.
- Authentication, authorization and trusted tenant context.
- Timeouts, idempotency, retries, dead-letter/replay and compensation.
- Observability, SLO candidates, operational owner and runbook.
- Deployment, scaling, cost, migration and rollback.

Do not share service-owned database tables. Do not introduce a broker, gateway, Kubernetes, service mesh, or separate database without a concrete requirement.

### 5. Design cross-cutting foundations

Evaluate only the foundations the product actually needs:

- Identity and authorization; session/token model; MFA and recovery.
- Tenant/workspace isolation and tenant-aware quotas.
- Billing, payment-provider adapters, entitlements and webhook verification.
- Notifications and delivery preferences.
- File/media storage and processing.
- Search, geospatial discovery and external API ingestion.
- Audit trails, rate limits, abuse prevention and admin operations.
- Observability, background jobs, backups, retention and data export/deletion.

Treat payment, identity, personal data and tenant isolation as high-risk boundaries. Prefer hosted/tokenized payment flows; never store raw card data or secrets in templates. Authentication is not authorization. JWT is an option, not a default architecture.

### 6. Select the technology stack from evidence

- Run `technology-stack-discovery` against the actual target repository before choosing implementation technology.
- For a new greenfield product, compare a small number of options against team familiarity, supported runtime, ecosystem maturity, deployment constraints, operational cost and verified repository support.
- Use `application-technology-support-matrix.md` to distinguish documented guidance from runnable templates and runtime verification.
- Load only the matching specialist skill(s).
- Do not infer language support from model capability, a catalog entry, a résumé, or a previous unrelated project.
- Do not install dependencies, upgrade runtimes, or create infrastructure merely because a technology appears in a feature list.

### 7. Produce an implementation-ready architecture package

Return:

1. Product summary, actors, journeys, constraints and MVP exclusions.
2. Selected archetypes and capability map.
3. Bounded-context/module map with ownership.
4. Deployment topology and a reasoned modular-monolith/microservice decision.
5. Data ownership, key entities, consistency and tenancy model.
6. API/event contract outline and external provider adapters.
7. Stack options, selected profile and evidence/maturity labels.
8. Security, privacy, reliability, performance and cost risks.
9. Relevant specialist skills to load, with reason and trigger.
10. Phased implementation plan with dependencies, exact ownership areas, acceptance criteria, tests, independent review and rollback.
11. Explicit unknowns and decisions requiring human approval.

Do not start implementation until the user approves consequential architecture, service boundaries, data migration, payment/security decisions, new infrastructure, or deployment scope.

## AI-agent execution rules

- Design before implementation; inspect before changing.
- Reuse canonical skills, packs, registries and project conventions.
- Assign parallel agents only after contracts and file ownership are stable. Use isolated worktrees and non-overlapping owner files.
- Keep product-specific stack profiles, ADRs, code, secrets and runtime data in the owning project repository/Project Brain, not in this generic template.
- Require tests appropriate to the risk: unit, integration, contract, end-to-end, security, resilience and performance.
- Have an independent reviewer inspect architecture and implementation evidence.
- Record actual commands, versions, exit codes and evidence paths. A planned test is not a passed test.
- Require human approval for destructive operations, permission changes, consequential architecture changes, production migrations, PR merges and deployments.

## Maturity and completion language

Use distinct states:

- `proposed`: design idea only.
- `documented`: reusable guidance exists.
- `prototype`: runnable experiment exists but is not production-ready.
- `verified`: defined tests and compatibility checks passed with evidence.
- `deployed`: deployed in the named environment with operational evidence.
- `deprecated`: no longer recommended; migration path documented.

Never claim a service, skill installation, template, language profile or production deployment is complete based only on documentation or registry presence.
