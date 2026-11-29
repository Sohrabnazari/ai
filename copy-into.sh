#!/usr/bin/env bash
# Root entry. The installer lives in installer/ so a docs edit does not replace the script.
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/installer/copy-into.sh" "$@"
