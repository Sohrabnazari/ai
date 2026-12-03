# Application Technology Support Matrix

Status: repository-evidence inventory and proposed support policy. This is not a certification of every framework or runtime.

## Evidence labels

| Label | Meaning |
|---|---|
| Verified reference | A runnable repository example or automated checks demonstrate the stated use |
| Documented | Guidance or a learning track exists, but there is no complete reusable starter |
| Partial | Used for tooling or a narrow example; not a general application template |
| Candidate | Reasonable future option; no repository-level template support is established |
| Unsupported / unverified | Do not claim compatibility until an implementation and tests exist |

A language being supported by an AI model does not mean the template supports its build, package manager, conventions, security, tests, deployment, or framework ecosystem.

## Current repository evidence

| Language / runtime | Frameworks and tools found in the kit | Evidence | Current limitation |
|---|---|---|---|
| TypeScript / Node.js | Fastify, Hono migration guidance, Express reference, Node.js, Zod, Vitest, PostgreSQL | Verified reference for the Architecture Learning Lab's Fastify/TypeScript implementation; other framework choices are documented | No general-purpose backend or microservices template is available yet |
| PHP | Laravel, plain PHP | Documented learning/legacy-refactoring track | Not a production-ready Laravel application template; no cross-language contract parity suite yet |
| JavaScript / React | React, Next.js and frontend engineering workflows | Frontend capability pack and React skill available | Frontend coverage does not imply backend or full-stack template support |
| Python | Python scripts, standard-library validators and platform tooling | Partial | No general-purpose Python API/service template is established |
| Other languages | No reusable application template evidenced in the current catalog | Candidate / unverified | Must be assessed and tested before being declared supported |

The project-template catalog currently marks `backend`, `fullstack`, and `microservices` as planned. The Architecture Learning Lab's current reference stack is TypeScript/Node.js with Fastify, PostgreSQL, Zod and Vitest. Its PHP/Laravel and plain-PHP track is for learning and legacy analysis, not a second production template.

## Proposed support tiers

### Tier 1 — initial implementation targets

1. **TypeScript + Node.js** — primary backend reference. Retain Fastify as the proven sample. Evaluate Hono and NestJS as optional adapters/profiles rather than supporting every framework simultaneously.
2. **PHP + Laravel** — second backend profile after a minimal API, migrations, queue, authentication adapter, tests and deployment recipe pass the shared contracts.
3. **React + Next.js** — frontend/full-stack presentation profile, reusing the existing frontend pack and adding backend/API integration only through explicit template composition.

### Tier 2 — candidates after shared contracts stabilize

- Python with FastAPI or Django.
- Go with its standard HTTP stack or a selected maintained router.
- Java/Kotlin with Spring Boot or a deliberately selected alternative.
- C# with ASP.NET Core.

### Tier 3 — evaluate only when a real project requires them

- Rust, Ruby/Rails, Elixir/Phoenix, and other ecosystems.

Do not add a language to Tier 1 merely to make the matrix look broad. Each additional stack creates maintenance work for dependencies, security defaults, generators, tests, documentation and release compatibility.

## Cross-language architecture contract

All supported stacks must implement the same language-neutral contracts:

- OpenAPI 3.1 HTTP API contracts with stable error, pagination and versioning conventions.
- Versioned event schemas; adopt AsyncAPI where it materially improves the event contract.
- Shared domain scenarios and deterministic fixtures.
- Explicit money representation (integer minor units plus currency), timestamps/time zones, IDs and validation rules.
- Idempotency and concurrency semantics for mutating operations.
- Authorization and tenant-isolation scenarios.
- Health/readiness and observability conventions.
- Contract tests that run against each implementation.

Share the contract, fixtures and expected behavior, not source code or framework-specific internals. Each language adapter may use idiomatic folder structure and libraries while preserving the same externally observable behavior.

## Infrastructure and integration evidence

| Area | Current evidence | Policy |
|---|---|---|
| Relational database | PostgreSQL in the reference application | Preferred first relational target; migrations and transaction semantics must be tested |
| Cache / sessions | Redis appears in architecture discussions and security patterns | Optional; do not require it for simple applications |
| Messaging | Transactional outbox and event-driven phases are documented | Add a broker only after delivery, retry, ordering and recovery needs are specified |
| Object storage | Media/file capability is a design concern | Use a provider-neutral adapter; select and verify an actual provider per project |
| HTTP API | OpenAPI reference contracts and REST examples | Default integration boundary for reusable services |
| GraphQL | Mentioned in the idea inventory | Candidate; no default GraphQL template is established |
| WebSockets / SSE | Real-time use cases are identified | Select per latency, scale and delivery requirements; test reconnect and backpressure |
| Containers | Docker Compose in the reference example | Local development baseline, not proof of production deployment |
| Kubernetes / Terraform / serverless | Appears in requested project ideas and platform discussions | Project-specific deployment profiles; not a universal prerequisite |
| CI | GitHub Actions validates repository contracts and examples | Reuse CI conventions; verify each target repository's actual runner and permissions |

## Testing-tool policy

Choose tools based on the selected language and test level. Do not install all named tools into every project.

| Test level | Preferred approach |
|---|---|
| Unit | Native language test runner; Vitest is used in the Node reference |
| Integration | Real disposable database/services where practical; verify migrations and transaction behavior |
| API contract | OpenAPI validation plus provider/consumer contract tests |
| End-to-end | Select one maintained browser automation tool for the target; Playwright is a candidate default for new web projects |
| Security | Dependency audit plus static analysis, secret scanning, authorization tests and targeted dynamic testing |
| Performance | k6 or an equivalent load tool with reproducible environment and raw results |
| Manual API exploration | Postman or an equivalent client; manual requests are not a substitute for automated contract tests |

Jest, Cypress, Puppeteer and Selenium remain valid tools for existing projects where already adopted. Do not migrate test infrastructure solely to standardize the template.

## Security defaults

Security guidance must be language/framework-specific and versioned. The shared baseline includes:

- Established OIDC/OAuth libraries rather than custom protocol implementations.
- Argon2id for new password-hashing implementations; bcrypt only when compatibility or platform constraints justify it.
- Secure, HttpOnly, SameSite cookies when cookie sessions are selected; CSRF defenses when browser credentials are ambient.
- Strict input validation and context-aware output encoding; sanitization is not a substitute for validation or safe rendering.
- Security headers with framework-supported middleware; CORS is not authorization.
- Rate limiting and abuse controls with a documented distributed strategy.
- Managed secrets and encryption keys, rotation, least privilege and audit trails.
- Signed webhook verification, replay protection and idempotent handlers.
- Dependency and container scanning, threat modeling, authorization tests and documented incident response.

JWT, Redis sessions, CSRF middleware, Helmet, bcrypt, and encryption libraries are implementation options, not mandatory features to bolt onto every service. Never store passwords with reversible encryption or place secrets in a public template.

## Template support rule

A project template or language profile may be marked `available` only when all of the following exist:

1. A versioned stack profile and supported runtime range.
2. A minimal runnable example or generator output.
3. Explicit package manager, build, lint, type-check and test commands.
4. Secure defaults and a documented secrets/configuration contract.
5. Database migrations and integration fixtures where persistence is used.
6. OpenAPI/event contract conformance tests.
7. CI validation and a fresh-project installation test.
8. Provider projection and installer compatibility evidence.
9. Rollback/uninstall behavior and a maintained upgrade policy.

Until then, label it `planned`, `documented`, or `candidate`; do not imply that a matrix entry means production readiness.
