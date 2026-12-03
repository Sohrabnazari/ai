# Start here: production engineering pack

This pack is installed as managed content under `.ai/vendor/packs/production-engineering/`. The safe installer intentionally does not edit root provider instructions or native provider settings.

## Bootstrap the project

1. Read the target repository's root instructions and shared core instructions first.
2. Read this file, `team.md`, and all relevant policy files.
3. Fill `templates/project-profile.md` with verified project-specific facts and commands.
4. Select the smallest set of roles needed for the task; do not launch every role by default.
5. Create a task from `templates/engineering-task.md` with acceptance criteria, exact `owner_files`, allowed commands, budget, timeout, dependencies, and required checks.
6. Follow the appropriate workflow in `workflows/`.
7. Require independent review and verifier evidence before marking work complete.
8. Obtain human approval for protected merges, production releases, production data changes, destructive operations, and policy exceptions.

## Backend and framework migrations

For non-trivial backend work or a framework migration:

1. Read `guides/backend-architecture-fundamentals.md` before introducing layers or patterns.
2. Read `guides/express-to-hono-reservation-case-study.md` for a worked migration example; treat it as reference material, not proof of another project's behavior.
3. Copy `templates/backend-module-migration.md` for each legacy module and record source-backed behavior before implementation.
4. Use `templates/domain-rules-catalog.md` to separate confirmed, inferred, unknown, and proposed rules.
5. Keep database/ORM choices open until the actual models, query patterns, and transaction requirements are inspected.
6. Preserve compatibility with regression and contract tests; do not remove the old implementation before cutover is accepted.


### TypeScript service stack

For Bun/Hono, Next.js, PostgreSQL/Drizzle, Redis, Winston/Sentry or Docker work, read `guides/typescript-service-stack.md`. Treat its configurations as reference examples: inspect the target's versions and package manager, verify runtime compatibility, and document service boundaries before implementation. Do not expose Redis/database secrets to browser code or automatically split Redis into multiple instances.

## Provider integration

The pack is provider-neutral. The existing provider adapters in this repository explain how each tool loads shared instructions, but safe pack installation only stages vendor files. It does not automatically rewrite `AGENTS.md`, `CLAUDE.md`, Cursor rules, MCP configuration, or native provider settings.

To activate this pack in a target project, explicitly reference this `START-HERE.md` from the project's chosen instruction entrypoint or include it in the task context. Do not overwrite an existing project instruction file automatically.

## Runtime boundary

This pack provides role guidance, workflows, policies, contracts, and templates. It does not provision the Remote AI Hub, agent workers, CI runners, monitoring, infrastructure, secrets, or production access.


## NestJS backend profile

When the target uses NestJS:

1. Read the NestJS backend guide and the cross-stack technology capability catalog.
2. Fill the backend stack profile template from the target repository's manifests, lockfiles, source, CI, and deployment configuration.
3. Use the official [NestJS Agent Skills](https://github.com/nestjs/agent-skills) for version-specific APIs. They are optional external skills and require separate, approved installation.
4. Keep the target's current package manager, Node.js LTS line, Nest major, adapter, database, and migration owner authoritative.
5. Start with a modular monolith. Do not create separate services or add Redis, gRPC, a broker, or observability products without a demonstrated requirement.

For an existing project, the documented upstream command is **npx @nestjs/skills@latest add --agent all**. Review provider compatibility and file changes before running it.
