#!/usr/bin/env bash
# One-time setup of a fresh Ubuntu/Debian VPS. From the cloned repository:  sudo bash deploy/setup_vps.sh
# Safe to run again: existing .env values and the certificate are kept.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $EUID -eq 0 ]] || { echo "Run with sudo."; exit 1; }
# this script takes ports 80/443 and turns the firewall on: never on the shared server of setup_shared.sh
if grep -q '^COMPOSE_FILE=.*docker-compose\.shared\.yml' .env 2>/dev/null; then
  echo "This folder is set up behind another proxy. Use deploy/setup_shared.sh (docs/DEPLOY_SHARED.md)."; exit 1
fi

echo "== System packages =="
# minimal server images lack some of these
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q ca-certificates curl openssl cron ufw gnupg rsync

echo "== Docker =="
command -v docker >/dev/null || curl -fsSL https://get.docker.com | sh
systemctl enable --now docker cron

echo "== Firewall: SSH, 80, 443 =="
# the port sshd really listens on, so that enabling the firewall cannot lock the owner out
ssh_port=$( (command -v sshd >/dev/null && sshd -T 2>/dev/null | awk '$1 == "port" {print $2; exit}') || true)
ufw allow "${ssh_port:-22}/tcp" && ufw allow 80/tcp && ufw allow 443/tcp && ufw --force enable

echo "== Settings (.env) =="
[[ -f .env ]] || cp .env.example .env
chmod 600 .env
value() { grep -E "^$1=" .env | head -1 | cut -d= -f2-; }
put() {  # put NAME VALUE (the value is written as it is, whatever characters it has)
  local tmp; tmp=$(mktemp)
  NAME="$1" VALUE="$2" awk 'BEGIN { n = ENVIRON["NAME"] "=" } index($0, n) == 1 { print n ENVIRON["VALUE"]; next } { print }' .env >"$tmp"
  cat "$tmp" >.env && rm "$tmp"
}
ask() {  # ask NAME "question" [secret]
  [[ -n "$(value "$1")" && "$(value "$1")" != "kundli.example.com" ]] && return 0
  local answer
  if [[ "${3:-}" == secret ]]; then read -rsp "$2: " answer; echo; else read -rp "$2: " answer; fi
  put "$1" "$answer"
}
for name in SECRET_KEY DATA_ENCRYPTION_KEY POSTGRES_PASSWORD; do
  [[ -n "$(value $name)" ]] || put $name "$(openssl rand -hex 32)"
done
ask DOMAIN "Domain name pointing to this server"
ask LETSENCRYPT_EMAIL "Email for the TLS certificate"
ask ADMIN_EMAILS "Admin email address(es), comma separated"
ask PRIVACY_CONTACT_EMAIL "Privacy contact email shown to users"
ask SMTP_HOST "SMTP server for sign-in codes"
ask SMTP_USER "SMTP user"
ask SMTP_PASSWORD "SMTP password" secret
ask SMTP_FROM "Sender address"
had_key=$(value ANTHROPIC_API_KEY)
ask ANTHROPIC_API_KEY "Anthropic API key (empty = rules-based report)" secret
if [[ -z "$(value ANTHROPIC_API_KEY)" ]]; then
  put NARRATOR_MODE rules
elif [[ -z "$had_key" ]]; then
  put NARRATOR_MODE llm  # a key given now lets Claude reword the report
fi

# backups are always encrypted: without a public key of the owner, a passphrase is made on this server
if [[ -z "$(value BACKUP_GPG_RECIPIENT)" && -z "$(value BACKUP_PASSPHRASE_FILE)" ]]; then
  key=/root/kundli-backup.passphrase
  [[ -s "$key" ]] || (umask 077 && openssl rand -hex 32 >"$key")
  grep -q '^BACKUP_PASSPHRASE_FILE=' .env || echo "BACKUP_PASSPHRASE_FILE=" >>.env
  put BACKUP_PASSPHRASE_FILE "$key"
fi

echo "== TLS certificate =="
if ! docker compose run --rm --entrypoint sh certbot -c "test -f /etc/letsencrypt/live/$(value DOMAIN)/fullchain.pem"; then
  docker compose run --rm -p 80:80 certbot certonly --standalone --non-interactive --agree-tos \
    -m "$(value LETSENCRYPT_EMAIL)" -d "$(value DOMAIN)" || {
    echo "No certificate. Check that the domain's A record points to this server and port 80 is open, then run again."
    exit 1
  }
fi

echo "== Build and start =="
docker compose up -d --build

echo "== Places (GeoNames, about 10 minutes the first time) =="
if [[ "$(docker compose exec -T db psql -U "$(value POSTGRES_USER)" -d "$(value POSTGRES_DB)" -tAc 'select count(*) from places')" == 0 ]]; then
  docker compose exec -T api python -m backend.tools.load_gazetteer --data /srv/backend/data
fi

echo "== Nightly backup and certificate renewal =="
cat >/etc/cron.d/kundli <<CRON
30 2 * * * root bash $PWD/deploy/backup.sh >>/var/log/kundli-backup.log 2>&1
*/5 * * * * root bash $PWD/deploy/watch.sh >>/var/log/kundli-watch.log 2>&1
15 3 * * 1 root cd $PWD && docker compose run --rm certbot renew --webroot -w /var/www/certbot && docker compose exec -T nginx nginx -s reload
CRON

echo "Done: https://$(value DOMAIN)"
echo "Copy .env AND the backup passphrase (or private key) away from this server: without DATA_ENCRYPTION_KEY the"
echo "birth details in a backup cannot be read, and without the backup key the backup cannot be opened at all."
