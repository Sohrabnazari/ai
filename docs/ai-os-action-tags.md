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

Nothing here limits the work you give to AI. The built-in tags are a reviewed starting set; your own tags live in a file of your own and can describe any kind of work.

### Your own tags

Your tags go in `~/.config/ai-kit/action-tags.json` (or the file named by `AI_KIT_TAGS_FILE` or `--tags-file`). They overlay the built-in tags, can add any tag, and can override a built-in id (the installer tells you). The built-in catalog is never written.

```bash
python3 installer/manage.py tags                                   # list built-in and your tags
python3 installer/manage.py tags add frontend-dev --name "My frontend setup" \
  --pack frontend --pack review-loop --skill react-frontend-engineering \
  --external owner/repo:react-best-practices --gap "no design system yet"
python3 installer/manage.py tags show frontend-dev
python3 installer/manage.py install /path/to/project @frontend-dev           # dry run
python3 installer/manage.py install /path/to/project @frontend-dev --apply
python3 installer/manage.py tags remove frontend-dev                          # your tags only
```

A tag can list packs from this kit (installed), recommended skills (named), external skills as `owner/repo:skill` (printed as `npx skills add` commands, never run, review the source first), the bots and agents it provides, and gaps. A tag that lists a pack this kit does not have fails with a message pointing at the builder. Combine tags freely: `@web-frontend @frontend-dev`.

### Build a skill, an agent or a bot for a job

```bash
python3 tools/capability_builder.py new bot short-form-studio \
  --description "Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery" \
  --audience "creators who want polished short-form content without editing it themselves" \
  --stages "research,script,voiceover,motion graphics,edit,QA,delivery" \
  --for claude,cursor,grok,codex --tag short-form --out /path/to/project
python3 tools/capability_builder.py check /path/to/project   # fails while any [fill in: ...] is left
```

`new skill` and `new agent` work the same way. A bot gets a provider-neutral card (`bots/<name>/bot.md`) in the shape of a provider bot listing, a numbered workflow, tools, approval points and guardrails, plus native files for Claude (`.claude/agents`), Cursor (`.cursor/agents`), Grok (`.grok/agents`) and Codex (`.codex/agents`). The Codex and Grok files are written where each provider's manifest says they go, and are marked as drafts to confirm against that tool's own documentation. `--tag` adds the result to your tag so `@short-form` recalls it.

The `capability-builder` skill tells an AI agent how to do this end to end: understand the job, check what exists, choose skill, agent or bot, scaffold, fill in real content from research, prove it on a real task, tag it and hand it over. Ask any agent: "use capability-builder to make a bot that does X for Y."

The only built-in limits are three human approval points (publishing, spending money, messaging people or using their accounts) and no secrets in generated files. The builder writes structure; a person or an agent supplies the substance.
