# Claude Code

`instructions/CLAUDE.md` imports the shared project instructions using `@AGENTS.md`. Keep Claude-specific instructions below that import; do not duplicate the shared policy.

Current Claude Code versions also support AGENTS.md through built-in project-instruction support; availability depends on version and plugin settings. The import remains a compatibility bridge.

## Configuration boundaries

- Project settings, hooks, and permissions belong under `.claude/`.
- Agent definitions belong under `.claude/agents/`.
- Skill definitions belong under `.claude/skills/`.
- `settings/user.settings.json` is an example for a user's home configuration. It is not safe to install automatically.
- `settings/project.settings.json` is an opt-in example. Review permissions, sandbox paths, hooks, and environment values before using it.
- Do not silently change a user's existing settings or permissions.

The current pack installer may merge selected Claude settings keys. It does not install the user settings example.

## Reuse in a new project

`./copy-into.sh /absolute/path/to/project` (frontend mode) or `./copy-into.sh /absolute/path/to/project review-loop` sets up Claude Code in a fresh project:

- Shared, meant to be committed: `CLAUDE.md` (imports `@AGENTS.md`), `AGENTS.md`, `.claude/settings.json` (model, worktree, env and hooks, plus the Nx plugin and sandbox keys when the project has `nx.json`) and the hook scripts in `.claude/hooks/`.
- Personal, kept out of Git: `.claude/settings.local.json` and `CLAUDE.local.md`, plus `.claude/worktrees/`. The installer adds these to `.gitignore`, and creates the file in a Git checkout that has none.
- Not installed: permissions and `user.settings.json`. Copy rules from `settings/project.settings.json` by hand after review.
- In a [Claude Projects](https://code.claude.com/docs/en/claude-projects) cloud thread only `CLAUDE.md` (with `@AGENTS.md`), `.claude/rules/`, skills, agents and commands load; hooks, permissions, `env` and `.mcp.json` do not. See [projects/README.md](projects/README.md) for project instructions and environment setup.

Hook commands quote the project path (`"${CLAUDE_PROJECT_DIR}/.claude/hooks/x.sh"`), as the [hooks reference](https://code.claude.com/docs/en/hooks) asks for shell-form commands, so they work when the project path has a space. `python3 tools/hook_selftest.py` fails on an unquoted path in any settings file under `providers/` or `packs/`. Re-running the installer replaces an older hook entry that differs only in that quoting, instead of adding a second copy.

## Supervised autonomy profile

The opt-in [supervised profile](profiles/supervised/README.md) adds conservative global/project settings examples, seven specialist agents, a metadata-only audit hook, and a mapping onto the shared ticket/evidence workflow. It does not replace existing settings examples or add a second installer/state store.

Run `python3 tests/providers/validate_claude_supervised.py` from the repository root to validate static contracts. A live Claude Code smoke test is still required before claiming runtime compatibility.

## Optional hook rules

`providers/claude/settings/hooks/block-destructive.sh` always blocks destructive commands and pushes to protected branches (`PROTECTED_BRANCHES` changes the list). Two more rules are off until you set them in the hook environment, for example under `env` in `.claude/settings.json`:

| Variable | Effect when `1` |
|---|---|
| `BLOCK_SUBAGENT_GIT_WRITES` | A subagent cannot run `git commit` or `git push`; only the lead session can. |
| `BLOCK_NO_VERIFY` | `git ... --no-verify` is blocked, so git hooks cannot be skipped. |

`python3 tools/hook_selftest.py` covers both.

## Verify

Start Claude Code from the target project and confirm the shared AGENTS.md content is loaded. Inspect `/permissions`, `/agents`, and `/hooks`; review hooks before enabling project settings.

See [the provider compatibility matrix](../../docs/provider-compatibility.md).

## MCP SDK 2.0 runtime

The current setup baseline is Claude Code 2.1.321. Claude Code's v2 MCP client runtime uses MCP TypeScript SDK 2.0 and negotiates protocol revision 2026-07-28 with compatible servers.

- Keep automatic protocol negotiation enabled. Do not set MCP_SDK_GENERATION=v1 or MCP_PROTOCOL_NEGOTIATION=legacy in default settings.
- Keep local stdio servers unless a server-specific runtime probe proves they need a change. Prefer Streamable HTTP for new remote request/response servers; legacy SSE is deprecated.
- Keep local/private servers at local or user scope. Project-scoped MCP entries require review before committing.
- Never commit tokens, API keys, OAuth values, private headers, or populated local account settings.
- Pin floating npm server versions before team-wide rollout. The current MCP template still contains several @latest entries.
- Do not claim that a configured server supports protocol 2026-07-28 until its negotiated revision and a harmless read-only tool call have been verified locally.
- Server-side MCP Tasks are conditional on the server, session surface, and feature flags. They are not the same as Claude Code's client-side automatic backgrounding.
- Skills over MCP require Claude Code 2.1.331+, so they are outside the 2.1.321 baseline. MCP Apps support in the Claude Code CLI remains unverified.

See [Claude Code MCP v2 readiness](../../docs/claude-code-mcp-v2-readiness.md) for the compatibility matrix and operator runbook.

The broader [AI Native Engineering Control Plane guide](../../docs/ai-native-engineering-control-plane.md) defines how Claude instructions, skills, subagents, hooks, MCP, plugins, LSP and worktrees fit into the shared Brain/Engineering OS/Hub ownership model. The [modernization plan](../../docs/ai-native-engineering-modernization-plan.md) defines the read-only-first upgrade and rollback workflow.
