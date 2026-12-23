# J. Support and legal pages

Milestone: M6. Flags: flag `support`.

## API

- `GET /help ; POST /tickets ; GET /tickets, /tickets/{id} ; POST /tickets/{id}/messages`
- `GET /legal/{page}?lang=  (templates filled from settings; missing values show 'to be filled')`

## Tables

tickets, ticket_messages

## Screens

help, ticket form and status, legal pages

## Notes

Built in M6. Texts: `content/help/`, `content/legal/` (templates to be reviewed by a lawyer). Company details come
from `site:` settings. The legal pages ignore the `support` flag so that they are always readable.

