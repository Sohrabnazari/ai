#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
python3 -m unittest discover -s "$ROOT/packs/claude-multi-model/tests" -p 'test_*.py' -v
bash -n "$ROOT/installer/copy-into.sh"
bash "$ROOT/packs/claude-multi-model/tests/test_installer.sh"
