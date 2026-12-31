#!/usr/bin/env bash
# Nightly encrypted database backup, kept for BACKUP_KEEP_DAYS days (14, the most the privacy notice allows). PDFs are made on request and never stored.
# One of these must be set (environment or .env):
#   BACKUP_GPG_RECIPIENT    public key in root's keyring (preferred: this server cannot read its own backups)
#   BACKUP_PASSPHRASE_FILE  file holding a long random passphrase; keep a copy off this server
# Optional: BACKUP_DIR, BACKUP_OFFSITE (an rsync destination directory; old backups are deleted there too), BACKUP_DB_URL (a libpq URL, to dump a database
# directly instead of the compose `db` service, e.g. a managed database).
set -euo pipefail
umask 077  # the dump holds user data: readable by root only
cd "$(dirname "$0")/.."
source deploy/env.sh

keep="${BACKUP_KEEP_DAYS:-14}"
[[ "$keep" =~ ^[1-9][0-9]*$ ]] || { echo "$(date -Is) BACKUP_KEEP_DAYS must be a whole number, 1 to 14" >&2; exit 1; }
[[ ${#keep} -le 2 && "$keep" -le 14 ]] || keep=14  # docs/PRIVACY.md: deleted data leaves the backups in 14 days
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
stamp=$(date +%Y%m%d-%H%M%S)
file="$target/kundli-$stamp.dump.gpg"
files="$target/kundli-$stamp.files.gpg"
trap 'rm -f "$file.part" "$files.part"' EXIT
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
# files kept outside the database: proofs of bookings and temple authorisations (each one is encrypted already)
if [[ -n "$(docker compose ps --status running -q api 2>/dev/null || true)" ]]; then
  docker compose exec -T api python -c '
import pathlib, sys, tarfile
root = pathlib.Path("/srv/backend/data")
with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as tar:
    for name in ("booking_proofs", "partner_docs"):
        if (root / name).is_dir():
            tar.add(root / name, arcname=name)
' </dev/null | gpg --batch --yes --quiet "${seal[@]}" --output "$files.part"
  mv "$files.part" "$files"
else
  files=""
  echo "$(date -Is) the api container is not running: uploaded files were not backed up" >&2
fi
# an hour of slack: tonight's run must remove the file written exactly $keep days ago
age=$((keep * 1440 - 60))
find "$target" -name 'kundli-*.dump.gpg' -mmin +"$age" -delete
find "$target" -name 'kundli-*.files.gpg' -mmin +"$age" -delete
# unencrypted dumps written by the earlier script
find "$target" -name 'kundli-*.sql.gz' -mmin +"$age" -delete
echo "$(date -Is) wrote $file"
if [[ -n "${BACKUP_OFFSITE:-}" ]]; then
  away="$BACKUP_OFFSITE"
  [[ "$away" == */ || "$away" == *: ]] || away="$away/"
  rsync -a "$file" ${files:+"$files"} "$away"
  # the destination expires like the local folder, by the date in the file name; no shell is needed there
  limit="kundli-$(date -d "-$age minutes" +%Y%m%d-%H%M%S)."
  listing=$(rsync --list-only "$away")
  old=()
  while read -r name; do
    [[ "$name" < "$limit" ]] && old+=(--include="$name")
  done < <(awk '{print $NF}' <<<"$listing" | grep -E '^kundli-[0-9]{8}-[0-9]+\.(dump|files)\.gpg$' || true)
  if [[ ${#old[@]} -gt 0 ]]; then
    empty=$(mktemp -d)
    rsync -r --delete "${old[@]}" --exclude='*' "$empty/" "$away"
    rmdir "$empty"
  fi
  touch "$target/.last-offsite"  # watch.sh alerts when this gets old
  echo "$(date -Is) copied off the server; ${#old[@]} expired there"
fi
