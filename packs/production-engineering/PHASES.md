# Phase 8 — Production Engineering capability pack

This plan is separate from the Remote AI Hub runtime H0–H6 plan.

<text-placeholder />

| Subphase | Scope | Exit criteria | Status |
|---|---|---|---|
| P8.1 | Repository and architecture alignment | Pack boundary, dependencies, base branch confirmed | Complete |
| P8.2 | Engineering organization and roles | Eight departments and 20 specialist role contracts documented | Complete |
| P8.3 | Workflows and task/evidence contracts | Delivery, security, release, incident, maintenance flows defined | Complete |
| P8.4 | Installer and registry integration | Manifest validates and safe installer resolves the pack | In progress |
| P8.5 | Automated validation and regression | Pack validator and temporary-target install tests pass | Pending |
| P8.6 | Review and release readiness | PR reviewed, limitations documented, owner accepts scope | Pending |

## Progress

**3 of 6 subphases complete (50%).** P8.4 has code changes in the branch, but it is not counted complete until validation and safe-install checks have evidence. P8.5 and P8.6 remain pending.

Progress is based on subphase exit-criterion evidence, not agent-reported percentages.

## Out of scope
- Remote AI Hub server, dashboard, database, queue, worker fleet, or model gateway.
- Project-specific infrastructure or secrets.
- Claims of live provider runtime smoke tests.
- Autonomous production deployment or destructive recovery.
