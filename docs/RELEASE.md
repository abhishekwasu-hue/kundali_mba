# Release guide

## 1. Server (web and API)

Needs: an Ubuntu or Debian VPS (2 vCPU, 8 GB, 100 GB), a domain whose A record points to it, SMTP details for sign-in
codes, and an Anthropic API key (without one the report is written from the interpretation library).

    git clone https://github.com/abhishekwasu-hue/kundali_mba.git kundli
    cd kundli
    sudo bash deploy/setup_vps.sh

The script installs Docker, opens ports 22/80/443, fills `.env`, gets the Let's Encrypt certificate, builds and starts
`db`, `api`, `web`, `nginx`, loads the place names, and adds cron jobs for the nightly backup and certificate renewal.

If the certificate step fails, the script says so and stops: fix the DNS record or port 80 and run it again.

**Keep a copy of `.env` away from the server.** Without `DATA_ENCRYPTION_KEY` stored birth details cannot be read.

Update: `git pull && sudo docker compose up -d --build` (database migrations run when `api` starts).

Backups: `/var/backups/kundli/`, 14 days, readable by root only. To restore (this **replaces** the current database):

    docker compose stop api
    docker compose exec -T db sh -c 'dropdb -U $POSTGRES_USER $POSTGRES_DB && createdb -U $POSTGRES_USER $POSTGRES_DB'
    gunzip -c FILE.sql.gz | docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U $POSTGRES_USER -d $POSTGRES_DB'
    docker compose start api
    docker compose exec -T api python -m backend.tools.load_gazetteer --data /srv/backend/data

Usage and LLM cost: sign in with an admin email, then `GET /api/v1/admin/stats` with that token.

### Sign-in email (SMTP)

Any standard SMTP relay works. Put these in `.env` (setup_vps.sh asks for them), then `docker compose up -d api`:

| Variable | Value |
|---|---|
| `SMTP_HOST` | relay host name |
| `SMTP_PORT` | `587` (STARTTLS) or `465` (TLS from the start) |
| `SMTP_USER`, `SMTP_PASSWORD` | the relay login; leave both empty if the relay needs none |
| `SMTP_FROM` | sender, e.g. `Kundli <no-reply@your-domain>` |

Set SPF, DKIM and DMARC records for the sender's domain as the relay's provider describes, or codes land in spam.
Test: open the app, Settings, sign in with your own address, and read `docker compose logs api` if nothing arrives.

With `APP_ENV=development` and no `SMTP_HOST`, the code is printed in the server log and no mail is sent.

### Checking the Claude narrator (spends money)

Once `ANTHROPIC_API_KEY` is in `.env`, on a development machine (section 4):

    python -m backend.tools.llm_smoke --lang mr     # then hi, en

It builds one full report from a golden chart with the real narrator, runs the validator, writes
`docs/review/llm/llm_<lang>.pdf` and prints input, output and cached tokens and the cost in INR. Without a key it says
so and sends nothing. Exit code 1 means a section had to be replaced by the rules text, or the call failed.
On the server: `docker compose exec api python -m backend.tools.llm_smoke --lang mr --out /tmp/llm`, then
`docker compose cp api:/tmp/llm ./llm`.

### App identity (decide before the first Play Store upload)

`app/identity.json` holds the application ID, the display name in the three languages and the web title. Edit it,
then run `python backend/tools/gen_i18n.py` and rebuild. The ID in the file is a placeholder; Play never lets it change
after the first upload.

## 2. Android (Play Store)

Create the upload key once and keep it, with its passwords, outside the repository:

    keytool -genkeypair -v -keystore ~/kundli-upload.jks -alias upload -keyalg RSA -keysize 4096 -validity 10000

Put `ANDROID_KEYSTORE_PATH`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, `ANDROID_KEY_PASSWORD` in `.env`, then:

    set -a; . ./.env; set +a
    cd app && flutter build appbundle --release --dart-define=API_BASE=https://YOUR_DOMAIN/api/v1
    # result: app/build/app/outputs/bundle/release/app-release.aab

Without those variables the bundle is signed with the debug key and Play will refuse it.

Play Console:
1. Create the app (name, default language Marathi, free).
2. Privacy policy URL: `https://YOUR_DOMAIN/#/privacy`.
3. Data safety: name and birth details collected, encrypted in transit, deletable in the app; no ads, no sharing for
   marketing. The first name and chart facts go to the AI provider that writes the analysis.
4. Content rating questionnaire; target audience 18+.
5. Store listing in Marathi, Hindi and English, screenshots from `docs/screenshots/`.
6. Upload the `.aab` to internal testing, try it on real phones, then promote to production.

Increase `version:` in `app/pubspec.yaml` for every upload.

## 3. iOS

The project is created for iOS (`app/ios`), but it can only be compiled on a Mac with Xcode. This has not been done.

## 4. Local development

    python -m venv .venv && . .venv/bin/activate
    pip install -r backend/requirements.txt pytest pytest-asyncio ruff pypdf && playwright install chromium
    python engine/tools/download_ephe.py
    # PostgreSQL 16 with a database "kundli"; then
    alembic upgrade head && python -m backend.tools.load_gazetteer
    NARRATOR_MODE=rules uvicorn backend.app.main:app --reload
    cd app && flutter run -d chrome --dart-define=API_BASE=http://127.0.0.1:8000/api/v1
    # with CORS_ORIGINS set to the address flutter prints

## 5. VPS dry run (2026-12-22)

**What it was:** `deploy/setup_vps.sh` run in a clean Ubuntu 24.04.5 container with systemd, its own Docker and nothing
else installed (no Docker, curl, cron or firewall). Not a real VPS.

**Differences from a real server**, needed only because of the build sandbox:
- outbound HTTPS went through the sandbox's proxy, so a throw-away copy of the two Dockerfiles also trusted its
  certificate and fetched Debian packages over HTTPS;
- Docker Hub images came through a mirror;
- there is no public domain, so a self-signed certificate was put in place of the Let's Encrypt one.

**Steps and output of the clean pass** (14 minutes, the script answering its prompts from a pipe):

    # 1st run
    == System packages ==
    == Docker ==
    == Firewall: SSH, 80, 443 ==
    Firewall is active and enabled on system startup
    == Settings (.env) ==
    == TLS certificate ==
    Unable to register an account with ACME server ... invalid email address     (expected: made-up domain)
    No certificate. Check that the domain's A record points to this server and port 80 is open, then run again.

    # self-signed certificate written into the letsencrypt volume, then 2nd run
    == Build and start ==
    downloaded de440s.bsp
    Container kundli-db-1 Healthy
    Container kundli-api-1 Healthy
    Container kundli-web-1 Healthy
    Container kundli-nginx-1 Started
    == Places (GeoNames, about 10 minutes the first time) ==
    591647 places loaded
    == Nightly backup and certificate renewal ==
    Done: https://kundli.example.test

**Checked on the running stack:** web page over HTTPS 200; HTTP redirects (301); `/api/health` ok; `/api/docs` 404;
place search in Marathi; a guest kundli to `ready`; its PDF downloaded; all four containers healthy; firewall open on
22, 80 and 443 only; the renewal command from cron runs; backup written, then restored with the steps in section 1 and
the same report and PDF read back.

**Problems found and fixed:**

| Problem | Fix |
|---|---|
| `curl: command not found` on a minimal image; the script stopped at once | installs `ca-certificates curl openssl cron ufw` first and enables Docker and cron |
| Firewall opened port 22 whatever port SSH used | opens the port `sshd` reports |
| Compose warned about a volume the script had created by hand | the script no longer creates it |
| A failed certificate request gave no hint | says what to check, then stops |
| An API key added on a second run left the analysis on templates | switches `NARRATOR_MODE` to `llm` |
| The backup file was readable by every user | written with mode 600 |
| (found while preparing) the API image lacked the rulebook and style guides, which the Claude narrator reads | `deploy/Dockerfile.api` copies them |

**Still unproven until a real server:** a real Let's Encrypt certificate and renewal, real SMTP delivery, a real
Anthropic call, and the sizing on 2 vCPU / 8 GB.

## Admin panel

Served by the API at `/admin` (nginx passes it on). After the first deployment each admin in `ADMIN_EMAILS` signs in at
once and adds the authenticator secret; keep two admins so that one can reset the other. Fill company and grievance
officer details under Settings, and have a lawyer review `content/legal/`.
