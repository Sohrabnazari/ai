#!/usr/bin/env bash
# Installer and discovery checks for the agentic-dev pack.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PACK="$ROOT/packs/agentic-dev"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/bin"
cat > "$TMP/bin/claude" <<'EOF'
#!/bin/sh
printf '%s\n' "claude 1.2.3"
EOF
cat > "$TMP/bin/gh" <<'EOF'
#!/bin/sh
if [ "${1:-}" = "auth" ]; then
  exit 0
fi
printf '%s\n' "gh version 2.67.0"
EOF
cat > "$TMP/bin/codex" <<'EOF'
#!/bin/sh
printf '%s\n' "no-digits-here"
EOF
cat > "$TMP/bin/tmux" <<'EOF'
#!/bin/sh
if [ "${1:-}" = "-V" ]; then
  printf '%s\n' "tmux 3.4"
  exit 0
fi
printf '%s\n' "tmux: unknown option" >&2
exit 1
EOF
chmod +x "$TMP/bin/claude" "$TMP/bin/gh" "$TMP/bin/codex" "$TMP/bin/tmux"

SECRET_PROBE="super-secret-value" PATH="$TMP/bin:/usr/bin:/bin" \
  "$PACK/discover.sh" --out "$TMP/matrix.json"

python3 - "$TMP/matrix.json" <<'PY'
import json
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text()
if "super-secret-value" in raw:
    raise SystemExit("matrix leaked the probe secret")
data = json.loads(raw)
by_id = {row["id"]: row for row in data["tools"]}
assert by_id["claude"]["installed"] is True
assert "1.2.3" in by_id["claude"]["version"]
assert by_id["gh"]["authenticated"] == "yes"
assert by_id["codex"]["version"] == "unparsed"
assert "3.4" in by_id["tmux"]["version"]
assert by_id["grok"]["installed"] is False
assert by_id["grok"]["authenticated"] == "absent"
assert data["controlPlane"] == "t3-code"
PY

if SECRET_PROBE="super-secret-value" "$PACK/discover.sh" --out "$TMP/.env"; then
  echo "discover.sh wrote a .env path" >&2
  exit 1
fi

mkdir -p "$TMP/proj"
"$ROOT/copy-into.sh" "$TMP/proj" agentic-dev
"$ROOT/copy-into.sh" "$TMP/proj" agentic-dev
python3 - "$TMP/proj/AGENTS.md" <<'PY'
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text()
if text.count("<!-- agentic-dev:start -->") != 1:
    raise SystemExit("agentic-dev block was duplicated")
if "@AGENTS.md" not in Path(sys.argv[1]).with_name("CLAUDE.md").read_text():
    raise SystemExit("CLAUDE.md is missing @AGENTS.md")
PY
test -x "$TMP/proj/tools/ai/discover-capabilities.sh"
test -f "$TMP/proj/docs/ai/agentic-dev/routing.json"
test -f "$TMP/proj/prompts/agentic-orchestrator.md"
test -f "$TMP/proj/.claude/agents/capability-scout.md"
test ! -f "$TMP/proj/docs/ai/agentic-dev/audit.md"

mkdir -p "$TMP/fe" "$TMP/loop"
"$ROOT/copy-into.sh" "$TMP/fe" >/dev/null
"$ROOT/copy-into.sh" "$TMP/loop" review-loop >/dev/null
test -f "$TMP/fe/.claude/agents/ticket-worker.md"
test -f "$TMP/loop/.cursor/agents/verifier.md"
test -f "$TMP/loop/tickets/SE-PLAN.md"

echo "agentic-dev checks passed"
