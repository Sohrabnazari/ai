# Application Platform Engineering — Implementation Plan

**Status:** capability catalog and specialist skill coverage are implemented in the repository; the application-composition skill is being added by the current PR. A reusable application runtime, complete service contracts, backend/full-stack generator and production microservices template are **not implemented**.

This plan is the agent-facing specification for completing the remaining work. It must be reconciled against `main`, existing skills, pack manifests and project-template schemas before every implementation phase.

## 1. Problem and motivation

The supplied application inventory mixes product archetypes, reusable business capabilities, repeated features, security techniques, testing tools and infrastructure. The repository now has a substantial set of specialist skills and a normalized capability catalog. The remaining gap is not another language catalog or another backend skill: it is the reliable composition of product requirements, domain capabilities, specialist skills, verified stack profiles and project templates into one approved implementation plan.

The desired system should let an AI agent translate a product request into a small set of reusable capabilities, select only relevant skills, define safe module/service boundaries, and produce an evidence-gated implementation plan.

## 2. Repository and ownership boundary

- Reusable catalog, contracts, schemas, skills, pack definitions and generic examples belong in `Sohrabnazari/ai`.
- Global Brain may curate approved reusable knowledge and installable skills. The source repository already contains its registered skill files; a local Brain/AI clone must be synchronized separately.
- Project Brain owns product-specific domain language, ADRs, stack decisions, environment and implementation plans.
- Application source, migrations, real provider credentials, runtime data and deployment configuration belong in the target application repository or its dedicated infrastructure repository.
- AI Coding Hub, Engineering OS and worker runtime remain separately owned platform components.
- Extend existing project-template, pack and installer contracts only when needed. Do not create a parallel generator, registry, installer, orchestrator or task database.

## 3. Existing implementation inventory

| Capability | Current state | Canonical owner |
|---|---|---|
| Application archetypes and domain capability taxonomy | Documented | `docs/application-capability-catalog.md` |
| Application stack maturity policy | Documented | `docs/application-technology-support-matrix.md` |
| Technology discovery and evidence model | Skill available | `technology-stack-discovery` |
| Polyglot implementation playbooks (Go, PHP, JS/TS, RabbitMQ, concurrency, distributed systems, Docker/DevOps, ProcessMaker) | Skill available | `polyglot-application-engineering` |
| Node/TypeScript backend stack | Skill/reference available | `backend-stack-engineering`, Production Engineering |
| Hono/Bun microservices guidance | Skill available | `hono-bun-microservices` |
| NestJS background jobs | Skill available | `nestjs-bullmq-background-processing` |
| Authentication/authorization | Skill and blueprint available | `authentication-authorization-engineering` |
| Subscription lifecycle | Skill available | `subscription-orchestration` |
| React/Next.js/Nx | Skill and profile template available | `react-frontend-engineering` |
| Browser SSE | Skill available | `realtime-frontend-engineering` |
| Performance/load testing | Skill available | `performance-engineering` |
| Media processing | Skill and pack guidance available | `media-production` |
| Engineering roles, workflows, security and release policies | Pack available | `packs/production-engineering/` |
| Product-to-capability composition | New skill in current PR | `application-platform-architecture` |

A skill or guide is not an implemented service, generated project, runtime installation or production deployment.

## 4. Remaining deliverables

| Deliverable | Proposed location | Purpose | State |
|---|---|---|---|
| Product-to-capability architecture skill | `skills/application-platform-architecture/` | Compose archetypes, capabilities, boundaries, skill routing and plans | Current PR |
| Capability catalog | Existing `docs/application-capability-catalog.md` | Canonical domain taxonomy | Documented |
| Technology support matrix | Existing `docs/application-technology-support-matrix.md` | Evidence-based stack support | Refreshed in current PR |
| Capability manifest schema | `schemas/application-capability.schema.json` | Machine-readable service/capability contract | Planned |
| Capability registry | New registry only if existing registry cannot represent capability composition | Stable IDs, maturity, dependencies and references | Planned; design review required |
| Shared API/event contracts | `contracts/application-platform/` or existing canonical contract location | Language-neutral API/event definitions and behavioral fixtures | Planned |
| Application Engineering pack | `packs/application-engineering/` only if existing Production Engineering pack cannot own the workflows | Reusable domain/architecture workflows and templates | Planned; avoid duplicating roles |
| Backend/full-stack templates | Existing project-template catalog/schema and installer | Generate verified starter projects | Planned |
| Distributed-systems reference | Existing Architecture Learning Lab / Production Engineering ownership | Outbox, retries, idempotency, broker, saga and failure testing | Partially documented; no runtime template |
| Cross-language conformance suite | Existing test conventions, location to be decided after schema review | Verify equivalent behavior across supported adapters | Planned |

## 5. Implementation phases and gates

| Phase | Scope | Current state | Exit evidence |
|---|---|---|---|
| A0 — Repository reconciliation | Inspect README, instructions, registries, packs, skills, templates, PRs and issues | Completed for current PR scope | No duplicate skill/catalog/installer; canonical owners recorded |
| A1 — Normalize catalog | Deduplicate ideas into archetypes, capabilities and cross-cutting concerns | Documented | Reviewed catalog and ownership map |
| A2 — Capability contract | Define capability schema and validate dependency graph | Planned | Schema validation, stable IDs, valid dependencies, examples |
| A3 — Stack and skill coverage | Map languages/frameworks to existing skills and evidence states | Specialist guidance implemented; runnable template support partial | Current matrix, clean install/build/test evidence for each claimed template |
| A4 — Domain contracts | Define identity, tenant, billing, commerce, content, notification, booking and communication contracts | Partial guidance only | Versioned OpenAPI/event contracts, invariants, fixtures and security/failure scenarios |
| A5 — Agent composition | Add product-to-capability architecture skill and connect specialist skills | Skill in current PR; no dedicated pack | Skill registry validation, routing examples, no duplicate role/router, successful skill install test |
| A6 — Template composition | Compose verified backend/full-stack templates through existing generator | Planned | Dry-run/apply/uninstall tests, safe ownership, clean generated-project checks |
| A7 — Distributed systems profile | Add gateway, service ownership, outbox, broker, saga, resilience and observability examples | Documentation partially exists; runtime absent | Failure injection, duplicate/delayed message tests, contract compatibility and recovery evidence |
| A8 — Language expansion | Add language adapters only for real demand | Go/PHP/legacy guidance documented; Python/Java/C# candidates | Same contract suite passes for each additional implementation |
| A9 — Release and maintenance | Version profiles/packs, compatibility, upgrade/rollback and deprecation | Existing repository release conventions; application profiles not yet versioned | Reproducible release, migration tests, compatibility policy and support evidence |

Phases are gated. Do not start A6 before A2/A4/A5 have approved contracts and verified stack profiles. Do not start a production microservices template before a modular reference application and distributed failure tests exist.

## 6. Recommended reference architecture

Start with a modular monolith and only the modules required by the selected archetype. Possible modules include Identity, Tenants, Billing, Catalog, Orders, Inventory, Content, Notifications, Scheduling, Community, Search and Audit.

Each module owns its domain rules and persistence boundary. Use explicit interfaces and application events internally where useful. Extract a module into a service only when independent scaling, release, ownership, isolation or reliability requirements justify the distributed-system cost.

For distributed deployment, require explicit service-owned data, versioned contracts, transactional outbox/inbox where needed, idempotent consumers, bounded retries, dead-letter handling, timeouts, observability and compensation for cross-service workflows.

## 7. Initial language and framework strategy

- **Frontend:** React/TypeScript with existing Next.js/Nx adapters. Preserve the target's package manager and UI/accessibility/RTL conventions.
- **Node backend:** use the Fastify Architecture Learning Lab as a verified reference; select NestJS or Hono/Bun only when project constraints justify them and runtime/library compatibility is checked.
- **PHP:** use polyglot Laravel/Yii2/Phalcon guidance and the Laravel database skill. Do not claim a reusable Laravel starter until it passes the shared API/security/data contract suite.
- **Go:** use the polyglot playbook for Go and concurrency. Add a runnable starter only when a real project requires it.
- **Python:** keep as repository-tooling support until a FastAPI/Django profile and conformance example are built.
- **Java/Kotlin and C#/.NET:** candidates, not current template support.
- **Legacy AngularJS:** maintenance guidance only; not modern Angular support.

The shared contracts must remain language-neutral. Each adapter must use idiomatic libraries, explicit supported versions, secure defaults, reproducible commands and independent validation.

## 8. Skill installation and selection

The repository already vendors and registers specialist skills. Do not copy every skill into every project or install every optional stack. The current PR adds the missing product-to-capability composition skill.

Baseline for a new application architecture task:
- `application-platform-architecture`
- `technology-stack-discovery`
- `polyglot-application-engineering`
- `review-loop`

Load optional skills only when the target stack or task requires them: backend stack, Hono/Bun, NestJS/BullMQ, Laravel database performance, authentication/authorization, subscriptions, React/Next/Nx, real-time SSE, performance, or media production.

Run the skill installer from the target project/Brain directory. Do not run it inside the generic source repository merely to reinstall skills already present under `skills/` and registered in `registry/skills.json`. Local Brain/AI synchronization is a separate filesystem operation and must be verified on that machine.

## 9. Agent responsibilities and parallel execution

Reuse existing Production Engineering and Agent Intelligence roles:

- Product/domain analyst: actors, journeys, invariants and MVP scope.
- Architect: bounded contexts, deployment topology, contracts and ADRs.
- Repository analyst: actual stack evidence and skill selection.
- Backend/frontend/database/integration implementers: approved module ownership.
- Security reviewer: identity, tenancy, payments, secrets and threat model.
- QA/contract engineer: fixtures, API/event conformance, integration and E2E evidence.
- DevOps/SRE: deployment, observability, backup, recovery and runbooks.
- Independent reviewer/verifier: inspect diffs and execute approved checks.

Parallelize only after contracts are locked. Assign exact `owner_files`, dependencies, commands and evidence outputs. Use isolated worktrees and a named integration owner; do not let parallel workers edit the same registry, schema or template catalog.

## 10. Acceptance criteria

- [ ] Product ideas are normalized and mapped to an archetype, capability or cross-cutting concern.
- [ ] Each capability has a bounded-context owner, use cases, data boundary and non-goals.
- [ ] The agent selects existing specialist skills and does not create duplicates.
- [ ] Stack support claims distinguish guidance, skill availability, runnable examples and target runtime verification.
- [ ] Capability schema and registry (if needed) validate IDs, dependencies, maturity and references.
- [ ] API/event contracts define errors, pagination, versioning, IDs, money, time, idempotency and authorization semantics.
- [ ] Tenant-isolation and authorization negative tests exist where applicable.
- [ ] Payment tests use provider simulators/sandboxes; no credentials or raw card data are committed.
- [ ] Outbox, retries, duplicate delivery, dead-letter and recovery are tested before distributed release.
- [ ] Template dry-run/apply/uninstall preserves project-owned files.
- [ ] Every available template passes clean install, build, lint, type-check, unit, integration and contract tests as applicable.
- [ ] Independent review and human approval gates are respected.
- [ ] Documentation accurately distinguishes proposed, documented, prototype, verified and deployed states.

## 11. Risks and rollback

| Risk | Mitigation |
|---|---|
| Duplicate skills/catalogs/registries | Reuse the canonical owners listed in this plan |
| Premature microservices | Modular monolith first; require measurable extraction drivers |
| Unsupported language claims | Evidence labels and contract-tested examples |
| Tenant/payment/security incidents | Threat model, isolation tests, hosted/tokenized payment, signed webhooks and human review |
| Event loss/duplication | Outbox, idempotent consumers, bounded retries, DLQ and replay |
| Installer overwrites | Existing safe installer, dry-run, ownership tracking, backup and rollback |
| Local Brain drift | Record exact source commit; synchronize on the local machine and verify installed skill paths/version |

Never automatically retry non-idempotent payment, booking, publishing or messaging operations without an idempotency and reconciliation contract.

## 12. Status reporting

Report separately: catalog coverage, registered skills, documented capabilities, runnable examples, contract-tested implementations, available templates, target runtime verification and production deployments. A merged skill is not a deployed service; a PR is not a merge; a local installation is not proven until the target filesystem is inspected.
