# Application Platform Engineering — Implementation Plan

Status: proposed implementation specification. This document is intended for future AI-agent execution. It does not implement backend services, a microservice runtime, or an installable application-platform pack.

## 1. Problem and motivation

The application idea inventory spans authentication, commerce, content, communication, booking, marketplaces, collaboration, media, business operations, utilities, security, testing and deployment. It contains duplicates and mixes product ideas, reusable business capabilities, technical patterns and infrastructure choices.

Implementing each idea independently creates duplicated authentication, payments, notifications, data models, APIs and deployment logic. Treating every feature as a microservice creates unnecessary distributed-system complexity.

The desired result is a reusable, language-aware application engineering capability that AI agents can compose through the existing project-template engine.

## 2. Repository and ownership boundary

- Reusable catalog, contracts, schemas, skills, pack definitions and generic examples belong in `Sohrabnazari/ai`.
- Global Brain may curate approved reusable knowledge and installable skills.
- Project Brain owns product-specific domain language, ADRs, stack decisions, environment and implementation plans.
- Application source, migrations, real provider credentials, runtime data and deployment configuration belong in the target application repository or its dedicated infrastructure repository.
- AI Coding Hub, Engineering OS and worker runtime remain separately owned platform components.
- Extend `registry/project-templates.json`, `schemas/project-template.schema.json`, `installer/project.py` and `installer/manage.py` only when their existing contracts need a tested extension. Do not create a parallel generator or installer.

## 3. Proposed deliverables

| Deliverable | Proposed location | Purpose |
|---|---|---|
| Capability catalog | `docs/application-capability-catalog.md` | Canonical normalized domain/service and archetype inventory |
| Technology matrix | `docs/application-technology-support-matrix.md` | Evidence-based language, framework, infrastructure and testing support |
| Implementation plan | This document | Phases, gates, dependencies and acceptance criteria |
| Application engineering pack | `packs/application-engineering/` | Future reusable roles, workflows, policies, contracts and templates |
| Application architecture skill | `skills/application-platform-architecture/` | Future agent procedure for discovery, capability selection and design |
| Capability manifest schema | `schemas/application-capability.schema.json` | Machine-readable service/capability contract |
| Capability registry | `registry/application-capabilities.json` | Stable IDs, maturity, dependencies and references |
| Stack profile schema/registry | New schema and registry, subject to design review | Runtime/framework compatibility and verification evidence |
| Template composition | Existing project template catalog/schema | Compose backend/fullstack/distributed templates from verified packs |
| Conformance fixtures | `tests/application-platform/` | Cross-language behavior and security regression suite |

These are proposed paths. Inspect current conventions and registries again before implementation; do not create a second registry if a suitable canonical one has since been added.

## 4. Pack and skill responsibilities

### Application Engineering pack

The future pack should provide reusable agent roles and workflows, not application source code:

- Product/domain analyst: turns product ideas into domain capabilities and invariants.
- Application architect: defines bounded contexts, module boundaries, API/event contracts and deployment topology.
- Backend engineer: implements approved service/module contracts in the selected stack.
- Database engineer: owns schema, migrations, indexes, transactions and data lifecycle.
- Integration engineer: implements external adapters, webhooks, queues and idempotency.
- Security engineer: threat model, identity, tenant isolation, secrets and abuse controls.
- QA/contract engineer: shared scenarios, API/event conformance, integration and E2E evidence.
- SRE/DevOps engineer: deployment profile, observability, backup, recovery and operational readiness.
- Independent reviewer and verifier: inspect changes and execute approved checks in a separate context.

Workflows should cover product discovery, capability mapping, architecture decision, API/event contract design, implementation planning, TDD, integration, security review, resilience testing and release readiness.

### Application Platform Architecture skill

The future skill should instruct an agent to:

1. Normalize an idea list and identify duplicates.
2. Separate product archetypes, domain capabilities, technical concerns and infrastructure choices.
3. Inspect the target repository, existing templates, stack and project instructions.
4. Retrieve only relevant capability and language profiles.
5. Recommend modular-monolith-first boundaries and justify any service extraction.
6. Define API/event contracts, data ownership, tenancy, authz and failure behavior.
7. Produce a phased implementation plan with file ownership, dependencies and acceptance criteria.
8. Stop for human approval before consequential architecture, security, data or payment decisions.
9. Implement only after the approved plan and target scope are explicit.
10. Require independent review and machine-verifiable evidence before marking work complete.

## 5. Capability manifest contract

Each capability should eventually declare:

- Stable ID, display name, version, owner/bounded context and maturity state.
- Business purpose, non-goals, primary use cases and domain invariants.
- API contract references and event schema references.
- Data ownership, persistence requirements and consistency model.
- Required capabilities and optional integrations.
- Authentication, authorization, tenant and privacy requirements.
- Supported language/framework profile IDs with evidence state.
- Local development, test, build and deployment requirements.
- Observability, SLO candidates, recovery and rollback guidance.
- Contract fixtures, test suites and independent verification steps.

Maturity states should distinguish `proposed`, `documented`, `prototype`, `verified`, `deprecated`. A capability is not production-ready merely because it has a manifest or sample code.

## 6. Implementation phases

| Phase | Scope | Exit evidence |
|---|---|---|
| A0 — Reconcile | Reinspect current repo, branches, PRs, templates, pack/skill schemas and relevant docs | No duplicate work; owner and target paths recorded |
| A1 — Normalize catalog | Deduplicate ideas into archetypes, bounded contexts and cross-cutting concerns | Reviewed catalog, explicit non-services, dependency map |
| A2 — Contract design | Define capability and stack-profile schemas plus sample fixtures | Schema validation, stable IDs, valid dependency graph |
| A3 — Initial stack profiles | Establish TypeScript/Node and PHP/Laravel evidence-based profiles; reuse React frontend pack | Fresh-project examples, build/test/security evidence for each declared profile |
| A4 — Reusable service contracts | Define Identity, Tenant, Billing, Commerce, Content, Notifications, Booking and Communication contracts | OpenAPI/event schemas, domain scenarios, security and failure cases |
| A5 — Pack and skill | Add roles, workflows, policies, templates and the architecture skill using existing registries | Pack/skill validators, safe installer mappings, documentation and provider compatibility checks |
| A6 — Template composition | Activate backend and fullstack templates only when their dependencies pass; keep microservices template gated | Dry-run/apply/uninstall tests, generated project metadata, no overwrite of project-owned files |
| A7 — Distributed systems profile | Add gateway, service ownership, outbox, broker, saga, resilience and observability examples | Failure injection, duplicate/delayed message tests, contract compatibility and recovery evidence |
| A8 — Language expansion | Evaluate Python/FastAPI, Go, Java/Spring and C#/ASP.NET only against real demand | Same contract suite passes for each added implementation |
| A9 — Release and maintenance | Version profiles/packs, compatibility policy, upgrade/rollback and deprecation | Reproducible release, changelog, migration tests and verified support matrix |

The phases are gated. Do not start A7 before a modular monolith and service contracts exist. Do not add a language profile without a runnable example and conformance evidence.

## 7. Initial service decomposition candidate

Use a modular monolith for the first end-to-end reference application. Suggested modules:

- Identity and Access
- Tenants and Workspaces
- Catalog and Content
- Orders and Booking
- Payments and Billing
- Inventory and Resources
- Notifications and Messaging
- Search and Discovery
- Administration and Audit

This is a teaching/reference decomposition, not a requirement that every application contains all modules. Keep module-owned tables private and expose explicit application contracts. Extract only modules that meet documented microservice criteria.

For distributed deployment, add an API gateway only where routing, auth enforcement, rate limits or client aggregation justify it. Each service owns its datastore. Use an outbox for reliable event publication, idempotent consumers, bounded retries, dead-letter handling and explicit saga/compensation for cross-service business workflows. Do not use distributed transactions as the default.

## 8. Language and framework strategy

The first release should be deliberately narrow:

- TypeScript/Node.js: proven Fastify reference; evaluate Hono or NestJS as alternative profiles after a shared contract suite exists.
- PHP/Laravel: documented track today; promote only after a runnable Laravel service passes the same API/domain/security checks.
- React/Next.js: compose the existing frontend pack for presentation; do not duplicate frontend agents.
- Python/FastAPI, Go, Java/Spring and C#/ASP.NET: later candidates, not currently verified templates.

Keep the service contracts language-neutral. Each implementation has its own dependency policy, framework idioms, secure defaults, test commands and CI workflow.

## 9. Non-functional requirements

- Security: threat model, least privilege, secret management, tenant isolation, secure auth/session lifecycle, dependency scanning and audit.
- Reliability: timeouts, bounded retries, idempotency, graceful degradation, backups and tested restore.
- Data: ownership, migrations, retention, export/deletion and consistency semantics.
- Observability: structured logs, correlation IDs, metrics, traces, health/readiness and actionable runbooks.
- Performance: establish baseline and realistic load tests before claiming scalability.
- Accessibility and UX: required for user-facing templates, with RTL/i18n support where the product requires it.
- Cost: include database, broker, media bandwidth/storage, observability and per-tenant usage costs in architecture decisions.

## 10. Parallel agent execution

Use existing Engineering OS task ownership and isolated worktrees. Parallel work is allowed only after contracts are locked:

- Contract/schema owner: capability and stack profile schemas.
- Backend profile owner: one language adapter at a time.
- Security owner: auth, tenancy, payments and threat-model review.
- QA owner: shared fixtures, contract tests and failure scenarios.
- Documentation owner: generated setup guides and matrix updates.
- Integration coordinator: resolves dependency order and owns the final integration.

Assign exact `owner_files`, dependencies, test commands and acceptance evidence. Do not allow two writers to modify the same registry, schema or template catalog concurrently.

## 11. Validation and acceptance criteria

The initial implementation is acceptable only when:

- [ ] All submitted ideas are deduplicated and mapped to an archetype, capability or cross-cutting concern.
- [ ] Each capability has a clear owner, contract, data boundary and security requirements.
- [ ] Stack support claims match actual runnable examples and test evidence.
- [ ] The initial TypeScript/Node profile passes clean install, typecheck, lint, unit, integration and contract tests.
- [ ] The PHP/Laravel profile is not marked available until equivalent checks exist.
- [ ] Cross-language fixtures define money, time, errors, IDs, idempotency and authorization behavior.
- [ ] Tenant-isolation and authorization negative tests are included where tenancy applies.
- [ ] Payment tests use provider simulators/sandbox adapters; no real card data or credentials are committed.
- [ ] Outbox, retries, duplicate delivery, dead-letter and recovery are tested before distributed profile release.
- [ ] Project-template dry-run/apply and rollback preserve existing project-owned files.
- [ ] Provider compatibility is evidenced per pack/template; model capability is not confused with runtime integration support.
- [ ] An independent reviewer verifies the diff and test evidence.
- [ ] Documentation clearly separates proposed, documented, prototype, verified and production states.

## 12. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Overengineering into microservices | Modular monolith first; require measurable extraction drivers |
| Too many languages/frameworks | Tiered support; add only with runnable conformance evidence |
| Duplicated service implementations | Canonical capability contracts and explicit ownership |
| Cross-tenant data leakage | Trusted tenant context, scoped repositories, adversarial isolation tests |
| Payment/security liability | Hosted/tokenized provider flows, signed webhooks, human-reviewed threat model |
| Event delivery loss/duplication | Transactional outbox, idempotent consumers, retries and DLQ |
| Template overwrites local configuration | Existing safe installer, dry-run, ownership tracking, backups and rollback |
| Unsupported support claims | Evidence labels and release gates; no inferred compatibility |

## 13. Rollback and failure handling

- Keep all new pack files staged through the existing installer ownership model.
- Do not overwrite target-owned provider files or project context.
- Version schemas and registries; retain migration notes for breaking changes.
- If a generated template fails validation, stop before writing and preserve the previous project state.
- If a capability integration fails, disable the adapter or route while preserving core domain data and a documented recovery path.
- Never automatically retry non-idempotent payment, booking, publishing or messaging operations without an explicit idempotency/reconciliation contract.

## 14. Status reporting

Report separate counts for catalog coverage, documented capabilities, runnable examples, contract-tested implementations, provider-tested templates and production deployments. Do not turn roadmap percentages into implementation claims. A documentation-only PR must be reported as documentation-only.
