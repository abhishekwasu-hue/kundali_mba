# Independent review 3 (31-12-2026)

Code reviewed: `main` at `6866e56`, the whole project. Five AI reviewers with a fresh context, who had not written
the code: money, security and deployment, astrology engine, report texts, app. Every serious finding was reproduced
again by the integrator before it was fixed, and each fix has a test unless noted.

## Summary

| Area | Result | Findings | Fixed | Logged |
|---|---|---|---|---|
| Money | no paise created or lost in the attack runs | 3 | 3 | 0 |
| Security, deployment | no access to another person's data | 7 | 7 | 0 |
| Engine | positions, vargas and dashas match an independent calculation | 8 | 6 | 2 (B1210, B1211) |
| Report texts | 3 critical | 9 | see below | |
| App | 3 serious | 11 | see below | |
| Reader's complaint | the same sentences repeated, reports too long | 1 | see below | |

## What was wrong and is fixed

**Money.** A subscription with a coming renewal cycle could be marked inactive by the daily reconciliation; a dispute
won, or lost late, on a payment not known at first left no trace; a partner's schedule ignored final payouts.

**Security and deployment.** An upload held a database connection and lock while waiting for the client; a sign-in mail
that could not be sent looked like success; passwords with special characters broke `.env`; the API image lacked the data
folder; nginx refused large uploads on some routes; the backup left out booking proofs and partner documents; a
restarted database did not restart its dependants.

**Engine.** Births near India's border took a neighbour's time zone; an unknown birth time was not noon everywhere; a
muhurta day could pass although the Sun changed sign during it; a birth "today" was refused in eastern time zones.

**App.** Changing the 12/24 hour setting moved a saved birth time by 12 hours; the form guessed AM (it is now asked);
a revoked sign-in silently went on as a guest and repeated the request; a chat message sent at the moment of a pause was lost;
one failed start hid every server-controlled feature until the app was restarted; an order edited after a cancelled
payment was refused; a full device made an existing kundli look like a failure; the wellbeing card was fetched on
every redraw; a profile added from the order page did not appear.

@@REPORTS@@

## Not fixed, and why

- B1210, B1211: readings of the texts on which astrologers differ. B1212: the sign-in limit per shared address.
- Slow pages (family board, profile alerts, first view of a panchang month) were measured on a loaded machine only;
  measure on the server before adding caches.
- A store build without the release keystore is signed with the debug key; Play refuses it, so it cannot be published
  by mistake. No App Links and no foreground service for calls on Android yet.

## Not covered

Real payment gateway, SMTP, voice and video servers and store builds (no keys); a physical phone, Safari and a screen
reader; load on the real server; a human astrologer's and a native reader's opinion.
