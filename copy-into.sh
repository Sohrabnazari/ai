#!/usr/bin/env bash
# Copy the generic frontend template into one project. Safe to re-run.
# Usage: ./copy-into.sh /path/to/project
set -euo pipefail

if [[ $# -ne 1 || ! -d $1 ]]; then
  echo "Usage: ./copy-into.sh /path/to/project" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$(cd "$1" && pwd)"
TEMPLATE="$ROOT/template"

if [[ $TARGET == "$ROOT" ]]; then
  echo "Refusing to copy the template onto itself." >&2
  exit 1
fi

mkdir -p "$TARGET/.claude/agents" "$TARGET/.claude/skills/frontend-workflow" \
  "$TARGET/tickets" "$TARGET/prompts"

cp -f "$TEMPLATE/agents/"*.md "$TARGET/.claude/agents/"
cp -f "$ROOT/skills/frontend-workflow/SKILL.md" "$TARGET/.claude/skills/frontend-workflow/SKILL.md"
cp -f "$TEMPLATE/prompts/"*.md "$TARGET/prompts/"
cp -f "$TEMPLATE/tickets/TICKET.template.md" "$TARGET/tickets/TICKET.template.md"
cp -f "$TEMPLATE/ai.config.example.json" "$TARGET/ai.config.example.json"
cp -f "$TEMPLATE/ai.config.json" "$TARGET/ai.config.quiet.json"
cp -f "$TEMPLATE/ai.config.no-storybook.example.json" "$TARGET/ai.config.no-storybook.example.json"
cp -f "$TEMPLATE/ai.config.no-storybook.json" "$TARGET/ai.config.no-storybook.json"
cp -f "$TEMPLATE/worktrees.md" "$TARGET/worktrees.md"

if [[ ! -f $TARGET/tickets/BOARD.md ]]; then
  cp "$TEMPLATE/tickets/BOARD.md" "$TARGET/tickets/BOARD.md"
fi
if [[ ! -f $TARGET/tickets/PROJECT.md ]]; then
  cp "$TEMPLATE/tickets/PROJECT.md" "$TARGET/tickets/PROJECT.md"
fi
if [[ ! -f $TARGET/ai.config.json ]]; then
  cp "$TEMPLATE/ai.config.example.json" "$TARGET/ai.config.json"
fi
if [[ -f $TARGET/nx.json ]]; then
  python3 - "$TARGET/.claude/settings.json" "$TEMPLATE/claude.settings.json" <<'PY'
import json
import sys
from pathlib import Path

dest = Path(sys.argv[1])
extra = json.loads(Path(sys.argv[2]).read_text())
current = json.loads(dest.read_text()) if dest.exists() else {}
for key in ("extraKnownMarketplaces", "enabledPlugins", "sandbox"):
    if key in extra:
        current[key] = extra[key]
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(current, indent=2) + "\n")
PY
fi
if [[ ! -f $TARGET/.mcp.json ]]; then
  cp "$TEMPLATE/mcp.json" "$TARGET/.mcp.json"
fi

python3 - "$TARGET/.claude/settings.json" "$TEMPLATE/settings.json" <<'PY'
import json
import sys
from pathlib import Path

dest = Path(sys.argv[1])
fragment = json.loads(Path(sys.argv[2]).read_text())
current = json.loads(dest.read_text()) if dest.exists() else {}
current["model"] = fragment["model"]
current["advisorModel"] = fragment["advisorModel"]
worktree = current.get("worktree")
if not isinstance(worktree, dict):
    worktree = {}
worktree.update(fragment.get("worktree", {}))
current["worktree"] = worktree
env = current.get("env")
if not isinstance(env, dict):
    env = {}
env.update(fragment.get("env", {}))
current["env"] = env
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(current, indent=2) + "\n")
PY

python3 - "$TARGET/CLAUDE.md" "$TEMPLATE/CLAUDE.workflow.md" "$TEMPLATE/CLAUDE.frontend.md" <<'PY'
import sys
from pathlib import Path

dest = Path(sys.argv[1])
blocks = [Path(path).read_text().strip() + "\n" for path in sys.argv[2:]]
text = dest.read_text() if dest.exists() else "# Project notes for Claude\n\n"

def upsert(text: str, block: str) -> str:
    start = block.splitlines()[0]
    end = block.strip().splitlines()[-1]
    if start in text and end in text:
        before, rest = text.split(start, 1)
        _, after = rest.split(end, 1)
        return before.rstrip() + "\n\n" + block + after.lstrip("\n")
    if text and not text.endswith("\n"):
        text += "\n"
    return text.rstrip() + "\n\n" + block

for block in blocks:
    text = upsert(text, block)
dest.write_text(text)
PY

echo "Installed into $TARGET"
echo "Active config: ai.config.json from the example (checks on). Quiet config: ai.config.quiet.json"
echo "Check /model (sonnet) and /advisor (opus)."
