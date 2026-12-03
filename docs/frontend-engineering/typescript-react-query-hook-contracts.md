# TypeScript contracts and React Query hook patterns

**Status:** reusable engineering guidance for future implementation agents  
**Scope:** TypeScript, React hooks, and TanStack Query custom-hook contracts  
**Authority:** the target repository's installed versions, local conventions, and public APIs

## Purpose

This guide captures a recurring implementation pattern: a custom React hook wraps a TanStack Query result, derives an empty-response state, and optionally dispatches a user-facing message. It turns that example into reusable TypeScript and React engineering rules without making the application-specific hook itself part of this generic template.

Use this guide as an extension of the existing [React frontend engineering skill](../../skills/react-frontend-engineering/SKILL.md), not as a separate skill or a replacement for the repository's TypeScript/API standards.

## 1. Inspect before designing the contract

Before changing or creating a hook, inspect:

1. The installed React, TypeScript, and TanStack Query versions from manifests and lockfiles.
2. The existing hook and query conventions, including error generic types and query-key factories.
3. The real type of any injected dependency such as Redux dispatch, context dispatch, navigation, or notification services.
4. The public export conventions and whether the hook is feature-local or genuinely shared.
5. Existing tests and the repository's lint, type-check, and test commands.

Do not infer a library API from memory when the installed version can be inspected. Do not introduce a second state, query, or notification abstraction for a small wrapper.

## 2. Separate the result contract, options, and callable hook type

For a hook that extends a TanStack Query result with a derived property, define the result and options independently:

```ts
import type { UseQueryResult } from '@tanstack/react-query';

export type ResponseValidatorType<T> = UseQueryResult<T> & {
  isEmpty: boolean;
};

export type QueryGuardMessage = {
  title?: string;
  description: string;
};

export type UseQueryGuardType = <T>(
  queryResult: UseQueryResult<T>,
  dispatch?: AppDispatch,
  message?: QueryGuardMessage
) => ResponseValidatorType<T>;
```

The generic belongs on the call signature (`<T>`), so each invocation can infer its own query-data type. The exported type name should describe the callable contract, and the implementation should use it directly:

```ts
const useQueryGuard: UseQueryGuardType = <T>(
  queryResult: UseQueryResult<T>,
  dispatch?: AppDispatch,
  message?: QueryGuardMessage
): ResponseValidatorType<T> => {
  // Hook implementation
};
```

Use the exact name `UseQueryGuardType` when that is the project's chosen convention. Do not maintain both `UseQueryGuard` and `UseQueryGuardType` as duplicate aliases for the same signature.

Keep types in a separate `.types.ts` or `types.ts` file when the project convention or reuse justifies it. Do not create a type file solely to move two local declarations if that makes navigation harder.

## 3. Type injected dependencies instead of using any

The example's `dispatch?: any` weakens the public contract and hides incorrect call sites. Replace it with the actual application dispatch type.

Preferred options, in order:

1. Import an exported `AppDispatch` or feature-specific dispatch type from the owning state/context module.
2. If the context exposes a typed hook, derive its return type with `ReturnType<typeof useAppDispatch>`.
3. If a helper's parameter is the exact dependency contract and its type is stable, derive the parameter type with `Parameters<typeof updateMessageStateContext>[0]`.
4. If the hook always belongs to one application context, consider obtaining dispatch inside the hook and removing the injectable parameter entirely.

Do not guess the dispatch shape or use a broad function type to silence TypeScript. Keep application-specific dispatch types out of the generic shared type package unless that package owns the state contract.

Use type-only imports for declarations that are not needed at runtime:

```ts
import type { UseQueryResult } from '@tanstack/react-query';
import type { MessageType } from '@core-banking/types';
```

A type file should import only types it actually uses. For example, `MessageType` belongs in the implementation file if only the hook constructs a message object.

## 4. Preserve the query lifecycle contract

For an empty-response guard:

- Do not classify data as empty until the query has succeeded.
- Keep query errors, pending states, and empty successful responses distinct.
- Preserve the original query result fields and add only the derived property.
- Use the project's canonical empty-response utility; do not duplicate its semantics in each hook.
- Confirm how the utility treats `undefined`, `null`, empty arrays, empty objects, and domain-specific sentinel values.
- Do not convert a successful empty response into a query error unless that is the documented API contract.

A simple derived boolean usually does not need `useMemo`. Add memoization only if the calculation is measurably expensive or a stable reference is required by a consumer. A pure expression is often clearer:

```ts
const isEmpty = isSuccess && checkIsResponseEmpty(data);
```

If the project intentionally standardizes memoized derivations, follow that convention and explain the reason.

## 5. Keep side effects idempotent and dependencies complete

When a successful empty response triggers a warning:

- Keep the side effect in `useEffect`, not during render.
- Use a ref or an explicit state machine to prevent duplicate notifications for the same empty-result episode.
- Reset the guard when the response becomes non-empty or when the query leaves the relevant state, according to the desired product behavior.
- Include every referenced reactive value in the effect dependency list. If the effect reads both `message.title` and `message.description`, both must be represented.
- Decide explicitly whether changing the message while the response remains empty should update the notification or remain suppressed.
- Avoid storing the entire query result in effect dependencies when only specific fields are needed.

The effect should not silently ignore a changed title just because the description stayed the same. If the intended behavior is one warning per empty episode regardless of message edits, document and test that behavior.

## 6. Keep message construction typed

Construct the domain message using the canonical `MessageType` and preserve its required discriminants. Add optional fields only when present:

```ts
const warning: MessageType = {
  type: 'warning',
  shouldTranslate: false,
  description: message.description,
  ...(message.title ? { title: message.title } : {}),
};
```

Use the project's established translation and notification conventions. Do not create a parallel notification model or move application-specific message semantics into a generic React utility.

## 7. Test the observable contract

For a hook with derived state and notification side effects, cover the meaningful behavior with the repository's existing hook-testing tools:

- A pending or error query is not reported as an empty successful response.
- A successful empty response sets `isEmpty` to `true`.
- A successful non-empty response sets `isEmpty` to `false`.
- The warning is dispatched once during one continuous empty-response episode.
- Repeated rerenders do not duplicate the warning.
- A transition from empty to non-empty resets the notification guard.
- A later empty episode can notify again.
- Optional title and required description are forwarded correctly.
- Changing message inputs follows the explicitly chosen notification policy.
- The returned object retains the original TanStack Query result properties.

Prefer behavior tests with a typed fake dispatch. Add compile-time type assertions only where they protect a meaningful public generic contract. Avoid tests coupled to internal hook implementation details.

## 8. Future-agent implementation workflow

1. **Understand:** identify the desired hook behavior and public API.
2. **Inspect:** read the target hook, callers, state/context types, package versions, tests, and scripts.
3. **Evaluate:** check whether an existing hook or shared utility already owns the behavior.
4. **Design:** define result, options, dependency, and generic callable types before implementation.
5. **Implement:** make the smallest change; do not move application-specific context imports into generic shared libraries.
6. **Test:** verify query-state transitions, effect idempotence, dependency changes, and TypeScript inference.
7. **Review:** inspect public API compatibility, effect dependencies, accessibility/user messaging, and error semantics.
8. **Report:** list changed files and actual lint, type-check, test, and build results. Never claim runtime verification from a type-only review.

## Acceptance criteria

- [ ] The callable hook type uses a generic call signature and the implementation is assigned to that type.
- [ ] Query data and error types are preserved according to the installed TanStack Query version.
- [ ] No `any` is introduced for dispatch or other injected dependencies.
- [ ] Type-only imports are used where appropriate.
- [ ] Pending, error, successful-empty, and successful-non-empty states remain distinct.
- [ ] Side effects are outside render, idempotent, and have complete dependencies.
- [ ] Message title/description behavior is explicit and tested.
- [ ] Existing query-result fields remain available to callers.
- [ ] Tests and type-check commands are executed and their real results recorded.
- [ ] No application-specific source, private data, credentials, or runtime configuration is copied into this generic repository.

## Non-goals

This guide does not prescribe a new query abstraction, notification library, Redux/Context architecture, folder layout, dependency, or runtime detector. It does not claim the example hook is implemented or tested in any downstream application.
