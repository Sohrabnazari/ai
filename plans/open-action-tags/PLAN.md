# Plan: open action tags, capability builder and optional AI bot teams

Goal: nothing in the kit should limit the work you do with AI. You can install a selected setup into a chosen project/workspace with one tag, add your own tags for any kind of work, and ask an AI agent to generate missing skills, agents, bots or coordinated bot teams.

Builds on merged PR #262 (`registry/action-tags.json`, `@tag` in `installer/manage.py`), then extends it through PR #267. The existing action-tag composition proposal is PR #261; do not create a second resolver, installer, orchestrator or task store.

## Design

1. **Your tags live outside the kit.** The built-in catalog stays reviewed and small. Your own tags go in a user file (`~/.config/ai-kit/action-tags.json`, or the file named by `AI_KIT_TAGS_FILE`, or `--tags-file`). Project tags live in `<project>/.ai/action-tags.json`. Adding a tag does not install it into every project.
2. **Installation is target-scoped and opt-in.** A user explicitly selects the project/workspace and invokes `install <target> @tag`. The default is a dry-run/plan; applying writes only to that target. Installing a tag makes its capabilities available; it does not start agents, create provider Bots, schedule routines or execute workflows.
3. **Manual invocation is the default runtime mode.** A task runs only when the user or an authorized AI agent invokes its action in the selected target. Scheduled, event-triggered and background execution are disabled until separately configured, tested and explicitly enabled by the owner.
4. **A tag can point anywhere.** Besides packs from this kit and recommended skills, a user tag can list external skills (`owner/repo:skill`, printed as `npx skills add` commands and never run automatically), and the bots/agents it provides. Items that do not exist yet are recorded as gaps, not silently ignored.
5. **Manage tags from the command line.** `manage.py tags` lists, `tags show ID`, `tags add ID ...`, `tags remove ID`. Only the selected user/project file is ever written.
6. **A builder scaffolds capabilities.** `tools/capability_builder.py new skill|agent|bot NAME --description ...` writes files for one job. Bot definitions include a canonical `bot.json` + `bot.md`, `RUNBOOK.md`, golden cases and provider projections. `check` refuses unfinished scaffolds. The current builder creates individual Bots; it does not yet generate or execute a multi-Bot team manifest.
7. **An AI agent completes the substance.** The `capability-builder` skill tells an AI agent to inspect existing work, choose skill vs agent vs bot, research the domain, fill the scaffold, run structural checks and real golden tasks, tag the result, prepare provider setup and report what is actually deployed.
8. **Provider deployment is an explicit lifecycle.** Generated files are drafts. Provider account creation/import, app connections, credentials, tool permissions and live execution are separate steps. An agent may perform supported steps when the host exposes the necessary authorized UI/API; otherwise it prepares exact instructions and asks the user to finish them.

## Update after reading the action-tag spec and AIDA-style Bot team

9. **Namespaced ids.** Tags may be dotted (`sohrab.creator.explainer-video`); the first segment is an owner boundary, not a limit on the kind of work.
10. **Layered registries.** Built-in, then org, then user, then project; a later layer overrides an earlier one and the installer says so. One earlier version of the user file is kept (`tags restore`).
11. **Richer tags.** Description, aliases (plain words resolve through `tags find`), version, requires (other tags, expanded first, cycles refused), approval gates, risks, verification and provenance.
12. **One canonical Bot, many provider projections.** `bot.json` + `bot.md` are the source of truth. Provider-specific files are generated from them and clearly labelled as drafts where compatibility is unverified.
13. **A team is a separate composition, not a giant Bot.** A future team manifest should define a coordinator, narrowly scoped members, workflow dependencies, handoff contracts, shared project references, permissions, budget/concurrency limits, approval gates, failure handling and verification. Use a single Bot for a single durable job; use a team only when multiple independent responsibilities and handoffs justify it.
14. **Sequential delegation is the safe default.** AIDA's CMO delegates one worker at a time. Parallelize only independent tasks with isolated ownership and compatible host support. Never broadcast the full conversation to every worker; pass a minimal brief, source references and explicit expected output.
15. **No default background work.** Bots may define wake/quiet conditions, but schedules, event triggers and autonomous routines remain off unless the owner explicitly requests and verifies them. A created or installed Bot is not an active routine.
16. **Team context is scoped.** Shared brand/project files are referenced by stable paths or approved knowledge sources. Do not copy private project files, credentials, customer records or provider account data into public templates or Global Brain.
17. **AIDA is a pattern, not a dependency.** Its public catalogue demonstrates specialist roles, anti-jobs, wake/quiet rules, shared references, sequential CMO delegation, draft-first handoffs and a distinct publishing gate. Do not copy its personal content, account identifiers, file paths or brand data.

## Proposed team manifest (not implemented by the current builder)

A future `team.json` should be versioned and provider-neutral. Minimum fields:

- `id`, `version`, `description`, `action_ids`, `owner`, `provenance`.
- `coordinator`: the accountable lead Bot/agent, its duties and anti-jobs.
- `members[]`: stable member id, one job, anti-jobs, provider projection, required skills/tools, allowed read/write scopes and expected outputs.
- `workflow`: ordered stages or a dependency DAG; default sequential handoffs; explicit conditions for safe parallelism.
- `handoff_contract`: task id, brief, input artifact references, expected output schema, source/provenance, status, unresolved questions and approval state.
- `shared_context`: project-scoped reference files or knowledge-source IDs, access mode and freshness policy.
- `activation`: `manual` by default; optional `scheduled` or `event` only after explicit owner enablement.
- `limits`: maximum workers, concurrency, retries, token/cost budget, wall-clock time and stop conditions.
- `approvals`: named gates for external writes, publishing, messaging, purchases, destructive changes, account access and production deployment.
- `verification`: member-level checks, independent final reviewer, golden cases and delivery manifest.
- `host_requirements`: required capabilities and adapter conformance, not just provider name.

Do not claim this schema, a team generator or cross-provider team execution exists until implemented and tested.

## AIDA-derived example: explainer video

`sohrab.creator.explainer-video` may resolve to a producer/coordinator plus research, script/storyboard, asset-rights, voice/audio, motion-graphics, editor and independent QA roles. The coordinator owns the brief and handoffs, not every specialist's work. The workflow should be:

1. Intake and scope the brief.
2. Research and verify claims; hand off source ledger.
3. Draft script/storyboard; stop for editorial approval.
4. Collect assets and rights evidence after approval.
5. Produce voice/audio and motion assets.
6. Edit/render platform variants.
7. Independently verify duration, dimensions, audio, captions, visual defects and source/license evidence.
8. Deliver editable source, final media, captions, thumbnail and QA manifest.
9. Publishing is a separate action and requires approval of the exact destination and payload.

This workflow may run as one AI agent using task-scoped specialist skills, as several agents in a local harness, or as provider-native Bots where the host supports delegation. The canonical team/workflow definition must survive all three options.

## Provider and host boundaries

- **Grok Bot:** supports durable personal Bots, a primary Bot that coordinates other Bots, skills/routines and Team Bots. A Team Bot is a shared Bot with team-level permissions and shared resources; it is not automatically equivalent to a roster of separate specialist Bots. Verify the required delegation and computer/tool features in the target account.
- **ChatGPT:** a Dot can hold ongoing responsibility and use connected apps/cloud computer where available. A Brain remote MCP/App can expose action discovery and approved tools in compatible ChatGPT workspaces. Do not assume a Dot can import arbitrary provider Bot files or that every account has custom MCP write access.
- **Claude/Codex/IDE agents:** use provider-native agent/skill files and invoke the same project-scoped Brain action/tool contracts where supported.
- **Other hosts:** add adapters only after documenting the actual create/import, tools, delegation, memory, approval and execution capabilities.

A provider projection is an instruction/configuration export, not proof of provider deployment. Report states separately: generated, structurally checked, provider format verified, imported/created, connected, test-run, approved for production, routine enabled.

## Lifecycle and acceptance criteria

- [x] Merged action-tag installer exists; user/project action registries and capability builder are being extended in PR #267.
- [x] Individual Bot scaffold has canonical files, provider exports, runbook and structural/golden-case scaffolding.
- [ ] Add a team manifest schema and validator.
- [ ] Add a team builder that creates only the coordinator and specialist members required by a brief.
- [ ] Add typed handoff artifacts and workflow dependency validation.
- [ ] Add project/workspace-scoped plan/apply and activation status; installing must not execute.
- [ ] Add provider capability discovery and deployment/run verification adapters.
- [ ] Run real host-specific golden tests; structural evaluation alone is insufficient.
- [ ] Add idempotent retry, partial failure, cancellation, budget and no-data tests.
- [ ] Prove that scheduled/event execution stays disabled until explicit enablement.
- [ ] Human review before enabling external writes, publishing, account access, spending or production changes.

## Guardrails

No secrets in generated files. No project data in public definitions. No default schedules or background runs. No silent publishing, sending, spending, deleting, permission changes or production deployment. Generated files are written only under the selected output folder and never overwrite without explicit force. Everything else is open to user-defined work, subject to law, platform terms and safety requirements.

## Not claimed

The current builder creates individual skill/agent/Bot scaffolds and provider projections. It does not yet create a team manifest, orchestrate multiple provider Bots, deploy provider accounts automatically, or prove runtime behavior across providers. Grok/Codex/ChatGPT/Gemini projection formats still require host-specific verification.