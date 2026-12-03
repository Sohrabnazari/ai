# Plan: open action tags and a builder for skills, agents and bots

Goal: nothing in the kit should limit the work you do with AI. You can install a whole setup with one tag, add your own tags for any kind of work, and have an AI agent generate a new skill, agent or provider bot for a job, then tag it so it installs the same way.

Builds on the action tags in PR #262 (`registry/action-tags.json`, `@tag` in `installer/manage.py`).

## Design

1. **Your tags live outside the kit.** The built-in catalog stays reviewed and small. Your own tags go in a user file (`~/.config/ai-kit/action-tags.json`, or the file named by `AI_KIT_TAGS_FILE`, or `--tags-file`). They overlay the built-in ones, can add any tag and can override a built-in id (the installer says so). No pull request needed to add a tag.
2. **A tag can point anywhere.** Besides packs from this kit and recommended skills, a user tag can list external skills (`owner/repo:skill`, printed as `npx skills add` commands and never run) and the bots and agents it provides. Items that do not exist yet are recorded as gaps, not errors.
3. **Manage tags from the command line.** `manage.py tags` lists, `tags show ID`, `tags add ID ...`, `tags remove ID`. Only your own file is ever written.
4. **A builder scaffolds new capabilities.** `tools/capability_builder.py new skill|agent|bot NAME --description ...` writes the files for one job: a skill folder, a Claude agent, or a provider-neutral bot card plus native files for Claude, Cursor, Grok and Codex. `check` fails while any `[fill in: ...]` marker is left, so a half-written scaffold cannot ship by accident. `--tag ID` adds the result to a tag.
5. **A skill teaches the agent how to use it.** `capability-builder` tells an AI agent how to research the job, choose skill versus agent versus bot, scaffold, fill in real content, test, tag and hand over, with approval points for anything that publishes, spends or sends.

## Update after reading the action-tag spec (PR #261) and an AIDA-style bot catalogue

6. **Namespaced ids.** Tags may be dotted (`sohrab.creator.explainer-video`); the first segment is an owner boundary, not a limit on the kind of work.
7. **Layered registries.** Built-in, then org, then user, then project; a later layer overrides an earlier one and the installer says so. One earlier version of the user file is kept (`tags restore`).
8. **Richer tags.** Description, aliases (plain words resolve through `tags find`), version, requires (other tags, expanded first, cycles refused), approval gates, risks, verification and provenance.
9. **One canonical bot, many providers.** `bot.json` plus `bot.md` (only job, anti-jobs, wake and stay-quiet rules, reference files, stages, output rules, approval points where silence is not approval), a `RUNBOOK.md` for people and agents, golden cases, and generated files for Claude, Cursor, Grok, Codex, ChatGPT and Gemini. Creating a file never publishes.
10. **Lifecycle commands.** `export` regenerates provider files, `eval` checks structure, `extend` adds a stage to an existing bot.

## Guardrails (the only limits)

No secrets in generated files. A bot that publishes, spends money or messages people has a human approval point by default. Generated files are written only under the folder you give and never overwrite without `--force`. Everything else is yours to define.

## Not claimed

The native bot file formats for Codex and Grok are written to the locations each provider's manifest lists; their exact field names were not verified against those tools, so the builder marks them as drafts to confirm. The builder makes the structure; a person or agent supplies the substance.
