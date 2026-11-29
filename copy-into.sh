#!/usr/bin/env bash
# Copy this template into one project. Safe to re-run.
# Usage: ./copy-into.sh /path/to/project [profile]
# The default profile is projects/frontend, the combined frontend template.
# Other profiles live under projects/. See projects/README.md.
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 || ! -d $1 ]]; then
  echo "Usage: ./copy-into.sh /path/to/project [profile]" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$(cd "$1" && pwd)"
PROFILE="${2:-frontend}"

if [[ $TARGET == "$ROOT" ]]; then
  echo "Refusing to copy the template onto itself." >&2
  exit 1
fi

PROFILE_DIR=""
if [[ -n $PROFILE ]]; then
  PROFILE_DIR="$ROOT/projects/$PROFILE"
  if [[ ! -d $PROFILE_DIR ]]; then
    echo "Unknown profile: $PROFILE" >&2
    echo "Profiles live under $ROOT/projects" >&2
    exit 1
  fi
fi

mkdir -p "$TARGET/.claude/agents" "$TARGET/.claude/skills/parallel-tickets" \
  "$TARGET/tickets" "$TARGET/prompts"

cp -f "$ROOT/agents/"*.md "$TARGET/.claude/agents/"
cp -f "$ROOT/skills/parallel-tickets/SKILL.md" "$TARGET/.claude/skills/parallel-tickets/SKILL.md"
cp -f "$ROOT/prompts/"*.md "$TARGET/prompts/"
cp -f "$ROOT/tickets/TICKET.template.md" "$TARGET/tickets/TICKET.template.md"

# Board and project notes are filled in by hand. Leave an existing copy alone.
if [[ ! -f $TARGET/tickets/BOARD.md ]]; then
  cp "$ROOT/tickets/BOARD.md" "$TARGET/tickets/BOARD.md"
fi
if [[ ! -f $TARGET/tickets/PROJECT.md ]]; then
  cp "$ROOT/tickets/PROJECT.md" "$TARGET/tickets/PROJECT.md"
fi

if [[ -n $PROFILE_DIR ]]; then
  python3 - "$TARGET" "$PROFILE_DIR" <<'PY'
import json
import sys
from pathlib import Path

target = Path(sys.argv[1])
profile = Path(sys.argv[2])

project_md = target / "tickets" / "PROJECT.md"
profile_md = profile / "PROJECT.md"
if profile_md.exists():
    current = project_md.read_text() if project_md.exists() else ""
    if (not project_md.exists()) or ("Fill this in once per repo." in current):
        project_md.write_text(profile_md.read_text())

settings_fragment = profile / "claude.settings.json"
dest_settings = target / ".claude" / "settings.json"
# The Nx marketplace and /tmp/.nx sandbox apply only to an Nx workspace.
if settings_fragment.exists() and (target / "nx.json").exists():
    extra = json.loads(settings_fragment.read_text())
    current = json.loads(dest_settings.read_text()) if dest_settings.exists() else {}
    for key in ("extraKnownMarketplaces", "enabledPlugins", "sandbox"):
        if key in extra:
            current[key] = extra[key]
    dest_settings.parent.mkdir(parents=True, exist_ok=True)
    dest_settings.write_text(json.dumps(current, indent=2) + "\n")

ai_config = profile / "ai.config.json"
if ai_config.exists() and not (target / "ai.config.json").exists():
    (target / "ai.config.json").write_text(ai_config.read_text())

mcp = profile / "mcp.json"
if mcp.exists() and not (target / ".mcp.json").exists():
    (target / ".mcp.json").write_text(mcp.read_text())
PY
fi

python3 - "$TARGET/.claude/settings.json" "$ROOT/settings.json" <<'PY'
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
dest.write_text(json.dumps(current, indent=2) + "\n")
PY

python3 - "$TARGET/CLAUDE.md" "$ROOT/CLAUDE.workflow.md" <<'PY'
import sys
from pathlib import Path

dest = Path(sys.argv[1])
block = Path(sys.argv[2]).read_text().strip() + "\n"
start = "<!-- parallel-dev:start -->"
end = "<!-- parallel-dev:end -->"
if dest.exists():
    text = dest.read_text()
else:
    text = "# Project notes for Claude\n\n"
if start in text and end in text:
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    text = before.rstrip() + "\n\n" + block + after.lstrip("\n")
else:
    if text and not text.endswith("\n"):
        text += "\n"
    text = text.rstrip() + "\n\n" + block
dest.write_text(text)
PY

if [[ -f $PROFILE_DIR/CLAUDE.frontend.md ]]; then
  python3 - "$TARGET/CLAUDE.md" "$PROFILE_DIR/CLAUDE.frontend.md" <<'PY'
import sys
from pathlib import Path

dest = Path(sys.argv[1])
block = Path(sys.argv[2]).read_text().strip() + "\n"
start = "<!-- frontend-dev:start -->"
end = "<!-- frontend-dev:end -->"
text = dest.read_text() if dest.exists() else "# Project notes for Claude\n\n"
if start in text and end in text:
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    text = before.rstrip() + "\n\n" + block + after.lstrip("\n")
else:
    if text and not text.endswith("\n"):
        text += "\n"
    text = text.rstrip() + "\n\n" + block
dest.write_text(text)
PY
fi

echo "Installed into $TARGET"
if [[ -n $PROFILE ]]; then
  echo "Profile: $PROFILE"
fi
echo "Next: check $TARGET/tickets/PROJECT.md, then open claude in that project."
echo "Check /model (sonnet) and /advisor (opus)."
