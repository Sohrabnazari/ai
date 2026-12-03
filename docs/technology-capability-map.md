# Engineering technology and skill coverage map

**Purpose:** map languages, frameworks and engineering tools from the recent work history and discussions to reusable capabilities in this repository. This is a discovery and routing reference, not a claim that every listed technology has a dedicated skill or has been runtime-verified.

## Evidence levels

Use explicit evidence labels in project profiles:

| Label | Meaning |
|---|---|
| `declared` | Present in a project manifest, lockfile or tool configuration |
| `observed-in-source` | Imports, source code or configuration demonstrate actual use |
| `runtime-verified` | An executable check confirms the capability in the target environment |
| `work-history-described` | Described as used in earlier work, but not inspected in the current repository |
| `design-discussed` | Appeared in an architecture discussion or proposed design |
| `documented` | Reusable guidance exists in this repository |
| `pending-pr` | A branch/PR contains the capability but it is not merged |
| `not-yet-specialized` | Generic guidance exists, but no dedicated framework skill exists |

A package in `package.json` proves declaration only. It does not prove that the package is imported, configured correctly, secure, compatible with the runtime, or covered by tests. A prior work-history item does not prove that a technology is present in a new project.

## Technology inventory

### Languages and runtimes

| Technology | Evidence from the discussions and supplied material | Reusable support |
|---|---|---|
| JavaScript | Current frontend stack and earlier frontend work | React frontend skill and frontend workflow |
| TypeScript | Current frontend stack, Nx workspace and backend design discussions | React frontend skill; Hono/Bun skill in pending PR |
| Node.js | Runtime constraint and tooling in the supplied frontend manifest; prior backend work | Generic frontend and Production Engineering guidance |
| Bun | Backend architecture discussion and Hono/Bun blueprint | Hono/Bun skill in [PR #202](https://github.com/Sohrabnazari/ai/pull/202), draft and not merged |
| PHP | Earlier freelance/backend work | Generic backend roles; no dedicated PHP skill |
| Python | Repository validation and automation scripts | Internal template tooling; not a user-project framework profile |

### Frontend frameworks and architecture

| Technology | Evidence | Reusable support |
|---|---|---|
| React | Current and previous frontend work | `react-frontend-engineering` is registered and available |
| Next.js | Supplied frontend manifest and recent application work | Next.js adapter guidance added to the React skill by this proposal |
| Nx | Supplied monorepo manifest and workspace workflows | Nx adapter guidance added to the React skill by this proposal |
| Redux Toolkit | Described in earlier DariaTech work; not present in the supplied Core Banking package manifest | Generic React guidance; do not assume it in the current application |
| Tailwind CSS | Described in earlier DariaTech work; not present in the supplied Core Banking package manifest | Generic styling guidance; do not assume it in the current application |
| NestJS | Earlier architecture and project-idea discussions | Generic Production Engineering backend roles; no dedicated skill yet |
| Hono | Backend design discussions | Hono/Bun skill and blueprint in draft PR #202 |

### Frontend libraries and tooling

| Area | Technologies identified | Agent guidance |
|---|---|---|
| Server state and HTTP | TanStack Query, Axios, REST APIs | Inspect query keys, cache invalidation, API boundaries and error handling |
| Client state | React Context, reducers, use-immer | Keep state near consumers; avoid introducing another store without need |
| UI and styling | Ant Design, styled-components, Stylis RTL, normalize.css | Reuse the target design system; inspect React/framework compatibility |
| Forms and validation | Zod, antd-zod, Ant Design Forms | Inspect current form and schema conventions; do not invent a new form library |
| Localization | i18next, react-i18next, Persian/English, Jalali date handling, RTL | Preserve locale keys, date semantics, formatting and RTL behavior |
| Interaction | DnD Kit, drag-and-drop sortable tables | Verify keyboard and accessibility behavior as well as pointer interactions |
| Data visualization and media | Recharts, Lottie React, Sharp | Use only where the feature requires them |
| Testing | Jest, React Testing Library, Playwright, Storybook, Chromatic; Selenium in earlier work | Use configured project scripts and test critical user behavior |
| Build and quality | Nx, SWC, Babel, ESLint, Prettier, Husky, lint-staged, Commitlint | Discover actual versions, targets, package manager and CI commands |
| Security and API documentation | JOSE, CryptoJS, secure storage libraries, Redoc | Dependency presence is not a security review; verify usage and server-side enforcement |

### Backend, data and operations

| Technology | Evidence | Reusable support |
|---|---|---|
| Laravel | Earlier PHP backend work | Generic backend role only; no dedicated Laravel skill |
| PostgreSQL | Microservices architecture discussions | Hono/Bun blueprint in draft PR #202 |
| Redis | Microservices, rate limiting and cache discussions | Hono/Bun blueprint in draft PR #202 |
| gRPC / Protobuf | Service-to-service communication discussions | Hono/Bun blueprint in draft PR #202; runtime compatibility must be proven |
| Docker / Docker Compose | Earlier engineering work and backend architecture | Generic Production Engineering guidance; Hono-specific guidance in PR #202 |
| Prometheus / OpenTelemetry | Proposed backend observability design | Documented in Hono/Bun blueprint in PR #202; not runtime-verified |
| REST APIs | Current frontend integration and backend work | Generic API integration guidance and frontend skill |

## Existing reusable capabilities

| Capability | Current state | What it should own |
|---|---|---|
| `frontend-workflow` | Available | Ticket-based frontend execution, worktrees, agent workflow and validation |
| `react-frontend-engineering` | Available; extended by the associated frontend technology-profile PR | React/TypeScript engineering, optional Next.js/Nx adapters, project stack discovery and quality guidance |
| `production-engineering` | Existing generic capability pack | Backend/frontend specialist roles, lifecycle, security, testing, release and operations |
| `hono-bun-microservices` | Draft PR #202 | Hono/Bun-specific service architecture, RPC, PostgreSQL, Redis, TLS, containers and observability |
| `review-loop` | Available | Independent review, evidence and completion gates |

## Known specialization gaps

1. **NestJS:** no dedicated skill was found. Use the existing backend roles and generic architecture guidance until a concrete NestJS repository justifies a framework adapter.
2. **Laravel/PHP:** no dedicated skill was found. Use the existing backend roles; create a Laravel-specific skill only when a real target project and its Laravel/PHP versions, Composer setup, ORM, queue, authorization and testing conventions have been inspected.
3. **Next.js/Nx:** the React skill is the correct existing owner. Add framework/workspace adapters rather than creating duplicate React, Next.js and Nx skills.
4. **Individual libraries:** do not create a separate skill for every UI, query, validation or test library. Record them in the project profile and load the relevant guidance from the owning framework skill.

## Agent routing rules

1. Inspect the target repository before choosing a skill. Read its project instructions, manifests, lockfiles, source, CI and architecture docs.
2. Create/update a project technology profile when the task spans architecture, onboarding, a cross-cutting migration or multiple agents. Use the template bundled with `react-frontend-engineering` or the target project's existing project-profile template.
3. Match the base language/framework skill first, then add only relevant toolchain guidance. A React + Next.js + Nx project uses the React skill with Next/Nx adapters; it does not need three competing frontend skills.
4. If a technology has only been discussed or proposed, mark it `design-discussed` or `planned`; do not treat it as installed or verified.
5. If no specialized skill exists, use the generic Production Engineering role, inspect official documentation for the installed version, and state the missing coverage. Do not fabricate framework conventions.
6. Keep generated profiles, exact dependency versions, internal endpoints, project names, business rules and private source details inside the owning project repository or its explicitly registered Project Brain.

## Benefits for AI-native software engineering

- **More accurate skill routing:** agents select guidance from the real stack instead of guessing from job titles or old conversations.
- **Lower hallucination risk:** declared, observed and runtime-verified capabilities are separate evidence states.
- **Version-aware implementation:** agents inspect installed framework versions and use matching documentation before applying version-sensitive APIs.
- **Consistent quality gates:** tests, lint, type-check, build and E2E commands come from the target repository rather than generic assumptions.
- **Safer parallel work:** Nx project boundaries and explicit file ownership help agents avoid overlapping changes.
- **Reusable knowledge without project leakage:** generic standards stay in this repository while project-specific profiles remain with their owning projects.
- **Better maintenance:** framework adapters extend existing skills instead of creating one overlapping skill per library.

## Future implementation sequence

1. Review and merge the existing React standards extension PR after owner review.
2. Review and merge the existing Hono/Bun skill PR #202 separately; its branch is already open as a draft.
3. Pilot the technology-profile template in one non-production or bounded project task and compare its accuracy with manual repository discovery.
4. Add NestJS or Laravel adapters only when a concrete target repository, version baseline, representative workflows and tests are available.
5. Promote repeated, verified project learnings into generic skills only after removing project-specific code, private data and business details.

**Implementation boundary:** this map and the associated React changes are documentation and skill-instruction changes. They do not add framework runtimes, dependencies, code generators, project-specific configurations or application implementations.
