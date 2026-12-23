# Sourced by the cron scripts: take these settings from .env when the environment does not have them.
for name in BACKUP_GPG_RECIPIENT BACKUP_PASSPHRASE_FILE BACKUP_DIR BACKUP_OFFSITE BACKUP_DB_URL BACKUP_KEEP_DAYS \
  DOMAIN ALERT_CMD; do
  if [[ -z "${!name:-}" && -f .env ]]; then
    value=$(grep -E "^$name=" .env | head -1 | cut -d= -f2- || true)
    value="${value%\"}"
    printf -v "$name" '%s' "${value#\"}"
  fi
done
