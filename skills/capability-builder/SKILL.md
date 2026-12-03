---
name: capability-builder
description: Design and build a new skill, agent or provider bot (Grok, ChatGPT, Gemini, Claude, Cursor, Codex) for any job the user wants AI to do, give it a namespaced action tag such as sohrab.creator.explainer-video so it installs with one @tag, and hand it over tested. Use when the user wants a new bot, agent or skill, wants to add or find an action tag, or says something like "make a bot that does X for Y".
---

# Capability builder

The user decides what AI does for them. Your job is to turn "I want AI to do X" into a working skill, agent or bot, tagged so it installs like everything else. Do not talk the user out of a job; build it, and say plainly what you could not verify.

## 1. Understand the job

Ask only what you cannot find out. You need: what the result is, who it is for, what inputs they have, what "good" means, and what must never happen without a human. Write the card first, in the shape used by provider bot listings: one sentence on what it makes and how, end to end, then who it is for.

> Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery. For creators who want polished short-form content without editing it themselves.

## 2. Check what exists

Run `python3 installer/manage.py tags find <words from the request>` (it matches ids, names, aliases and descriptions), then look in `skills/` and `packs/` of the kit and in the user's own skills folder. Reuse a tag or skill when it fits; extend rather than duplicate (`capability_builder.py extend` adds a stage to an existing bot).

Action tags are `namespace.domain.name`, lowercase with hyphens: `sohrab.creator.explainer-video`, `team.marketing.campaign-launch`, `software.frontend.build`. The namespace says who owns it and avoids collisions; it does not restrict the kind of work. Tags are layered built-in, then org (`AI_KIT_ORG_TAGS_FILE`), then the user's file, then the project's `.ai/action-tags.json`; a later layer overrides an earlier one and the installer says so.

## 3. Choose the form

| Form | Pick it when | Result |
|---|---|---|
| Skill | An agent needs know-how it can apply inside any session | `skills/<name>/SKILL.md` |
| Agent | One role should run in its own context, with its own tools and model | `.claude/agents/<name>.md` |
| Bot | A whole end-to-end job with stages, tools and approval points, possibly for several providers | `bots/<name>/bot.md` plus native files for Claude, Cursor, Grok, Codex |
| Tag | The user wants to install or recall a setup by name | an entry in the user's tags file |

When unsure, build the bot card first; skills and agents can be cut from it later.

## 4. Scaffold

```bash
python3 tools/capability_builder.py new bot <name> --description "<card sentence>" --audience "<who it is for>" \
  --stages "research,script,voiceover,edit,QA,delivery" --uses files,network,code \
  --for claude,cursor,grok,codex,chatgpt,gemini --tag <namespace.domain.name> --out <project>
```

A bot gets one canonical definition (`bots/<name>/bot.json` and `bot.md`), a `RUNBOOK.md` that tells an agent how to install, run, test and deploy it, golden cases in `tests/cases.json`, and provider files generated from the canonical one. Use `new skill` or `new agent` for those forms. The tool never overwrites without `--force` and writes only under `--out`. After editing the canonical files, regenerate every provider file with `capability_builder.py export bots/<name> --for all`; never hand-edit a provider file.

## 5. Fill in real content

Every `[fill in: ...]` must become concrete. A specialist bot needs, in this order: its **Only job** (one outcome), its **Anti-jobs** (what it must refuse or hand to another bot), when it **wakes** and when it **stays quiet**, voice and style rules, the shared **reference files** it reads first, numbered **workflow stages** with the artifact each produces, **output rules** (for example "show the draft, then stop"), the tools it may use and where it may write, **approval points** ("silence is not approval"), guardrails, example requests, conversation starters and golden cases. Name tools, commands, files and quality bars; research the domain first (official documentation, the user's existing work) and record sources next to the claims they support. Scheduled or routine runs stay off unless the owner asks. Do not leave generic filler.

Then run `capability_builder.py check <project>` (fails while a marker is left) and `capability_builder.py eval bots/<name>` (structure, the approval rule, at least three golden cases, license, no secret values). `eval` reads files; it does not run the bot.

## 6. Prove it

Run the capability on one small real task and on each golden case. Show the user the output and what went wrong. Native files for Codex, Grok, ChatGPT and Gemini are drafts until a person has checked them against that tool's own documentation and created the bot there; creating a file never publishes anything. `export` prints what each target must be checked for (files, schedule, network, code).

## 7. Tag and hand over

`--tag <id>` adds the result to the user's own tags file (`python3 installer/manage.py tags show <id>`; `tags restore` undoes the last change). Add aliases, approval gates and a description with `tags add`. To install a setup by tag: `python3 installer/manage.py install <project> @<id>`. Report what was built, where it lives, how to install it, what was tested, and what is still a draft.

## Limits

Anything is allowed except what harms people or breaks the law. Three things always need a human: publishing or posting, spending money, and messaging people or using their accounts. Never put secrets or personal data in generated files.

## 8. Build only the execution surface the user asked for

Installing a tag is scoped to the target the user names. Never install a capability into every repository, workspace or provider by default. The normal flow is: inspect target → show plan → get approval to apply → install into that target → report what is available. Installation does not start a Bot, agent, routine or background worker.

Manual invocation is the default. Run an action only when the user or an authorized agent invokes it for a specific task and target. Scheduled, event-triggered and background runs stay disabled unless the owner explicitly asks to enable them, the host supports them, and a safe test has passed.

Distinguish these states in every handoff: generated, structurally checked, provider-format checked, imported/created in the provider, connected to required apps/tools, test-run, approved for production, and routine enabled. Do not call a generated Markdown/TOML export a deployed Bot. If provider deployment needs a UI step or account permission that the agent cannot perform, give the user exact steps and leave the state pending.

## 9. Decide whether this is one Bot or a team

Use one skill or task-scoped agent when the work is a repeatable procedure or a single bounded responsibility. Create a persistent Bot only when it needs an independent long-lived job, context or provider lifecycle. Create a coordinated team only when distinct responsibilities have real handoffs, different tools/permissions, or approval boundaries. Do not create a large roster just because a task has many steps.

AIDA's public Grok Bot catalogue is a useful pattern: a chief-of-staff/CMO coordination layer, narrow specialists, explicit anti-jobs, wake and quiet conditions, shared reference files, one-at-a-time delegation, draft-first handoffs and a separate publishing gate. The catalogue lists 25 Bots across idea/research, writing, design/production, publishing and interaction. It is a role/workflow design example, not evidence that the same runtime or integrations exist in every provider.

For a team, define (the current builder does not yet scaffold this manifest):

- A coordinator with one job: intake, assign, track handoffs, manage budget and report. It must not redo specialist work unless explicitly assigned.
- Members with one job each, explicit anti-jobs, wake/quiet rules, tools, read/write scope and expected artifacts.
- A workflow DAG or ordered stages. Sequential delegation is the default; parallel work needs independent inputs and isolated outputs.
- Minimal handoff envelopes: task/brief, source references, required output, provenance, status, open questions and approval state. Do not forward the entire conversation by default.
- Shared project references with scoped access; no credentials or private data in public bot definitions.
- Retry/idempotency rules, concurrency and usage budgets, stop conditions, escalation and partial-completion reporting.
- Independent QA and human approval gates for publishing, messaging, spending, account use, destructive operations and production deployment.

Use the canonical team definition to generate provider-specific members only where the provider actually supports them. If a host supports only one agent, let that agent execute the same workflow using task-scoped skills/subagents or report the unsupported delegation feature. Never pretend that provider exports create a working team automatically.

## 10. Explainer-video team example

For `sohrab.creator.explainer-video`, a reasonable first composition is a coordinator plus researcher, script/storyboard specialist, asset-rights researcher, voice/audio producer, motion-graphics/editor and independent media reviewer. The coordinator should pass approved artifacts between stages, not broadcast the full brief to everyone. Require approval after the script/storyboard and before publishing. Delivery includes final variants, editable source, subtitles, thumbnail, source/license ledger and QA report. Publishing is a separate action.

The user may ask Brain to run this once using available agents, generate a Grok Bot team, or prepare a ChatGPT/Claude/Codex-compatible setup. These are different deployment modes. Ask for the target only if it cannot be inferred; otherwise generate the portable definition and show the target-specific plan.
