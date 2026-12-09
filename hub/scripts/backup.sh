#!/usr/bin/env bash
# Usage: DATABASE_URL=... scripts/backup.sh <output-dir>
# Writes a pg_dump custom-format archive plus a SHA-256 file. Never prints the connection string.
set -euo pipefail
out_dir="${1:?output directory required}"
: "${DATABASE_URL:?DATABASE_URL is required}"
# PG_BIN selects the client tools; their major version must match the server's, because a newer
# pg_dump writes settings (e.g. transaction_timeout in 17) that an older server rejects on restore.
bin="${PG_BIN:+$PG_BIN/}"
server_major="$("${bin}psql" "$DATABASE_URL" -Atc "SHOW server_version_num" | cut -c1-2)"
client_major="$("${bin}pg_dump" --version | grep -oE '[0-9]+' | head -1)"
if [ "$server_major" != "$client_major" ]; then
  echo "pg client $client_major does not match server $server_major; set PG_BIN to the matching bin directory" >&2
  exit 2
fi
umask 077
mkdir -p "$out_dir"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
archive="$out_dir/hub-$stamp.dump"
"${bin}pg_dump" --format=custom --no-owner --no-privileges --dbname="$DATABASE_URL" --file="$archive"
(cd "$out_dir" && sha256sum "$(basename "$archive")" > "$(basename "$archive").sha256")
echo "$archive"
