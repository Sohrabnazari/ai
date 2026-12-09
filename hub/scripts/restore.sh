#!/usr/bin/env bash
# Usage: DATABASE_URL=<empty target database> scripts/restore.sh <archive.dump>
# Verifies the checksum, refuses a non-empty target, restores in one transaction.
set -euo pipefail
archive="${1:?archive path required}"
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
(cd "$(dirname "$archive")" && sha256sum --check --quiet "$(basename "$archive").sha256")
tables="$("${bin}psql" "$DATABASE_URL" -Atc "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'")"
if [ "$tables" != "0" ]; then
  echo "refusing to restore into a non-empty database ($tables tables)" >&2
  exit 1
fi
"${bin}pg_restore" --no-owner --no-privileges --single-transaction --exit-on-error --dbname="$DATABASE_URL" "$archive"
echo "restored $(basename "$archive")"
