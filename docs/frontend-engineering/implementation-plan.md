# Frontend engineering standards rollout

This plan describes adoption of the guide in an existing React codebase. It is not a mandate to restructure every application at once.

## Phases

| Phase | Scope | Deliverable | Exit criteria | Status |
|---|---|---|---|---|
| 1. Repository discovery | Read project docs, framework versions, architecture, scripts, and existing conventions | Baseline inventory | Current conventions and constraints recorded | Complete |
| 2. Architecture and component boundaries | Feature ownership, shared boundaries, SRP, decomposition, naming | Architecture guide | Decision rules and examples documented | Complete |
| 3. State, data, and performance | Server/client state, state locality, query lifecycle, memoization | Quality guidance | React.memo caveats and state-isolation approach documented | Complete |
| 4. Quality and accessibility | Testing, TypeScript, API contracts, accessibility, security, resilience | Review checklist | Practical checks and test priorities documented | Complete |
| 5. Skill and repository integration | Publish installable skill, update registry and root README | Skill discoverability | Registry and install instructions point to the skill | Complete |
| 6. Validation and review | Check consistency, links, diagrams, phase accounting, and PR | Review-ready PR | No merge; owner reviews and requests changes | In progress |

## Progress model

The six phases are equally weighted. A phase is complete only when its exit criteria are met. Phase 6 remains in progress until the pull request has been reviewed by the repository owner.

```mermaid
pie showData
  title Rollout phase status (equal phase weights)
  "Complete (5 phases)" : 5
  "In progress (1 phase)" : 1
```

**Current progress: 5/6 phases = 83.3%.** This measures delivery of the standards initiative, not adoption across downstream applications. Downstream rollout has not started and must be planned per target repository.

## Scope boundaries

Included:
- React component organization and decomposition guidance.
- Feature-oriented architecture and dependency direction.
- TypeScript naming and contract guidance.
- Server-state versus client-state ownership.
- Performance and memoization corrections.
- Testing, accessibility, security, resilience, and documentation practices.
- Installable skill and repository registry entry.

Not included:
- Automatic migration of any downstream application.
- Enforcing a single folder layout on all repositories.
- Adding mandatory runtime dependencies or test frameworks.
- Requiring per-page README files or tests for trivial components.
- Changing existing provider workflows or installer behavior.

## Review decisions requested

The repository owner should review:
1. Whether `react-frontend-engineering` is the desired skill name.
2. Whether the feature-oriented reference structure matches the intended default for new projects.
3. Whether any additional standards should be mandatory rather than advisory.

Keep this plan updated if review changes the scope.