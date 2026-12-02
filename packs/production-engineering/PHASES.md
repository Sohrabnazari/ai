# Phase 8 — Production Engineering capability pack

This plan is separate from the Remote AI Hub runtime H0–H6 plan.

| Subphase | Scope | Exit criteria | Status |
|---|---|---|---|
| P8.1 | Repository and architecture alignment | Pack boundary, dependencies, base branch confirmed | Complete |
| P8.2 | Engineering organization and roles | Eight departments and 20 specialist role contracts documented | Complete |
| P8.3 | Workflows and task/evidence contracts | Delivery, security, release, incident, maintenance flows defined | Complete |
| P8.4 | Installer and registry integration | Manifest validates and safe installer resolves, installs, reports, and rolls back the pack | Complete |
| P8.5 | Automated validation and regression | Provider validation, pack validation, and real-pack installer integration tests pass in CI | Complete |
| P8.6 | Review and release readiness | PR reviewed, limitations documented, owner accepts scope | Pending |

## Progress

**5 of 6 subphases complete (83.3%).** P8.4 and P8.5 are complete based on the production-engineering pack installation test and passing GitHub Actions run. P8.6 remains pending until the project owner reviews the draft PR and accepts or requests changes.

Progress is based on subphase exit-criterion evidence, not agent-reported percentages.

## Validation evidence

- Provider manifest validation: passed.
- Capability pack validation: passed.
- Safe installer tests, including production-engineering plan → dry-run → apply → status → rollback: passed.
- GitHub Actions run: [Validate AI templates](https://github.com/Sohrabnazari/ai/actions/runs/46270734532).

## Out of scope
- Remote AI Hub server, dashboard, database, queue, worker fleet, or model gateway.
- Project-specific infrastructure or secrets.
- Claims of live provider runtime smoke tests.
- Autonomous production deployment or destructive recovery.
