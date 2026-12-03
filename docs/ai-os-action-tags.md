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
```

`@tag` and plain pack names can be mixed; duplicates are removed. The plan ends with `Recommended skills for the selected tags`, installed with the existing skill command (`npx skills add Sohrabnazari/ai --skill <name> -y -a claude-code`).

## Tag catalog

| Tag | For | Status | Packs | Open gaps |
| --- | --- | --- | --- | --- |
| `ai-os-core` | Every project: agent profiles, efficiency, skill catalog | available | agent-intelligence, claude-ultra-efficiency, agent-skills-catalog | none |
| `web-frontend` | React/TypeScript web apps, realtime UIs | available | frontend, review-loop | none |
| `web-design` | UI and web design delivery | partial | frontend | design-system and visual QA pack; design handoff contract |
| `backend` | APIs, data, security, services | available | production-engineering | none |
| `fullstack` | Frontend plus backend products | available | frontend, review-loop, production-engineering | none |
| `ai-agents` | Multi-agent and workflow systems | available | multi-agent-orchestration, langgraph-orchestration, dify-workflows, claude-multi-model | none |
| `video-editing` | Video editing and media pipelines | partial | media-production | timeline/NLE workflow pack; captions and colour checklists |
| `short-form-social` | YouTube Shorts, Instagram Reels, TikTok | partial | media-production, personal-visibility | platform format/safe-area specs; hook, caption and thumbnail templates; posting calendar and analytics loop |
| `personal-brand` | Personal brand, career, community | available | personal-visibility-os, personal-visibility, career-intelligence | none |
| `learning` | Architecture study and learning journeys | available | architecture-learning-lab | none |

## Language and skill support audit

Supported with cited evidence: TypeScript/JavaScript, Go, PHP (plus Docker, RabbitMQ, concurrency and distributed-systems guidance in `polyglot-application-engineering`).

Planned, with no skill yet: Python, Rust, Java/Kotlin, C#, Swift/Dart (mobile). They are listed in the catalog as `planned` so agents do not assume coverage.

Not yet covered by any pack, grouped by the tag that needs them:

- `web-design`: design tokens, accessibility and responsive audit, visual regression evidence.
- `video-editing` and `short-form-social`: editing workflow, subtitle and caption QA, vertical-format specs per platform, hook/caption/thumbnail templates, publishing calendar with analytics review.
- Mobile, data/ML and DevOps/infrastructure have no tag yet.

## Roadmap, in order

1. `media-shorts` pack: platform specs, hook/caption/thumbnail templates, calendar and review loop (closes `short-form-social`).
2. `video-editing` workflow pack: timeline, captions, colour and delivery checklists (closes `video-editing`).
3. `design-system` pack: tokens, accessibility and visual QA, handoff (closes `web-design`).
4. Language skills for Python, then Rust and Java/Kotlin, then mobile.
5. Promote the planned `backend`, `fullstack`, `monorepo` project templates in `registry/project-templates.json` to reference these tags.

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

### What an AIDA-style bot team adds

A public catalogue of 25 specialist Grok bots for one creator's content workflow shows the shape worth copying: each bot has a single job, explicit anti-jobs, wake and stay-quiet rules, shared reference files, output rules such as "show the draft and stop", and no posting or scheduling without an explicit yes. A chief-of-staff and a CMO bot hand work to the others one at a time. That is a workflow composed of bots, not one big bot: build each bot with `new bot`, tag the set, and let a coordinating bot or the kit's orchestration hand work between them. The catalogue shows no export feature, and it covers Grok only; the portable definition and provider exports here are the part it lacks.
