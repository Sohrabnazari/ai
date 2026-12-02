#!/usr/bin/env bash
# Copy one template into a project. Safe to re-run.
# Usage: ./copy-into.sh /path/to/project [frontend|review-loop|agentic-dev|claude-multi-model]
set -euo pipefail

if [[ $# -lt 1 || $# -gt 2 || ! -d $1 ]]; then
  echo "Usage: ./copy-into.sh /path/to/project [frontend|review-loop|agentic-dev|claude-multi-model]" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="$(cd "$1" && pwd)"
MODE="${2:-frontend}"
TEMPLATE="$ROOT/packs/frontend"
CONFIG="$ROOT/skills/frontend-workflow/template"
LOOP="$ROOT/packs/review-loop"
CORE="$ROOT/core/instructions"

if [[ $TARGET == "$ROOT" ]]; then
  echo "Refusing to copy the template onto itself." >&2
  exit 1
fi

if [[ $MODE != frontend && $MODE != review-loop && $MODE != agentic-dev && $MODE != claude-multi-model ]]; then
  echo "Unknown template: $MODE" >&2
  exit 1
fi

merge_settings() {
  python3 - "$TARGET/.claude/settings.json" "$1" "$2" <<'PY'
import json
import sys
from pathlib import Path

dest = Path(sys.argv[1])
fragment = json.loads(Path(sys.argv[2]).read_text())
include_hooks = sys.argv[3] == "hooks"
current = json.loads(dest.read_text()) if dest.exists() else {}
if "model" in fragment:
    current["model"] = fragment["model"]
for key in ("worktree", "env"):
    if key in fragment:
        section = current.get(key)
        if not isinstance(section, dict):
            section = {}
        section.update(fragment[key])
        current[key] = section
if include_hooks and "hooks" in fragment:
    hooks = current.get("hooks")
    if not isinstance(hooks, dict):
        hooks = {}
    for event, entries in fragment["hooks"].items():
        existing = hooks.get(event)
        if not isinstance(existing, list):
            existing = []
        incoming = entries if isinstance(entries, list) else [entries]
        for entry in incoming:
            if entry not in existing:
                existing.append(entry)
        hooks[event] = existing
    current["hooks"] = hooks
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(current, indent=2) + "\n")
PY
}

wire_shared() {
  mkdir -p "$TARGET/.cursor/rules" "$TARGET/.gemini" "$TARGET/.grok/rules"
  if [[ ! -f $TARGET/AGENTS.md ]]; then
    cp "$CORE/AGENTS.md" "$TARGET/AGENTS.md"
  fi
  if [[ ! -f $TARGET/GEMINI.md ]]; then
    cp "$ROOT/providers/gemini/instructions/GEMINI.md" "$TARGET/GEMINI.md"
  fi
  if [[ ! -f $TARGET/GROK.md ]]; then
    cp "$ROOT/providers/grok/instructions/GROK.md" "$TARGET/GROK.md"
  fi
  if [[ ! -f $TARGET/.gemini/settings.json ]]; then
    cp "$ROOT/providers/gemini/settings/settings.json" "$TARGET/.gemini/settings.json"
  fi
  if [[ ! -f $TARGET/.cursor/rules/agents-md.mdc ]]; then
    cp "$ROOT/providers/cursor/rules/agents-md.mdc" "$TARGET/.cursor/rules/agents-md.mdc"
  fi
  if [[ ! -f $TARGET/.grok/rules/agents-md.md ]]; then
    cp "$ROOT/providers/grok/rules/agents-md.md" "$TARGET/.grok/rules/agents-md.md"
  fi
  python3 - "$TARGET/CLAUDE.md" <<'PY'
import sys
from pathlib import Path

dest = Path(sys.argv[1])
text = dest.read_text() if dest.exists() else "# Project notes\n\n"
if "@AGENTS.md" not in text:
    text = "@AGENTS.md\n\n" + text.lstrip("\n")
if not text.endswith("\n"):
    text += "\n"
dest.write_text(text)
PY
}

upsert_blocks() {
  python3 - "$1" "${@:2}" <<'PY'
import sys
from pathlib import Path

dest = Path(sys.argv[1])
blocks = [Path(path).read_text().strip() + "\n" for path in sys.argv[2:]]
text = dest.read_text() if dest.exists() else ""
if not text:
    text = "# Project notes\n\n"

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
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(text if text.endswith("\n") else text + "\n")
PY
}

plant_hooks() {
  mkdir -p "$TARGET/.claude/hooks"
  cp -f "$ROOT/providers/claude/settings/hooks/block-destructive.sh" "$TARGET/.claude/hooks/block-destructive.sh"
  cp -f "$ROOT/providers/claude/settings/hooks/post-edit-check.sh" "$TARGET/.claude/hooks/post-edit-check.sh"
  chmod +x "$TARGET/.claude/hooks/block-destructive.sh" "$TARGET/.claude/hooks/post-edit-check.sh"
  merge_settings "$ROOT/providers/claude/settings/hooks.fragment.json" "hooks"
  if [[ -f $TARGET/.gitignore ]] && ! grep -qxF '.claude/worktrees/' "$TARGET/.gitignore"; then
    printf '\n.claude/worktrees/\n' >> "$TARGET/.gitignore"
  fi
}

if [[ $MODE == claude-multi-model ]]; then
  if ! git -C "$TARGET" rev-parse --show-toplevel >/dev/null 2>&1; then
    echo "claude-multi-model requires a Git checkout." >&2
    exit 1
  fi
  if [[ "$(git -C "$TARGET" rev-parse --show-toplevel)" != "$TARGET" ]]; then
    echo "Install into the Git repository root, not a subdirectory." >&2
    exit 1
  fi
  PACK="$ROOT/packs/claude-multi-model"
  mkdir -p "$TARGET/.claude/agents" "$TARGET/.claude/commands" "$TARGET/.ai" "$TARGET/.ai/worker-profiles" "$TARGET/tools/ai"
  cp -f "$PACK/agents/"*.md "$TARGET/.claude/agents/"
  cp -f "$PACK/commands/multi-model.md" "$TARGET/.claude/commands/multi-model.md"
  cp -f "$PACK/tools/multi_model.py" "$TARGET/tools/ai/multi_model.py"
  cp -f "$PACK/workers/"*.md "$TARGET/.ai/worker-profiles/"
  cp -f "$PACK/CLAUDE.block.md" "$TARGET/.claude/claude-multi-model.block.md"
  chmod +x "$TARGET/tools/ai/multi_model.py"
  wire_shared
  if [[ ! -f $TARGET/.ai/multi-model.json ]]; then
    cp "$PACK/config/multi-model.example.json" "$TARGET/.ai/multi-model.json"
  fi
  if [[ ! -f $TARGET/.gitignore ]]; then
    touch "$TARGET/.gitignore"
  fi
  if ! grep -qxF '.claude/worktrees/' "$TARGET/.gitignore"; then
    printf '\n.claude/worktrees/\n' >> "$TARGET/.gitignore"
  fi
  python3 - "$TARGET/CLAUDE.md" "$PACK/CLAUDE.block.md" <<'PY'
import sys
from pathlib import Path

target = Path(sys.argv[1])
block = Path(sys.argv[2]).read_text().strip()
text = target.read_text() if target.exists() else "# Project notes\n\n"
start = "<!-- BEGIN CLAUDE SUBSCRIPTION MULTI-MODEL -->"
end = "<!-- END CLAUDE SUBSCRIPTION MULTI-MODEL -->"
if start in text and end in text:
    before, rest = text.split(start, 1)
    _, after = rest.split(end, 1)
    text = before.rstrip() + "\n\n" + block + after.lstrip("\n")
else:
    text = text.rstrip() + "\n\n" + block
target.write_text(text.rstrip() + "\n")
PY
  echo "Installed Claude-led subscription multi-model workflow into $TARGET"
  echo "Run /multi-model in Claude Code; provider authentication is not inspected or changed."
  exit 0
fi

if [[ $MODE == frontend ]]; then
  mkdir -p "$TARGET/.claude/agents" "$TARGET/.claude/skills/frontend-workflow" \
    "$TARGET/tickets" "$TARGET/prompts"

  cp -f "$TEMPLATE/agents/"*.md "$TARGET/.claude/agents/"
  cp -f "$ROOT/skills/frontend-workflow/SKILL.md" "$TARGET/.claude/skills/frontend-workflow/SKILL.md"
  mkdir -p "$TARGET/.claude/skills/frontend-workflow/template"
  cp -f "$CONFIG/"*.json "$TARGET/.claude/skills/frontend-workflow/template/"
  cp -f "$TEMPLATE/prompts/"*.md "$TARGET/prompts/"
  cp -f "$TEMPLATE/tickets/TICKET.template.md" "$TARGET/tickets/TICKET.template.md"
  cp -f "$CONFIG/ai.config.example.json" "$TARGET/ai.config.example.json"
  cp -f "$CONFIG/ai.config.json" "$TARGET/ai.config.quiet.json"
  cp -f "$CONFIG/ai.config.no-storybook.example.json" "$TARGET/ai.config.no-storybook.example.json"
  cp -f "$CONFIG/ai.config.no-storybook.json" "$TARGET/ai.config.no-storybook.json"
  cp -f "$TEMPLATE/worktrees.md" "$TARGET/worktrees.md"

  if [[ ! -f $TARGET/tickets/BOARD.md ]]; then
    cp "$TEMPLATE/tickets/BOARD.md" "$TARGET/tickets/BOARD.md"
  fi
  if [[ ! -f $TARGET/tickets/PROJECT.md ]]; then
    cp "$TEMPLATE/tickets/PROJECT.md" "$TARGET/tickets/PROJECT.md"
  fi
  if [[ ! -f $TARGET/ai.config.json ]]; then
    cp "$CONFIG/ai.config.example.json" "$TARGET/ai.config.json"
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
    cp "$CONFIG/mcp.json" "$TARGET/.mcp.json"
  fi

  merge_settings "$TEMPLATE/settings.json" "hooks"
  plant_hooks
  upsert_blocks "$TARGET/CLAUDE.md" "$TEMPLATE/CLAUDE.workflow.md" "$TEMPLATE/CLAUDE.frontend.md"
  wire_shared
  echo "Installed frontend into $TARGET"
  echo "Active config: ai.config.json from the example (checks on). Quiet config: ai.config.quiet.json"
  echo "Claude lead: Opus. All subagents: Haiku (forced). Verify with /model and /tasks."
  exit 0
fi

if [[ $MODE == agentic-dev ]]; then
  ADE="$ROOT/packs/agentic-dev"
  mkdir -p "$TARGET/.claude/agents" "$TARGET/prompts" \
    "$TARGET/docs/ai/agentic-dev" "$TARGET/tools/ai"
  cp -f "$ADE/agents/"*.md "$TARGET/.claude/agents/"
  cp -f "$ADE/prompts/orchestrator.md" "$TARGET/prompts/agentic-orchestrator.md"
  cp -f "$ADE/architecture.md" "$ADE/patterns.md" "$ADE/sessions.md" \
    "$ADE/github.md" "$ADE/README.md" "$ADE/routing.json" \
    "$ADE/capability-matrix.template.json" \
    "$TARGET/docs/ai/agentic-dev/"
  cp -f "$ADE/discover.sh" "$TARGET/tools/ai/discover-capabilities.sh"
  chmod +x "$TARGET/tools/ai/discover-capabilities.sh"
  wire_shared
  upsert_blocks "$TARGET/AGENTS.md" "$ADE/rules/agents-block.md"
  echo "Installed agentic-dev into $TARGET"
  echo "Probe: tools/ai/discover-capabilities.sh"
  exit 0
fi

mkdir -p "$TARGET/.claude/agents" "$TARGET/.claude/skills/review-loop" \
  "$TARGET/.cursor/agents" "$TARGET/.cursor/rules" \
  "$TARGET/tickets" "$TARGET/prompts" "$TARGET/providers"

cp -f "$TEMPLATE/agents/"*.md "$TARGET/.claude/agents/"
cp -f "$LOOP/agents/cursor/"*.md "$TARGET/.cursor/agents/"
cp -f "$LOOP/agents/claude/"*.md "$TARGET/.claude/agents/"
mkdir -p "$TARGET/.claude/hooks"
cp -f "$LOOP/tools/scope-guard.py" "$TARGET/.claude/hooks/scope-guard.py"
chmod +x "$TARGET/.claude/hooks/scope-guard.py"
cp -f "$ROOT/skills/review-loop/SKILL.md" "$TARGET/.claude/skills/review-loop/SKILL.md"
cp -f "$LOOP/prompts/"*.md "$TARGET/prompts/"
cp -f "$LOOP/providers/"*.md "$TARGET/providers/"
cp -f "$LOOP/rules/review-loop.mdc" "$TARGET/.cursor/rules/review-loop.mdc"
cp -f "$LOOP/tickets/TICKET.template.md" "$TARGET/tickets/TICKET.template.md"
cp -f "$LOOP/tickets/evidence.template.json" "$TARGET/tickets/evidence.template.json"
cp -f "$LOOP/tickets/evidence.template.md" "$TARGET/tickets/evidence.template.md"

if [[ ! -f $TARGET/tickets/BOARD.md ]]; then
  cp "$LOOP/tickets/BOARD.md" "$TARGET/tickets/BOARD.md"
fi
if [[ ! -f $TARGET/tickets/PROJECT.md ]]; then
  cp "$TEMPLATE/tickets/PROJECT.md" "$TARGET/tickets/PROJECT.md"
fi
# A project that already has the plan, under its new or its old name, keeps its own copy.
if [[ ! -f $TARGET/tickets/software-engineering-plan.md && ! -f $TARGET/tickets/SE-PLAN.md ]]; then
  cp "$LOOP/software-engineering-plan.md" "$TARGET/tickets/software-engineering-plan.md"
fi

merge_settings "$LOOP/settings.claude.json" "hooks"
merge_settings "$LOOP/hooks.claude.json" "hooks"
plant_hooks
wire_shared
upsert_blocks "$TARGET/CLAUDE.md" "$TEMPLATE/CLAUDE.workflow.md" "$LOOP/rules/claude-review-loop.md"
upsert_blocks "$TARGET/AGENTS.md" "$LOOP/rules/agents-review-loop.md"
wire_shared

echo "Installed review-loop into $TARGET"
echo "Evidence file for a ticket: tickets/<id>.evidence.json"
echo "Done requires that file, verifier exit codes of 0, and the advisor."
