# Skills and plugins catalog

Candidate Claude Code skills and plugins, with fit, install commands, and how to share them across your own machines and with coworkers. Source: a skill audit of a banking docs-portal project (Next.js, Ant Design). Fit ratings are for that project; re-rate them per project. Install commands were taken from each project's marketplace file on 2026-12-03 and have not been run from this repo.

Nothing here is installed by this kit. The kit copies files and does not manage plugins (see [install-later.md](../install-later.md)).

The same data is installable as the `agent-skills-catalog` pack (`packs/agent-skills-catalog/`): a machine-readable `catalog.json`, a read-only `skills_catalog.py plan --agent <name>` and an AI runbook (`INSTALL.agent.md`) that any agent in this repo can follow. Plugins are Claude-only, so other agents get the text-only skills.

Claude Code mods (aitmpl) are assessed in [ai-native-mods-and-skills-adoption.md](ai-native-mods-and-skills-adoption.md).

## Decisions

| Item | Fit | Decision | Reason |
|---|---|---|---|
| `frontend-design` | Partial | Install | Helps new screens. Check it against the project's design system (Ant Design) first. |
| `mcp-builder` | Low | Install, user scope | Useful only when you build an MCP server. |
| `skill-creator` | Yes | Already available | Anthropic plugin. |
| `webapp-testing` | Yes | Already in the project | Nothing to do. |
| `find-skills` | Low | Skip for Claude | Tells Claude to run `npx skills add/update`, which creates symlinks and a `.grok/skills` folder in the repo. |
| `impeccable` | Low | Skip | Runs a hook after every edit. Overlaps `antislop-ui` and `design-taste-frontend`. |
| `champion-kit` | No | Skip | Hackathon and team-adoption reporting. Harmless. |
| `ponytail` full plugin | Conflicts | Do not enable by default | Lifecycle hooks and optional task ledger/webhook/statusline behavior overlap the kit's own hooks and usage/task authorities. Prefer the separate skill-only entry in the machine catalog. |
| `superpowers` | Conflicts | Keep opt-in / selectively reuse | Its brainstorming, planning, TDD and review skills overlap existing workflows; worktree guidance must not override the kit's one-ticket/one-worktree owner. |
| `gstack`, `ECC` (everything-claude-code) | Conflict | Skip | Their own commit, push and PR commands, hooks and memory override the repo's rules (no AI attribution, no pushes to protected branches). |
| `claude-mem` | No | Skip for regulated repos | Stores full tool input and output in a local SQLite database, sends usage data unless disabled, edits shell startup files. |
| `hookify` | Medium | Evaluate, opt-in | Generates project-local Markdown rules and dynamic hooks. Review generated regex rules; never replace deterministic core safety hooks. |
| `ralph-loop` | Medium | Evaluate, opt-in | Stop-hook-driven loop overlaps `loop-harness`; require explicit iteration, time and cost limits. |
| `security-guidance` | High | Evaluate, opt-in | Adds security warnings and LLM diff/commit review. Source diffs may be sent to configured model endpoints; require data-classification approval. |
| `code-review` | Medium | Evaluate, opt-in | Parallel PR review overlaps supervised-code-review. Use as a second opinion; independently verify findings and disable automatic comments unless approved. |
| `ponytail` skill-only | High | Evaluate, opt-in | Minimal-change/YAGNI guidance without the full plugin's lifecycle hooks; compare against core instructions before enabling. |
| `subagents-pane` | Optional | Skip | Comes from a 2-star repository. Writes prompt snippets to disk every second. |
| `best-claude-skills` | Unknown | Not checked | No source found. It is not in aitmpl's plugin list. |

The skipped items come from widely used repositories. They are skipped for conflicts with this setup, not because their sources are unsafe.

## Install commands

Run inside Claude Code, one block per source.

```text
# Official Anthropic skills (frontend-design, mcp-builder, webapp-testing, skill-creator and more)
/plugin marketplace add anthropics/skills
/plugin install example-skills@anthropic-agent-skills

# aitmpl, a third-party marketplace (champion-kit, subagents-pane)
/plugin marketplace add https://www.aitmpl.com/marketplace.json
/plugin install champion-kit@aitmpl
/plugin install subagents-pane@aitmpl

# impeccable (hook after every edit)
/plugin marketplace add pbakaus/impeccable
/plugin install impeccable@impeccable

# ponytail full plugin (opt-in; lifecycle hooks and optional ledger/webhook)
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail

# ponytail skill-only (preferred low-impact trial; no plugin hooks)
npx skills add DietrichGebert/ponytail --skill ponytail -y -a claude-code

# superpowers (creates worktrees on its own)
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace

# gstack (own ship, PR and push commands); run /gstack:gstack-setup afterwards
/plugin marketplace add garrytan/gstack
/plugin install gstack@gstack

# Individual Anthropic engineering plugins (all opt-in; inspect hooks/data flow first)
/plugin marketplace add anthropics/claude-plugins-official
/plugin install hookify@claude-plugins-official
/plugin install ralph-loop@claude-plugins-official
/plugin install security-guidance@claude-plugins-official
/plugin install code-review@claude-plugins-official

# ECC, the renamed everything-claude-code
/plugin marketplace add affaan-m/ECC
/plugin install ecc@ecc

# claude-mem (not recommended for regulated repos)
/plugin marketplace add thedotmack/claude-mem
/plugin install claude-mem@thedotmack
```

`find-skills` installs from a terminal, not inside Claude Code. Do not run it inside a repo, because it creates symlinks there.

```bash
npx skills add vercel-labs/skills --skill find-skills -g
```

`frontend-design` and `mcp-builder` can also be hand-copied into `~/.claude/skills` (both are text-only, no hooks), as was done on the audited machine. Skills in `~/.agents/skills` are read by other AI tools, not by Claude Code.

## Share across your own machines

Declare plugins in `~/.claude/settings.json` so each PC installs them on startup.

```json
{
  "extraKnownMarketplaces": {
    "aitmpl": { "source": { "source": "url", "url": "https://www.aitmpl.com/marketplace.json" } },
    "anthropic-agent-skills": { "source": { "source": "github", "repo": "anthropics/skills" } }
  },
  "enabledPlugins": {
    "example-skills@anthropic-agent-skills": true
  }
}
```

Sync these three paths between PCs:

- `~/.claude/settings.json`
- `~/.claude/skills/` (hand-copied skills such as `mcp-builder`, `frontend-design`, `antislop`)
- `~/.claude/scripts/` (status line scripts)

Plan: a "user profile" pack in this kit holding those three, plus a script that copies them into `~/.claude`. Copies, not symlinks, per the kit's rule. On a new PC: clone the kit, run the script, start Claude Code. Keep `settings.local.json` and anything with secrets out of the kit.

## Share with coworkers through the project

- **Plugins:** add the same two keys (`extraKnownMarketplaces`, `enabledPlugins`) to the project's tracked `.claude/settings.json`. Claude Code offers to install them when a coworker trusts the folder. List only plugins that fit the project. Conflicting ones would bring their hooks to every teammate.
- **Skills:** copy them into the repo, as the existing skills are. In the audited portal each new skill needs:
  - copies in all four skill folders, including `.claude/skills` and `.agents/skills`
  - an entry in `skills-lock.json`
  - a row in the routing check (`tools/ai/check-skill-routing.mjs`)
  - a row in the "Who owns each AI file" table in `ai/agents.md`

Recommendation for the portal: share only `frontend-design`, and maybe `mcp-builder`. Keep everything else personal.

## Plan

1. Decide which plugins go into the project's `.claude/settings.json` and which into the user profile.
2. Build the user-profile pack and copy script in this kit (copies, no secrets).
3. In the portal, add the project settings and the chosen skills with the four registrations above, on top of the unpushed `chore/shared-agents-md` commits. Restore `apps/docs-portal/next-env.d.ts` with `git restore` first; a Next.js dev run rewrites it.
4. Re-check every install command before use. Marketplace names change (for example, `everything-claude-code` was renamed to ECC).


## Outcome-first delivery and visual-feedback candidates

The source analysis and implementation contract are in [outcome-first delivery and visual feedback](outcome-first-delivery-and-visual-feedback.md). These are optional external capabilities, not part of the default installed skill set.

| Candidate | Decision | License / compatibility | Adoption boundary |
|---|---|---|---|
| `LottieFiles/motion-design-skill` | Recommended optional | MIT; provider-agnostic Agent Skills format | Install only for motion/UI animation tasks. Reduced-motion and design-system rules remain mandatory. |
| `jakubkrehel/skills` / `better-ui` | Evaluate as optional | MIT; skill instructions for supported coding agents | Narrow visual polish only. Preserve project tokens and existing design conventions. |
| `ibelick/ui-skills` / `improve-ui` | Evaluate for read-only audits | MIT; Claude Code, Codex and Cursor support documented upstream | Use to diagnose an existing product against its own design evidence; do not treat it as an implementation or accessibility certification. |
| `benjitaylor/agentation` | Conditional project opt-in | PolyForm Shield 1.0.0; React 18+; desktop-oriented | Not an OSI-approved open-source license. Require owner/legal review before commercial redistribution or bundling. Keep development-only and local by default. |
| `danyuchn/asd-ste100-skill` | Optional communication aid | MIT; ASD-STE100-inspired controlled language | Prefer pragmatic use for agent-facing instructions. Preserve exact technical terms and semantic qualifiers. |
| WhisperFlow | Personal input tool only | External service; not an Agent Skill | No template dependency. Review privacy, retention, platform and pricing before use. |

Do not install these candidates automatically. Check the upstream revision, source files, scripts, license, permissions, hooks, telemetry, token cost and provider compatibility before adoption. Do not install overlapping UI skills together without a representative-task evaluation.
