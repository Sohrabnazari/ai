# Claude Pro + Grok subscription orchestration roadmap

## Scope

A generic, opt-in development workflow using only the user's Claude Pro ($20/month) and Grok subscription ($30/month). No GPT/Codex/Gemini/Qwen provider, local inference server, extra model subscription, API billing, or credential extraction is in scope.

The repository remains a reusable AI tooling kit. This roadmap does not install anything into a live project or personal home directory.

## Phases and status

Progress is based on deliverables present in this branch, not optimistic agent-reported percentages.

| Phase | Scope | Status | Progress |
| --- | --- | --- | ---: |
| 1. Repository discovery and constraints | Read project docs, inspect branches/PRs, define provider and privacy boundaries | Complete | 100% |
| 2. Subscription profile and contracts | Claude/Grok roles, task workflow, autonomy modes, dashboard data semantics, sample usage and skill | In progress | 80% |
| 3. Provider runtime adapters | Supported Claude Code and Grok subscription login/runtime checks, capability detection, graceful unavailable state | Not started | 0% |
| 4. Task scheduler and workspace isolation | Task DAG, durable queue, worktree lifecycle, file ownership locks, resumability | Not started | 0% |
| 5. Verification, review and audit | Test runner, evidence records, independent review, policy enforcement, audit trail | Not started | 0% |
| 6. Dashboard and usage analytics | Dashboard UI, charts, task board, provider health, approval inbox, imported usage | Not started | 0% |
| 7. Installer, end-to-end validation and hardening | Non-destructive install/update, rollback, docs, tests, security and release | Not started | 0% |

**Phase count:** 7. **Current phase:** 2 of 7. **Phase-weighted progress:** 25.7% (Phase 1 complete plus 80% of Phase 2, divided evenly across seven phases). This is documentation/profile progress, not a claim that the runtime or dashboard is operational.

## Acceptance gates

- Phase 2: explicit provider boundary, role assignments, three autonomy modes, task contract extensions, dashboard metrics contract and sample usage data.
- Phase 3: user completes supported interactive sign-in; provider health is detected without reading private tokens; no API-key fallback.
- Phase 4: task queue survives restart; overlapping file ownership blocks parallel execution; worktrees are cleaned only after explicit lifecycle approval.
- Phase 5: every completion has command/exit-code evidence; Claude inspects actual diff; merge remains human-gated.
- Phase 6: charts distinguish actual subscription invoices from imported API-equivalent estimates; cost per successful task is hidden until task outcomes can be attributed.
- Phase 7: installer is idempotent, backs up/merges safely, has rollback, and passes clean temporary-project tests.

## Baseline data supplied by the user

- Subscription budget: $50/month ($20 Claude Pro + $30 Grok subscription); invoice amounts are not independently verified by this repo.
- CLI usage export: 10,270,645,412 reported tokens and $1,826.55 reported cost-equivalent.
- Sum of rounded weekly cost values: $1,826.57; retain the $0.02 discrepancy as a data-quality warning.
- Successful task count and task-level token attribution were not supplied. Cost per successful task is therefore unknown.

The imported report contains historical provider rows from earlier configurations. They are preserved only as historical measurement data; they do not authorize those providers in this Claude + Grok profile.
