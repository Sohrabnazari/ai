# AI OS action tags: install the right setup for any project

This guide turns the Brain/AI template into one installable "AI OS": choose what you are about to do (an action tag) and the installer pulls in the matching packs, then lists the skills to add. It is written so an AI agent can implement and extend it from this file alone.

## Why this is a correct AI-native engineering setup

- **One source of truth.** `registry/action-tags.json` maps what a person wants to do to packs (installable, dependency-resolved) and skills (task guidance). Nothing is duplicated; tags only point at packs and skills that already exist.
- **Safe by construction.** Tags expand to pack names inside `installer/manage.py`, so every existing guarantee still applies: dry-run by default, lockfile, conflict detection, no overwriting project files, rollback.
- **Honest status.** A tag is `available` only when its packs exist and no gap is open. `partial` and `planned` tags must list their gaps, and the installer prints them at plan time. The validator enforces this, so the catalog cannot over-claim.
- **Evidence-gated languages.** A language is `supported` only if the catalog cites a skill that covers it, and `planned` languages may not claim evidence.
- **Context economy.** Install only the tags a project needs; unused packs never enter the agent's context.

## Use it

```bash
python3 installer/manage.py tags
python3 installer/manage.py plan /path/to/project @fullstack @ai-os-core
python3 installer/manage.py install /path/to/project @short-form-social --apply
python3 installer/manage.py plan /path/to/project @video-studio
```

`@tag` and plain pack names can be mixed; duplicates are removed. The plan ends with `Recommended skills for the selected tags`, installed with the existing skill command (`npx skills add Sohrabnazari/ai --skill <name> -y -a claude-code`).

## Tag catalog

| Tag | For | Status | Packs | Open gaps |
| --- | --- | --- | --- | --- |
| `ai-os-core` | Every project: agent profiles, efficiency, skill catalog | available | agent-intelligence, claude-ultra-efficiency, agent-skills-catalog | none |
| `web-frontend` | React/TypeScript web apps, realtime UIs | available | frontend, review-loop | none |
| `web-design` | UI and web design delivery | available | frontend, design-system | none |
| `backend` | APIs, data, security, services | available | production-engineering | none |
| `fullstack` | Frontend plus backend products | available | frontend, review-loop, production-engineering | none |
| `ai-agents` | Multi-agent and workflow systems | available | multi-agent-orchestration, langgraph-orchestration, dify-workflows, claude-multi-model | none |
| `video-editing` | Video editing and media pipelines | available | media-production, video-editing | none |
| `short-form-social` | YouTube Shorts, Instagram Reels, TikTok | available | media-production, media-shorts, personal-visibility | none |
| `video-studio` | Conversational AI studio for animated explainers and vertical short-form production | available | media-production, media-shorts, video-editing | none |
| `personal-brand` | Personal brand, career, community | available | personal-visibility-os, personal-visibility, career-intelligence | none |
| `learning` | Architecture study and learning journeys | available | architecture-learning-lab | none |
| `data-ml` | Data pipelines, notebooks to production, model evaluation, MLOps, privacy | partial | production-engineering, claude-ultra-efficiency | no dedicated pack, no evaluation or data-quality templates |
| `devops` | CI/CD, containers, IaC, observability, release and rollback, secrets | partial | production-engineering, claude-ultra-efficiency | no dedicated pack, no pipeline or IaC templates, no cloud-provider guidance |

## Language and skill support audit

Supported with cited evidence: TypeScript/JavaScript, Go, PHP, Python via `python-engineering`, Java via `java-engineering`, C# via `csharp-engineering`, Swift/Dart mobile via `mobile-engineering`, data/ML guidance via `data-ml-engineering` and DevOps guidance via `devops-engineering` (plus Docker, RabbitMQ, concurrency and distributed-systems guidance in `polyglot-application-engineering`).

No language is currently `planned`. Rust and Kotlin (including Android-native) are intentionally out of scope and are not listed as supported.

Not yet covered by any pack, grouped by the tag that needs them:

- `data-ml` and `devops` have skills but no dedicated packs (templates, tooling, provider guidance); they stay `partial` until a pack closes those gaps.
- Mobile has no dedicated tag; `mobile-engineering` is attached to `fullstack`.

## Roadmap, in order

1. ~~`media-shorts` pack~~ done: closes `short-form-social`.
2. ~~`video-editing` pack~~ done: closes `video-editing`.
3. ~~`design-system` pack: tokens, accessibility and visual QA, handoff (closes `web-design`).~~ Done.
4. ~~Language skills: Python, Java, C# and mobile (Swift/Dart).~~ Done. Rust and Kotlin are out of scope.
5. Dedicated `data-ml` and `devops` packs (skills done), then promote both tags to `available`.
6. ~~Promote project templates to reference these tags.~~ Done for `backend` (tag `backend`) and `fullstack` (tag `fullstack`): both are `available` with real packs. `monorepo`, `microservices` and `ai-native-production` stay `planned` until a pack covers them. `tests/platform/validate_project_templates.py` checks pack and tag references.

Each step is one pack plus its skill, a catalog update that removes the gap, and a passing `tests/platform/validate_action_tags.py`.

## Agent implementation guide

1. Add or change a pack under `packs/<id>/` with a `manifest.json`, and register it in `registry/packs.json`.
2. Add skills under `skills/<name>/SKILL.md` and register them in `registry/skills.json`.
3. Edit `registry/action-tags.json`: point the tag at the new pack and skills, remove closed gaps, and set `status` to `available` only when no gaps remain.
4. Run `python3 tests/platform/validate_action_tags.py` and `python3 -m unittest tests/installer/test_action_tags.py -v`.
5. Open one pull request per pack, and do not claim a tag or language as supported without evidence in the catalog.

## Add your own tags and build new capabilities

Nothing here limits the work you give to AI. The built-in tags are a reviewed starting set; your own tags can describe any kind of work, and an agent can build the skill, agent or bot behind a tag. This follows the action-tag contract in `docs/action-tag-driven-ai-os-composition.md` (PR #261): dotted identifiers, an open catalog, layered registries, install-or-generate, one canonical bot definition with provider exports.

### Naming and layers

Tags are lowercase and may be dotted: `software.frontend.build`, `team.marketing.campaign-launch`, `sohrab.creator.explainer-video`. The first segment is an owner and collision boundary, not a restriction on the kind of work. Registries are layered, lowest first:

| Layer | Where | Written by |
|---|---|---|
| built-in | `registry/action-tags.json` | the kit, by pull request |
| org | the file named by `AI_KIT_ORG_TAGS_FILE` | your organization |
| user | `~/.config/ai-kit/action-tags.json`, `AI_KIT_TAGS_FILE` or `--tags-file` | you |
| project | `<project>/.ai/action-tags.json` | the project |

A later layer overrides an earlier one with the same id, and the installer says so; nothing is replaced silently. The built-in catalog is never written. `tags add` keeps one earlier version of your file, and `tags restore` undoes the last change (run it again to undo the undo).

### Your own tags

```bash
python3 installer/manage.py tags                                   # list every layer, with its source
python3 installer/manage.py tags find grok bot explainer reels      # plain words -> ids, names, aliases, descriptions
python3 installer/manage.py tags add sohrab.creator.explainer-video \
  --name "Explainer video creator" --description "Makes short explainer videos end to end" \
  --alias "make a grok bot for explainer reels" --pack frontend --skill react-frontend-engineering \
  --external owner/repo:react-best-practices --requires base.setup.install \
  --gate "publishing" --gate "asset rights" --verify "duration check" --gap "no voice provider chosen"
python3 installer/manage.py tags show sohrab.creator.explainer-video
python3 installer/manage.py install /path/to/project @sohrab.creator.explainer-video          # dry run
python3 installer/manage.py install /path/to/project @sohrab.creator.explainer-video --apply
python3 installer/manage.py tags add proj.a.b --scope project --project /path/to/project --skill s1   # project layer
python3 installer/manage.py tags remove sohrab.creator.explainer-video                        # your file only
python3 installer/manage.py tags restore
```

A tag can list packs from this kit (installed), recommended skills (named), external skills as `owner/repo:skill` (printed as `npx skills add` commands, never run; review the source first), other tags it requires (expanded first; a cycle is an error), the bots and agents it provides, approval gates (printed as a notice at install), risks, verification checks, a version, and gaps. A tag that lists a pack this kit does not have fails with a message pointing at the builder. Combine tags freely.

### Build a skill, an agent or a bot for a job

```bash
python3 tools/capability_builder.py new bot explainer-reels \
  --description "Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery" \
  --audience "creators who want polished short-form content without editing it themselves" \
  --stages "research,script,voiceover,motion graphics,edit,QA,delivery" --uses files,network,code \
  --for claude,cursor,grok,codex,chatgpt,gemini --tag sohrab.creator.explainer-video --out /path/to/project
python3 tools/capability_builder.py check /path/to/project/bots/explainer-reels    # fails while any [fill in: ...] is left
python3 tools/capability_builder.py eval  /path/to/project/bots/explainer-reels    # structure, approval rule, golden cases, license, secrets
python3 tools/capability_builder.py extend /path/to/project/bots/explainer-reels --stage subtitles --after voiceover
python3 tools/capability_builder.py export /path/to/project/bots/explainer-reels --for all   # regenerate provider files
```

`new skill` and `new agent` work the same way. A bot is one canonical definition: `bot.json` (id, version, actions, stages, what it uses, license, author, secret names only) and `bot.md`, the card in the shape of a provider bot listing, with the fields a specialist bot needs (only job, anti-jobs, when it wakes, when it stays quiet, voice, reference files, numbered workflow, output rules, tools, approval points where silence is not approval, guardrails, example requests, conversation starters, done-when). Beside them sit `RUNBOOK.md` (how a person or an AI agent installs, runs, tests, deploys and rolls it back) and `tests/cases.json` (golden cases with must and must-not lists). Provider files are generated from the canonical definition for Claude (`.claude/agents`), Cursor (`.cursor/agents`), Grok (`.grok/agents`), Codex (`.codex/agents`), and paste-ready definitions for a ChatGPT custom GPT and a Gemini Gem (`exports/`). Creating a file never publishes a bot to a provider account; a person does that, following the runbook.

`eval` is a structural evaluation: it reads files and cannot show that a bot behaves well, so run the golden cases against the real bot too. The Codex, Grok, ChatGPT and Gemini formats and publishing steps are written to the locations the provider manifests list, or as paste-ready text, and are drafts until checked against each tool's own documentation.

The `capability-builder` skill tells an AI agent how to do all of this end to end: understand the job, find what exists, choose skill, agent or bot, scaffold, fill in real content from research, prove it, tag it and hand it over. Ask any agent: "use capability-builder to make a bot that does X for Y."

The only built-in limits are three human approval points (publishing, spending money, messaging people or using their accounts) and no secrets in generated files. The builder writes structure; a person or an agent supplies the substance.

### AIDA-style Bot teams: what the example actually demonstrates

The public [AIDA Bot Team catalogue](https://aida-bot-team.vercel.app/) lists 25 specialist Grok Bots across coordination, ideas/research, writing, design/production, publishing and interaction. It exposes 24 Grok Bot template links; one listed Bot has no template link. The page says users must separately connect accounts, tools and reference files. Treat it as a concrete role/instruction catalogue, not a downloadable multi-agent runtime or proof that all integrations are automatically provisioned.

The useful design patterns are:

- **Coordinator and functional owner:** a chief-of-staff Bot monitors usage and coordination; a CMO owns the content workflow and assigns work. The coordinator does not become a second content creator.
- **One job and anti-jobs per specialist:** idea research, scriptwriting, carousel design, asset discovery, video editing and publishing are separate responsibilities. Each Bot says what it must not do.
- **Wake and quiet conditions:** specialists are invoked only by a matching request, approved upstream artifact or explicitly enabled routine. They remain quiet outside their remit.
- **Shared references:** brand voice, content rules and project files are named as inputs. Their actual filesystem/app access is provisioned separately.
- **Minimal sequential handoffs:** the CMO delegates to one specialist at a time and sends a short brief rather than forwarding the entire conversation.
- **Approval gates:** idea → writing approval → script approval → asset/edit approval → final review → separate publishing approval. Silence is never approval.
- **Usage-aware coordination:** the chief-of-staff monitors excessive usage and unnecessary routines. Heavy tasks can be routed to another authorized execution environment.

The public page describes an AIDA-specific setup, including a custom `SendToAgent` handoff instruction. Do not assume that mechanism is a public, portable API. Verify the actual delegation tool exposed by each target host.

Grok's official product documentation separately describes durable personal Bots, a primary Bot that coordinates other Bots, reusable skills and routines, and Team Bots. A Grok Team Bot is a shared Bot with team roles, apps, secrets and files; it is not the same thing as a roster of separate specialist Bots. Grok also recommends creating a focused Bot when a job has a long-lived owner, while keeping the roster small. Sources: [Grok Bots](https://docs.grok.com/grok-bot/bots), [Team Bots](https://docs.grok.com/grok-bot/team-bots), and [Skills and routines](https://docs.grok.com/grok-bot/skills-routines-and-automations).

### Do not run everywhere by default

An action tag is a capability selector, not a global activation switch.

- User/org tags are definitions that can be installed into a specifically selected project or workspace.
- Project tags and installed files affect only that project/workspace.
- Installing a tag makes its packs, skills and bot definitions available; it does not launch agents, create provider accounts, connect tools or start routines.
- Manual invocation for a named task and target is the default.
- Schedules, event triggers, autonomous/background execution and provider routines remain disabled until explicitly requested, configured, tested and enabled by the owner.
- If an AI host cannot execute a capability itself, it can still generate the instructions, provider configuration, runbook and deployment plan, or delegate to another authorized agent/runtime that can. It must report the actual limitation and deployment state.

The lifecycle must distinguish: generated → structurally validated → provider-format verified → imported/created in the provider → connected to required tools/accounts → test-run → approved for production → optional routine enabled. A file export is not a deployed Bot; a deployed Bot is not proof of a successful workflow run.

### Team composition contract (future capability)

The current builder creates individual skills, agents and Bots. It does not yet create or orchestrate a multi-Bot team. A future team manifest should define:

- A coordinator, its one responsibility, anti-jobs and escalation path.
- Specialist members with one job each, allowed tools, project-scoped read/write permissions and expected outputs.
- An ordered workflow or dependency DAG; sequential delegation by default and parallel execution only for independent tasks.
- Typed handoff envelopes containing a task brief, source/artifact references, expected output, provenance, status, open questions and approval state.
- Shared knowledge references and freshness rules without copying private data into public templates.
- Maximum workers/concurrency, retry limits, idempotency keys, usage/cost budgets, timeouts and stop conditions.
- Wake/quiet conditions and activation mode; manual by default, scheduled/event modes opt-in.
- Independent verification and human gates for external writes, publishing, messaging, spending, account use, destructive operations and production deployment.
- Host capability requirements and explicit unsupported-feature reporting.

For `sohrab.creator.explainer-video`, a coordinator can hand approved artifacts to research, script/storyboard, asset-rights, voice/audio, motion-graphics/editing and independent QA specialists. The user can choose to run it once through a local agent harness, generate a Grok Bot setup, or prepare a ChatGPT/Claude/Codex-compatible setup. These are distinct deployment targets over the same portable action and workflow definition.

Do not generate 25 persistent Bots automatically. Start with one Bot or task-scoped agent and add durable specialist Bots only when separate context, tools, lifecycle or approval boundaries justify them. This keeps cost and maintenance proportional to the actual workflow.
