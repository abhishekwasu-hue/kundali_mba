# K. Web public site and SEO

Milestone: M7. Flags: flag `public_site`.

## API

- server-rendered GET /{lang}/kundli|matching|panchang|horoscope/{sign}|astrologers|learn/{slug}
- `GET /sitemap.xml, /robots.txt`

## Tables

none (reads the module APIs)

## Screens

Jinja pages with the design tokens, per-language URLs

## Notes

Built (M7): `backend/app/site.py`, `site_templates/`; also `/{lang}/legal/{page}`; nginx routes these to the API.
Astrologers are listed only after `PUT /astrologer/public-listing` and with a chat rate. Production needs
`PUBLIC_BASE_URL`.
