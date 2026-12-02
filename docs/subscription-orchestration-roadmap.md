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
| 3. Provider runtime adapters | CLI discovery, supported sign-in verification, capability detection, bounded smoke tests and graceful unavailable state | In progress | 25% |
| 4. Task scheduler and workspace isolation | Task DAG, durable queue, worktree lifecycle, file ownership locks, resumability | Not started | 0% |
| 5. Verification, review and audit | Test runner, evidence records, independent review, policy enforcement, audit trail | Not started | 0% |
| 6. Dashboard and usage analytics | Dashboard UI, charts, task board, provider health, approval inbox, imported usage | Not started | 0% |
| 7. Installer, end-to-end validation and hardening | Non-destructive install/update, rollback, docs, tests, security and release | Not started | 0% |

**Phase count:** 7. **Current phase:** 3 of 7. **Phase-weighted progress:** 29.3% (Phase 1 complete, Phase 2 at 80%, Phase 3 at 25%, divided evenly across seven phases). This is artifact progress, not a claim that either account has passed authentication or that the runtime/dashboard is operational.

## Acceptance gates

- Phase 2: explicit provider boundary, role assignments, three autonomy modes, task contract extensions, dashboard metrics contract and sample usage data.
- Phase 3: CLI discovery is implemented; user completes supported interactive sign-in; provider health and model/feature access are verified without reading private tokens; no API-key fallback. A version probe alone does not pass this gate.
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


## Phase 3 implementation detail

| Deliverable | Status |
| --- | --- |
| Non-invasive Claude CLI discovery | Implemented; authentication still unknown |
| Non-invasive Grok CLI discovery (default executable: `agent`, configurable) | Implemented; authentication still unknown |
| Sanitized local evidence output | Implemented |
| Offline fake-CLI regression tests | Added; CI execution pending |
| Claude bounded smoke test | Reuse existing PR #61 harness; do not duplicate it |
| Grok bounded subscription smoke test | Not implemented; exact supported client command and account entitlement must be confirmed first |
| Live subscription/model/quota verification | 0 verified |

Phase 3 has four evidence gates: (1) CLI/version discovered, (2) operator confirms the paid plan and completes official sign-in, (3) documented model/agent capabilities are enumerated, and (4) a bounded smoke task passes. Only gate 1 has an implementation artifact in this PR. Account authentication and entitlement are deliberately reported as unknown.

The profile remains Claude Pro + Grok subscription only. The tool does not read credential stores or environment secrets, call model APIs, create API spend, or enable a provider based only on a binary being present.
