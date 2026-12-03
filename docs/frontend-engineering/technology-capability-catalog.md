# Technology and language capability catalog

**Status:** reusable guidance and discovery procedure; not a claim that every listed technology is installed, adopted, or runtime-verified.  
**Owner:** Frontend Engineering standards, consumed by the provider-independent Agent Intelligence layer.  
**Scope:** language, framework, library, platform, testing, build, API, quality, and delivery capabilities that coding agents may encounter in application repositories.

## Purpose

Give future agents one reusable way to discover a project's real stack, select relevant engineering guidance, and identify capability gaps without treating a broad technology list as an implementation mandate.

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

A catalog entry is not a reason to load every related skill. Skill selection should be based on task intent, project evidence, and declared skill triggers.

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
| JS runtimes and package management | Node.js, Bun, npm, pnpm, Yarn, Corepack | Use the project's declared package manager and supported runtime; never switch package managers casually |
| Frontend frameworks | React, Next.js, React Native, Expo, Vue, Angular, Svelte | Load framework-specific guidance only when detected or explicitly selected |
| Rendering and React/Next concepts | CSR, SSR, SSG, ISR, App Router, React Server Components, Server Actions, Suspense, hydration | Verify the installed framework/version; do not assume a feature is available from a framework name alone |
| Routing and state | React Router, TanStack Router, Context, Redux Toolkit, Zustand, Jotai, Recoil | Prefer existing state/routing conventions; distinguish server state from client state |
| Forms and validation | React Hook Form, Formik, Zod, Yup, JSON Schema | Reuse the project's validation source of truth and validate untrusted input at runtime |
| Server-state and data fetching | TanStack Query, SWR, Fetch API, Axios | Inspect cache invalidation, retries, cancellation, pagination, and error handling |
| UI and component systems | Ant Design, Material UI, Mantine, Bootstrap, Chakra UI, shadcn/ui, Radix UI, Headless UI, React Aria, React Spectrum | Check design-system ownership, accessibility behavior, theming, bundle cost, and compatibility before adoption |
| Styling and design systems | Tailwind CSS, styled-components, Emotion, CSS Modules, PostCSS, CSS variables, BEM, Atomic Design, design tokens, theming | Follow the current styling architecture; do not mix styling systems without a clear boundary |
| Animation and interaction | Framer Motion, CSS transitions/animations | Respect reduced-motion preferences and measure runtime cost |
| APIs and protocols | REST, GraphQL, tRPC, WebSockets, Server-Sent Events (SSE), OpenAPI/Swagger | Treat API contracts as versioned boundaries; preserve authentication, authorization, and error semantics |
| Build and bundling | Webpack, Babel, Vite, Turbopack, code splitting, lazy loading, tree shaking | Inspect actual build pipeline and production output before changing bundlers |
| Monorepos and task runners | Nx, Turborepo, npm/pnpm/Yarn workspaces | Reuse the existing task graph and project boundaries; do not introduce a second orchestrator |
| Code quality | ESLint, Prettier, Biome, oxlint, Stylelint | Use configured tools; avoid overlapping formatters/linters without an explicit ownership decision |
| Testing | Jest, Vitest, React Testing Library, Cypress, Playwright, Selenium, Mock Service Worker, Storybook, TDD | Select unit/component, integration, contract, visual, and E2E checks according to risk |
| Browser/platform capabilities | PWA, Service Workers, Web Workers, browser storage, responsive web | Check browser support, offline behavior, lifecycle, security, and accessibility requirements |
| Accessibility and UX | WCAG, WAI-ARIA, keyboard navigation, focus management, responsive design, cross-browser compatibility | Prefer semantic HTML and native behavior; test keyboard and assistive-technology paths |
| Performance | Lighthouse, Core Web Vitals, React Profiler, performance budgets, caching, image optimization, compression | Establish a baseline and measure the actual user journey; do not claim optimization from configuration alone |
| Frontend security | OWASP guidance, XSS, CSRF, CSP, secure cookie handling, OAuth 2.0, JWT | Enforce authorization server-side; never expose secrets in client bundles |
| Deployment and edge | Vercel, Netlify, Cloudflare Pages/Workers, Docker, GitHub Actions, CI/CD | Treat deployment providers as optional project infrastructure; inspect existing pipelines and rollback behavior |
| Desktop and mobile | React Native, Expo, Electron, Tauri | Separate web UI expertise from native/mobile/desktop runtime experience; require platform-specific validation |
| Backend and persistence | Laravel, PHP, Node.js, Express, NestJS, MySQL, PostgreSQL, Redis, Prisma | Include only when task scope crosses the backend boundary; inspect existing service ownership and data model |
| Engineering practices | Git, GitFlow, Scrum, Kanban, code review, pair programming, TDD, clean code, design systems, micro frontends | Use practices where they solve an actual coordination or architecture problem; do not add process ceremony by default |

## Important distinctions

- **Language vs runtime:** JavaScript and TypeScript are languages; Node.js and Bun are runtimes. HTML and CSS are web platform languages/technologies, not JavaScript frameworks.
- **Framework vs rendering mode:** Next.js is a framework; SSR, SSG, ISR, and CSR describe rendering/data-delivery strategies.
- **Library vs platform:** React is a UI library; React Native targets native mobile application runtimes; Expo is a platform/toolchain around React Native.
- **API style vs transport:** REST, GraphQL, and tRPC describe API approaches; WebSocket and SSE describe communication mechanisms.
- **Tool vs practice:** Jest, Playwright, and Selenium are tools; unit testing, E2E testing, and TDD are practices or test levels.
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

## Backend frameworks and asynchronous processing

Backend technologies are task-selected capabilities, not a mandate to standardize every project on one framework.

| Area | Examples | Agent guidance |
|---|---|---|
| TypeScript / Node.js backend frameworks | NestJS, Express, Fastify, Hono | Detect the actual framework and runtime; preserve project module and dependency-injection conventions |
| Application architecture | Modular monolith, layered architecture, ports/adapters, use cases | Keep transport, application policy, domain invariants and infrastructure separate where the complexity justifies it |
| Background processing | BullMQ, Redis, worker processes, scheduled jobs | Define durable job contracts, idempotency, retry classification, bounded concurrency, observability and recovery |
| Data and persistence | PostgreSQL, MySQL, Redis, ORM/query builders | Keep authoritative business state in the database; use atomic transactions for invariants |
| API and integration | REST/OpenAPI, GraphQL, WebSocket, gRPC | Define contracts, validation, authorization, timeouts and compatibility evidence |

For NestJS + BullMQ work, load `nestjs-bullmq-background-processing` and read [the batch-processing specification](../backend-engineering/nestjs-bullmq-batch-processing.md). This is focused guidance for Nest-managed queue producers/processors, injected application services, durable batch state, retry safety and financial correctness. It does not imply that NestJS or BullMQ is installed in a target project.

## Future extension

A future machine-readable registry may normalize technology identifiers, aliases, categories, framework/runtime compatibility, skill references, and validation profiles. Add it only when an actual consumer needs structured selection. Do not introduce a second dependency inventory: the target repository's manifests and lockfiles remain authoritative.
