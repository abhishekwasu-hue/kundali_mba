# Deploying next to other apps, behind an existing Caddy

For a server where a Caddy container already owns ports 80 and 443 and other apps run. On a server of its own, use
`deploy/setup_vps.sh` instead. **Never run `setup_vps.sh` on a shared server**: it takes ports 80/443 and turns the
firewall on. (It refuses to run in a folder already set up as described here, but not in a fresh clone.)

```
internet -> the server's Caddy (TLS) --network "edge"--> kundli-gate (nginx, plain HTTP) -> api, web -> db
```

- Compose project `kundli-shared`: its own private network, volumes and images. No port is published on the host.
- Only `kundli-gate` is on `edge`, under that name. It reaches the others as `kundli-shared-api` and
  `kundli-shared-web`, so another project's `api` or `web` cannot be taken for ours.
- The firewall is not touched, nothing is installed, Docker is not restarted, Caddy is only reloaded.
- No certbot (Caddy gets the certificate). No voice or video: LiveKit and coturn are not part of this mode.
- Memory limits: db 768 MB, api 2 GB, web and gate 64 MB each (about 2.9 GB in all). CPU limits: api 1.5, db 1,
  web and gate 0.5 each. One PDF renderer instead of two.

## Before you start

1. A domain name whose A record points to the server.
2. A Docker network `edge` with the Caddy container on it. If it does not exist: `docker network create edge`, then
   add it (as an external network) to the Caddy project's own compose file and apply that. Do this yourself: it
   changes the other project.
3. A directory on the server, mounted into the Caddy container, that its Caddyfile imports, for example
   `import /etc/caddy/sites/*.caddy`. Use a mounted directory, not single files.
4. Caddy 2.7 or newer, Docker Compose 2.24.4 or newer (`docker compose version`), and `openssl`, `curl`, `gpg`,
   `cron` (without cron there are no backups). The script checks and does not install.
5. About 15 GB free disk and 4 GB free memory plus swap for the build (the script's thresholds).

### Memory for the build

The Flutter web build is the heavy step; expect it to need a few GB (an estimate, not measured on this server). The
script builds one image at a time, but the build is not held by the limits above, and it competes with the other
apps for memory and both CPUs. Run it at a quiet time. If memory is short, either add a swap file (your decision;
it does not restart Docker) or build on another machine with the same CPU type:

```
# on the other machine, in a clone of the same commit
docker build -f deploy/Dockerfile.api -t kundli-shared-api . && docker build -f deploy/Dockerfile.web -t kundli-shared-web .
docker save kundli-shared-api kundli-shared-web | gzip | ssh <user>@<server> 'gunzip | docker load'
# on the server
sudo SKIP_BUILD=1 bash deploy/setup_shared.sh
```

## Set up

```
git clone <this repository> && cd <folder>
sudo bash deploy/setup_shared.sh
```

It asks for the domain, the admin and privacy emails, the SMTP server and the Caddy sites directory (and the Caddy
container's name if it cannot tell). At the end it sends a test mail to the admin address, and asks for the mail
settings again if that fails: without mail nobody can sign in. It then makes the secrets, builds, starts, loads the place names (about 10
minutes), and writes `kundli-shared.caddy` into the sites directory. Before reloading Caddy it checks that Caddy
really reads the file and that `caddy validate` passes; if not, the file is removed (or the previous one put back)
and Caddy is left as it was. If the Caddyfile is not at `/etc/caddy/Caddyfile` in the container, run with
`CADDYFILE=/path/in/container`.

Copy `.env` and `/root/kundli-backup.passphrase` away from the server.

To update: `git pull`, then run the script again. Settings and secrets are kept.

## Client addresses and rate limits

Caddy replaces `X-Forwarded-For` with the client's address and adds a secret header (`EDGE_KEY` in `.env`).
`kundli-gate` answers 403 without that header, and takes the address only from a private (Docker) network. So a
visitor cannot choose the address the rate limits count, and another container on `edge` cannot either. Anyone who
can read the site file in the sites directory can read the key.

If a CDN or another proxy stands in front of Caddy, set Caddy's `trusted_proxies` for it; without that, all its
visitors share its addresses.

## Daily use

`.env` holds `COMPOSE_FILE=docker-compose.yml:deploy/docker-compose.shared.yml`, so plain `docker compose` commands
run **from the repository folder** act on this stack only: `docker compose ps`, `docker compose logs api`,
`docker compose up -d` after a change in `.env`. `deploy/backup.sh`, `deploy/restore.sh` and `deploy/watch.sh` work
unchanged (a backup is two files: `.dump.gpg` the database, `.files.gpg` the uploaded proofs and temple papers;
`restore.sh` takes either); setup adds `/etc/cron.d/kundli-shared` (backup nightly, checks every 5 minutes). Place names are not in
backups: after a restore into an empty database, run the setup script again to load them.

Do not run `docker system prune` or `docker volume prune` on a shared server to free space without checking what
they would remove from the other apps.

## Undo

```
sudo bash deploy/setup_shared.sh --undo
```

removes the site file, reloads Caddy (after validating), removes the cron file and stops the containers. The
database, `.env`, images and backups stay; running the setup again brings the site back. To delete them too, **which
destroys all user data**:

```
docker compose down -v                                   # database and place names
docker image rm kundli-shared-api kundli-shared-web
sudo rm -r /var/backups/kundli                           # the backups (or your BACKUP_DIR)
sudo rm /root/kundli-backup.passphrase /var/log/kundli-backup.log /var/log/kundli-watch.log
rm .env
```

The `edge` network and Caddy's stored certificate are left alone.

## What has been tried

On a test machine with a real Caddy 2 and nginx, stand-in `api` and `web` images, and neighbour containers named
`api`, `web`, `nginx` and `livekit` on `edge`: setup (with `SKIP_BUILD=1`), a second run, `--undo`, the refusals for
a missing import line and an invalid Caddyfile, routing, headers, spoofed addresses, separate rate limits, backup,
restore and `watch.sh`. **Not tried:** building the real images in this mode, the real API behind the gate, loading
the place names, chat over WebSocket, a public certificate, cron running the jobs, memory use under the limits, and
the real server.
