# Release guide

## 1. Server (web and API)

Needs: an Ubuntu or Debian VPS (2 vCPU, 8 GB, 100 GB), a domain whose A record points to it, SMTP details for sign-in
codes, and an Anthropic API key (without one the analysis comes from fixed templates).

    git clone https://github.com/abhishekwasu-hue/Nse_Option_Chain.git kundli
    cd kundli
    sudo bash deploy/setup_vps.sh

The script installs Docker, opens ports 22/80/443, fills `.env`, gets the Let's Encrypt certificate, builds and starts
`db`, `api`, `web`, `nginx`, loads the place names, and adds cron jobs for the nightly backup and certificate renewal.

**Keep a copy of `.env` away from the server.** Without `DATA_ENCRYPTION_KEY` stored birth details cannot be read.

Update: `git pull && sudo docker compose up -d --build` (database migrations run when `api` starts).

Backups: `/var/backups/kundli/`, 14 days. Restore into an empty database:

    gunzip -c FILE.sql.gz | docker compose exec -T db psql -U kundli -d kundli
    docker compose exec -T api python -m backend.tools.load_gazetteer --data /srv/backend/data

Usage and LLM cost: sign in with an admin email, then `GET /api/v1/admin/stats` with that token.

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
    pip install -r backend/requirements.txt pytest pytest-asyncio ruff && playwright install chromium
    python engine/tools/download_ephe.py
    # PostgreSQL 16 with a database "kundli"; then
    alembic upgrade head && python -m backend.tools.load_gazetteer
    LLM_PROVIDER=template uvicorn backend.app.main:app --reload
    cd app && flutter run -d chrome --dart-define=API_BASE=http://127.0.0.1:8000/api/v1
    # with CORS_ORIGINS set to the address flutter prints
