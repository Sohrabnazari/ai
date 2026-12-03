# Quality gates and review checklist

Use these checks proportionally to the change. Read the target repository's scripts and established tooling first; the tools below are examples, not mandatory dependencies.

## State and data fetching

- [ ] Remote/server state uses the established query/cache layer rather than ad hoc duplicated effects.
- [ ] Client UI state is kept near its consumers.
- [ ] Shared state has a clear owner and a documented reason for its scope.
- [ ] Loading, error, empty, stale, and success states are handled where relevant.
- [ ] Mutations invalidate or update the correct cached data.
- [ ] Cancellation, race conditions, pagination, and optimistic updates are handled when applicable.
- [ ] API errors are mapped to useful user-facing behavior without leaking sensitive details.

For typed custom hooks that extend query results or trigger notifications, also use [TypeScript contracts and React Query hook patterns](typescript-react-query-hook-contracts.md). In particular, preserve query lifecycle distinctions, type injected dependencies, and test side-effect idempotence.

## Performance

- [ ] No memoization was added solely as a style convention.
- [ ] State updates do not unnecessarily re-render broad application regions.
- [ ] Expensive rendering or derived calculations have evidence or a clear reason for optimization.
- [ ] Large routes or optional features are split when it materially improves initial loading.
- [ ] Lists use stable keys and avoid avoidable expensive work.
- [ ] Performance-sensitive behavior is measured with the React Profiler or suitable browser tooling when needed.

### Correct use of memoization

`React.memo` performs a shallow prop comparison by default. A memoized component can still render when its own state changes, a consumed context changes, or its props compare as changed. New object and function references can defeat shallow comparison.

```tsx
// Avoid recreating object props when a measured memo boundary depends on stable references.
const settings = useMemo(() => ({ theme }), [theme]);

return <MemoizedProfile profile={profile} settings={settings} />;
```

Do not add this pattern unless the memo boundary is justified. Often the simpler fix is to move rapidly changing state closer to the component that consumes it:

```tsx
function Dashboard() {
  return (
    <>
      <UserProfile />
      <StockTicker />
    </>
  );
}

function StockTicker() {
  const prices = useStockPrices();
  return <StockTickerView prices={prices} />;
}
```

The price updates now stay within the ticker's state boundary rather than forcing the dashboard to own the update.

## Testing

Prioritize tests for:
- business rules and calculations;
- form validation and submission;
- custom hooks with meaningful state or side effects;
- complex conditional UI and user interactions;
- API integration boundaries and error handling;
- critical end-to-end workflows.

Recommended tool categories, depending on the existing stack:
- Unit/component: Vitest or Jest with React Testing Library.
- Network boundary: MSW or the project's API test utilities.
- End-to-end: Playwright or an established equivalent.

Test observable behavior and accessibility semantics. Avoid asserting private state, implementation-specific hook calls, or incidental markup.

A trivial static wrapper or label does not automatically need its own isolated test. Prefer coverage at a meaningful parent behavior boundary.

## TypeScript and API contracts

- [ ] Public component props and API boundaries have explicit, useful types.
- [ ] Avoid `any`; use `unknown` and narrow untrusted values.
- [ ] Runtime-validate untrusted API or external input when correctness requires it.
- [ ] Keep domain types distinct from transport types when their contracts differ.
- [ ] Avoid redundant JSDoc that repeats obvious TypeScript signatures.
- [ ] Document non-obvious invariants, business rules, and public contracts.
- [ ] Give generic custom hooks an explicit, inferable callable contract when it is part of their public API.
- [ ] Preserve the query's data/error generics when extending a TanStack Query result.
- [ ] Type injected dependencies from their owning context/store; do not expose `any` in public hook signatures.
- [ ] Use type-only imports for type declarations where supported by the project's compiler configuration.

## Accessibility and UX

- [ ] Interactive controls have accessible names and correct semantics.
- [ ] Keyboard navigation and visible focus work.
- [ ] Dialogs, menus, and popovers manage focus appropriately.
- [ ] Form errors are associated with inputs and announced when appropriate.
- [ ] Color is not the only way information is conveyed.
- [ ] Dynamic updates are announced appropriately without excessive noise.
- [ ] Responsive behavior and zoom do not block core tasks.

## Security and resilience

- [ ] Untrusted content is rendered safely; avoid unsafe HTML injection.
- [ ] Authorization is enforced by the server, not only by hiding UI.
- [ ] Secrets and sensitive tokens are not exposed in client bundles or logs.
- [ ] Error boundaries are used where isolating render failures improves resilience.
- [ ] User-facing errors do not expose stack traces or internal implementation details.

## Documentation

Document:
- cross-cutting architecture and dependency rules;
- complex feature workflows and business constraints;
- public component or utility contracts that are not self-evident;
- operational setup or configuration that developers need.

Do not require a README for every page. Keep root setup documentation at the root, cross-cutting decisions in architecture docs, and feature-specific documentation next to genuinely complex features. Prefer updating existing docs over creating duplicate explanations.

## Suggested pull-request checklist

- [ ] Scope follows the existing architecture or explains a necessary deviation.
- [ ] Component boundaries are cohesive; no splitting by arbitrary line count.
- [ ] State and data ownership are clear.
- [ ] Error/loading/empty states and accessibility are covered.
- [ ] Tests cover meaningful behavior.
- [ ] Relevant lint, type-check, test, and build commands pass.
- [ ] Performance optimizations are justified.
- [ ] Documentation is updated where behavior or architecture changed.
