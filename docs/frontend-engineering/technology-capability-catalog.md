# Technology and language capability catalog

**Status:** reusable guidance and discovery procedure; not a claim that every listed technology is installed, adopted, or runtime-verified.  
**Owner:** Cross-stack engineering guidance, consumed by the provider-independent Agent Intelligence layer and Production Engineering pack.  
**Scope:** language, framework, library, platform, testing, build, API, quality, and delivery capabilities that coding agents may encounter in application repositories.

## Purpose

Give future agents one reusable way to discover a project's actual stack, select relevant engineering guidance, and identify capability gaps without treating a broad technology list as an implementation mandate.

This catalog complements, rather than replaces:

- `docs/frontend-engineering/architecture.md` for frontend design decisions;
- `docs/frontend-engineering/quality-gates.md` for verification;
- `skills/react-frontend-engineering` for React-specific engineering;
- `docs/ai-native-engineering-modernization-plan.md` for version and compatibility audits;
- the target repository's own README, manifests, lockfiles, configuration, tests, and CI.

It is a discovery index, not a new package manager, dependency registry, project architecture, or provider-specific tool configuration.

## Core rules

1. **Inspect before recommending.** Read project instructions, README, manifests, lockfiles, framework/build/test configuration, CI workflows, and representative source files.
2. **Evidence before classification.** A dependency in a manifest means declared, not necessarily used. A source import is evidence of use; a passing project check is evidence of verification.
3. **Do not equate familiarity with support.** A skill can explain a technology without the current agent having the tools, runtime, credentials, or tested capability to execute it.
4. **Do not install by catalog.** Add a dependency only when a requirement cannot be met with the existing stack and the benefit outweighs maintenance, security, bundle, and migration costs.
5. **Respect project ownership.** Existing project conventions and architecture decisions win unless there is a concrete, documented reason to change them.
6. **Use official, version-matched documentation.** Framework APIs, compiler behavior, and migration steps are version-sensitive.
7. **Keep provider-independent guidance canonical.** Provider-specific prompts and settings are projections; they must not redefine technology support or grant additional permissions.
8. **Keep uncertainty visible.** Record unknown, partial, experimental, or unverified support instead of guessing.
9. **No LinkedIn inflation.** A technology appearing in this catalog or being suggested by an agent is not evidence that a person has used it professionally.

## Technology evidence model

Agents must distinguish these states in project inventories and task plans:

| State | Meaning | Minimum evidence |
|---|---|---|
| Detected | A relevant file, runtime, or configuration was found | Exact file/command and observation |
| Declared | Dependency or tool appears in a manifest/configuration | Manifest/config path and version/range |
| Used | Production or test source imports/invokes it | Representative source references |
| Configured | Build, test, lint, CI, or runtime configuration uses it | Config path and relevant target |
| Tested | A relevant check actually ran successfully | Exact command, working directory, exit code, report |
| Runtime-verified | Behavior was exercised in the target runtime/environment | Version, environment class, scenario, evidence |
| Candidate | Plausible option, not adopted in this project | Requirement and comparison rationale |
| Unknown | Evidence is insufficient or unavailable | Missing evidence stated explicitly |

These states are not a simple maturity ladder. For example, a tool may be declared but unused, or used but not covered by tests. Never infer one state from another.

For each technology that materially affects a task, record: name, category, project role, version/range, evidence state, source files/configuration, compatibility constraints, relevant skill, validation commands, security/licensing considerations, and unresolved questions.

## Project discovery procedure

### 1. Establish the project boundary

- Read root and nested `AGENTS.md`, `CLAUDE.md`, and other provider instructions that apply.
- Read the README, architecture/ADR documents, and contribution guide.
- Identify the repository root, active branch, package manager, workspace/monorepo structure, and relevant application/package.
- Do not inspect secrets, environment values, credentials, or private machine state.

### 2. Inspect authoritative evidence

Inspect only files relevant to the project and task, for example:

| Evidence | What it can establish |
|---|---|
| `package.json`, lockfiles, workspace files | Declared JS dependencies and package manager |
| `tsconfig*.json`, `jsconfig.json` | TypeScript/JavaScript compiler configuration |
| `next.config.*`, `vite.config.*`, `webpack.config.*` | Framework/build configuration |
| `nx.json`, project files, `turbo.json` | Workspace and task graph |
| `composer.json`, `composer.lock` | Declared PHP dependencies |
| `pyproject.toml`, `requirements*.txt`, `poetry.lock` | Declared Python dependencies |
| `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle*` | Rust, Go, or JVM declarations when present |
| `*.html`, `*.css`, `*.scss`, `*.tsx`, `*.jsx`, `*.ts`, `*.js`, `*.php` | Source-level usage, subject to generated/vendor exclusions |
| Test and lint configuration | Configured quality tools and test scope |
| `.github/workflows/*` or other CI | Automated checks actually configured |
| Dockerfiles and deployment manifests | Container/deployment configuration, not proof of a successful deployment |

Do not infer a framework solely from a directory name or a transitive dependency. Exclude generated output, vendored code, build artifacts, and lockfile-only transitive packages from claims of direct use.

### 3. Produce a concise stack inventory

Group findings into:

- languages and markup;
- runtimes and package managers;
- frontend frameworks and rendering modes;
- state, forms, validation, and data access;
- styling, component systems, and design tokens;
- APIs and real-time communication;
- build, monorepo, and developer tooling;
- tests and quality automation;
- accessibility, security, and performance;
- deployment and observability;
- backend/database technologies when relevant.

Include exact versions only when observed. Separate direct dependencies from transitive dependencies and globally installed tools from project dependencies.

### 4. Select task-relevant skills

Load only the skill needed for the requested work. Examples:

| Task | Guidance to load |
|---|---|
| React component, state, data fetching, or frontend architecture | `react-frontend-engineering` |
| Independent frontend tickets and worktree workflow | `frontend-workflow` |
| Test strategy or implementation verification | `review-loop` and project test guidance |
| Dependency/framework upgrade | Modernization plan and official migration guide |
| API contract integration | Existing API/OpenAPI documentation and project API conventions |
| Accessibility or frontend security review | Relevant quality gates and authoritative standards |
| Load, stress, spike, soak, capacity, or latency benchmarking | `performance-engineering` and the performance-testing guide |
| SSE, EventSource, browser real-time subscriptions, or cross-tab delivery | `realtime-frontend-engineering` and the SSE guide |
| Backend service architecture and cross-language integration | `backend-stack-engineering` and `polyglot-application-engineering` |
| NestJS modules, auth, persistence, or background queues | `technology-stack-discovery`, `backend-stack-engineering`, and the relevant NestJS/BullMQ skill |
| Bun/Hono service architecture | `hono-bun-microservices` plus the backend engineering guidance |
| Laravel/PHP database performance | `laravel-database-performance` plus the backend engineering guidance |
| Authentication, sessions, RBAC, or authorization boundaries | `authentication-authorization-engineering` plus the target framework guidance |

A catalog entry is not a reason to load every related skill. Skill selection should be based on task intent, project evidence, and declared skill triggers.

### 4.1 Cross-stack skill routing

After discovery, route to the existing owner instead of creating or loading overlapping skills:

| Detected task stack / concern | Load existing guidance |
|---|---|
| Go, PHP, JavaScript/TypeScript, AngularJS, Laravel/Yii2/Phalcon, RabbitMQ, concurrency, distributed systems, Docker/DevOps or ProcessMaker | [Polyglot Application Engineering](../../skills/polyglot-application-engineering/SKILL.md) and only the relevant section of its capability matrix |
| React, Next.js, Nx, frontend libraries, accessibility and frontend quality | [React Frontend Engineering](../../skills/react-frontend-engineering/SKILL.md) |
| Bun/Node.js + Hono backend, PostgreSQL, Redis, Docker and service boundaries | [Backend Stack Engineering](../../skills/backend-stack-engineering/SKILL.md) and, when relevant, [Hono + Bun Microservices](../../skills/hono-bun-microservices/SKILL.md) |
| NestJS backend architecture | Production Engineering's NestJS backend guide; use official NestJS Agent Skills only after version/provenance review and owner approval |
| NestJS + BullMQ background jobs | [NestJS + BullMQ Background Processing](../../skills/nestjs-bullmq-background-processing/SKILL.md) |
| Laravel database schema, indexing and query optimization | [Laravel Database Performance](../../skills/laravel-database-performance/SKILL.md); use polyglot guidance for broader PHP/framework concerns |
| Authentication, sessions, OAuth/OIDC and authorization | [Authentication and Authorization Engineering](../../skills/authentication-authorization-engineering/SKILL.md) |
| SSE/EventSource, React stream lifecycle and cross-tab distribution | [Real-time Frontend Engineering](../../skills/realtime-frontend-engineering/SKILL.md) |
| Load, stress, spike, soak, capacity or latency testing | [Performance Engineering](../../skills/performance-engineering/SKILL.md) |
| Media production, FFmpeg/ffprobe and media verification | [Media Production](../../skills/media-production/SKILL.md) and the Media Production pack guides |
| Independent code review and verification | Existing `review-loop` skill/pack and target-project quality gates |

The cross-stack polyglot skill is a broad implementation playbook, not proof of deep specialization for every listed framework. Load framework-specific guides only when the target's inspected versions and task require them. Do not install a tool, dependency, language server, framework, or skill solely because a row matches.

### 5. Recommend adoption only after comparison

For a proposed new technology, document:

- the concrete problem and current limitation;
- existing project solution and why it is insufficient;
- alternatives, including no new dependency;
- compatibility with framework/runtime/package manager;
- maintenance activity, license, security posture, bundle/performance impact;
- migration and rollback cost;
- proof-of-concept scope and acceptance criteria.

Ask for approval before major framework changes, architecture migrations, new production services, permission changes, or consequential deployment changes.

## Language and platform coverage

The following categories are a discovery vocabulary for common web projects. They are not all mandatory, and the list is intentionally extensible.

| Category | Technologies and languages to recognize | Agent guidance |
|---|---|---|
| Web languages and markup | JavaScript, TypeScript, HTML5, CSS, Sass/SCSS, SQL, PHP, JSX, TSX | Inspect compiler/runtime and project conventions; distinguish languages from markup, styles, and query languages |
| JS runtimes and package management | Node.js, Bun, npm, pnpm, Yarn, Corepack | Record runtime and package manager separately; pin the runtime, preserve the declared package manager and test native/runtime-sensitive dependencies |
| Frontend frameworks | React, Next.js, React Native, Expo, Vue, Angular, Svelte | Load framework-specific guidance only when detected or explicitly selected |
| Rendering and React/Next concepts | CSR, SSR, SSG, ISR, App Router, React Server Components, Server Actions, Suspense, hydration | Verify the installed framework/version; do not assume a feature is available from a framework name alone |
| Routing and state | React Router, TanStack Router, Context, Redux Toolkit, Zustand, Jotai, Recoil | Prefer existing state/routing conventions; distinguish server state from client state |
| Forms and validation | React Hook Form, Formik, Zod, Yup, JSON Schema | Reuse the project's validation source of truth and validate untrusted input at runtime |
| Server-state and data fetching | TanStack Query, SWR, Fetch API, Axios | Inspect cache invalidation, retries, cancellation, pagination, and error handling |
| UI and component systems | Ant Design, Material UI, Mantine, Bootstrap, Chakra UI, shadcn/ui, Radix UI, Headless UI, React Aria, React Spectrum | Check design-system ownership, accessibility behavior, theming, bundle cost, and compatibility before adoption |
| Styling and design systems | Tailwind CSS, styled-components, Emotion, CSS Modules, PostCSS, CSS variables, BEM, Atomic Design, design tokens, theming | Follow the current styling architecture; do not mix styling systems without a clear boundary |
| Animation and interaction | Framer Motion, CSS transitions/animations | Respect reduced-motion preferences and measure runtime cost |
| Backend HTTP frameworks | Hono, Express, Fastify, NestJS | Inspect runtime adapter, middleware, validation, error handling and framework version; keep domain logic framework-independent |
| APIs and protocols | REST, GraphQL, tRPC, Hono typed RPC (`hono/client`), gRPC/Protobuf, ConnectRPC, WebSockets, Server-Sent Events (SSE), OpenAPI/Swagger | Distinguish shared TypeScript HTTP route types from independent network RPC contracts; version contracts and preserve auth, deadlines, errors and compatibility |
| Build and bundling | Webpack, Babel, Vite, Turbopack, code splitting, lazy loading, tree shaking | Inspect actual build pipeline and production output before changing bundlers |
| Monorepos and task runners | Nx, Turborepo, npm/pnpm/Yarn workspaces | Reuse the existing task graph and project boundaries; do not introduce a second orchestrator |
| Code quality | ESLint, Prettier, Biome, oxlint, Stylelint | Use configured tools; avoid overlapping formatters/linters without an explicit ownership decision |
| Testing | Jest, Vitest, React Testing Library, Cypress, Playwright, Selenium, Mock Service Worker, Storybook, TDD | Select unit/component, integration, contract, visual, and E2E checks according to risk |
| Browser/platform capabilities | PWA, Service Workers, Web Workers, browser storage, responsive web | Check browser support, offline behavior, lifecycle, security, and accessibility requirements |
| Accessibility and UX | WCAG, WAI-ARIA, keyboard navigation, focus management, responsive design, cross-browser compatibility | Prefer semantic HTML and native behavior; test keyboard and assistive-technology paths |
| Frontend performance | Lighthouse, Core Web Vitals, React Profiler, performance budgets, caching, image optimization, compression | Establish a baseline and measure the actual user journey; do not claim optimization from configuration alone |
| Load and API performance testing | k6 (JavaScript), Autocannon (Node.js), wrk (Lua scripts; Unix/WSL), Bombardier (Go), Vegeta (Go), Fortio (Go), JMeter (JMX/JVM), Locust (Python), Gatling (Java/Kotlin/Scala/JavaScript/TypeScript), winrk (Rust; experimental), Siege (Unix/Cygwin) | Select by workload, host OS, language, protocol semantics, reproducibility, and output quality; use `performance-engineering`; never generate unauthorized traffic |
| Frontend security | OWASP guidance, XSS, CSRF, CSP, secure cookie handling, OAuth 2.0, JWT | Enforce authorization server-side; never expose secrets in client bundles |
| Deployment and edge | Vercel, Netlify, Cloudflare Pages/Workers, Docker, GitHub Actions, CI/CD | Treat deployment providers as optional project infrastructure; inspect existing pipelines and rollback behavior |
| Desktop and mobile | React Native, Expo, Electron, Tauri | Separate web UI expertise from native/mobile/desktop runtime experience; require platform-specific validation |
| Backend and persistence | Laravel, PHP, Node.js, Bun, Hono, Express, NestJS, MySQL, PostgreSQL, Redis, Drizzle, Prisma | Include only when task scope crosses the backend boundary; inspect runtime, service ownership, database driver and data model |
| Database migrations | Drizzle Kit, `node-pg-migrate`, Prisma Migrate, framework-native migrations | Select one migration authority per schema; verify the migration runner's runtime prerequisites and execute migrations as a controlled release job |
| Observability and operations | Winston, Sentry, Prometheus, OpenTelemetry, structured logs, health/readiness probes | Select distinct tools for logs, errors, metrics and traces; verify runtime SDK support, cardinality, redaction and shutdown behavior |
| Engineering practices | Git, GitFlow, Scrum, Kanban, code review, pair programming, TDD, clean code, design systems, micro frontends | Use practices where they solve an actual coordination or architecture problem; do not add process ceremony by default |


## Capabilities from the supplied engineering profile

The source screenshot visibly names the following items. This is a technology-discovery input, not proof that every item is installed in a target repository or that a person has a particular proficiency level. The hidden `+5`, `+2`, and `+7` entries are not recoverable and must not be guessed.

| Category | Visible items | Correct classification |
|---|---|---|
| Programming languages | Go (Golang), PHP, JavaScript | Languages |
| PHP frameworks | Yii2, Phalcon | PHP application frameworks |
| Frontend technologies | React.js, AngularJS | React UI library; AngularJS is the legacy 1.x framework and must not be confused with modern Angular |
| Messaging | RabbitMQ | Message broker / AMQP-based messaging infrastructure |
| Containers | Docker | Container build and runtime tooling |
| Engineering disciplines | Software Systems Engineering, Systems Design, Distributed Systems, Concurrent Programming | Engineering knowledge domains, not programming languages or installable tools |
| Delivery discipline | DevOps Engineering | Engineering role/practice spanning build, delivery, infrastructure, and operations |
| Platform extension | ProcessMaker components and plugins | Product-specific extension/integration work; exact ProcessMaker version and SDK must be discovered |

### Current template coverage audit

The following is the state found on the audited `main` branch, not a claim about every historical branch or external project.

| Capability | Existing template evidence | Coverage assessment |
|---|---|---|
| React | `skills/react-frontend-engineering/` and `docs/frontend-engineering/*` | **Existing dedicated guidance**; reuse it rather than create another React skill |
| JavaScript | React/frontend guidance and general frontend roles | **Partial**; JavaScript is present through frontend guidance, but not a standalone language skill |
| PHP | Generic backend roles and PHP/Laravel references in routing documentation | **Partial**; no dedicated PHP engineering skill |
| Go | No dedicated Go skill or Go backend guide found | **Gap** |
| Yii2 and Phalcon | No framework-specific skills or implementation guides found | **Gap** |
| AngularJS | No dedicated legacy AngularJS maintenance guidance found | **Gap**; modern Angular guidance is not a substitute |
| RabbitMQ | No dedicated broker/messaging skill or operational guide found | **Gap** |
| Docker | Docker appears in the agentic-development capability probe and the DevOps role exists | **Partial**; tool discovery is not container-engineering guidance |
| Systems design | Solution Architect role, Architecture Learning Lab, and system-architecture documentation | **Partial**; reuse these owners and identify missing practical system-design guidance before adding another skill |
| Distributed systems | Mentioned in system-architecture and routing-domain documentation | **Partial**; no dedicated distributed-systems skill found |
| Concurrent programming | No dedicated concurrency skill or verification suite found | **Gap** |
| DevOps | Production Engineering has DevOps, infrastructure, and SRE roles plus delivery/operations policies | **Existing role coverage, partial skill coverage**; extend the role's capability mapping rather than creating a duplicate agent |
| ProcessMaker | No dedicated ProcessMaker plugin or integration guidance found | **Gap / optional specialization**; only implement after discovering the target product version, SDK, extension points, and licensing constraints |

Relevant existing owners include `packs/production-engineering/agents/backend-developer.md`, `backend-lead.md`, `devops-engineer.md`, and `solution-architect.md`; `packs/agentic-dev/capability-matrix.template.json`; `packs/architecture-learning-lab/`; `docs/model-skill-routing-architecture.md`; and the React skill. These are foundations to extend, not evidence that the missing technology-specific guidance already exists.

### Recommended reusable skill coverage

Do not create one permanent agent per language or tool. Keep agent roles (Backend Developer, Frontend Developer, DevOps Engineer, Solution Architect, Reviewer, Verifier) separate from technology capabilities. Existing role profiles should reference only the capability IDs needed for a task.

| Proposed capability skill or extension | Scope | Implementation direction |
|---|---|---|
| `go-backend-engineering` | Go language, modules, package boundaries, interfaces, error handling, context cancellation, HTTP/RPC services, testing, benchmarks, profiling, graceful shutdown | New focused skill |
| `php-backend-engineering` | PHP runtime/version, Composer, PSR conventions, autoloading, type discipline, security, database transactions, testing, deployment | New focused skill |
| Yii2 and Phalcon framework guides | Framework lifecycle, routing/controllers, dependency injection, services, ORM/query behavior, migrations, validation, authentication, testing, and version compatibility | Framework-specific sections or separately loadable add-ons under PHP guidance; do not conflate Yii2 and Phalcon APIs |
| `angularjs-maintenance` | AngularJS 1.x scopes/digest cycle, controllers/services/factories/directives, dependency injection, forms, routing, asynchronous updates, cleanup, tests, and incremental migration | New legacy-maintenance skill; do not silently modernize the application |
| `distributed-systems-engineering` | Failure domains, consistency, timeouts, retries, idempotency, ordering, backpressure, transaction boundaries, outbox/inbox, observability, and recovery | New cross-language engineering skill |
| `rabbitmq-messaging-engineering` | Exchanges, queues, bindings, routing keys, publisher confirms, acknowledgements, prefetch, retries, dead-letter queues, poison messages, consumer concurrency, ordering, and monitoring | New focused skill or a separately loadable module of distributed-systems guidance if the implementation remains small |
| `concurrent-programming` | Shared-state safety, synchronization, worker pools, cancellation, deadlocks, race detection, atomicity, bounded parallelism, and load testing | New cross-language skill; Go guidance should link to it rather than duplicate it |
| `docker-container-engineering` | Reproducible and multi-stage builds, image pinning, non-root execution, networking, volumes, Compose, health checks, signal handling, resource limits, image scanning, and safe runtime configuration | New focused skill that complements the existing DevOps role |
| Systems design / software systems engineering | Requirements and non-functional constraints, capacity, data ownership, architecture boundaries, failure analysis, security, observability, trade-offs, and ADRs | First extend the existing Solution Architect and Architecture Learning Lab guidance; create a standalone skill only if a demonstrated gap remains |
| DevOps engineering | CI/CD, build artifacts, environment configuration, infrastructure, deployment, monitoring, SLOs, runbooks, rollback, and incident feedback | Extend existing DevOps/SRE role and policy references; do not create another DevOps agent |
| ProcessMaker extension development | Plugin packaging, supported extension points, events/hooks, permissions, compatibility, upgrade behavior, and tests | Optional PHP-platform add-on only after inspecting the actual ProcessMaker version and official SDK/API |

The first implementation should prioritize the missing reusable skills (Go, PHP with Yii2/Phalcon coverage, AngularJS maintenance, distributed systems/RabbitMQ, concurrency, and Docker). ProcessMaker remains conditional on a real target project. Systems design and DevOps should reuse their existing role and policy owners.

### Engineering-depth and proficiency evidence

Do not assess engineering ability from a project label such as "fintech", "SaaS", "enterprise", or "AI-powered", nor from a technology keyword list, job title, degree, course certificate, or years claimed in isolation. A small CRUD application can be a valid exercise, but its marketing label does not establish financial-domain or distributed-systems complexity.

For engineering tasks and skill evaluations, inspect the actual work across these dimensions:

- **Domain complexity:** business invariants, state transitions, authorization rules, edge cases, and audit requirements.
- **Integration complexity:** API contracts, external systems, legacy behavior, data mapping, and failure boundaries.
- **Data correctness:** transactions, consistency, idempotency, migrations, concurrency conflicts, and recovery.
- **Operational behavior:** deployment, configuration, observability, capacity, incident handling, and rollback.
- **Quality:** meaningful tests, regression coverage, security, accessibility, performance, and maintainability.
- **Ownership:** requirements clarification, design trade-offs, implementation, debugging, maintenance, and independently verified outcomes.

A capability skill being present means that reusable guidance exists; it does not prove that an agent can execute it in a particular runtime or that a human has professional experience with it. Record skill availability, runtime/tool availability, project adoption, and demonstrated task evidence separately.

### Future implementation sequence

1. **Capability mapping:** add stable technology/capability identifiers and aliases to the existing skill and agent-routing contracts only where a consumer needs them. Keep `registry/skills.json` as the install index; do not create a competing skill registry or dependency inventory.
2. **Project evidence:** extend the discovery skill's file-evidence guidance for `go.mod`, `go.sum`, `composer.json`, `composer.lock`, AngularJS source/configuration, RabbitMQ topology/configuration, Dockerfiles/Compose files, and ProcessMaker plugin manifests or SDK references. Treat each as a detection hint, not proof of production use.
3. **Skill authoring:** add focused skills with version-aware read-first steps, architecture boundaries, common failure modes, security rules, testing/verification commands, migration guidance, and explicit anti-jobs.
4. **Agent routing:** map the existing Backend Developer, Frontend Developer, DevOps Engineer, and Solution Architect roles to task-relevant capabilities. Select skills independently from provider/model choice and load only the skills required by the task.
5. **Evaluation:** add sanitized fixtures and representative tasks for each capability. Test discovery precision, correct skill selection, version compatibility, security constraints, and actual verification evidence. Do not treat a successful JSON parse or skill installation as runtime proficiency.
6. **Adoption:** install only the skills required by a target project; keep project-specific facts in its Project Brain/repository and reusable guidance in this generic template.

### Future acceptance criteria

- [ ] The source screenshot's visible technologies and disciplines are represented without guessing hidden `+` entries.
- [ ] Every catalog item has a correct category (language, framework, tool, platform, or engineering discipline).
- [ ] Existing React, DevOps, architecture, Agent Intelligence, and skill-routing owners are reused.
- [ ] No technology is reported as installed, adopted, used, or verified without project evidence.
- [ ] Go, PHP/Yii2/Phalcon, AngularJS, RabbitMQ, distributed systems, concurrency, and Docker guidance is independently loadable when implemented.
- [ ] ProcessMaker guidance is gated on version-specific official documentation and a real target project.
- [ ] Skill selection is task-scoped, explainable, version-aware, and separate from model/provider routing.
- [ ] New skills have focused examples, safety boundaries, verification steps, and automated fixtures.
- [ ] CI validates skill registration and any new schemas/fixtures; runtime claims require real runtime evidence.
- [ ] No project source, personal resume, private Brain content, credentials, or account data is added to the public template.

**Current status:** this PR adds the discovery procedure and documents the coverage gaps and future implementation contract. The technology-specific skills listed above are proposed, not implemented or runtime-verified by this documentation change.


## Detailed backend profile: Node.js, TypeScript, and NestJS

This is the first detailed backend profile in the catalog. It is a reusable starting point, not a mandatory stack and not evidence that a target project has adopted these tools. The Production Engineering pack contains an installable [NestJS backend guide](../../packs/production-engineering/guides/nestjs-backend-engineering.md) and [backend stack profile template](../../packs/production-engineering/templates/backend-stack-profile.md).

### Language and framework

| Concern | Candidate / preferred baseline | Evidence and adoption rule |
|---|---|---|
| Language | TypeScript | Inspect `tsconfig`, source, compiler version, module system, and strictness. |
| Runtime | Node.js Active LTS or Maintenance LTS | Record exact version from `.nvmrc`, `.node-version`, `engines`, CI, and Docker. At the 2026-12-03 snapshot, Node 26, 24, and 22 are LTS; Node 27 is Alpha. Recheck the official release schedule before each baseline. |
| Framework | NestJS | Record installed major/minor and adapter. Use official, version-matched docs and Agent Skills. |
| HTTP adapter | Existing Express or Fastify adapter | Do not switch for theoretical performance; verify plugin compatibility and measure first. |
| API contract | REST + OpenAPI where suitable | Preserve existing endpoint/error contracts; GraphQL, gRPC, and event transports require a concrete use case. |
| Validation | Nest `ValidationPipe` with class-validator, or a Standard Schema-compatible pipe such as Zod | Choose one consistent runtime validation source per boundary. |

### Persistence and data movement

| Concern | Candidate / preferred baseline | Guardrail |
|---|---|---|
| Relational database | PostgreSQL | Durable source of truth for users, catalog, orders, payments, and inventory. |
| Query layer | Drizzle ORM with `pg` / node-postgres | Keep ORM access in infrastructure adapters; inspect transactions and SQL behavior for installed versions. |
| Migration owner | `node-pg-migrate` for the example profile | Use one migration system per schema. Drizzle Kit migrations are an alternative, not a second owner. |
| Migration execution | One deployment migration job before application replicas | Do not let every replica run migrations on bootstrap. Tool locking is an additional safeguard, not deployment ordering. |
| Cache / ephemeral state | Redis | Cache, session state, distributed throttling, and queues where justified; never the only durable source for orders or payments. |

### Security and service communication

| Concern | Candidate / preferred baseline | Guardrail |
|---|---|---|
| Authentication | JWT access tokens plus refresh-token rotation, or secure server-side sessions | Choose cookie vs bearer semantics deliberately; apply CSRF controls to cookie-authenticated flows. |
| Authorization | Nest guards and explicit RBAC/policy checks | Enforce server-side; do not trust frontend roles. |
| Password hashing | Argon2id for new systems where supported; bcrypt for compatibility/existing policy | Use a maintained password-hashing library and appropriate work factor. |
| Rate limiting | `@nestjs/throttler` plus compatible Redis storage for multiple replicas | Built-in storage is in-memory. Ensure user tracking runs after auth and configure trusted proxies deliberately. |
| Internal RPC | Nest gRPC with protobuf contracts when services are independently deployed | Optional; use deadlines, idempotency for side effects, TLS, and mTLS where required. |
| Secret handling | Runtime secret manager / mounted secrets | Never bake private keys, certificates, JWT secrets, DB URLs, or Sentry DSNs into images or source. |

### Observability and operations

| Concern | Candidate / preferred baseline | Guardrail |
|---|---|---|
| Application logging | Nest built-in structured logger; Winston only when extra transports/formatting are needed | If Winston is selected, adapt it through Nest's `LoggerService`; avoid competing logger implementations. |
| Error/performance tracking | `@sentry/nestjs` | Sentry is not a replacement for structured logs or Prometheus metrics. Redact sensitive data. |
| Metrics | Prometheus Node client | The current upstream client is published as `@prometheus-io/client` (formerly `prom-client`) at this snapshot; verify package and compatibility before install. Keep labels low-cardinality. |
| Tracing | OpenTelemetry where distributed tracing is useful | Propagate context across HTTP, gRPC, and async messages. |
| Health | `@nestjs/terminus` | Separate liveness (process only) from readiness (critical dependencies). |
| Dashboard | Grafana if Prometheus needs dashboards | Optional; docs or a metrics endpoint do not prove monitoring is deployed. |
| Containers | Multi-stage Docker, non-root runtime, pinned LTS base | Test native modules before selecting Alpine; use a compatible minimal base if musl is a problem. |
| CI | GitHub Actions or existing CI | Run lint, typecheck, tests, migration checks, security checks, and Docker build. A workflow config is not proof that a pass occurred. |

### Testing profile

- Unit tests for domain rules and use cases.
- Nest testing-module tests for DI, guards, interceptors, and providers.
- HTTP E2E tests with Supertest.
- Integration tests against real PostgreSQL and Redis instances, not only mocks.
- Migration tests from an empty database and the previous supported schema.
- Concurrency tests for inventory reservations, checkout, idempotency, and payment webhooks.
- Contract tests for OpenAPI and gRPC contracts where present.
- Record actual commands, versions, and exit codes.

### Commerce domain reference

For a general-purpose shopping backend:

- Catalog: products, variants, categories, attributes, media, and authoritative prices.
- Product types: physical, digital, and service; subscriptions/bundles can be later extensions.
- Inventory: track only where required; reserve stock transactionally to prevent overselling.
- Cart: store product/variant identity and quantity; recalculate authoritative prices server-side at checkout.
- Orders: snapshot product name/SKU, unit price, quantity, discounts, tax, and address.
- Payments: provider abstraction, idempotency keys, signed webhook verification, and duplicate-event handling.
- Fulfillment: shipping, digital entitlement/download, or service scheduling.

Do not turn each domain module into a microservice by default. Start with a modular NestJS application and extract only for independent deployment, scaling, security, or team ownership needs.

### Official NestJS Agent Skills

NestJS maintains official Agent Skills for project setup, features, authentication, data, testing, and production. Use them for current APIs and known pitfalls rather than copying their recipes into this repository.

- Repository: [nestjs/agent-skills](https://github.com/nestjs/agent-skills)
- Existing project install: `npx @nestjs/skills@latest add --agent all`
- Skill areas: `nestjs`, `nestjs-feature`, `nestjs-auth`, `nestjs-data`, `nestjs-testing`, `nestjs-production`

The upstream skills are external and version-sensitive. Review compatibility, license, provider support, and file changes before installation. This repository's technology-stack-discovery skill remains the provider-neutral discovery and selection layer.

### Authoritative references

- [Node.js release schedule](https://nodejs.org/en/about/previous-releases)
- [NestJS documentation](https://docs.nestjs.com/)
- [NestJS Agent Skills](https://github.com/nestjs/agent-skills)
- [NestJS validation](https://docs.nestjs.com/techniques/validation)
- [NestJS rate limiting](https://docs.nestjs.com/security/rate-limiting)
- [NestJS gRPC](https://docs.nestjs.com/microservices/grpc)
- [NestJS logging](https://docs.nestjs.com/techniques/logger)
- [NestJS Sentry recipe](https://docs.nestjs.com/recipes/sentry)
- [NestJS Terminus](https://docs.nestjs.com/recipes/terminus)
- [Drizzle PostgreSQL](https://orm.drizzle.team/docs/get-started-postgresql)
- [Drizzle migrations](https://orm.drizzle.team/docs/migrations)
- [node-pg-migrate CLI and locking](https://salsita.github.io/node-pg-migrate/cli)
- [Prometheus Node.js client](https://github.com/prometheus/client_js)
- [Docker multi-stage builds](https://docs.docker.com/build/building/multi-stage)

## Important distinctions

- **Language vs runtime:** JavaScript and TypeScript are languages; Node.js and Bun are runtimes. HTML and CSS are web platform languages/technologies, not JavaScript frameworks.
- **Framework vs rendering mode:** Next.js is a framework; SSR, SSG, ISR, and CSR describe rendering/data-delivery strategies.
- **Library vs platform:** React is a UI library; React Native targets native mobile application runtimes; Expo is a platform/toolchain around React Native.
- **API style vs transport:** REST, GraphQL, and tRPC describe API approaches; WebSocket and SSE describe communication mechanisms.
- **Tool vs practice:** Jest, Playwright, and Selenium are tools; unit testing, E2E testing, and TDD are practices or test levels.
- **Performance workload distinction:** concurrency, virtual users, arrival rate, and requests per second are different controls. A benchmark tool is not interchangeable with a realistic user-journey load-testing framework.
- **Capability vs adoption:** A developer/agent may understand a concept without having used the associated product, and a project may declare a tool without using it.

## Quality and safety gates

Before changing a technology stack:

- [ ] Existing framework, language, runtime, and package-manager versions were identified.
- [ ] Direct and transitive dependencies were distinguished.
- [ ] Current project conventions and ADRs were reviewed.
- [ ] Official documentation and compatibility were checked for the installed version.
- [ ] A concrete need and alternatives were documented.
- [ ] Security, accessibility, licensing, maintenance, and supply-chain risks were considered.
- [ ] Bundle/runtime/performance impact was considered where relevant.
- [ ] Migration, tests, rollback, and owner approval are defined.
- [ ] No unsupported technology is represented as already adopted or verified.

## Agent implementation contract

When asked to implement work involving one of these technologies, the agent must:

1. Return a short evidence-based stack inventory relevant to the task.
2. State which technology guidance/skill applies and why.
3. Identify missing or conflicting project evidence before making assumptions.
4. Follow the existing stack and project instructions by default.
5. Propose a design and acceptance criteria before significant changes.
6. Implement incrementally within the approved file scope.
7. Run the project's actual lint, type-check, test, build, and runtime checks as applicable.
8. Record exact commands, exit codes, versions, and limitations.
9. Request independent review and human approval for consequential changes.
10. Update the project's own documentation when its architecture or technology adoption changes.

The agent must not claim a technology is supported, installed, adopted, tested, or production-ready unless the corresponding evidence exists.

## Future extension

A future machine-readable registry may normalize technology identifiers, aliases, categories, framework/runtime compatibility, skill references, and validation profiles. Add it only when an actual consumer needs structured selection. Do not introduce a second dependency inventory: the target repository's manifests and lockfiles remain authoritative.


## Implementation playbooks

This catalog remains the canonical source for technology discovery, evidence states and project-adoption decisions. For approved implementation work across the catalogued languages and platforms, use the separate [Polyglot Application Engineering skill](../../skills/polyglot-application-engineering/SKILL.md).

The skill adds actionable, selectively loaded guidance for Go, PHP/Laravel/Yii2/Phalcon, React/Next.js/AngularJS, RabbitMQ, concurrency, distributed systems, Docker, DevOps and ProcessMaker. Its bundled capability matrix provides discovery evidence, engineering concerns, version-sensitive cautions and candidate verification approaches.

Use the two layers together:

1. Technology Stack Discovery identifies what the target repository actually declares, uses, configures and verifies.
2. Polyglot Application Engineering provides the implementation guidance for the relevant, approved task.
3. The target repository remains authoritative for versions, scripts, architecture and production adoption.

This separation avoids duplicating the evidence model and prevents a catalog entry from being mistaken for an installed or verified capability.
