#!/usr/bin/env bash
# Usage: DATABASE_URL=<empty target database> scripts/restore.sh <archive.dump>
# Verifies the checksum, refuses a non-empty target, restores in one transaction.
set -euo pipefail
archive="${1:?archive path required}"
: "${DATABASE_URL:?DATABASE_URL is required}"
(cd "$(dirname "$archive")" && sha256sum --check --quiet "$(basename "$archive").sha256")
tables="$(psql "$DATABASE_URL" -Atc "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'")"
if [ "$tables" != "0" ]; then
  echo "refusing to restore into a non-empty database ($tables tables)" >&2
  exit 1
fi
pg_restore --no-owner --no-privileges --single-transaction --exit-on-error --dbname="$DATABASE_URL" "$archive"
echo "restored $(basename "$archive")"
