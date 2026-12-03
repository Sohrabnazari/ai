# Reusable Application Capability Catalog

Status: proposed catalog and architecture guidance. Documentation-only; no application runtime, service, or production-ready template is implemented by this document.

## Purpose

Turn a large collection of application ideas into a small, composable catalog of business capabilities and application archetypes. The catalog is intended for Global Brain / `Sohrabnazari/ai` and future project templates. An AI agent should select and compose capabilities for a concrete product instead of generating a new, unrelated backend for every idea.

This is a capability catalog, not a mandate to deploy every capability as a microservice.

## Architectural principles

1. Model business capabilities and bounded contexts before selecting deployment units.
2. Start with a modular monolith unless independent deployment, scaling, ownership, or reliability requirements justify a service boundary.
3. Keep domain rules independent of language, framework, database, transport, and cloud provider.
4. Define versioned API and event contracts before parallel implementation.
5. Give each independently deployed service clear data ownership; do not share service-owned tables.
6. Use asynchronous messaging only where decoupling, throughput, or workflow reliability justify it.
7. Require idempotency, bounded retries, dead-letter handling, observability, and recovery for distributed workflows.
8. Treat multi-tenancy, authorization, auditability, and data isolation as first-class design concerns.
9. Keep provider adapters replaceable and secrets outside source control.
10. Reuse existing project-template, pack, installer, Engineering OS, and review-loop contracts. Do not introduce a second registry, installer, task database, or orchestrator.

## Capability catalog

Capabilities below are logical modules. A deployment may combine several modules or extract one into a service. The owner and contract must be explicit before extraction.

| Capability / bounded context | Reusable responsibilities | Typical consumers |
|---|---|---|
| Identity and access | Registration, sign-in, password reset, MFA, OAuth/OIDC federation, sessions, roles, permissions, service identities | Almost every authenticated product |
| Tenant and workspace | Tenant lifecycle, membership, invitations, tenant configuration, isolation policy, quotas | SaaS, B2B platforms, team products |
| Billing and subscriptions | Plans, entitlements, trials, subscription lifecycle, metering, invoices, payment-provider adapters, refunds | SaaS, memberships, marketplaces |
| Commerce | Product catalog, variants, pricing, carts, checkout, orders, inventory, promotions, coupons, wishlists, reviews | E-commerce, digital goods, retail |
| Content and publishing | CMS, pages, posts, media metadata, comments, likes, moderation, editorial workflow, SEO metadata | Blogs, news, portfolios, knowledge sites |
| Communication | In-app notifications, email/SMS/push adapters, templates, preferences, delivery receipts, retries | SaaS, commerce, social, booking |
| Real-time collaboration | Chat, presence, typing/read receipts, support conversations, WebSocket/SSE gateways, collaboration sessions | Chat, support, communities, teamwork |
| Scheduling and reservations | Availability, calendars, resources, booking, reservations, cancellation, waitlists, ticketing, RSVP | Booking, events, travel, appointments |
| Community and social | Profiles, follows, feeds, groups, forums, threads, reactions, comments, moderation, reporting | Community, social dashboards, Q&A |
| Discovery and aggregation | Search, indexing, feeds, RSS/API ingestion, deduplication, ranking, geospatial filtering, external news data | News, local discovery, content aggregators |
| Media and delivery | File upload, object storage adapters, image processing, video metadata/transcoding orchestration, streaming delivery integration | Video/music sharing, live media, portfolios |
| Work and productivity | Projects, tasks, Kanban, time tracking, calendars, documents, mind maps, shared whiteboards | Project management, team tools |
| Marketplace and listings | Sellers/providers, listings, offers, matching, commissions, payouts, disputes, ratings | Freelance, rentals, real estate, classifieds, services |
| Workforce and business operations | CRM, HR, onboarding, support tickets, inventory operations, ERP and supply-chain workflows | Internal business systems |
| Finance and reporting | Ledger-oriented records, account balances, reconciliation, expenses, savings goals, financial dashboards, exports | Finance and business applications |
| Integration and automation | Webhooks, external API adapters, scheduled jobs, workflow orchestration, bots, import/export | Cross-cutting integrations |
| Platform operations | API gateway, configuration, feature flags, audit logs, rate limits, health, metrics, tracing, admin operations | Shared platform foundation |

### Cross-cutting platform capabilities

These are not automatically standalone services. They are shared platform concerns that each application or service must adopt through common contracts and libraries:

- API authentication and authorization, tenant context, request correlation and audit context.
- Validation, consistent errors, pagination, filtering, versioning and OpenAPI documentation.
- Rate limiting, abuse prevention, idempotency keys and webhook signature verification.
- Secrets and key management, encryption in transit/at rest, data retention and privacy controls.
- Structured logs, metrics, distributed traces, health/readiness probes and operational runbooks.
- Background jobs, transactional outbox, retry policy, dead-letter queues and replay controls.
- Unit, integration, contract, end-to-end, security and performance testing.

## Application archetypes

Archetypes compose capabilities; they are not separate implementations of the same business logic.

| Archetype | Typical capability composition |
|---|---|
| SaaS / subscription product | Identity, tenants, billing, entitlements, notifications, audit, admin |
| E-commerce / product catalog | Commerce, identity, payments, notifications, reviews, search, admin |
| Digital-goods marketplace | Identity, marketplace, catalog, billing/payments, files, reviews, disputes |
| Booking / reservation / event system | Identity, scheduling, payments, notifications, tickets/RSVP, calendar |
| Blog / CMS / news platform | Content, media, identity, moderation, search, discovery, notifications |
| Forum / community / Q&A | Community, identity, moderation, notifications, search, real-time collaboration |
| Social application | Identity, profiles, community, feeds, media, notifications, moderation |
| Job board / freelance platform | Identity, listings, search, applications, messaging, billing, moderation |
| Real-estate / rental / classifieds | Listings, geospatial discovery, identity, messaging, booking, payments |
| Learning platform | Identity, content, media, courses, progress, assessments, payments, notifications |
| Project / team collaboration | Identity, tenants, work, real-time collaboration, files, calendar, notifications |
| Media streaming / live platform | Identity, media, subscriptions, payments, chat, notifications, moderation |
| Travel / local guide | Discovery, geospatial search, content, itinerary, booking, notifications |
| CRM / HR / ERP | Identity, tenants, workforce, workflows, reporting, integrations, audit |
| Personal utilities / PWA | A focused domain module plus offline cache/sync and optional notifications |

### Standalone features are not automatically services

URL shorteners, QR generators, PDF generation, currency conversion, lyrics lookup, weather/news readers, personal finance trackers, PWA shopping lists, and portfolio websites are application features or small products. They should use a shared platform capability only when there is a real reuse or operational reason. A feature does not need a network boundary merely because it has an API.

## Normalize the supplied idea inventory

The supplied list contains repeated ideas and overlapping names. Normalize them into the archetypes and capabilities above rather than creating duplicate entries. In particular:

- Blog, blog platform, AI blog, CMS, blog comments/likes and news publishing share Content and Publishing.
- Chat, team chat, chat support, real-time chat, voice chat and video calling share Communication and Real-time Collaboration, with distinct media/transport adapters.
- Booking, reservation, hotel, ticket, event RSVP and travel booking share Scheduling and Reservations, with domain-specific policies.
- E-commerce product pages, catalog, cart, orders, inventory, coupons, wishlist and reviews share Commerce.
- Job boards, freelance marketplaces, classifieds, rentals, real estate, art and handmade marketplaces share Marketplace and Listings.
- Forum, bulletin board, comments, likes, Q&A and community share Community and Social.
- Video/music streaming, video sharing and live streaming share Media and Delivery, but have different ingest, transcoding, rights, delivery and cost profiles.
- Weather, sports scores, stock prices, news APIs, RSS and location-based mashups are external-data integrations, not necessarily owned core services.
- JWT, OAuth2, bcrypt, Redis sessions, rate limiting, Helmet, CSRF, encryption and 2FA are identity/security implementation concerns, not application archetypes.
- Jest, Cypress, Puppeteer, Selenium and Postman are testing tools or techniques, not product features.
- Docker, Kubernetes, Terraform, Jenkins, Travis CI, GitHub Actions, AWS Lambda and Netlify are delivery/runtime choices, not business capabilities.

## Service boundary and contract requirements

Every candidate reusable service must have a design record containing:

1. Business capability, bounded context, owner and non-goals.
2. Consumers, use cases, domain invariants and data classification.
3. Public API contract (OpenAPI for HTTP) and event contract (AsyncAPI or versioned event schema) where applicable.
4. Authentication, authorization, tenant propagation and service-to-service trust model.
5. Data ownership, consistency model, retention, migration and backup requirements.
6. Idempotency, concurrency, retries, timeouts, circuit breaking and failure behavior.
7. Observability, SLO candidates, alerts, operational runbook and support ownership.
8. Contract, integration, security, resilience and load-test evidence.
9. Deployment, scaling, cost, rollback and version-compatibility strategy.

A service must not expose another service's database tables as its API. Cross-context workflows use explicit APIs/events and define eventual consistency or compensation.

## Multi-tenancy requirements

For products serving multiple customer applications or organizations, the architecture decision must explicitly select and justify the isolation model: shared tables with tenant keys, schema-per-tenant, database-per-tenant, or a hybrid. Every request must derive tenant context from trusted identity/session claims, not an arbitrary client-supplied tenant header. Enforce tenant scoping in authorization and persistence layers, test cross-tenant access denial, and include tenant-aware rate limits, quotas, audit records, data export/deletion, and backup/restore procedures.

## Payment and identity safety

- Prefer established OAuth 2.0 / OpenID Connect providers and libraries; do not invent an identity protocol.
- Choose session cookies or token-based authentication from the client threat model. JWT is not a default requirement for every app.
- If using passwords, use a maintained password-hashing algorithm and current parameters (Argon2id is the preferred starting point; bcrypt may be retained for compatibility where justified). Never encrypt passwords reversibly.
- Implement refresh-token rotation/revocation, MFA recovery, brute-force protection, session invalidation and account recovery deliberately.
- Keep raw card data out of the platform where possible; use hosted/tokenized payment-provider flows and verify signed webhooks. Document the applicable PCI scope rather than assuming an integration removes it.
- Use a maintained cryptographic library and managed key lifecycle; do not treat CryptoJS or application-level obfuscation as a key-management strategy.

## When to extract a microservice

Extract only when at least one measurable driver exists: independent scaling, release cadence, team ownership, security/isolation boundary, fault containment, regulatory boundary, or materially different runtime needs. Before extraction, prove the module boundary inside a modular monolith and measure coupling, load, operational burden and failure modes. A microservice adds network failure, deployment, observability, data consistency and on-call costs.

## Agent output contract

For a new product request, the agent should produce:

- Deduplicated archetype and capability selection with rationale.
- Domain map and bounded-context ownership.
- A modular-monolith-first deployment recommendation and explicit extraction decisions.
- Language/framework profile selected from the support matrix, including evidence status.
- API/event contracts, data ownership and integration map.
- Security, multi-tenancy, privacy and operational risks.
- Phased implementation plan, acceptance criteria, test strategy and rollback.
- Explicit list of capabilities not needed for the MVP.

Do not generate service code until the user approves the domain boundaries, target stack, and implementation scope.
