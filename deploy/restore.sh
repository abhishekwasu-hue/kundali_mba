#!/usr/bin/env bash
# Restore an encrypted backup:  bash deploy/restore.sh FILE.dump.gpg [--replace]
# Without --replace the database must be empty. --replace DELETES everything in it first.
# The file is decrypted (and so checked for damage) completely before the database is touched.
# Public-key backups need the private key in the keyring; passphrase backups need BACKUP_PASSPHRASE_FILE.
# RESTORE_DB_URL (a libpq URL) restores into that database instead of the compose `db` service.
set -euo pipefail
umask 077
file=$(realpath "${1:?usage: restore.sh FILE.dump.gpg [--replace]}")
replace="${2:-}"
cd "$(dirname "$0")/.."
source deploy/env.sh

plain=$(mktemp)
trap 'rm -f "$plain"' EXIT
unlock=()
[[ -s "${BACKUP_PASSPHRASE_FILE:-}" ]] && unlock=(--pinentry-mode loopback --passphrase-file "$BACKUP_PASSPHRASE_FILE")
gpg --batch --yes --quiet "${unlock[@]}" --output "$plain" --decrypt "$file"

run() {  # run psql|pg_restore with the connection to the target
  local tool=$1; shift
  if [[ -n "${RESTORE_DB_URL:-}" ]]; then
    "$tool" -d "$RESTORE_DB_URL" "$@"
  else
    docker compose exec -T db sh -c 'tool=$1; shift; exec "$tool" -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"' sh "$tool" "$@"
  fi
}
tables=$(run psql -tAc "select count(*) from pg_tables where schemaname = 'public'")
if [[ "$tables" != 0 ]]; then
  [[ "$replace" == --replace ]] || { echo "The database is not empty. Add --replace to delete it and restore."; exit 1; }
  run psql -v ON_ERROR_STOP=1 -qc 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;'
fi
run pg_restore --no-owner --exit-on-error --single-transaction <"$plain"
echo "restored $file"
