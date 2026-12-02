#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git -C "$TMP" init -q
git -C "$TMP" config user.email test@example.invalid
git -C "$TMP" config user.name "Installer Test"
printf '# Existing project notes\n\nKeep this text.\n' > "$TMP/CLAUDE.md"\nprintf 'Project-owned shared instructions.\n' > "$TMP/AGENTS.md"
mkdir -p "$TMP/.ai"
printf '{"owner":"project"}\n' > "$TMP/.ai/multi-model.json"

"$ROOT/copy-into.sh" "$TMP" claude-multi-model
"$ROOT/copy-into.sh" "$TMP" claude-multi-model

test -f "$TMP/.claude/commands/multi-model.md"
test -f "$TMP/AGENTS.md"
test -f "$TMP/GEMINI.md"
test -f "$TMP/.gemini/settings.json"
test -f "$TMP/.claude/agents/subscription-auditor.md"
test -f "$TMP/.claude/agents/independent-reviewer.md"
test -x "$TMP/tools/ai/multi_model.py"
test -f "$TMP/.ai/worker-profiles/codex.md"
test -f "$TMP/.ai/worker-profiles/cursor.md"
test -f "$TMP/.ai/worker-profiles/gemini.md"
test -f "$TMP/.ai/worker-profiles/glm-zcode.md"
test -f "$TMP/.ai/worker-profiles/glm-zai-plan.md"
grep -q 'Keep this text.' "$TMP/CLAUDE.md"
grep -q 'Project-owned shared instructions.' "$TMP/AGENTS.md"
test "$(grep -c 'BEGIN CLAUDE SUBSCRIPTION MULTI-MODEL' "$TMP/CLAUDE.md")" -eq 1
test "$(grep -c '^\.claude/worktrees/$' "$TMP/.gitignore")" -eq 1
grep -q '"owner":"project"' "$TMP/.ai/multi-model.json"
echo "Claude multi-model installer idempotency checks passed."
