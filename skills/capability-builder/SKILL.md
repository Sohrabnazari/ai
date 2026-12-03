---
name: capability-builder
description: Design and build a new skill, agent or provider bot for any job the user wants AI to do, tag it so it installs with one @tag, and hand it over finished. Use when the user wants a new bot, agent or skill, wants to add an action tag for a kind of work, or says something like "make a bot that does X for Y".
---

# Capability builder

The user decides what AI does for them. Your job is to turn "I want AI to do X" into a working skill, agent or bot, tagged so it installs like everything else. Do not talk the user out of a job; build it, and say plainly what you could not verify.

## 1. Understand the job

Ask only what you cannot find out. You need: what the result is, who it is for, what inputs they have, what "good" means, and what must never happen without a human. Write the card first, in the shape used by provider bot listings: one sentence on what it makes and how, end to end, then who it is for.

> Makes short explainer videos, reels and carousels end to end: research, script, voiceover, coded motion graphics, edit, QA and delivery. For creators who want polished short-form content without editing it themselves.

## 2. Check what exists

Run `python3 installer/manage.py tags` and look in `skills/` and `packs/` of the kit and in the user's own skills folder. Reuse a tag or skill when it fits; extend rather than duplicate.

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
  --stages "research,script,voiceover,edit,QA,delivery" --for claude,cursor,grok,codex --tag <tag-id> --out <project>
```

Use `new skill` or `new agent` for those forms. Names are lowercase with hyphens. The tool never overwrites without `--force` and writes only under `--out`.

## 5. Fill in real content

Every `[fill in: ...]` must become concrete: named tools, commands, files, quality bars, example inputs and outputs. Research the domain first (official documentation, the user's existing work) and record sources next to the claims they support. Do not leave generic filler. Then run `python3 tools/capability_builder.py check <project>`; it fails while a marker is left.

## 6. Prove it

Run the capability on one small real task. Show the user the output and what went wrong. A native bot file for Codex or Grok is a draft until checked against that tool's own documentation; say so.

## 7. Tag and hand over

`--tag <id>` adds the result to the user's own tags file (`python3 installer/manage.py tags show <id>`). To install a setup by tag: `python3 installer/manage.py install <project> @<id>`. Report what was built, where it lives, how to install it, what was tested, and what is still a draft.

## Limits

Anything is allowed except what harms people or breaks the law. Three things always need a human: publishing or posting, spending money, and messaging people or using their accounts. Never put secrets or personal data in generated files.
