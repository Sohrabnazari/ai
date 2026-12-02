# Architecture and component design

## Suggested feature-oriented structure

Use this as a reference for a medium-to-large React + TypeScript application, not as a mandatory migration target.

```text
src/
├── app/
│   ├── providers/
│   ├── router/
│   ├── layouts/
│   └── config/
├── features/
│   ├── stocks/
│   │   ├── api/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── types/
│   │   └── utils/
│   └── portfolio/
│       ├── api/
│       ├── components/
│       ├── hooks/
│       ├── pages/
│       ├── types/
│       └── utils/
├── shared/
│   ├── components/
│   ├── hooks/
│   ├── utils/
│   ├── types/
│   └── constants/
└── main.tsx
```

A small app can keep a flatter structure. A monorepo may map these boundaries to packages or Nx libraries with explicit tags and dependency constraints. Avoid introducing empty layers or duplicating code to satisfy a diagram.

## Dependency direction

The intended direction is from application composition toward feature capabilities and from features toward stable shared primitives. Shared code must not import feature code.

```mermaid
flowchart TD
  App[Application composition] --> FeatureA[Feature: Stocks]
  App --> FeatureB[Feature: Portfolio]
  FeatureA --> Shared[Shared primitives and utilities]
  FeatureB --> Shared
  FeatureA -. forbidden dependency .-> FeatureB
  Shared -. must not depend on .-> FeatureA
```

Features may communicate through explicit public contracts, application-level orchestration, or shared domain services. Avoid reaching into another feature's internal files.

## Component decomposition example

A page can coordinate independent regions without owning every detail:

```tsx
function StockPage({ stockId }: { stockId: string }) {
  const stockQuery = useStockQuery(stockId);

  if (stockQuery.isPending) return <StockPageSkeleton />;
  if (stockQuery.isError) return <StockPageError error={stockQuery.error} />;
  if (!stockQuery.data) return <StockNotFound />;

  return (
    <main>
      <StockDetails stock={stockQuery.data} />
      <StockBookmark stockId={stockId} />
      <StockHistory stockId={stockId} />
    </main>
  );
}
```

This is an example, not a rule that every section needs a separate file. `StockHistory` may own its query if its lifecycle and pagination are independent. Alternatively, the page can coordinate shared data when avoiding duplicate requests or ensuring a consistent snapshot matters.

## File and folder conventions

| Item | Convention | Example |
|---|---|---|
| React component file | PascalCase | `StockDetails.tsx` |
| Hook file | camelCase with `use` prefix | `useStockQuery.ts` |
| Utility file | camelCase | `formatPrice.ts` |
| Type-only file | descriptive camelCase or project convention | `stock.types.ts` |
| Component folder | PascalCase when grouping multiple files | `StockDetails/` |
| Shared directories | lowercase | `components/`, `hooks/`, `utils/` |

Use `.tsx` for files containing JSX and `.ts` for TypeScript without JSX. Follow established naming in the target repository if it differs consistently.

## Component folder decision

```mermaid
flowchart TD
  A[New UI element] --> B{Multiple related files or meaningful internal structure?}
  B -->|Yes| C[Create a component folder]
  B -->|No| D[Keep a colocated component file]
  C --> E{Used across unrelated features with stable semantics?}
  D --> E
  E -->|Yes| F[Promote to shared after validating the contract]
  E -->|No| G[Keep feature-local]
```

Do not create `index.ts` barrels, helper files, stories, or folders automatically. Add them when they improve imports, encapsulation, documentation, or testing.

## Separation of concerns

Keep boundaries explicit where complexity warrants them:

| Concern | Typical owner |
|---|---|
| Rendering and interaction | React components |
| Business rules and calculations | Domain functions or feature services |
| Remote API communication | Feature API adapter |
| Remote caching and request lifecycle | Query/cache layer |
| Local UI state | Component state or reducer |
| Cross-tree client state | Context or client store |
| Input constraints | Schema/validation layer |
| Shared pure transformations | Utilities |

A component may coordinate these pieces. Separation does not mean one file per function; avoid indirection that hides a simple flow.

## State ownership examples

- Modal open/closed state: local state near the modal trigger and modal.
- Multi-step form draft: form owner or feature-level state if several steps need it.
- API response and cache: query layer.
- Theme or authenticated-user context: app-level provider when broadly consumed.
- Complex cross-feature client workflow: a client store only when local state and Context are insufficient.

Use the lowest common owner for coordinated state. Avoid duplicating the same source of truth in multiple stores.