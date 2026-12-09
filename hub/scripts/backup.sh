#!/usr/bin/env bash
# Usage: DATABASE_URL=... scripts/backup.sh <output-dir>
# Writes a pg_dump custom-format archive plus a SHA-256 file. Never prints the connection string.
set -euo pipefail
out_dir="${1:?output directory required}"
: "${DATABASE_URL:?DATABASE_URL is required}"
umask 077
mkdir -p "$out_dir"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
archive="$out_dir/hub-$stamp.dump"
pg_dump --format=custom --no-owner --no-privileges --dbname="$DATABASE_URL" --file="$archive"
(cd "$out_dir" && sha256sum "$(basename "$archive")" > "$(basename "$archive").sha256")
echo "$archive"
