# Context compilation contract

The context compiler prepares a bounded, auditable context manifest for one agent run. It is a specification for the future Brain/Hub runtime, not a retrieval service in this repository.

## Assembly order

1. Load the Engineering OS task and immutable base revision.
2. Load the selected agent profile and its allowed scopes, sensitivity exclusions, and token budget.
3. Retrieve global policies and reusable knowledge relevant to the task.
4. Retrieve only the matching project's Brain documents and repository instructions.
5. Retrieve task-owned files, API contracts, tests, and decision records needed for the assigned action.
6. Rank by authority, direct relevance, freshness, and trust state; deduplicate by content hash.
7. Exclude secrets, credentials, unrelated projects, private personal notes, and untrusted raw exports unless a separately authorized workflow explicitly requires them.
8. Emit a context manifest with source references, hashes, scope, sensitivity, trust state, inclusion decision, and token budget.

## Invariants

- Global Brain is not a substitute for Project Brain; project-specific truth stays with the project.
- Project Brain retrieval is project-isolated by default.
- Raw imports and agent-generated summaries are untrusted until reviewed.
- Every included section has provenance and a content hash.
- Excluded sources are recorded by reason without leaking their content.
- Context is bounded; the compiler must not dump the whole Brain or repository into every prompt.
- Provider adapters receive the same canonical context manifest, then project it into supported provider formats.
- The compiler must not expose secret values in prompts, logs, traces, or artifacts.

## Token accounting

Record requested budget, estimated tokens before dispatch, actual input/output tokens after completion, truncation decisions, and source references. A budget overrun is an orchestration event, not permission to silently omit security or task constraints.
