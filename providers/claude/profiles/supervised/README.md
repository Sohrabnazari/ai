# Claude Code supervised autonomy profile

Opt-in reference configuration extending the Claude provider adapter. It is not a second installer and is never copied into a target automatically.

## Safety model
- Keep normal permission prompts: `permissions.defaultMode` is `default`.
- No broad Bash allow rules and no `acceptEdits`, `dontAsk`, `auto`, or bypass mode.
- Deny common secret paths; ask before protected Git, publishing, and PR actions.
- Reuse the existing `block-destructive.sh` hook.
- Audit hook records metadata only, never command text, prompts, file contents, or tool results.
- Plan and integration approval remain human decisions. JSON state or model output is not an authorization boundary.

## Contents
- `user.settings.json`: optional user-scope starting profile.
- `project.settings.json`: optional project-scope profile.
- `agents/`: seven specialist agent definitions.
- `hooks/audit-event.py`: metadata-only SessionStart/PostToolUse audit hook.

These files do not replace existing settings examples.

## Ubuntu: inspect and back up first
```bash
claude --version
claude doctor
test -d "$HOME/.claude" && find "$HOME/.claude" -maxdepth 2 -type f -print
test -d .claude && find .claude -maxdepth 3 -type f -print
git status --short --branch
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$HOME/.claude/backups/$stamp"
[ ! -f "$HOME/.claude/settings.json" ] || cp -a "$HOME/.claude/settings.json" "$HOME/.claude/backups/$stamp/"
[ ! -f .claude/settings.json ] || { mkdir -p ".claude/backups/$stamp"; cp -a .claude/settings.json ".claude/backups/$stamp/"; }
```

## Install only into missing settings paths
```bash
mkdir -p "$HOME/.claude" .claude/agents .claude/hooks
if [ ! -e "$HOME/.claude/settings.json" ]; then
  install -m 600 providers/claude/profiles/supervised/user.settings.json "$HOME/.claude/settings.json"
else
  echo "Existing global settings preserved; merge reviewed keys manually."
fi
if [ ! -e .claude/settings.json ]; then
  install -m 600 providers/claude/profiles/supervised/project.settings.json .claude/settings.json
else
  echo "Existing project settings preserved; merge reviewed keys manually."
fi

for src in providers/claude/profiles/supervised/agents/*.md; do
  dst=".claude/agents/$(basename "$src")"
  if [ -e "$dst" ]; then echo "SKIP existing: $dst"; else install -m 644 "$src" "$dst"; fi
done
if [ ! -e .claude/hooks/audit-event.py ]; then
  install -m 755 providers/claude/profiles/supervised/hooks/audit-event.py .claude/hooks/audit-event.py
fi
if [ ! -e .claude/hooks/block-destructive.sh ]; then
  install -m 755 providers/claude/settings/hooks/block-destructive.sh .claude/hooks/block-destructive.sh
fi
```

Install skills separately (this does not install agents or settings):
```bash
npx skills add Sohrabnazari/ai --skill supervised-feature-development -y -a claude-code
npx skills add Sohrabnazari/ai --skill supervised-bug-investigation -y -a claude-code
npx skills add Sohrabnazari/ai --skill supervised-code-review -y -a claude-code
npx skills add Sohrabnazari/ai --skill supervised-release-readiness -y -a claude-code
```

Add `.claude/.runtime/` to the target `.gitignore` manually if absent; do not replace an existing ignore file.

## Validate
```bash
python3 tests/providers/validate_claude_supervised.py
claude doctor
```
In Claude Code inspect `/status`, `/permissions`, `/agents`, and `/hooks`. Confirm normal permission mode, secret denies, and resolved hook paths.

## Workflow and worktrees
Use `core/workflows/` and `packs/review-loop/` as the canonical workflow/task/evidence contracts. Do not add another state database or worktree manager. For an independent ticket use `claude --worktree <ticket-branch>`; parallel tasks require disjoint `owner_files`. The builder cannot approve its own plan, review, or completion.

## Experimental Agent Teams
Disabled by default. Enable only for one process when workstreams are independent:
```bash
CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1 claude
```
This is experimental and may increase usage. Normal subagents remain the default.
For team size, the task gate hook, and usage checks, see the [claude-parallel-max pack](../../../../packs/claude-parallel-max/policy.md).

## Rollback
If this profile created a previously missing settings file, remove only that exact file after checking it has not been edited. If settings were merged, restore the timestamped backup instead. Remove only the runtime audit directory if no useful data remains. This reference profile does not implement automatic transactional rollback; that belongs to the repository's safe installer.
