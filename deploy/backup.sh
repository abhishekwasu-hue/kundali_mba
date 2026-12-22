#!/usr/bin/env bash
# Nightly database backup, kept for 14 days. PDFs are made on request and never stored, so there are no files to copy.
set -euo pipefail
umask 077  # the dump holds user data: readable by root only
cd "$(dirname "$0")/.."
target="${BACKUP_DIR:-/var/backups/kundli}"
mkdir -p "$target" && chmod 700 "$target"
file="$target/kundli-$(date +%Y%m%d-%H%M).sql.gz"
# the place names are public data and can be loaded again, so they are left out
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --exclude-table-data=place_names --exclude-table-data=places' | gzip >"$file.part"
mv "$file.part" "$file"
find "$target" -name 'kundli-*.sql.gz' -mtime +14 -delete
echo "$(date -Is) wrote $file"
