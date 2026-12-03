---
name: react-frontend-engineering
description: Apply maintainable React and TypeScript architecture, component boundaries, state ownership, data fetching, Next.js and Nx integration, performance, testing, accessibility, and documentation practices. Use when designing, reviewing, refactoring, or implementing React frontend features.
---

# React frontend engineering

Use this skill when designing or reviewing a React application. The goal is maintainable product architecture, not a prescribed folder tree or maximum component count.

## Read first

1. Read the target repository's README, `AGENTS.md`, architecture decisions and existing feature documentation.
2. Inspect the actual app structure, package manager and lockfile, TypeScript configuration, framework/workspace configuration, scripts, CI workflows, routing, API layer and established component patterns.
3. Follow the repository's conventions unless they create a concrete correctness, security, accessibility or maintainability problem.
4. Read documentation matching the installed framework and library versions before using version-sensitive APIs.
5. For a new project, a cross-cutting change or agent onboarding, create or update a project technology profile from the bundled template. Skip this artifact for a small isolated change when the stack is already clear.

Reference guidance in this repository:
- `../../docs/frontend-engineering/README.md`: principles and decision rules.
- `../../docs/frontend-engineering/architecture.md`: feature-oriented structure and dependency boundaries.
- `../../docs/frontend-engineering/quality-gates.md`: state, performance, testing, accessibility and review checklist.
- `../../docs/frontend-engineering/technology-profile-and-stack-adapters.md`: Next.js, Nx, toolchain discovery and technology-specific quality guidance.
- `../../docs/technology-capability-map.md`: reusable language/framework skill coverage and gaps.
- `templates/technology-profile.template.md`: project-local technology inventory template.

## Evidence and technology discovery

Classify each technology instead of treating every package or discussion as proof of use:

- `declared`: present in a manifest or lockfile.
- `observed-in-source`: imports, configuration or source code demonstrate actual use.
- `runtime-verified`: an executable check confirms the capability in the target environment.
- `planned`: documented as a future decision, not implemented.
- `unknown`: evidence is insufficient.
- `not-applicable`: the capability is not part of the target project.

A dependency declaration does not prove that a library is used correctly, configured, secure, or runtime-compatible. A technology mentioned in a previous project or discussion must not be assumed to exist in the current repository.

Inspect:
- `package.json`, lockfiles and package-manager metadata;
- `nx.json`, `project.json`, workspace/project configuration and dependency graph when present;
- `next.config.*`, route structure and framework configuration when present;
- TypeScript, lint, test, build and CI configuration;
- representative imports and feature implementations;
- existing project instructions and architecture decisions.

Record the detected versions, commands, evidence source, compatibility concerns and unknowns. Never invent a type-check, test, build or E2E command.

## Optional framework and workspace adapters

### Next.js

When Next.js is present:

- Identify the installed Next.js version and whether the project uses the App Router, Pages Router or both.
- Inspect server/client component boundaries, route handlers, server actions, middleware, rendering modes, caching/revalidation and authentication boundaries as they exist in the target.
- Keep server-only modules and secrets out of client bundles. Treat client components as explicit boundaries, not the default for every component.
- Verify version-sensitive behavior against the documentation for the installed Next.js release. Do not copy caching, routing or configuration advice from a different major version without checking.
- Preserve the current router and rendering strategy unless the task explicitly includes a justified migration.

### Nx monorepos

When Nx is present:

- Inspect `nx.json`, project configuration, package boundaries, tags, generators, target defaults, plugins and the project graph before changing workspace structure.
- Identify application and library ownership and enforce the repository's existing dependency constraints.
- Prefer existing package scripts and configured Nx targets. Use affected commands only when the base/head refs and target configuration are known.
- Consider Nx caching and affected execution where configured; do not claim a task is cacheable without checking its inputs, outputs and dependencies.
- Do not create a new library, app, plugin or workspace abstraction solely to follow a generic diagram.
- Keep parallel agent ownership aligned with project boundaries and non-overlapping files.

### Data, state and API integration

- Use the project's established query/cache layer for remote state when available (for example TanStack Query).
- Use local React state, reducers, Context or an existing client store for client-owned state according to scope. Context is a dependency-sharing mechanism, not a universal state manager.
- Keep HTTP transport, API contracts, query keys, invalidation and error mapping consistent with the target's established API layer.
- Handle loading, error, empty, stale and success states; consider cancellation, race conditions, pagination and optimistic updates when relevant.
- Do not add Redux, another query library or a new API client when an established solution already exists.

### UI, forms and localization

- Reuse the project's component library, theme, styling system and design tokens.
- Keep form validation aligned with the existing form library and schema approach (for example Zod with Ant Design forms when those are actually installed).
- Keep domain validation separate from presentation details where that improves reuse and testability.
- Preserve localization, RTL layout, date/calendar rules, number/currency formatting and keyboard accessibility where required.
- Do not assume Tailwind, Redux Toolkit, React Hook Form or a particular UI kit merely because they appear in another project or an older work-history description.

### Testing and build tooling

- Inspect configured Jest/Vitest, React Testing Library, Playwright/Cypress, Storybook and CI targets; use only tools present or explicitly approved for the target.
- Test business behavior, form validation, critical interactions, accessibility semantics and end-to-end user journeys.
- Validate the installed Node/package-manager versions against engines, lockfiles, CI and Nx plugin versions.
- Treat version-line differences among framework plugins, type packages, ESLint integrations and runtime declarations as compatibility checks, not automatic proof of defects. Do not mass-upgrade dependencies as part of an unrelated feature.
- Use the repository's actual lint, type-check, test, build and E2E scripts and record exact commands and exit codes.

## Non-negotiable decision rules

- Optimize for cohesive responsibilities, not small files or low line counts. Extract a component when it has an independent responsibility, behavior, reuse case, state boundary or testing value.
- Keep a component in its feature/page directory when it is local. Create a component folder when related implementation, tests, styles, stories or helpers justify grouping.
- Put genuinely cross-feature primitives in the shared layer. Confirm their API and semantics are stable before promoting them.
- Keep state at the lowest common owner of all consumers. Prefer local state and state isolation before memoization.
- Do not add `React.memo`, `useMemo` or `useCallback` by default. Profile first or identify a concrete expensive boundary and verify the optimization.
- Test user-visible behavior and meaningful logic. Do not require a dedicated test for every trivial wrapper or static label.
- Preserve accessibility, security, error, loading and empty-state behavior while refactoring.
- Avoid introducing dependencies or abstractions without a demonstrated need.
- Keep project-specific technology profiles, manifests, internal endpoints, business workflows and private implementation details in the target project or its owned Project Brain, not in this public generic repository.

## Suggested workflow

1. Explore the existing architecture and identify the feature boundary.
2. Discover and record the actual technology stack when the task warrants a profile.
3. Write acceptance criteria and identify state, data, framework and dependency ownership.
4. Implement the smallest cohesive change consistent with local conventions.
5. Add or update behavior-focused tests.
6. Run the repository's relevant lint, type-check, test, E2E and build commands.
7. Review accessibility, loading/error/empty states, performance assumptions, security and dependency direction.
8. Update only documentation that is now missing or inaccurate.

When in doubt, explain the trade-off and choose the simplest design that meets the feature's requirements.
