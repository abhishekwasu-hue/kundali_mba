#!/usr/bin/env bash
# Restore an encrypted backup:  bash deploy/restore.sh FILE.dump.gpg [--replace]
# Uploaded files (proofs, temple authorisations) are in a file of their own: bash deploy/restore.sh FILE.files.gpg
# Without --replace the database must be empty. --replace DELETES everything in it first.
# The file is decrypted and turned into SQL completely before the database is touched, and the old data is dropped
# and the new loaded in one transaction: a backup that cannot be restored, or a connection that drops, leaves the database as it was.
# Public-key backups need the private key in the keyring; passphrase backups need BACKUP_PASSPHRASE_FILE.
# RESTORE_DB_URL (a libpq URL) restores into that database instead of the compose `db` service. It is required when
# BACKUP_DB_URL is set: the data then does not live in the compose database.
set -euo pipefail
umask 077
file=$(realpath "${1:?usage: restore.sh FILE.dump.gpg [--replace]}")
replace="${2:-}"
cd "$(dirname "$0")/.."
source deploy/env.sh

if [[ "$file" == *.files.gpg ]]; then
  unlock=()
  [[ -s "${BACKUP_PASSPHRASE_FILE:-}" ]] && unlock=(--pinentry-mode loopback --passphrase-file "$BACKUP_PASSPHRASE_FILE")
  work=$(mktemp -d)
  trap 'rm -rf "$work"' EXIT
  gpg --batch --yes --quiet "${unlock[@]}" --output "$work/files.tar" --decrypt "$file"  # whole, before anything is written
  docker compose exec -T api python -c '
import sys, tarfile
with tarfile.open(fileobj=sys.stdin.buffer, mode="r|") as tar:
    tar.extractall("/srv/backend/data", filter="data")
' <"$work/files.tar"
  echo "restored $file"
  exit 0
fi

if [[ -n "${RESTORE_DB_URL:-}" ]]; then
  echo "target: $(sed -E 's#(//[^:/@]+):[^@]*@#\1:***@#; s#(password=)[^&]*#\1***#g' <<<"$RESTORE_DB_URL")"
elif [[ -n "${BACKUP_DB_URL:-}" ]]; then
  echo "BACKUP_DB_URL is set, so the database is not the local one. Set RESTORE_DB_URL to the database to restore." >&2
  exit 1
else
  echo "target: the database of the compose db service in $PWD"
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
unlock=()
[[ -s "${BACKUP_PASSPHRASE_FILE:-}" ]] && unlock=(--pinentry-mode loopback --passphrase-file "$BACKUP_PASSPHRASE_FILE")
gpg --batch --yes --quiet "${unlock[@]}" --output "$work/dump" --decrypt "$file"

run() {  # run psql|pg_restore with the connection to the target
  local tool=$1; shift
  if [[ -n "${RESTORE_DB_URL:-}" ]]; then
    "$tool" -d "$RESTORE_DB_URL" "$@"
  else
    docker compose exec -T db sh -c 'tool=$1; shift; exec "$tool" -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"' sh "$tool" "$@"
  fi
}
archive() {  # pg_restore without a connection
  if [[ -n "${RESTORE_DB_URL:-}" ]]; then pg_restore "$@"; else docker compose exec -T db pg_restore "$@"; fi
}
# both fail here, before anything is changed, when the file is not a complete dump
archive --list <"$work/dump" >/dev/null
archive --no-owner -f - <"$work/dump" >"$work/data.sql"

tables=$(run psql -tAc "select count(*) from pg_tables where schemaname = 'public'")
# BEGIN and COMMIT are part of the stream: if it is cut off, COMMIT never arrives and nothing changes. (psql's
# --single-transaction would commit whatever it had received.)
echo 'BEGIN;' >"$work/all.sql"
if [[ "$tables" != 0 ]]; then
  [[ "$replace" == --replace ]] || { echo "The database is not empty. Add --replace to delete it and restore."; exit 1; }
  echo 'DROP SCHEMA public CASCADE; CREATE SCHEMA public;' >>"$work/all.sql"
fi
# A newer pg_restore than the server puts this setting in the header, and an older server rejects it.
sed '1,40{/^SET transaction_timeout = 0;$/d}' "$work/data.sql" >>"$work/all.sql"
echo 'COMMIT;' >>"$work/all.sql"
run psql -v ON_ERROR_STOP=1 -q -f - <"$work/all.sql" >/dev/null
echo "restored $file"
