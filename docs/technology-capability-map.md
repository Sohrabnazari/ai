# Engineering technology and skill coverage map

**Purpose:** current routing index for reusable engineering skills and technology guidance in this repository. It distinguishes documentation, runnable examples, installable skills, and production-ready templates. This is not a claim that every technology is installed or runtime-verified in a target application.

## Evidence model

Use the following independent evidence states:

| State | Meaning |
|---|---|
| `detected` | Relevant file, runtime, or configuration was found |
| `declared` | Dependency/tool appears in a manifest or configuration |
| `used` | Source code imports or invokes it |
| `configured` | Build, test, lint, CI, or runtime configuration uses it |
| `tested` | A relevant check actually ran successfully |
| `runtime-verified` | Behavior was exercised in the target environment |
| `documented` | Reusable guidance exists in this repository |
| `candidate` | Plausible option, not adopted or verified |
| `unknown` | Evidence is insufficient |

A skill being registered proves that reusable instructions are available. It does not prove that the target project has the technology installed, that an agent can execute it, or that a generated application is production-ready.

## Canonical skill ownership

| Skill | Owns | Use when |
|---|---|---|
| `application-platform-architecture` | Product archetype selection, capability composition, bounded contexts, deployment boundaries and implementation planning | New product, broad idea inventory, reusable backend/BaaS, architecture planning |
| `technology-stack-discovery` | Repository stack inspection and evidence classification | Before technology selection, migrations, onboarding or compatibility review |
| `polyglot-application-engineering` | Go, PHP, JavaScript/TypeScript, legacy frameworks, RabbitMQ, concurrency, distributed systems, Docker and DevOps playbooks | Cross-stack implementation or systems work |
| `backend-stack-engineering` | TypeScript service stack and backend implementation routing | Relevant TypeScript/Node backend work |
| `hono-bun-microservices` | Hono/Bun service architecture, RPC, PostgreSQL, Redis, TLS, containers and observability | Hono/Bun stack is detected or approved |
| `authentication-authorization-engineering` | Identity, OAuth/OIDC, JWT/opaque tokens, sessions, refresh lifecycle and authorization models | Authentication, authorization or service identity work |
| `nestjs-bullmq-background-processing` | NestJS/BullMQ producers, workers, job contracts and failure handling | NestJS background jobs or batch processing |
| `laravel-database-performance` | Laravel database performance and query guidance | Laravel database profiling/optimization |
| `subscription-orchestration` | Subscription lifecycle and entitlements | SaaS billing/subscription workflows |
| `react-frontend-engineering` | React/TypeScript frontend, optional Next.js/Nx adapters and frontend quality | React/Next.js UI or frontend architecture |
| `realtime-frontend-engineering` | Browser SSE/EventSource and frontend connection ownership | SSE-driven browser updates |
| `performance-engineering` | Workload design, load testing and evidence-based performance analysis | Capacity, latency, throughput or load testing |
| `media-production` | Media workflow, FFmpeg and media evidence | Media inspection/processing |
| `architecture-learning-lab` | Architecture education and comparable reference implementations | Learn/compare architecture styles or safely refactor legacy examples |
| `review-loop` | Independent review, verification evidence and completion gates | Any implementation requiring review and proof |

Production Engineering remains the owner of reusable backend, QA, security, DevOps, SRE, architecture and release roles. Do not create one permanent agent or one skill per language or library.

## Language and framework coverage

| Language / framework | Repository support | What this does not prove |
|---|---|---|
| JavaScript / TypeScript / Node.js | React frontend skill; backend-stack guidance; Fastify/TypeScript Architecture Learning Lab reference; NestJS and Hono/Bun specialist guidance | No single universal backend starter or every-runtime compatibility |
| Bun / Hono | Registered `hono-bun-microservices` skill and Production Engineering reference | Not proof that every Node package, gRPC library or Alpine image works under Bun |
| NestJS | NestJS backend guidance and `nestjs-bullmq-background-processing` skill | Not a generated, tested NestJS project template |
| React / Next.js / Nx | Registered React skill with Next.js/Nx adapters and technology-profile template | Not proof that a particular target repository uses the same versions or plugins |
| PHP / Laravel / Yii2 / Phalcon | Polyglot playbooks; Laravel database performance skill | Not a production-ready PHP/Laravel starter or proof of compatibility across framework generations |
| Go | Polyglot engineering playbook | Not a Go service generator or verified deployment profile |
| AngularJS 1.x | Legacy maintenance guidance in polyglot capability | Not modern Angular support; migrations require explicit approval |
| Python | Registered `python-engineering` skill with FastAPI/Starlette, Django/DRF, Flask, packaging, typing, async, persistence, jobs, testing, security and deployment guidance | Skill guidance is reusable; no universal Python service starter or target-runtime verification is implied |
| Java (JVM) | Dedicated `java-engineering` skill with Maven/Gradle, Spring Boot, concurrency/virtual threads, JPA/Hibernate, testing, security and deployment guidance; also registered in backend/fullstack action tags | Guidance is reusable, but no universal Java starter or target-runtime verification is implied |
| Kotlin, C#/.NET, Rust, Ruby, Elixir | Candidate vocabulary only unless a target project supplies evidence | No dedicated reusable implementation profile is claimed |

For detailed libraries, package managers, build tools, testing tools and frontend technologies, use [the technology capability catalog](frontend-engineering/technology-capability-catalog.md). For application-service support and maturity, use [the application technology support matrix](application-technology-support-matrix.md).

## Infrastructure, integration and engineering disciplines

| Area | Reusable guidance | Limit |
|---|---|---|
| PostgreSQL / migrations | Architecture Lab reference, Hono/Bun and backend stack guidance | No universal database adapter or service starter |
| Redis | Cache/session/rate-limit/queue guidance in backend skills | Redis is optional; it is not the source of truth for durable business records |
| RabbitMQ / AMQP | Polyglot capability matrix: acknowledgements, retries, DLX, idempotency, outbox/inbox | No broker runtime deployed by the skill |
| gRPC / Protobuf | Hono/Bun and backend stack guidance | Verify target runtime/library compatibility and contracts |
| Docker / Compose / DevOps | Production Engineering and polyglot playbooks | Guidance is not proof of a production image/deployment |
| CI/CD / observability | Production Engineering policies; Prometheus/OpenTelemetry guidance in stack references | Must be verified in the target repository and environment |
| Identity/security | Authentication and authorization skill; shared security policies | No authentication service or security certification is implied |
| Billing/subscriptions | Subscription orchestration skill and capability catalog | No payment gateway or billing runtime is implemented by the skill |
| Real-time | SSE/EventSource frontend skill; relevant backend stack references | No universal WebSocket/chat platform or durable event bus is provided |
| Performance | Performance engineering skill and load-testing guide | Tools are not installed and benchmarks are not run automatically |
| Media | Media Production skill and Node/FFmpeg/Docker execution specification | No FFmpeg runtime is installed by the documentation |

## Application-domain capability coverage

The [application capability catalog](application-capability-catalog.md) is the canonical domain taxonomy. It documents reusable modules for identity, tenancy, billing, commerce, content, communication, real-time collaboration, booking, community, discovery, media, productivity, marketplaces, workforce, finance, integration and platform operations.

These are **documented capability boundaries**, not implemented services. The repository does not yet provide a complete reusable runtime for authentication, payments, CMS, chat, booking, e-commerce, forum, marketplace or other listed application archetypes.

## Agent routing procedure

1. Load `application-platform-architecture` for product-to-capability composition and architecture planning.
2. Load `technology-stack-discovery` to inspect the actual target repository.
3. Select only relevant specialist skills from the ownership table above.
4. Verify exact versions, package manager, runtime, tests, CI and deployment configuration.
5. If no specialist skill exists, use Production Engineering roles and official version-matched documentation; record the gap rather than inventing framework behavior.
6. Keep project-specific profiles, ADRs, endpoints, source and secrets in the owning application repository or its registered Project Brain.
7. Require human approval for consequential architecture, data, payment/security, permissions and deployment decisions.
8. Require independent review and actual test evidence before claiming completion.

## Benefits for AI-native engineering
**Audit snapshot:** 2026-12-04, based on the current repository contents on `main`. This is template capability evidence, not proof that a technology is installed in a particular application or that every documented workflow has passed a live runtime test.
| Area | Technologies to recognize | Current reusable support | Coverage boundary |
|---|---|---|---|
| Languages and runtimes | JavaScript, TypeScript, Node.js, Bun, PHP, Go, Python, Java/JVM, C#/.NET, Swift/iOS, Dart/Flutter | `technology-stack-discovery`, `polyglot-application-engineering`, `python-engineering`, `java-engineering`, `csharp-engineering`, `mobile-engineering`, `react-frontend-engineering`, `backend-stack-engineering` | Python, Java, C# and Swift/Flutter have dedicated reusable skills; Go/PHP/JS/TS have cross-stack playbooks. Kotlin and Rust do not. Skill availability does not prove target runtime verification. The maturity record is [`registry/language-support-matrix.json`](../registry/language-support-matrix.json). |
| Frontend | React, Next.js, Nx, AngularJS, modern Angular, Vue, Svelte, React Native/Expo | `react-frontend-engineering`, technology profile/catalog, polyglot guidance for legacy AngularJS | React/Next/Nx have the strongest dedicated guidance. AngularJS is legacy-specific; modern Angular and other frameworks are recognized, not equivalent specialist coverage. |
| Node.js backend | NestJS, Hono, Express, Bun | NestJS production-engineering guide, `hono-bun-microservices`, `backend-stack-engineering`, `nestjs-bullmq-background-processing` | NestJS has a detailed guide and official skill discovery path; Hono/Bun has a dedicated skill. Do not treat framework discovery as proof of runtime compatibility. |
| PHP backend | PHP, Laravel, Yii2, Phalcon | `polyglot-application-engineering`, `laravel-database-performance`, authentication/authorization skill, production-engineering backend guidance | Cross-stack PHP/framework guidance exists. Laravel database performance is specialized; a complete Laravel application profile is still a potential future specialization. |
| Systems engineering | System design, concurrency, distributed systems, modular monoliths, microservices, API contracts | `polyglot-application-engineering`, Architecture Learning Lab, Production Engineering roles and guides | Reuse existing architecture and specialist roles. Do not create a microservice or permanent agent per technology by default. |
| Messaging and jobs | RabbitMQ/AMQP, BullMQ, Redis-backed jobs | `polyglot-application-engineering`, `nestjs-bullmq-background-processing`, backend profiles | RabbitMQ has cross-stack operational guidance; BullMQ has a dedicated NestJS skill. Broker semantics and idempotency must be tested. |
| Data stores | PostgreSQL, MySQL, Redis | `backend-stack-engineering`, NestJS guide, Hono/Bun blueprint, Laravel database performance | Technology recognition and stack profiles exist; no universal database-specific skill is required for every project. |
| Frontend libraries | TanStack Query, Axios, Zod, Ant Design, MUI, Mantine, Tailwind, styled-components, DnD Kit, i18next, Storybook | `react-frontend-engineering` and the technology capability catalog | Reuse the owning framework skill and project profile; do not create one skill per library. |
| Real-time communication | SSE, EventSource, BroadcastChannel, SharedWorker, WebSockets | `realtime-frontend-engineering` | SSE/EventSource and cross-tab design have dedicated guidance. WebSocket is recognized in the catalog; use a separate transport-specific skill only when justified. |
| Testing and quality | Jest, React Testing Library, Playwright, Selenium, Storybook, static analysis, accessibility | React skill, Production Engineering quality gates, review-loop pack | Use the target repository's configured test commands. Tool presence is not proof of configured or passing tests. |
| Performance testing | k6, wrk, Autocannon; load, stress, spike, soak and capacity testing | `performance-engineering` and its load-testing guide | Reusable cross-language playbook exists. It does not install tools, authorize production traffic, or guarantee throughput. |
| Delivery and operations | Docker, Compose, Linux, CI/CD, DevOps, observability, rollback | Production Engineering pack, `devops-engineering` and `polyglot-application-engineering` | Reuse existing operational roles and delivery contracts; no infrastructure is installed or applied merely because the catalog lists it. |
| Media engineering | Node.js, FFmpeg/ffprobe, Docker, H.264 and image/frame outputs such as PNG; CUDA/PowerShell host considerations | `media-production` skill/pack and Node.js + FFmpeg execution/frame-extraction guidance | FFmpeg workflows are documented. CUDA and PowerShell are environment-specific options, not mandatory dependencies or standalone skills. Verify codecs, image support, driver/runtime and licensing on the actual host. |
| Workflow platforms | ProcessMaker | `polyglot-application-engineering` | Generic version-sensitive integration guidance exists; a dedicated plugin skill requires a concrete ProcessMaker generation, edition and verified extension SDK. |
The full technology vocabulary and evidence model remain in [the canonical technology capability catalog](frontend-engineering/technology-capability-catalog.md). This map explains which reusable engineering skills own implementation guidance after discovery.
## Existing reusable capabilities and specialization gaps
### Canonical skill and pack ownership
| Existing capability | Owns | Reuse rule |
| `technology-stack-discovery` | Repository inspection, technology evidence classification, version discovery and skill selection | Run before technology selection, framework upgrades or cross-stack implementation planning. |
| `polyglot-application-engineering` | Go, PHP, JavaScript/TypeScript, AngularJS, Laravel/Yii2/Phalcon, RabbitMQ, systems design, concurrency, distributed systems, Docker/DevOps and ProcessMaker guidance | Load only the relevant reference sections after stack discovery; do not turn it into a mandate to adopt every technology. |
| `python-engineering` | Python packaging, typing, FastAPI/Starlette, Django/DRF, Flask, async, persistence, jobs, testing, security and deployment | Load after technology discovery for approved Python changes; follow the target's interpreter, package manager and configured checks. |
| `java-engineering` | JVM services, Maven/Gradle, Spring Boot, concurrency/virtual threads, JPA/Hibernate, testing, security and deployment | Load after technology discovery for approved Java changes; follow the configured JDK/build wrapper and target checks. |
| `csharp-engineering` | C#/.NET services and libraries, SDK-style builds, ASP.NET Core, EF Core, async, testing, security and deployment | Load after technology discovery for approved .NET changes. Unity, Xamarin and MAUI are out of scope. |
| `mobile-engineering` | Swift/iOS and Dart/Flutter application changes | Load after technology discovery. Android/Kotlin and Rust are out of scope. |
| `data-ml-engineering` | Pipelines, notebook-to-production boundaries, evaluation, reproducibility and data privacy | Load for approved data or model work. Do not read production personal data or retrain without approval. |
| `devops-engineering` | CI/CD, containers, infrastructure as code, observability, release, rollback and secrets handling | Load for approved delivery changes. Produce a plan or dry run before any apply or deploy. |
| `react-frontend-engineering` | React/TypeScript architecture, Next.js/Nx adapters, state/data access, accessibility, performance and frontend verification | Canonical frontend implementation skill; extend it rather than creating duplicate React/Next/Nx skills. |
| `backend-stack-engineering` | Bun/Node.js, Hono, PostgreSQL, Drizzle, Redis, Docker and backend/frontend boundaries | Use for the documented TypeScript backend profile; verify exact runtime compatibility. |
| NestJS production-engineering guide | NestJS modular backend architecture, PostgreSQL, migrations, Redis, auth, gRPC, observability, Docker and testing | Detailed implementation guide; not a claim that every optional dependency is installed. |
| `nestjs-bullmq-background-processing` | NestJS queues, BullMQ, Redis, retries, idempotency and batch processing | Load only when the target uses or has approved BullMQ. |
| `laravel-database-performance` | Laravel/Eloquent schema, migrations, indexes and query-plan-based optimization | Specialized database capability; it is not a complete Laravel application architecture skill. |
| `authentication-authorization-engineering` | Authentication, sessions, OAuth/OIDC, tokens and authorization models | Cross-stack security guidance; adapt to the target framework and identity boundary. |
| `realtime-frontend-engineering` | SSE/EventSource, React connection ownership, BroadcastChannel and SharedWorker decisions | Load for server-pushed frontend updates and cross-tab distribution. |
| `performance-engineering` | Workload design, k6/wrk/Autocannon, result validity and backend bottleneck analysis | Use for measurable performance work; require authorization and bounded load. |
| `media-production` | Media workflow, tool selection, Node.js/FFmpeg execution profile and media verification | Use for media production; external tools remain optional and require preflight. |
| Production Engineering pack | Backend, DevOps, SRE, QA, security, architecture, release and operations roles/guides | Reuse the existing specialist roles; do not create one permanent agent per language. |
| `agent-skills-catalog` pack | Skill/plugin inventory and read-only install planning | Use its planner and approval workflow; a printed install plan does not install anything. |
The cross-stack capability additions in PR #220 supersede the earlier narrower polyglot proposal in PR #217, which was closed unmerged. PR #201 and subsequent stack/skill additions supply the discovery and specialist layers. The current skill registry is `registry/skills.json`; do not create a parallel registry.
### Intentional specialization gaps
The template can recognize more technologies than it has deep, dedicated implementation skills for. Keep these distinctions explicit:
- **Laravel full-stack/application engineering:** cross-stack PHP guidance and a Laravel database-performance skill exist. A complete Laravel profile (routing, Eloquent, queues, authorization, events, API conventions, testing, deployment and upgrades) remains a candidate only when a concrete Laravel target and version baseline are available.
- **Go application engineering:** Go language, concurrency and distributed-systems guidance exists in the polyglot skill. A deeper Go service profile is optional future work, justified by a real Go repository or recurring task evidence.
- **AngularJS:** legacy AngularJS 1.x maintenance guidance is present in the polyglot capability. Do not confuse it with modern Angular. A migration/maintenance playbook is optional if a real AngularJS target requires it.
- **ProcessMaker:** version-sensitive integration guidance exists; a dedicated plugin skill is deferred until product generation, edition, SDK, extension lifecycle and licensing are verified.
- **Python application engineering:** a registered `python-engineering` skill and capability matrix now cover common service, library, CLI and data/ML-adjacent workflows. This is reusable guidance, not a universal starter or proof of target runtime compatibility.
- **Java:** a registered `java-engineering` skill covers common JVM service workflows. It is guidance, not a universal starter.
- **C# / .NET:** a registered `csharp-engineering` skill covers service and library work. Unity, Xamarin and MAUI remain out of scope.
- **Swift / iOS and Dart / Flutter:** a registered `mobile-engineering` skill covers those two stacks. Android/Kotlin and Rust remain out of scope.
- **Still candidates:** Kotlin, Scala, Rust, Ruby, Elixir and other ecosystems stay candidate vocabulary until a maintained skill and validation evidence exist. The canonical maturity list is [`registry/language-support-matrix.json`](../registry/language-support-matrix.json).
- **Database-specific specialization:** PostgreSQL, MySQL and Redis are recognized in backend profiles. Add a dedicated database skill only for a demonstrated workload or operational gap.
- **Other frontend frameworks and libraries:** Vue, modern Angular, Svelte, React Native/Expo and individual libraries are catalogued for discovery; this is not equivalent to a maintained framework-specific skill.
A gap is not a reason to install a new dependency or create a skill automatically. Use the existing Production Engineering roles and version-matched official documentation until a repeatable, evidence-backed specialization need exists.

- Product ideas are translated into reusable capabilities instead of duplicated applications.
- Skill routing follows repository evidence and explicit ownership rather than broad keyword matching.
- Agents reuse specialist playbooks while avoiding overlapping registries, skills and permanent agent roles.
- Language/framework support is reported honestly: documented guidance is distinct from runnable templates and runtime verification.
- Architecture plans become executable through bounded phases, file ownership, dependencies, acceptance criteria and rollback.
- Human oversight and independent verification remain part of the lifecycle.

## Maintenance rule

Update this map whenever a skill or capability is added, renamed, deprecated or materially expanded. Reconcile merged PRs against `main`; never leave a merged PR labelled pending or describe a registered skill as an unavailable capability. Keep detailed technology inventories in their canonical catalog and link to them rather than copying them here.
## Benefits for AI-native software engineering

- **More accurate skill routing:** agents select guidance from the real stack instead of guessing from job titles or old conversations.
- **Lower hallucination risk:** declared, observed and runtime-verified capabilities are separate evidence states.
- **Version-aware implementation:** agents inspect installed framework versions and use matching documentation before applying version-sensitive APIs.
- **Consistent quality gates:** tests, lint, type-check, build and E2E commands come from the target repository rather than generic assumptions.
- **Safer parallel work:** Nx project boundaries and explicit file ownership help agents avoid overlapping changes.
- **Reusable knowledge without project leakage:** generic standards stay in this repository while project-specific profiles remain with their owning projects.
- **Better maintenance:** framework adapters extend existing skills instead of creating one overlapping skill per library.

## Future implementation sequence

Prioritize capability validation and reuse before expanding the skill count.

1. **Validate distribution:** in a disposable fixture, verify the registered skill catalog and Skills CLI installation paths for the intended agents (Claude Code, Codex, Cursor, Gemini CLI and Grok). Record exact CLI version, generated paths, symlink/copy behavior, update behavior and uninstall/rollback. Do not install into a user's real Brain or project without explicit approval.
2. **Pilot technology discovery:** run the discovery skill against one bounded, non-production repository. Compare its inventory against manifests, source imports, CI and a human-reviewed stack profile. Track false positives, missed technologies and context overhead.
3. **Validate skill routing:** test representative React/Next/Nx, NestJS/BullMQ, Hono/Bun, PHP/Laravel, Go, Python, Java, SSE and performance tasks. Confirm that only the relevant skill is loaded and that commands match each target's actual toolchain.
4. **Consider Laravel specialization:** only if a real Laravel repository demonstrates gaps beyond the current PHP/polyglot and database-performance guidance. Inspect Laravel/PHP versions, Composer, database, queues, auth, API style, tests and deployment before designing it.
5. **Consider Go specialization:** only if a real Go service or repeated Go implementation tasks justify a profile beyond the current language/concurrency guidance.
6. **Consider AngularJS or ProcessMaker specialization:** only with a real target, exact version/edition, extension points and executable test environment.
7. **Validate existing Python/Java profiles:** add representative routing/evaluation fixtures for the registered skills before considering deeper specialization. Consider other-language profiles only when recurring application work and maintainable verification fixtures justify them.
8. **Promote learnings:** convert repeated, independently verified project patterns into generic skills after removing application-specific code, business rules, endpoints, credentials and private data.

### Installation policy

- The repository's `skills/` directory and `registry/skills.json` are the canonical reusable sources. They are already present in the template; do not copy them into a second in-repository skills tree.
- The Skills CLI installs selected skills for an agent in a target project or supported user scope. Use the [agent skills catalog](../packs/agent-skills-catalog/README.md) and its read-only planner first.
- Install only skills relevant to the target stack and task. Do not install every language/framework skill by default.
- Pack installation via `python3 installer/manage.py` is separate from Skills CLI installation. Do not confuse a skill with a pack or duplicate the same content in both.
- The install planner does not execute commands. Review each proposed command, permissions/hooks and destination; require owner approval before applying it.
- A skill being present in this public repository does not mean it is installed in the user's local `Brain/AI`, IDE, or global agent profile.

**Implementation boundary:** this sequence describes future validation and optional specialization work. It does not claim that cross-agent installation, live language-server support, IDE integration or application runtime testing has been completed.

## Additional frontend platform coverage

The following library families should be recognized by the reusable React/Next.js/Nx guidance. They are examples from a supplied enterprise frontend dependency inventory, not mandatory defaults for every project and not proof of source usage or runtime correctness.

| Concern | Technologies to recognize | Agent implementation guidance |
|---|---|---|
| React and Next.js integration | React, React DOM, Next.js, @ant-design/nextjs-registry, React-version compatibility patches | Inspect installed React/Next.js majors, rendering mode, hydration behavior and framework integration before changing providers or registries. |
| Nx workspace plugins | Nx, @nx/next, @nx/react, @nx/js, @nx/web, @nx/jest, @nx/playwright, @nx/storybook, @nx/eslint | Inspect the complete Nx plugin version matrix, workspace graph, executors and targets. Mixed plugin majors/minors are a compatibility signal to investigate, not automatic proof of a defect. |
| Component system and styling | Ant Design, styled-components, Stylis, stylis-plugin-rtl, normalize.css, Ant Design theme configuration | Preserve the existing design system, SSR integration, theme tokens and RTL behavior. Avoid adding a second component or styling system for isolated features. |
| Server-state and HTTP | TanStack Query, Axios, React Query Devtools | Keep API transport, query keys, invalidation, cancellation, retries, pagination and error mapping consistent. Do not create parallel caches or API clients without a clear boundary. |
| Client state | React Context, reducers, use-immer | Use Context for scoped dependency/state sharing and immutable updates where justified. Do not assume Redux or introduce another global store by default. |
| Forms and runtime validation | Ant Design Forms, Zod, antd-zod | Keep schema validation aligned with form behavior, API contracts and domain invariants. Test invalid, boundary and edit-mode states. |
| Drag and drop | @dnd-kit/core, @dnd-kit/sortable, @dnd-kit/modifiers, @dnd-kit/utilities, @dnd-kit/accessibility | Validate keyboard interaction, screen-reader announcements, collision behavior, touch/pointer behavior and stable ordering; pointer-only drag tests are insufficient. |
| Localization, dates and formatting | i18next, react-i18next, Day.js, Jalali Day.js plugin, react-number-format | Preserve locale keys, Persian/English behavior, Jalali calendar semantics, timezone boundaries and currency/number formatting at UI and API boundaries. |
| Visualization and media | Recharts, Lottie React, Sharp | Keep chart data transformations testable; use Sharp in the appropriate server/build environment and verify supported image formats and deployment constraints. |
| Security-sensitive utilities | JOSE, CryptoJS, react-secure-storage | Inspect actual cryptographic and token flows. Prefer maintained, platform-appropriate primitives; never treat client-side storage or encryption as a substitute for server-side authorization and key management. |
| Request context | request-ip | Use only in the correct server-side boundary; configure trusted proxies explicitly and do not treat arbitrary forwarded headers as authenticated identity. |
| API documentation | Redoc | Treat generated API documentation as a view of the authoritative OpenAPI contract; validate that the contract matches actual backend behavior. |
| Component development and visual review | Storybook, Storybook test runner, Chromatic | Use stories for meaningful component states and visual regression where configured. A Storybook dependency alone does not prove stories or Chromatic CI are active. |
| Automated testing | Jest, jest-environment-jsdom, React Testing Library, Playwright, Selenium (earlier work) | Select the test runner already configured by the target project. Keep unit/component, integration and E2E evidence distinct. |
| Compiler and transpilation | SWC, Babel, TypeScript | Inspect the actual compiler pipeline and plugins before changing transforms. Avoid overlapping transpilation stages without a demonstrated requirement. |
| Code quality and Git hooks | ESLint, TypeScript ESLint, eslint-plugin-react, eslint-plugin-react-hooks, eslint-plugin-jsx-a11y, Prettier, Husky, lint-staged, Commitlint | Reuse the repository's configured lint/format/commit hooks and validate the real scripts; do not invent commands from tool names. |
| Build/runtime assets | Node.js, Sharp, tslib, core-js | Verify Node engines, native module compatibility, polyfill requirements and production build behavior. Do not assume every transitive dependency needs direct configuration. |

### Manifest-to-implementation evidence rule

When a project provides a dependency manifest, agents should record each package under declared first. Promote it to observed-in-source only after locating real imports/configuration and to runtime-verified only after executing an appropriate check. The project profile should also capture:

- the declared package manager and lockfile authority;
- runtime and compiler constraints;
- framework and Nx plugin compatibility;
- actual scripts for development, build, lint, unit tests, E2E and Storybook;
- whether browser-only, server-only, build-time and shared packages are placed in the correct execution boundary;
- accessibility and RTL behavior demonstrated by source/tests, not inferred from dependency names.

For example, if a manifest declares a newer Next.js/React combination alongside framework integration packages, inspect official compatibility guidance and actual SSR/hydration behavior. If Nx plugins span different version lines, verify the supported matrix and run configured workspace checks before proposing alignment. Do not mass-upgrade dependencies merely to make version numbers look uniform.

This additional coverage belongs in the existing react-frontend-engineering skill and its technology profile. It does not justify one skill per package, a duplicate technology registry, or copying an application's manifest into the generic template.
