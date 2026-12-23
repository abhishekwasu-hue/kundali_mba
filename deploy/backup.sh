#!/usr/bin/env bash
# Nightly encrypted database backup, kept for BACKUP_KEEP_DAYS (14). PDFs are made on request and never stored.
# One of these must be set (environment or .env):
#   BACKUP_GPG_RECIPIENT    public key in root's keyring (preferred: this server cannot read its own backups)
#   BACKUP_PASSPHRASE_FILE  file holding a long random passphrase; keep a copy off this server
# Optional: BACKUP_DIR, BACKUP_OFFSITE (an rsync destination), BACKUP_DB_URL (a libpq URL, to dump a database
# directly instead of the compose `db` service, e.g. a managed database).
set -euo pipefail
umask 077  # the dump holds user data: readable by root only
cd "$(dirname "$0")/.."
source deploy/env.sh

target="${BACKUP_DIR:-/var/backups/kundli}"
mkdir -p "$target" && chmod 700 "$target"
if [[ -n "${BACKUP_GPG_RECIPIENT:-}" ]]; then
  seal=(--trust-model always --encrypt --recipient "$BACKUP_GPG_RECIPIENT")
elif [[ -s "${BACKUP_PASSPHRASE_FILE:-}" ]]; then
  seal=(--pinentry-mode loopback --passphrase-file "$BACKUP_PASSPHRASE_FILE" --symmetric --cipher-algo AES256)
else
  echo "$(date -Is) no backup: set BACKUP_GPG_RECIPIENT or BACKUP_PASSPHRASE_FILE" >&2
  exit 1
fi
file="$target/kundli-$(date +%Y%m%d-%H%M%S).dump.gpg"
trap 'rm -f "$file.part"' EXIT
# the place names are public data and can be loaded again, so they are left out
options=(--format=custom --exclude-table-data=place_names --exclude-table-data=places)
dump() {
  if [[ -n "${BACKUP_DB_URL:-}" ]]; then
    pg_dump "${options[@]}" -d "$BACKUP_DB_URL"
  else
    docker compose exec -T db sh -c 'exec pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"' sh "${options[@]}"
  fi
}
dump | gpg --batch --yes --quiet "${seal[@]}" --output "$file.part"
mv "$file.part" "$file"
find "$target" -name 'kundli-*.dump.gpg' -mtime +"${BACKUP_KEEP_DAYS:-14}" -delete
# unencrypted dumps written by the earlier script
find "$target" -name 'kundli-*.sql.gz' -mtime +14 -delete
if [[ -n "${BACKUP_OFFSITE:-}" ]]; then
  rsync -a "$file" "$BACKUP_OFFSITE"
fi
echo "$(date -Is) wrote $file"
