# Install later

These skills are not vendored here. Add them when a project needs them.

```bash
npx skills add nrwl/nx-ai-agents-config
npx skills add nrwl/nx-ai-agents-config --skill nx-workspace
npx skills add mattpocock/skills --skill grill-me --skill grilling
npx skills add mattpocock/skills --skill grill-with-docs --skill grilling --skill domain-modeling
npx skills add mattpocock/skills --skill improve-codebase-architecture
```

Install a skill from this repository. The short GitHub form is `Sohrabnazari/ai`.

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
npx skills add Sohrabnazari/ai --skill technology-stack-discovery -y -a claude-code
npx skills add Sohrabnazari/ai --skill performance-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill realtime-frontend-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill polyglot-application-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill hono-bun-microservices -y -a claude-code
npx skills add Sohrabnazari/ai --skill nestjs-bullmq-background-processing -y -a claude-code
npx skills add Sohrabnazari/ai --skill authentication-authorization-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill laravel-database-performance -y -a claude-code
```

Superpowers is a Claude Code plugin. It is not installed here. In a Claude Code session, user scope, then restart:

```text
/plugin install superpowers@claude-plugins-official
```

The marketplace form is `/plugin marketplace add obra/superpowers-marketplace` and then `/plugin install superpowers@superpowers-marketplace`. The workflow those skills reinforce is in `CONTEXT.md`.

The full URL works the same way:

```bash
npx skills add https://github.com/Sohrabnazari/ai --skill frontend-workflow
npx skills add https://github.com/Sohrabnazari/ai --skill review-loop
```

For plugin and skill candidates, their fit, and how to share them across machines and with coworkers, see [docs/skills-and-plugins-catalog.md](docs/skills-and-plugins-catalog.md).

## Selection guidance

Do not install every skill into every application. The technology catalog and `technology-stack-discovery` skill should identify the task-relevant subset from repository evidence. The following are the practical baseline for a reusable frontend/backend engineering workflow:

- `technology-stack-discovery`: inspect and classify the actual stack before planning.
- `frontend-workflow` and `review-loop`: plan, implement, review, verify, and capture evidence.
- `backend-stack-engineering` or `polyglot-application-engineering`: use when the task crosses backend or multiple language boundaries.
- `performance-engineering`: load testing, capacity, latency, and performance investigations.
- `realtime-frontend-engineering`: only when SSE/EventSource or similar real-time browser behavior is required.
- Framework-specific skills (NestJS/BullMQ, Hono/Bun, Laravel, authentication) only when the target project and task require them.

These commands install skills into the selected agent's skill location; they do not install project dependencies or prove that a provider runtime can execute every technology. For a project-local install, run from that project. For a user/global install, use the Skills CLI's global option deliberately. Inspect the resulting diff and avoid copying personal settings or secrets into the generic kit.

The official NestJS Agent Skills are a separate project-level option. The discovery skill documents their installer, but they are not installed automatically because they modify project skill directories and require project-owner approval.
