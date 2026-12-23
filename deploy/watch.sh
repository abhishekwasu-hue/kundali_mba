#!/usr/bin/env bash
# Local uptime checks, every 5 minutes from cron. Prints only what is wrong and exits 1; ALERT_CMD (if set) gets the
# same text on its standard input, at most once an hour for the same text. No outside service is used.
# This cannot report that the whole server is down: an uptime check from another machine is needed for that.
set -uo pipefail
cd "$(dirname "$0")/.."
source deploy/env.sh
problems=()
curl -fsS --max-time 15 "https://$DOMAIN/api/health/ready" >/dev/null 2>&1 || problems+=("API or database is not ready")
backups="${BACKUP_DIR:-/var/backups/kundli}"
[[ -n "$(find "$backups" -name 'kundli-*.dump.gpg' -mmin -1560 2>/dev/null)" ]] || problems+=("no backup in 26 hours")
if [[ -n "${BACKUP_OFFSITE:-}" ]]; then
  [[ -n "$(find "$backups/.last-offsite" -mmin -1560 2>/dev/null)" ]] || problems+=("no offsite backup copy in 26 hours")
fi
used=$(df --output=pcent . | tail -1 | tr -dc 0-9)
[[ "$used" -lt 90 ]] || problems+=("disk is ${used}% full")
echo | openssl s_client -connect "$DOMAIN:443" -servername "$DOMAIN" 2>/dev/null |
  openssl x509 -noout -checkend $((14 * 86400)) >/dev/null 2>&1 || problems+=("TLS certificate expires within 14 days")
stamp="$backups/.last-alert"
[[ ${#problems[@]} -gt 0 ]] || { rm -f "$stamp"; exit 0; }
text="Kundli $DOMAIN: $(IFS=';'; echo "${problems[*]}")"
echo "$(date -Is) $text"
if [[ -n "${ALERT_CMD:-}" ]] && { [[ "$(cat "$stamp" 2>/dev/null)" != "$text" ]] || [[ -n "$(find "$stamp" -mmin +60)" ]]; }; then
  echo "$text" | sh -c "$ALERT_CMD" && { echo "$text" >"$stamp"; }
fi
exit 1
