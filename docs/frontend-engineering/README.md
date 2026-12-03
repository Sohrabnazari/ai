# React frontend engineering standards

This guide turns the original component-structure notes into practical engineering rules. It covers both file organization and application design. It is intentionally guidance, not a rigid template: inspect the target repository before changing its architecture.

## Goals

- Keep code understandable and cohesive as features grow.
- Make ownership of UI, state, remote data, and business rules explicit.
- Avoid premature abstraction and premature optimization.
- Make behavior testable and accessible.
- Keep documentation proportional to complexity.

## Principles

### 1. Organize around features and ownership

Prefer feature-oriented organization for medium and large applications. Keep a feature's pages, components, hooks, API adapters, types, and utilities together when they change together. Reserve shared directories for stable, genuinely cross-feature code.

A small application may use a simpler structure. Do not migrate an existing repository solely to match the example in this guide.

### 2. Component responsibility is about cohesion

A component should have one cohesive responsibility and a clear reason to change. "One component does one thing" is a useful reminder, not a requirement that every visual fragment becomes a component.

Extract a component when it:
- owns independent interaction or state;
- represents a meaningful domain or UI concept;
- is reused with a stable contract;
- has complex conditional rendering;
- benefits from isolated testing or independent evolution;
- creates a useful rendering or ownership boundary.

Do not extract solely because a component exceeds an arbitrary line count. A cohesive 250-line component may be clearer than a fragmented tree with excessive prop plumbing.

### 3. Keep state close to its consumers

Place state at the lowest common ancestor that needs to coordinate its consumers. If rapidly changing state is used by one region, keep that state inside that region rather than lifting it into a broad page component without a reason.

### 4. Separate server state from client state

Remote data has caching, freshness, retries, synchronization, and request lifecycle concerns. Use the project's query/cache abstraction for server state. Use React local state, reducers, Context, or a client store for client-owned state according to scope and complexity.

### 5. Optimize from evidence

Component extraction does not automatically improve performance. Start by isolating state and reducing unnecessary work. Use profiling to find expensive renders, then apply memoization where it produces a measurable or clearly justified benefit.

### 6. Test behavior, not implementation shape

Prioritize business rules, forms, critical interactions, data transformations, hooks with meaningful logic, and key user journeys. Avoid brittle tests that assert private implementation details.

### 7. Document complexity, not directory structure

Use the root README for setup and project overview, architecture docs for cross-cutting decisions, and feature docs for complex workflows or domain rules. Use types and clear names for self-explanatory contracts. Do not create a README in every page directory by default.

## Quick decision matrix

| Question | Default decision |
|---|---|
| Is this UI used only by one feature? | Keep it inside that feature |
| Is it a stable primitive used across unrelated features? | Consider the shared layer |
| Does the component have an independent behavior or state boundary? | Consider extracting it |
| Is the only reason to split that the file is long? | Keep it cohesive; reassess complexity |
| Is the data fetched from a remote API? | Use the server-state/query layer |
| Is state used by one small region? | Keep it local to that region |
| Is a render slow or expensive? | Profile, then optimize the identified boundary |
| Is a component a trivial wrapper? | Do not require a standalone test by default |
| Is a page self-explanatory? | Do not create a README solely to describe its files |

## Real-time event delivery

- [Real-time frontend engineering: Server-Sent Events](realtime-sse.md): transport selection, EventSource lifecycle, React ownership, cross-tab sharing, backend requirements, security, and verification.

## Related references

- [Technology and language capability catalog](technology-capability-catalog.md): project discovery, evidence states, and technology-selection rules.
- [Performance engineering and load-testing capability](../performance-engineering/load-testing-capability.md): workload selection, Windows tooling, safe execution, and measurement evidence.

- [Architecture and folder structure](architecture.md)
- [Quality gates and review checklist](quality-gates.md)
- [Implementation phases and progress](implementation-plan.md)

## Adoption

Apply incrementally. Existing conventions win unless there is a concrete problem. Any structural migration should have a scoped plan, explicit acceptance criteria, and validation appropriate to the repository.