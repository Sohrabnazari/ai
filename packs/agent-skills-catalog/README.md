# agent-skills-catalog

A machine-readable catalog of skills and plugins, with fit decisions, plus a read-only planner any agent can run. The catalog includes the existing frontend-design skill, a skill-only Ponytail option, and opt-in Claude Code plugins for Hookify, Ralph Loop, Security Guidance and Code Review. Superpowers and the full Ponytail plugin remain conflict-gated rather than enabled by default. The human version is [docs/skills-and-plugins-catalog.md](../../docs/skills-and-plugins-catalog.md).

## Use

After installing the pack (`python3 installer/manage.py install /path agent-skills-catalog --apply`), from the target project:

```bash
python3 .ai/vendor/packs/agent-skills-catalog/tools/skills_catalog.py list
python3 .ai/vendor/packs/agent-skills-catalog/tools/skills_catalog.py plan --agent codex
python3 .ai/vendor/packs/agent-skills-catalog/tools/skills_catalog.py plan --agent claude --include superpowers
python3 .ai/vendor/packs/agent-skills-catalog/tools/skills_catalog.py validate
```

`plan` prints commands and never runs them. The default plan holds only items whose decision is `install`. Items with `conflicts`, `not-recommended` or `unverified` appear only when named with `--include`.

## Per agent

| Agent | Skills (`npx skills add ... -a`) | Plugins (`/plugin`) |
|---|---|---|
| Claude Code | `claude-code` | Yes |
| Codex | `codex` | No |
| Cursor | `cursor` | No |
| Gemini | `gemini-cli` | No |
| Grok | `grok` | No |

Plugins are a Claude Code feature, so other agents get text-only skills. The `-a` agent names are from the skills CLI and are unverified here.

## AI-assisted install

Point an agent at [INSTALL.agent.md](INSTALL.agent.md). It plans, asks, installs only what the user approves, then reports.

## Sharing

Machine and coworker sharing steps are in the human doc. A user-profile pack that syncs `~/.claude` is planned and not built.
