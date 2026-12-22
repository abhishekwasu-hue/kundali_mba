# Kundli app (Flutter: web, Android, iOS)

    flutter gen-l10n
    flutter analyze && flutter test
    flutter build web --no-web-resources-cdn
    flutter build appbundle --release --dart-define=API_BASE=https://YOUR_DOMAIN/api/v1

Generated files (do not edit): `lib/l10n/*.arb`, `lib/generated/` (from `backend/i18n/strings.yaml` and
`docs/language/glossary.json`). See `docs/RELEASE.md`.
