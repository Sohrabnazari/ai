---
name: react-frontend-engineering
description: Apply maintainable React and TypeScript architecture, component boundaries, state ownership, data fetching, performance, testing, accessibility, and documentation practices. Use when designing, reviewing, refactoring, or implementing React frontend features.
---

# React frontend engineering

Use this skill when designing or reviewing a React application. The goal is maintainable product architecture, not a prescribed folder tree or maximum component count.

## Read first

1. Read the target repository's README and architecture documentation.
2. Inspect the existing app structure, package manager, TypeScript configuration, lint/test scripts, routing, API layer, and established component patterns.
3. Follow the repository's conventions unless they create a concrete correctness, security, accessibility, or maintainability problem.
4. Read the matching framework documentation for the installed version before using version-sensitive APIs.
5. Use the [technology and language capability catalog](../../docs/frontend-engineering/technology-capability-catalog.md) to classify relevant project evidence; do not treat catalog entries as adoption recommendations.

The reference guide is in `docs/frontend-engineering/` in this repository:
- `README.md`: principles and decision rules.
- `architecture.md`: feature-oriented structure and dependency boundaries.
- `quality-gates.md`: state, performance, testing, accessibility, and review checklist.
- `typescript-react-query-hook-contracts.md`: generic hook signatures, typed dependencies, query lifecycle preservation, effect safety, and hook tests.
- `implementation-plan.md`: rollout phases and measurable progress.

## Non-negotiable decision rules

- Optimize for cohesive responsibilities, not small files or low line counts. Extract a component when it has an independent responsibility, behavior, reuse case, state boundary, or testing value.
- Keep a component in its feature/page directory when it is local. Create a component folder when related implementation, tests, styles, stories, or helpers justify grouping. Do not create folders for folder symmetry.
- Put genuinely cross-feature primitives in the shared layer. Do not promote a component to shared just because it is used twice; confirm its API and semantics are stable.
- Keep state at the lowest common owner of all consumers. Prefer local state and state isolation before memoization.
- Distinguish server state from client state. Use the repository's established query/cache layer (for example TanStack Query) for remote data; use React state/reducers or a client store for UI and client-owned state. Context is a dependency-sharing mechanism, not a universal state manager.
- Do not add `React.memo`, `useMemo`, or `useCallback` by default. Profile first or identify a concrete expensive boundary and verify the optimization.
- Do not expose `any` in public hook contracts for injected dependencies; reuse or derive the owning context/store type.
- Keep generic hook result types, options, and callable signatures explicit and inferable. Avoid duplicate aliases for the same signature.
- Keep effects idempotent, include all reactive dependencies, and test observable side effects.
- Test user-visible behavior and meaningful logic. Do not require a dedicated test for every trivial wrapper or static label.
- Document non-obvious contracts, business rules, public APIs, and complex features. Do not require a README for every page.
- Preserve accessibility, security, error, loading, and empty-state behavior while refactoring.
- Avoid introducing dependencies or abstractions without a demonstrated need.

## Suggested workflow

1. Explore the existing architecture and identify the feature boundary.
2. Write acceptance criteria and identify state, data, and dependency ownership.
3. Implement the smallest cohesive change consistent with local conventions.
4. Add or update behavior-focused tests.
5. Run the repository's relevant lint, type-check, test, and build commands.
6. Review accessibility, loading/error/empty states, performance assumptions, and dependency direction.
7. Update only documentation that is now missing or inaccurate.

When in doubt, explain the trade-off and choose the simplest design that meets the feature's requirements.
