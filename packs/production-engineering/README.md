# Production engineering

Reusable project-local operating model for a full software engineering team. This is a capability pack, not a server runtime.

## Included
- Sol (CTO/advisor), Luna (execution manager), and 20 specialist roles across eight departments.
- Eight workflows: project initialization, feature delivery, bug fix, security assessment, release, incident response, maintenance, and a configurable 15-stage software engineering lifecycle.
- Engineering, security, deployment, observability, and incident-response policies.
- Role/task/release evidence contracts and project/task/runbook/incident/release templates.
- A project lifecycle from intake and discovery through requirements, architecture, implementation, verification, release, maintenance, and knowledge extraction.

## Backend stack reference

- [TypeScript service stack](guides/typescript-service-stack.md): Bun + Hono API, separate Next.js frontend, PostgreSQL + Drizzle, Redis workload boundaries, Winston/Sentry observability, and multi-stage Docker/Compose examples.
- [Effect-TS contract-first service architecture](guides/effect-typescript-contract-first-stack.md): optional Effect-based typed contracts and shared services for HTTP APIs, RPC, MCP, CLIs, AI operations, and durable background work. This is a decision guide, not a required stack.
- The guide is a decision reference, not a requirement to adopt every technology. Inspect the target repository and record compatibility evidence before implementation.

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
3. Select only roles needed for each task.
4. Use bounded tasks with exact write scopes and acceptance criteria.
5. Run independent review and verification.
6. Require human approval for protected merges, production releases, destructive operations, and policy exceptions.

Installation supplies reusable instructions and contracts only; it does not prove provider runtime compatibility or production readiness.


## NestJS projects

Read the backend architecture fundamentals guide and the NestJS backend engineering guide. Fill the backend stack profile template from observed repository evidence.

For current framework APIs, prefer the official [NestJS Agent Skills](https://github.com/nestjs/agent-skills). They cover project setup, features, authentication, data, testing, and production. Install them separately and only after reviewing compatibility and approving target-project changes:

~~~bash
npx @nestjs/skills@latest add --agent all
~~~

The Production Engineering pack does not install external skills or change target dependencies.
