# Frontend engineering standards rollout

This plan describes adoption of the reusable React frontend standards. It is not a mandate to restructure every application at once.

## Phases

| Phase | Scope | Deliverable | Exit criteria | Status |
|---|---|---|---|---|
| 1. Repository discovery | Read project docs, framework versions, architecture, scripts, and existing conventions | Baseline inventory | Current conventions and constraints recorded | Complete |
| 2. Architecture and component boundaries | Feature ownership, shared boundaries, SRP, decomposition, naming | Architecture guide | Decision rules and examples documented | Complete |
| 3. State, data, and performance | Server/client state, state locality, query lifecycle, memoization | Quality guidance | React performance and state-isolation approach documented | Complete |
| 4. Quality and accessibility | Testing, TypeScript, API contracts, accessibility, security, resilience | Review checklist | Practical checks and test priorities documented | Complete |
| 5. Skill and repository integration | Publish installable skill, update registry and root README | Skill discoverability | Registry and install instructions point to the skill | Complete |
| 6. Validation and owner review | Check consistency, links, diagrams, phase accounting, and merge | Review-ready standards | PR #33 merged and repository integration verified | Complete |

## Progress model

The six original phases are equally weighted. All six were completed; PR #33 merged on 2026-12-02.

```mermaid
pie showData
  title Original React standards rollout
  "Complete" : 6
```

**Original standards rollout: 6/6 phases = 100%.** This measures delivery of the reusable standards in this repository, not adoption across downstream applications. Downstream adoption must be inventoried and verified separately for each target repository.

The subsequent technology-profile and framework-adapter extension is documented separately in [technology profiles and framework adapters](technology-profile-and-stack-adapters.md). It does not retroactively change the completion status of the original six-phase rollout.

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
- Claiming that a documented framework adapter proves runtime compatibility.

## Follow-up adoption rules

1. Generate a project technology profile from the target repository's manifests, lockfiles, source, CI and documentation.
2. Keep the generated profile in the target repository or its explicitly owned Project Brain, not in the public generic kit.
3. Load only the framework and tooling guidance that matches evidence from that project.
4. Add a dedicated framework skill only when repeated, concrete implementation needs justify its maintenance.
5. Track downstream adoption and runtime compatibility separately from documentation completion.
