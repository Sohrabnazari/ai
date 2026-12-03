# aitmpl component review: what was taken

Checked on 2026-12-03 from aitmpl.com pages and its catalog JSON (2,103 components: 992 skills, 424 agents, 288 commands, 177 MCPs, 88 settings, 65 hooks, 51 mods). Pages were read, not their source. "Official" labels are the site's own. Only the useful part of each item was taken and nothing was installed. The `chrome://bookmarks` link in the request cannot be fetched and was not read.

## Implemented in this change

| Source | Taken | Where |
|---|---|---|
| `settings/environment/dependency-cooldown` | 7-day minimum package age for npm (`npm_config_min_release_age=7`, needs npm 11.10+), pnpm (`pnpm_config_minimum_release_age=10080`, needs pnpm 11+) and uv (`UV_EXCLUDE_NEWER="7 days"`), plus an ask prompt on any command that mentions an override. pip, yarn and bun are not covered. | `providers/claude/settings/dependency-cooldown.settings.json`, opt-in, not merged by the installer. Matches the 7-day policy already used on the maintainer's machine. |
| `hooks/security/secret-scanner` | Block `git commit` when added staged lines hold a credential-shaped string. Never prints the value. | `providers/claude/settings/hooks/commit-secret-scan.sh`, registered in `hooks.fragment.json`, 5 self-test cases. |

To use the cooldown, merge its `env` and `permissions.ask` into the project or user settings by hand. It changes security settings, so the installer does not do it. Set `npm_config_min_release_age=0` only with the user's approval.

## Taken as written rules, not code

| Source | Rule |
|---|---|
| `agents/development-team/release-manager` | Never move an existing tag or rewrite published history. If a fix must reach a release branch, make a new commit and a new tag, and state what the old tag now misses. Added to the git conventions doc. |
| `skills/development/code-reviewer` | Label each finding Confirmed, Plausible or Dropped, require a failure scenario, cap style notes at three. The `review-loop` pack and this repo's review reports already use that shape. |
| `agents/development-tools/code-reviewer` | End a review with a merge recommendation: BLOCK, APPROVE WITH SUGGESTIONS or APPROVE. |
| `skills/development/senior-frontend` | Before building UI, list every state (loading, empty, error, success, pending, long content, partial failure) and check the page at 375 px and 1280 px before saying done. |
| `skills/creative-design/frontend-design` | Avoid generic tells unless the brief asks: cream plus terracotta, near-black plus acid green, identical rounded cards, all-caps eyebrow labels, arrows appended to links. |
| `agents/development-team/frontend-developer` | Set explicit width and height on images, video and iframes to prevent layout shift. |
| `agents/development-team/ui-ux-designer` | Each design issue gets Problem, Evidence, Impact, Fix, Priority, ranked by impact over effort. Its research figures were not verified. |
| `skills/development/show-me` | Keep every review round as a labelled, timestamped version; never overwrite old screenshots or notes. |
| `commands/utilities/code-review` | Inline live repo state (status, diff stat, log) into the review prompt. Its `HEAD~5` base fails on short histories; use the merge base. |
| `commands/testing/generate-tests` | Order: analyze, strategy, mock design, unit, integration, quality check; test names describe behavior. |
| `plugins/productivity/subagents-pane` | Pin catalog entries to one reviewed commit; a session that stops updating drops out after 90 seconds. |

## Not taken

| Item | Reason |
|---|---|
| `hooks/security/skill-shell-guard` | Uses the `PreSkillShellCommand` event, which needs Claude Code 2.1.332 or later. This machine runs 2.1.331. Revisit after the Claude Code update. The idea is sound: skill `!` shell lines skip `PreToolUse` hooks, so an allowlist hook is the only guard. |
| `skills/security/vulnerability-scanner` | Prompt-only audit skill with no scanner. Its severity format (Severity, Location, Attack, Impact, Fix) is covered by the review rules above. |
| `agents/*` frontend and design agents, `show-me`, `senior-frontend`, `frontend-design` skills | The `frontend-workflow` skill and the installed `frontend-design` skill already cover them. |
| Subagents-pane, stitch plugins | See the adoption document. |

## Company pages: official components worth a later look

These are pointers for projects that use the vendor, not defaults.

| Vendor | Official components listed |
|---|---|
| Railway | 12 skills (deploy, database, environment and others) and an MCP server |
| Supabase | MCP server, `supabase-postgres-best-practices` skill; a community `supabase-remote-guard` hook |
| Sentry | `find-bugs`, `code-review`, `commit`, `iterate-pr` skills; `sentry` and `sentry-local` MCP servers |
| Neon | MCP server, `neon-postgres-best-practices` skill |
| Vercel | `react-best-practices` skill; community deploy skills and hooks |
| Microsoft | `playwright-mcp`, `microsoft-clarity`, `microsoft-dev-box` MCP servers |
| Google | Google Workspace CLI commands, 13 cloud skills, the Stitch plugins |
| OpenAI | 21 skills, including `security-best-practices` and `playwright` |
| Firecrawl, Bright Data, Notion | One official MCP server each (Bright Data also two skills) |

MCP servers need credentials and a data-handling decision before use. Check each vendor's own documentation first.
