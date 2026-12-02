# Claude Code

The main Claude Code session is **Opus** and acts as engineering lead/advisor/orchestrator. Every standard subagent is **Haiku**; avoid forked and `model: inherit` subagents in this workflow.

Claude settings in this kit:
- `model: opus` — actual main-session model.
- `worktree.baseRef: head` — task worktrees start from the approved parent session HEAD.
- `env.CLAUDE_CODE_SUBAGENT_MODEL: haiku`.
- `env.CLAUDE_CODE_SUBAGENT_MODEL_FORCE: 1` — forces every subagent to Haiku, overriding individual agent model fields.
- `ticket-worker` also declares `model: haiku` and `isolation: worktree`.

The previous `advisorModel: opus` entry in the pack settings is gone. `advisorModel` is a supported setting, but it is a user-level preference that `/advisor` saves in the user's own settings, so packs and the installer do not write it. The main session now runs Opus instead; there is intentionally no separate Opus subagent because the force-Haiku policy applies to every subagent.

Launch explicitly when needed:

```bash
claude --model opus
```

Verify the main model with `/model` and worker model/work with `/tasks`. The forced subagent model setting requires Claude Code v2.1.257 or newer. The default three-worker limit is an Opus scheduling policy, not a hard Claude Code semaphore.

Agent files installed by the legacy compatibility installer:
- `.claude/agents/ticket-explorer.md`
- `.claude/agents/ticket-worker.md`
- `.claude/agents/ticket-reviewer.md`
- `.claude/agents/ticket-test-runner.md`

The ticket worker runs in a temporary isolated worktree. Worktrees with changes remain available for review; workers commit locally but do not push or publish PRs. The Opus lead coordinates independent verification, then publishes one PR per task after review. Push and PR commands remain subject to permission prompts.

`copy-into.sh` merges the model, worktree, environment, and review Stop hook into the project's `.claude/settings.json`. It does not merge the separate user/project permission examples. The destructive-command hook and permission examples remain in `providers/claude/settings/`.
