# Production engineering

Reusable project-local operating model for a full software engineering team. This is a capability pack, not a server runtime.

## Included
- Sol (CTO/advisor), Luna (execution manager), and 20 specialist roles across eight departments.
- Seven workflows: project initialization, feature delivery, bug fix, security assessment, release, incident response, and maintenance.
- Engineering, security, deployment, observability, and incident-response policies.
- Role/task/release evidence contracts and project/task/runbook/incident/release templates.
- Backend architecture guide covering Clean Architecture, use cases, repository ports, DI, DDD-lite, SOLID, and Hono/Nest trade-offs.
- Express-to-Hono migration reference, module migration record, and domain-rules catalog.

## Backend architecture references

- [Backend architecture fundamentals](guides/backend-architecture-fundamentals.md): beginner-friendly explanation and TypeScript examples.
- [Express-to-Hono reservation case study](guides/express-to-hono-reservation-case-study.md): target architecture, migration process, decisions, and eight-phase reference plan.
- [Backend module migration record](templates/backend-module-migration.md): copy per legacy module in the target project.
- [Domain rules catalog](templates/domain-rules-catalog.md): distinguish confirmed rules from assumptions and proposals.
- [Machine-readable example roadmap](roadmaps/reservation-express-to-hono.json): status data validated by CI. It is a reference example, not live application telemetry.

## Boundary
Consumes shared `core/` contracts and existing provider integrations. Installs generic content under `.ai/vendor/packs/production-engineering/`. Does not install a dashboard, API, database, queue, worker service, monitoring stack, credentials, or production automation. The Remote AI Hub is a separate runtime product documented under `docs/remote-ai-hub-*`.

## Install
```bash
python3 installer/manage.py plan /absolute/path/to/project production-engineering
python3 installer/manage.py install /absolute/path/to/project production-engineering
python3 installer/manage.py install /absolute/path/to/project production-engineering --apply
```

Review the plan before applying. The safe installer tracks ownership and refuses unowned or locally modified conflicts.

## Adoption
1. Read installed team and policies.
2. Fill target project profile, allowed commands, and environment details.
3. Select only roles needed for each task; do not launch every role by default.
4. For backend work, read the architecture guide and create a migration record for each legacy module.
5. Create a task with acceptance criteria, exact `owner_files`, allowed commands, budget, timeout, and dependencies.
6. Follow the appropriate workflow.
7. Require independent review and verifier evidence before marking work complete.
8. Require human approval for protected merges, production releases, destructive operations, and policy exceptions.

Installation supplies reusable instructions and contracts only; it does not prove provider runtime compatibility or production readiness.
