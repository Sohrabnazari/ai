#!/usr/bin/env bash
# PostToolUse for Edit and Write. Checks the one saved file with Biome when this repo has Biome.
# Exits 0 when Biome is absent or the path is not a source file. Exits 2 when Biome reports an error.
set -euo pipefail

python3 -c '
import json, os, shutil, subprocess, sys
from pathlib import Path

raw = sys.stdin.read()
try:
    data = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    sys.exit(0)

tool_input = data.get("tool_input") or data.get("input") or {}
path = ""
if isinstance(tool_input, dict):
    path = tool_input.get("file_path") or tool_input.get("path") or ""
if not path:
    sys.exit(0)

file = Path(path)
if file.suffix.lower() not in {".js", ".jsx", ".ts", ".tsx", ".json", ".css"}:
    sys.exit(0)
if not file.is_file():
    sys.exit(0)

biome = shutil.which("biome")
# Prefer the project root copy, so the check works whatever directory the session is in, then a
# copy in the working directory (a monorepo package with its own node_modules), then PATH.
for base in (os.environ.get("CLAUDE_PROJECT_DIR"), "."):
    local = Path(base) / "node_modules" / ".bin" / "biome" if base else None
    if local and local.is_file():
        biome = str(local)
        break
if not biome:
    sys.exit(0)

result = subprocess.run([biome, "check", str(file)], capture_output=True, text=True)
if result.returncode == 0:
    sys.exit(0)
sys.stderr.write(result.stdout)
sys.stderr.write(result.stderr)
sys.stderr.write("Biome check failed for " + str(file) + "\n")
sys.exit(2)
'
