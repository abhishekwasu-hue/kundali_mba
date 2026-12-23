# Agent board

The lead owns integration, `docs/PROGRESS.md`, `docs/OPEN_QUESTIONS.md`, `config/`, this board and every merge into a
milestone branch. At most 5 agents at once; one owner per path at a time; agents reply with what changed, files, test
result and open questions only.

| Workstream | Paths | Model tier |
|---|---|---|
| astro-engine | `engine/` | strong |
| backend | `backend/app`, `backend/migrations`, `backend/tests` (own files) | strong for money, routine otherwise |
| realtime | `backend/realtime`, `deploy/media` | strong |
| app | `app/` | routine |
| admin | `admin/`, `backend/app/admin_*` | routine |
| content | `content/`, `docs/language` | routine |
| qa | `tools/`, `docs/screenshots`, end-to-end tests | routine |
| review (fresh, read only) | security+money, astrology, language | strong |

Branches: `claude/phase2-m<N>` per milestone (pull request target `main`); agents work in local worktrees and their
commits are brought into the milestone branch by the lead.

## Current assignments

| Agent | Paths | State |
|---|---|---|
| none | | M1 complete |
| content M2 (horoscope and feature texts, learn) | `content/`, `backend/narrator` | running |
| backend M2 (free feature APIs) | `backend/app`, `backend/migrations` | running |
