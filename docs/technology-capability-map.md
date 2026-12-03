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
| Python | Repository automation/validation scripts | Not a general-purpose FastAPI/Django application profile |
| Java/Kotlin, C#/.NET, Rust, Ruby, Elixir | Candidate vocabulary only unless a target project supplies evidence | No dedicated reusable implementation profile is claimed |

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

- Product ideas are translated into reusable capabilities instead of duplicated applications.
- Skill routing follows repository evidence and explicit ownership rather than broad keyword matching.
- Agents reuse specialist playbooks while avoiding overlapping registries, skills and permanent agent roles.
- Language/framework support is reported honestly: documented guidance is distinct from runnable templates and runtime verification.
- Architecture plans become executable through bounded phases, file ownership, dependencies, acceptance criteria and rollback.
- Human oversight and independent verification remain part of the lifecycle.

## Maintenance rule

Update this map whenever a skill or capability is added, renamed, deprecated or materially expanded. Reconcile merged PRs against `main`; never leave a merged PR labelled pending or describe a registered skill as an unavailable capability. Keep detailed technology inventories in their canonical catalog and link to them rather than copying them here.
