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
| Python services, APIs, workers, libraries or CLI tools | `python-engineering` |
| Java/JVM services, Spring Boot, Maven or Gradle | `java-engineering` |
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
npx skills add Sohrabnazari/ai --skill review-loop -y -a claude-code
npx skills add Sohrabnazari/ai --skill technology-stack-discovery -y -a claude-code
npx skills add Sohrabnazari/ai --skill realtime-frontend-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill polyglot-application-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill hono-bun-microservices -y -a claude-code
npx skills add Sohrabnazari/ai --skill nestjs-bullmq-background-processing -y -a claude-code
npx skills add Sohrabnazari/ai --skill laravel-database-performance -y -a claude-code
npx skills add Sohrabnazari/ai --skill python-engineering -y -a claude-code
npx skills add Sohrabnazari/ai --skill java-engineering -y -a claude-code
```

The same repository can be referenced by its full URL: `https://github.com/Sohrabnazari/ai`.

## Plugin and provider notes

The skill installer distributes skills; it does not install Claude Code plugins, create application infrastructure, provision databases, or configure external accounts. Provider-specific plugins require separate review and explicit installation. For plugin and skill candidates, see [the skills and plugins catalog](docs/skills-and-plugins-catalog.md).

Superpowers is a Claude Code plugin, not a vendored skill. Its install command is:

```text
/plugin install superpowers@claude-plugins-official
```

Do not confuse this with the repository's existing review-loop workflow. Review the current worktree and destructive-command policies before adopting any external workflow plugin.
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
- `english-coach`: a personal skill, not a project skill. It adds a short "English check" to the end of each reply. Install it for yourself; see `skills/english-coach/README.md`.

These commands install skills into the selected agent's skill location; they do not install project dependencies or prove that a provider runtime can execute every technology. For a project-local install, run from that project. For a user/global install, use the Skills CLI's global option deliberately. Inspect the resulting diff and avoid copying personal settings or secrets into the generic kit.

The official NestJS Agent Skills are a separate project-level option. The discovery skill documents their installer, but they are not installed automatically because they modify project skill directories and require project-owner approval.


## Optional visual feedback, motion and technical-language skills

Install these only when the target project and task need them. They are external candidates, not vendored or enabled by the template.

```bash
# Motion principles for animation and micro-interaction work (MIT)
npx skills add LottieFiles/motion-design-skill --skill motion-design -a claude-code

# Fine visual polish; evaluate against the project's design-system rules first (MIT)
npx skills add jakubkrehel/skills --skill better-ui -a claude-code

# Read-only design audit against an existing product's own visual evidence (MIT)
npx skills add ibelick/ui-skills --skill improve-ui -a claude-code

# Controlled technical English; use pragmatic mode and preserve technical terms (MIT)
npx skills add danyuchn/asd-ste100-skill -a claude-code
```

Agentation is an application development dependency, not a global skill. Its upstream repository uses PolyForm Shield 1.0.0, so review the license before commercial use or redistribution. If approved for a React 18+ project, add it as a development dependency and keep its toolbar out of production:

```bash
pnpm add -D agentation
```

Direct agent synchronization is optional. Start with copy/paste feedback. If MCP is justified, use the upstream local server setup, bind the app to localhost, run the upstream doctor command, and verify an end-to-end annotation before use. Do not expose the annotation server publicly.

WhisperFlow is a personal dictation product, not a project skill or template dependency. Do not add it to a project manifest or require team members to use it. Review its current privacy, retention, platform and pricing terms independently.

For the engineering workflow, use [the outcome-first delivery and visual-feedback guide](docs/outcome-first-delivery-and-visual-feedback.md). No external candidate is installed by these instructions.


## Optional context-compression runtime — Caveman v5.1.0

[Caveman](https://github.com/JuliusBrussee/caveman) has two separate adoption paths. Its concise-response skill changes output style only; it does not reduce input context and its instructions add input tokens. The local runtime is the relevant path for testing repeated tool-output/history compression. It stores original payloads locally before lossy compression and exposes recovery; local token counts are inferred estimates, not provider billing counters.

The local CLI requires Node.js 22.13 or later. Pin the version during a pilot:

```bash
npm install -g @caveman-ai/cli@5.1.0
caveman setup --install
caveman setup
```

Start with an ephemeral wrapper, not persistent provider configuration:

```bash
caveman wrap --off claude
caveman wrap claude
caveman status
```

`caveman wrap claude` is the one-session wrapper. `caveman claude` persistently enables the native integration; do not use that path until the ephemeral pilot passes and the generated host configuration diff is reviewed. Caveman stores recoverable originals locally (CCR). Review its local storage/retention and deletion controls, keep private Brain content and secrets out of hosted gateways, and verify recovery plus fail-open pass-through. Do not enable Caveman model auto-selection; AI Coding Hub remains the routing authority.

Caveman runtime is not installed by the Skills CLI. Installation commands above are references only; review upstream install/update and security documentation before execution.

## Optional engineering discipline plugin — Ponytail v5

[Ponytail](https://github.com/DietrichGebert/ponytail) is an MIT-licensed external ruleset/plugin. The upstream package and Claude Code plugin currently report v5.3.3. It encourages the smallest complete change after inspecting the relevant code, reusing existing code/platform features/dependencies, and retaining tests, validation, security and accessibility.

It is **optional**. Do not copy it into every project or let it override `core/instructions/AGENTS.md`, project instructions, the canonical task lifecycle or independent Review Loop verification.

Prefer a skill-only trial if the prompt is all that is needed:

```bash
npx skills add DietrichGebert/ponytail --skill ponytail -y -a claude-code
```

For Claude Code's full plugin (commands, lifecycle hooks and optional band UI), installation requires explicit approval after reviewing the upstream source and generated configuration:

```text
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

**Privacy and compatibility checks before plugin installation:**

- The plugin registers `SessionStart`, `SubagentStart` and `UserPromptSubmit` hooks and requires Node.js on PATH.
- Its task-board ledger is enabled by default and stores per-task metrics under `~/.config/ponytail/band/`; disable it for the initial pilot.
- Task-name transmission is enabled by default; disable it. Keep webhook URL/token empty.
- Do not run the optional historical-session import until its access to Claude Code session JSONL files has been explicitly approved.
- Pin the release, inspect all hooks/dependencies, install in user scope first, and test in a disposable repository/worktree.
- Treat `/ponytail-review` as advisory; retain the repository's independent verifier, tests and human approval.
- Do not use upstream benchmark percentages as guaranteed savings; reproduce a matched local evaluation.

The generic adoption policy, source-review notes, pilot steps and acceptance criteria are in [third-party Claude Code capability adoption](docs/third-party-claude-code-capability-adoption.md#14-ponytail-v533-reassessment-2026-12-04). **Documented here only; Ponytail has not been installed or enabled.**


## Optional anti-slop and visual explanation skills

These are source-derived candidates from the [12-Factor Factories and anti-slop guide](docs/12-factor-factories-and-anti-slop.md). They are not template dependencies and must not be installed automatically.

```bash
# Visual explanations, diagrams and focused HTML artifacts (user-scope / opt-in)
npx skills add humanlayer/skills --skill show-me -a claude-code

# TypeScript/JavaScript anti-slop rules (project-level mutation; inspect the diff)
npx skills add dmmulroy/anti-slop --skill install-anti-slop -a claude-code
```

Selection policy:

- **Show Me:** optional user-scope skill for visual explanations and design alignment. It does not replace browser/device verification, accessibility testing or the target design system. Upstream: https://github.com/humanlayer/skills/tree/main/plugins/show-me/skills/show-me (MIT).
- **Anti-Slop:** only for a selected TypeScript/JavaScript project after inspecting its current Oxlint setup, rules, license, dependencies and generated diff. The upstream skill vendors rules into the project; it is not a universal npm dependency. Upstream: https://github.com/dmmulroy/anti-slop (MIT).
- **Factory ESLint plugin:** use its rule documentation as examples for codebase-specific rules. Upstream recommends adapting rules rather than blindly importing the package: https://github.com/Factory-AI/eslint-plugin.
- **eslint-plugin-slop:** optional ESLint alternative; review every rule and prefer changed-code inspection. Its style opinions are not universal correctness rules: https://github.com/antfu/eslint-plugin-slop (MIT).
- **Python Slop Code Bench rules:** research input only until a maintained, licensed, compatible implementation is verified. Do not claim a reusable Python plugin exists based only on the talk.

Do not run the Anti-Slop installer from this generic template repository. Run it from the explicitly selected target project, review all modified files and package changes, run its tests plus the project's full checks, and retain a rollback diff. Keep the project's canonical lint/test tools and CI as the enforcement authority.
