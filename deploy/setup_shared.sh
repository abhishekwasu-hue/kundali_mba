#!/usr/bin/env bash
# Setup on a server that already runs other apps and whose ports 80/443 belong to a Caddy container
# (docs/DEPLOY_SHARED.md). From the cloned repository:  sudo bash deploy/setup_shared.sh
# Safe to run again: existing .env values are kept.    Take it out again:  sudo bash deploy/setup_shared.sh --undo
# It does not touch the firewall, installs no package and never restarts Docker or Caddy (Caddy is only reloaded).
# Optional environment: SKIP_BUILD=1 (images were built elsewhere), SKIP_CHECKS=1 (ignore the disk/memory check),
# CADDYFILE (path inside the Caddy container, default /etc/caddy/Caddyfile).
set -euo pipefail
cd "$(dirname "$0")/.."
# this stack is chosen by .env alone: the same commands must work later from cron
unset COMPOSE_FILE COMPOSE_PROJECT_NAME COMPOSE_PROFILES
die() { echo "$*" >&2; exit 1; }
[[ $EUID -eq 0 ]] || die "Run with sudo."

site_name=kundli-shared.caddy
value() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- || true; }
put() {  # put NAME VALUE (the value is written as it is, whatever characters it has)
  if ! grep -q "^$1=" .env; then
    [[ -z "$(tail -c1 .env)" ]] || echo >>.env
    echo "$1=" >>.env
  fi
  local text
  text=$(NAME="$1" VALUE="$2" awk 'BEGIN { n = ENVIRON["NAME"] "=" } index($0, n) == 1 { print n ENVIRON["VALUE"]; next } { print }' .env)
  printf '%s\n' "$text" >.env
}
ask() {  # ask NAME "question" [secret]
  [[ -n "$(value "$1")" && "$(value "$1")" != "kundli.example.com" ]] && return 0
  local answer
  if [[ "${3:-}" == secret ]]; then read -rsp "$2: " answer; echo; else read -rp "$2: " answer; fi
  put "$1" "$answer"
}
caddy() { docker exec "$container" caddy "$@"; }
reload_caddy() { caddy reload --config "$caddyfile" --adapter caddyfile; }
valid_caddy() { caddy validate --config "$caddyfile" --adapter caddyfile; }

undo() {
  [[ -f .env ]] || die "No .env here: nothing was set up from this folder."
  local dir
  dir=$(value CADDY_SITES_DIR) container=$(value CADDY_CONTAINER)
  if [[ -n "$dir" && -n "$container" && -f "$dir/$site_name" ]]; then
    rm -f "${dir:?}/${site_name:?}"
    if valid_caddy && reload_caddy; then
      echo "Site removed from Caddy."
    else
      echo "Removed $dir/$site_name, but Caddy did not reload. It keeps serving the old configuration; see above." >&2
    fi
  fi
  rm -f /etc/cron.d/kundli-shared
  docker compose down
  echo "Stopped. The database, .env, backups and images are kept; docs/DEPLOY_SHARED.md says how to delete them."
}
caddyfile="${CADDYFILE:-/etc/caddy/Caddyfile}"
if [[ "${1:-}" == --undo ]]; then
  undo
  exit 0
fi
[[ $# -eq 0 ]] || die "usage: setup_shared.sh [--undo]"

echo "== Checks (nothing is changed yet) =="
for tool in docker openssl curl gpg awk; do
  command -v "$tool" >/dev/null || die "'$tool' is missing. Install it yourself, after checking that this does not restart Docker."
done
docker info >/dev/null 2>&1 || die "Docker is not answering."
compose_version=$(docker compose version --short 2>/dev/null) || die "The 'docker compose' plugin is missing."
compose_version=${compose_version#v}
[[ "$(printf '2.24.4\n%s\n' "$compose_version" | sort -V | head -1)" == 2.24.4 ]] ||
  die "Docker Compose $compose_version is too old: 2.24.4 or newer is needed."
docker network inspect edge >/dev/null 2>&1 ||
  die "There is no Docker network 'edge'. Create it and attach the Caddy container to it first (docs/DEPLOY_SHARED.md)."
if [[ -z "${SKIP_CHECKS:-}" ]]; then
  root=$(docker info -f '{{.DockerRootDir}}')
  [[ -d "$root" ]] || root=/
  disk=$(df -Pk "$root" | awk 'NR == 2 {print int($4 / 1048576)}')
  memory=$(awk '/^(MemAvailable|SwapFree):/ {kb += $2} END {print int(kb / 1048576)}' /proc/meminfo)
  need_disk=15 need_memory=4
  [[ -z "${SKIP_BUILD:-}" ]] || need_disk=5 need_memory=2
  [[ "$disk" -ge "$need_disk" ]] || die "Only ${disk} GB free in $root; ${need_disk} GB are needed (SKIP_CHECKS=1 to try anyway)."
  [[ "$memory" -ge "$need_memory" ]] ||
    die "Only ${memory} GB of memory and swap free; ${need_memory} GB needed. See docs/DEPLOY_SHARED.md (SKIP_CHECKS=1 to try anyway)."
fi

echo "== Settings (.env) =="
[[ -f .env ]] || cp .env.example .env
chmod 600 .env
ask DOMAIN "Domain name pointing to this server"
domain=$(value DOMAIN | tr '[:upper:]' '[:lower:]')
# it is written into the proxy's configuration: a plain host name only
[[ "$domain" =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]] || {
  put DOMAIN ""
  die "'$domain' is not a host name (no https://, no path). Run again."
}
put DOMAIN "$domain"
ask ADMIN_EMAILS "Admin email address(es), comma separated"
ask PRIVACY_CONTACT_EMAIL "Privacy contact email shown to users"
ask SMTP_HOST "SMTP server for sign-in codes"
ask SMTP_USER "SMTP user"
ask SMTP_PASSWORD "SMTP password" secret
ask SMTP_FROM "Sender address"
ask CADDY_SITES_DIR "Directory on this server whose *.caddy files the Caddy container imports"
sites=$(value CADDY_SITES_DIR)
[[ "$sites" == /* && -d "$sites" ]] || { put CADDY_SITES_DIR ""; die "'$sites' is not an existing directory (full path). Run again."; }
sites=$(realpath "$sites")
[[ "$sites" != / ]] || die "The sites directory cannot be /."
put CADDY_SITES_DIR "$sites"

echo "== The running Caddy =="
container=$(value CADDY_CONTAINER)
if [[ -z "$container" ]]; then
  container=$(docker ps --filter network=edge --format '{{.Names}} {{.Image}}' | awk 'tolower($0) ~ /caddy/ {print $1}')
  if [[ -z "$container" || "$container" == *$'\n'* ]]; then
    ask CADDY_CONTAINER "Name of the Caddy container (see: docker ps)"
    container=$(value CADDY_CONTAINER)
  fi
fi
[[ "$(docker inspect -f '{{.State.Running}}' "$container" 2>/dev/null)" == true ]] ||
  { put CADDY_CONTAINER ""; die "Container '$container' is not running."; }
put CADDY_CONTAINER "$container"
[[ -n "$(docker inspect -f '{{with index .NetworkSettings.Networks "edge"}}yes{{end}}' "$container")" ]] ||
  die "Container '$container' is not on the network 'edge'."
version=$(caddy version | awk '{print $1}')
version=${version#v}
[[ "$(printf '2.7\n%s\n' "$version" | sort -V | head -1)" == 2.7 ]] || die "Caddy $version is too old: 2.7 or newer is needed."
# where the directory is inside the container: the longest mount that holds it
inside=$(docker inspect -f '{{range .Mounts}}{{.Source}}|{{.Destination}}{{println}}{{end}}' "$container" |
  SITES="$sites" awk -F'|' 'NF == 2 { s = ENVIRON["SITES"]
    if ((s == $1 || index(s, $1 "/") == 1) && length($1) > best) { best = length($1); out = $2 substr(s, best + 1) } }
    END { print out }')
[[ -n "$inside" ]] || die "'$sites' is not mounted into the container '$container'."
valid_caddy >/dev/null 2>&1 || {
  valid_caddy || true
  die "Caddy's configuration is invalid as it stands (see above). Nothing was changed."
}

echo "== Secrets =="
for name in SECRET_KEY DATA_ENCRYPTION_KEY POSTGRES_PASSWORD EDGE_KEY; do
  [[ -n "$(value $name)" ]] || put $name "$(openssl rand -hex 32)"
done
[[ "$(value EDGE_KEY)" =~ ^[A-Za-z0-9]{32,}$ ]] || die "EDGE_KEY in .env must be 32 or more letters and digits."
[[ -n "$(value ANTHROPIC_API_KEY)" ]] || put NARRATOR_MODE rules
put CALL_PROVIDER ""
put COMPOSE_FILE "docker-compose.yml:deploy/docker-compose.shared.yml"
# backups are always encrypted: without a public key of the owner, a passphrase is made on this server
if [[ -z "$(value BACKUP_GPG_RECIPIENT)" && -z "$(value BACKUP_PASSPHRASE_FILE)" ]]; then
  key=/root/kundli-backup.passphrase
  [[ -s "$key" ]] || (umask 077 && openssl rand -hex 32 >"$key")
  put BACKUP_PASSPHRASE_FILE "$key"
fi
docker compose config --quiet

if [[ -z "${SKIP_BUILD:-}" ]]; then
  echo "== Build, one image at a time (the web app's Flutter build takes the most memory) =="
  docker compose build api
  docker compose build web
fi

echo "== Start =="
docker compose up -d --no-build
docker compose up -d --no-build --force-recreate --no-deps kundli-gate  # reads a changed key, domain or config

echo "== Places (GeoNames, about 10 minutes the first time) =="
if [[ "$(docker compose exec -T db psql -U "$(value POSTGRES_USER)" -d "$(value POSTGRES_DB)" -tAc 'select count(*) from places')" == 0 ]]; then
  docker compose exec -T api python -m backend.tools.load_gazetteer --data /srv/backend/data
fi

echo "== Site file for Caddy =="
site="${sites:?}/${site_name:?}"
old="" new="$sites/.$site_name.new"  # neither name ends in .caddy: Caddy never imports them
[[ ! -f "$site" ]] || { old="$sites/.$site_name.before"; (umask 077 && cp "$site" "$old"); chmod 600 "$old"; }
# the site file holds EDGE_KEY: only the user Caddy runs as (root in the usual image) may read it
caddy_uid=$(docker exec "$container" id -u)
[[ "$caddy_uid" =~ ^[0-9]+$ ]] || die "Cannot tell which user '$container' runs as."
restore_site() {
  if [[ -n "$old" ]]; then chown "$caddy_uid" "$old" && mv "$old" "$site"; else rm -f "${sites:?}/${site_name:?}"; fi
}
trap restore_site EXIT
rm -f "$new"
(umask 077 && cat >"$new") <<SITE
# Written by the kundli app's deploy/setup_shared.sh. Changes are overwritten by the next run.
$domain {
	reverse_proxy kundli-gate:80 {
		# replaced, never passed on: the client cannot choose the address the rate limits see
		header_up X-Forwarded-For {client_ip}
		header_up X-Edge-Key $(value EDGE_KEY)
	}
}
SITE
chmod 600 "$new"
chown "$caddy_uid" "$new"
mv "$new" "$site"
caddy adapt --config "$caddyfile" --adapter caddyfile 2>/dev/null | grep -F "\"$domain\"" >/dev/null || {
  valid_caddy || true
  die "Caddy does not take in the new file (or rejects it, see above). $caddyfile needs a line such as:  import $inside/*.caddy"
}
valid_caddy || die "Caddy rejects the configuration with our file (see above). The file was removed; Caddy was not reloaded."
reload_caddy || die "Caddy did not reload. The file was removed; Caddy keeps its previous configuration."
trap - EXIT
[[ -z "$old" ]] || rm -f "${sites:?}/.${site_name:?}.before"

echo "== Nightly backup and checks =="
if [[ -d /etc/cron.d ]] && { command -v cron >/dev/null || command -v crond >/dev/null; }; then
  cat >/etc/cron.d/kundli-shared <<CRON
45 2 * * * root bash $PWD/deploy/backup.sh >>/var/log/kundli-backup.log 2>&1
*/5 * * * * root bash $PWD/deploy/watch.sh >>/var/log/kundli-watch.log 2>&1
CRON
else
  echo "WARNING: no cron here, so NO nightly backup and no checks. See docs/DEPLOY_SHARED.md."
fi

ready=""
for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do
  if curl -fsS --max-time 10 "https://$domain/api/health/ready" >/dev/null 2>&1; then ready=yes; break; fi
  sleep 5
done
if [[ -n "$ready" ]]; then
  echo "Done: https://$domain"
else
  echo "Set up, but https://$domain/api/health/ready does not answer yet. Check the DNS A record and the Caddy log."
fi
echo "Copy .env AND the backup passphrase (or private key) away from this server: without DATA_ENCRYPTION_KEY the"
echo "birth details in a backup cannot be read, and without the backup key the backup cannot be opened at all."
