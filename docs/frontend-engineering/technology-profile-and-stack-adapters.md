# Frontend technology profiles and framework adapters

## Purpose

The React frontend skill already defines general component architecture, state ownership, performance, testing, accessibility and security rules. This document adds a repeatable way to discover a real project's stack and apply optional Next.js, Nx and library-specific guidance without turning one project's dependencies into mandatory template defaults.

The source of truth for a target project's actual stack is that target repository: manifests, lockfiles, configuration, source imports, CI workflows and documented architecture. The generic AI repository stores only reusable guidance and a blank profile template.

## Non-goals

- Do not copy an application's full `package.json`, lockfile, internal endpoints, feature names or business workflows into this public repository.
- Do not require Next.js or Nx for every React project.
- Do not add dependencies or upgrade versions as part of documentation or unrelated feature work.
- Do not treat a package declaration as proof of correct use or runtime compatibility.
- Do not create a separate skill for every UI, query, form or testing library.

## Technology discovery procedure

For a medium/large project, a cross-cutting change or onboarding of multiple agents:

1. Read `AGENTS.md`, README, architecture decisions and existing project profile.
2. Inspect package manifests and lockfiles to identify language/runtime versions and package manager.
3. Inspect framework and workspace configuration, including Next.js and Nx files when present.
4. Inspect source imports and representative feature modules to distinguish declared dependencies from actual use.
5. Inspect CI and package scripts to determine the commands that are really supported.
6. Record compatibility concerns and unknowns; do not silently upgrade or infer missing capabilities.
7. Save the result in the target repository's existing project documentation location. If none exists, use a small project-owned location such as `docs/engineering/technology-profile.md`.

Use `skills/react-frontend-engineering/templates/technology-profile.template.md` as the starting point. Keep the profile in the target project or its explicitly registered Project Brain, not in this generic repository.

## Optional stack adapters

### React and TypeScript

- Follow the installed React and TypeScript versions and the target's existing compiler settings.
- Keep components cohesive and colocate feature-specific UI, hooks, API adapters, types and tests where that matches the repository.
- Preserve strict type boundaries at API and component interfaces; narrow untrusted values instead of using `any`.
- Keep component extraction, memoization and shared-library promotion evidence-driven.

### Next.js

Detect the router and rendering model before implementation:

- App Router, Pages Router or a mixed migration;
- server and client component boundaries;
- route handlers, server actions and middleware;
- server-side data access and client-side query/cache behavior;
- SSR, static generation, revalidation and caching configuration;
- authentication and authorization boundaries;
- image optimization, metadata and deployment adapter configuration.

Use documentation for the installed Next.js version. Do not assume the project uses App Router, server actions, a specific caching default or a particular deployment platform. Keep secrets and server-only dependencies out of client bundles. Do not move server logic to the browser merely to simplify a component.

### Nx monorepos

Inspect the actual workspace before changing its graph:

- `nx.json`, `project.json`, package manifests and workspace configuration;
- application and library projects, tags and dependency constraints;
- configured executors/plugins, target defaults and named inputs/outputs;
- generators, affected commands, cache configuration and CI integration;
- project graph and existing import boundaries.

Use configured targets and package scripts. Respect library ownership and public entry points. Do not create a new library or application just to match an example structure. Before parallelizing work, assign project/file ownership and ensure the work does not overlap. Treat cacheability and affected execution as configuration facts to verify, not automatic Nx properties.

### Remote data, API and client state

- Use the established query/cache layer for server state when one exists (for example TanStack Query).
- Use the established HTTP/API layer (for example Axios) and preserve typed request/response contracts.
- Keep client-owned UI state local where practical; use Context or a store only when the sharing scope justifies it.
- Keep query keys, invalidation, pagination, cancellation, retry and error mapping consistent with project conventions.
- Handle loading, empty, error, stale and success states for critical workflows.
- Avoid parallel caches or duplicate API clients unless a concrete boundary requires them.

### Forms and validation

- Reuse the current form library and validation approach.
- If the project uses Ant Design Forms with Zod/antd-zod, preserve the schema-to-field integration and existing error presentation.
- Keep business invariants testable outside visual components where appropriate.
- Do not assume React Hook Form, Yup or another validation library when it is absent from the target project.

### UI, styling, localization and interaction

- Reuse the existing UI library, theme and styling conventions.
- Preserve RTL behavior, locale keys, date/calendar semantics and number/currency formatting where relevant.
- Verify Jalali date handling and locale conversion at API boundaries; do not substitute Gregorian assumptions.
- Keep keyboard operation and accessible semantics for sortable/drag-and-drop interactions.
- Avoid adding a second styling system or component library for a single isolated feature.

### Testing, documentation and toolchain

- Use the test tools actually configured in the target repository: for example Jest, React Testing Library, Playwright, Storybook or an established alternative.
- Test business rules, form validation, critical interactions, API failure behavior and end-to-end journeys.
- Inspect package scripts and CI to determine the real lint, type-check, test, build and E2E commands.
- Verify Node/package-manager constraints against the lockfile and CI.
- Review version alignment among framework packages, Nx plugins, ESLint integrations, type packages and React compatibility patches. A version mismatch is a compatibility risk to investigate, not automatic permission to upgrade.
- Do not infer that a package is safe because it appears in the manifest. Review security-sensitive libraries and their actual usage separately.

## Profile fields

A useful project profile records:

| Field | Required evidence |
|---|---|
| Language and runtime | Manifest, runtime config, CI image or toolchain file |
| Framework and router | Installed version, config files and source route structure |
| Workspace/monorepo | Nx/workspace config, project graph and package boundaries |
| UI and styling | Manifest plus imports/configuration |
| State and data fetching | Query/client-state packages plus representative usage |
| Forms and validation | Form configuration, schema definitions and validation tests |
| Localization | Locale resources, translation setup, RTL/date/number handling |
| Testing | Test configuration, scripts and CI targets |
| Build and quality | Package scripts, Nx targets and CI workflows |
| Security-sensitive dependencies | Actual usage, data flow and server-side enforcement |
| Skill mapping | Registered skill ID and reason it applies |
| Unknowns and risks | Explicitly unresolved evidence or compatibility questions |

Use the evidence states `declared`, `observed-in-source`, `runtime-verified`, `planned`, `unknown` and `not-applicable`. Never label a technology runtime-verified from a package manifest alone.

## Future-agent workflow

1. Produce a read-only inventory before changing project architecture.
2. Ask one focused clarification only when an unresolved decision blocks safe progress.
3. Present detected technologies, evidence, version constraints, unknowns and recommended skill mapping.
4. Design a minimal implementation plan and acceptance criteria.
5. Assign isolated worktrees and non-overlapping file ownership when parallel agents are justified.
6. Implement incrementally using existing patterns and version-matched documentation.
7. Run the actual project quality gates and capture exact commands, exit codes and artifacts.
8. Obtain independent review; require human approval for consequential architecture changes, dependency changes with material risk, protected merges and production deployment.
9. Update the project-local technology profile with verified changes, not speculative claims.

## Acceptance criteria

- [ ] The profile identifies the actual language/runtime, framework, router and workspace from repository evidence.
- [ ] Each technology has an evidence status and source.
- [ ] Package manager and validation commands match the lockfile, scripts and CI.
- [ ] Optional framework adapters are loaded only when the target uses those technologies.
- [ ] Version-sensitive behavior is checked against the installed version's documentation.
- [ ] Unknowns and compatibility risks are explicit.
- [ ] Project-specific details remain in the owning project repository.
- [ ] No dependency, application code or runtime behavior is changed by adopting this documentation.

**Status:** reusable specification and template. Downstream profile generation and runtime verification are project-specific future work.
