# Install later and select skills by project need

Skills in this repository are already stored under `skills/` and registered in `registry/skills.json`. They are reusable source assets; they are not automatically installed into every target project or every agent.

**Do not install every skill into every repository.** Run the installer from the target project or Brain directory where the agent should discover the skill. A successful repository registration is not proof of local installation.

## Application architecture baseline

For a new product or reusable backend/platform design, install this small baseline into the target project:

```bash
npx skills add Sohrabnazari/ai --skill application-platform-architecture -y -a claude-code
npx skills add Sohrabnazari/ai --skill technology-stack-discovery -y -a claude-code
npx skills add Sohrabnazari/ai --skill polyglot-application-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
```

The architecture skill composes product capabilities and produces the plan. Technology discovery inspects the actual repository. Polyglot engineering supplies stack-specific playbooks. Review-loop enforces independent verification and evidence.

## Optional skills — install only when relevant

| Project/task evidence | Skill |
|---|---|
| Node.js/TypeScript backend stack | `backend-stack-engineering` |
| Hono + Bun services | `hono-bun-microservices` |
| NestJS background jobs / BullMQ | `nestjs-bullmq-background-processing` |
| Authentication, sessions, OAuth/OIDC, authorization | `authentication-authorization-engineering` |
| Laravel database profiling | `laravel-database-performance` |
| SaaS subscription lifecycle / entitlements | `subscription-orchestration` |
| React / Next.js / Nx frontend | `react-frontend-engineering` |
| Browser SSE / EventSource | `realtime-frontend-engineering` |
| HTTP load / performance testing | `performance-engineering` |
| FFmpeg / media processing | `media-production` |
| Frontend ticket/worktree workflow | `frontend-workflow` |
| Architecture learning and comparable reference projects | `architecture-learning-lab` |

Install a selected optional skill with:

```bash
npx skills add Sohrabnazari/ai --skill <skill-id> -y -a claude-code
```

Use the exact skill IDs in the table. Check `registry/skills.json` for the current canonical list.

## Existing external skill candidates

These skills are not vendored here. Add them only when a project needs them:

```bash
npx skills add nrwl/nx-ai-agents-config
npx skills add nrwl/nx-ai-agents-config --skill nx-workspace
npx skills add mattpocock/skills --skill grill-me --skill grilling
npx skills add mattpocock/skills --skill grill-with-docs --skill grilling --skill domain-modeling
npx skills add mattpocock/skills --skill improve-codebase-architecture
```

Evaluate upstream skills for permissions, hooks, file writes, telemetry, worktree behavior, license and overlap before installation. Do not install a third-party skill just because it is popular.

## Other existing repository skills

```bash
npx skills add Sohrabnazari/ai --skill frontend-workflow -y -a claude-code
npx skills add Sohrabnazari/ai --skill backend-stack-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill authentication-authorization-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill subscription-orchestration -y -a claude-code
npx skills add Sohrabnazari/ai --skill performance-engineering -y -a claude-code
```

The same repository can be referenced by its full URL: `https://github.com/Sohrabnazari/ai`.

## Plugin and provider notes

The skill installer distributes skills; it does not install Claude Code plugins, create application infrastructure, provision databases, or configure external accounts. Provider-specific plugins require separate review and explicit installation. For plugin and skill candidates, see [the skills and plugins catalog](docs/skills-and-plugins-catalog.md).

Superpowers is a Claude Code plugin, not a vendored skill. Its install command is:

```text
/plugin install superpowers@claude-plugins-official
```

Do not confuse this with the repository's existing review-loop workflow. Review the current worktree and destructive-command policies before adopting any external workflow plugin.
