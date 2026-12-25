# Question map (PROMPT 10, A8 / B4)

One row of facts per question type. A programmer implements this file as written; numbers are settings.
Source marks: **[C]** classical text, passage checked; **[S]** secondary or later convention, not found in the
texts checked; **[A]** app convention (our own choice). Texts checked: BPHS, R. Santhanam English translation
(archive.org `ParasharaHoraSastra`); Phaladeepika, V. Subrahmanya Sastri 2nd ed. 1950 (archive.org
`phaladeepika-2nd-ed.-1950-by-v-subrahmanya-sastri`). PD = Phaladeepika. Saravali and Jataka Parijata were not
consulted: no rule here cites them.

## 0. Common definitions

- `H(n)` house n from the reference (lagna; Moon if the birth time is unknown). `L(n)` its lord.
- `str(p)` = `planet_strength` (0..1). `hs(n)` = `house_score(n)/10`. Both [A].
- `good(p)` = p sits in house 1,4,5,7,9,10,2 or 11. `bad(p)` = p sits in 6,8 or 12 [C BPHS 32.35-37].
- `occ(n)` planets in H(n). `asp(n)` planets aspecting H(n) (`aspected_signs`, BPHS ch. 26).
- `afflicted(p)` = debilitated (not cancelled), or combust, or `str(p) < 0.45` [A].
- `well(p)` = `str(p) >= 0.55` and not `bad(p)` [A].
- `dv(p, D)` = dignity of p in divisional chart D: `up` (exalted, moolatrikona, own, friend), `flat`, `down`
  (enemy, debilitated). `vargottama(p)` = same sign in D1 and D9 [C PD ch. 3].
- House karakas in house order [C BPHS 32.31-34]: Sun, Jupiter, Mars, Moon, Jupiter, Mars, Venus, Saturn,
  Jupiter, Mercury, Jupiter, Saturn.
- Use of vargas [C BPHS 7.1-8]: D4 fortunes, D7 sons and grandsons, D9 spouse, D10 power and position,
  D24 learning. (D4 for property is a later reading of "fortunes" [S].)

### 0.1 Verdict

`primary` houses and `karakas` come from the type's row.
`promise = 0.5*mean(hs(primary)) + 0.3*str(L(primary[0])) + 0.2*mean(str(karakas))` [A].
Evaluate every S (supports) and C (care) condition of the type; each is true or false.

| verdict | rule [A] |
|---|---|
| `supported` | promise >= 0.55 and count(S) >= count(C) |
| `conditions` | not supported, and (promise >= 0.45 or count(S) > count(C)) |
| `prepare` | otherwise |

The answer is built in this order: (1) direct answer (verdict sentence of the type, plus the conditions = the
true C items); (2) reasons: at most 3 true S, then at most 2 true C; (3) timing (0.2); (4) practical steps.
Each sentence carries the type's topic tag; a sentence with another tag is refused.
Never word `prepare` as a "no": it is "build the base first".

### 0.2 Time windows

Computed once per report by one function `windows(chart, type)`; every section reads its result (A3).

1. `core` = lords of primary houses, `occ` and `asp` of primary houses, karakas, plus the type's extra planets.
   Basis: a planet's period brings the matters of houses it owns, occupies or aspects
   [C PD 10.13, 12.27; PD ch. 20; BPHS ch. 46-47].
2. For every antardasha touching today .. today+5 years: `d = 2 if antar in core else 0` + `1 if maha in core`.
   Keep those with `d >= 2`.
3. Cut each kept antardasha at Jupiter and Saturn sign changes and score each piece:
   `score = d + J + S`. `J = 1` if transiting Jupiter occupies or aspects a target sign, or is in house
   2,5,7,9,11 from the Moon; `S = 1` if transiting Saturn occupies or aspects a target sign, or is in 3,6,11
   from the Moon [C PD 26.2]. Target signs = signs of primary houses and the signs where their lords sit
   [C PD 10.14, 12.25 for Jupiter; using both planets together on a house is a modern method [S], already in
   `double_transits`].
4. A window is a run of pieces with `score >= 3`. Merge touching pieces. Drop runs shorter than 45 days [A].
   Show the best 3 by (max score, earlier start), then in date order.
5. A care window: antardasha lord is L(6), L(8) or L(12) and not in core, or the run overlaps Sade Sati or
   Ashtama Shani and no J [C PD 26 for the houses; combination [A]].
6. Print the real start and end (A1); "running" if it began before today; name both dasha levels (A2); state
   the factor ("Venus antardasha; Venus owns your 7th").
7. If no window: say so and give the next antardasha with `d >= 2` as "the next time to review".
8. Unknown birth time: no dasha windows and no divisional conditions; transit J/S windows only, marked
   provisional.

Two types may produce the same window only if their core and target sets coincide; then print
"the same planets speak for both matters" [A].

### 0.3 As implemented (`backend/findings/windows.py` `type_windows`, `backend/narrator/qa.py`)

Differences from 0.2, each an app convention [A] logged in `docs/OPEN_QUESTIONS.md` (B210-B214):
- A favourable piece must also lie in a `support` stretch of the report's one tone timeline, and a care piece in a
  `prepare` stretch, so that no answer calls a month favourable that the month plan calls a time to prepare (A3).
- Only the best 3 favourable and 2 care windows that reach at least 30 days ahead are printed.
- Two types can print the same dates more often than "core and target sets coincide", because the tone timeline
  narrows both alike; the reason sentence is printed whenever the printed dates are the same.
- When the dates of an area section were already printed above, the section says so instead of repeating them.
- The divisional chart of the type is always read: where no condition of the map on it is true, one sentence says
  how the lord of the first primary house stands in it. It does not enter the verdict.

## 1. career_direction (tag `career_direction`)

- Houses 10 (primary), 2, 11. Karakas: Sun, Mercury, Saturn (10th: Mercury per BPHS 32; Sun, Saturn [S]).
  D10. BPHS 11.11: the 10th shows profession, authority, honour [C].
- **Field of work** (this is the direct answer; no yes/no) [C PD 5.1-8]:
  - `p1` = planet in the 10th from the lagna, else in the 10th from the Moon (take the reference whose lord is
    stronger first [A]).
  - `p2` = lord of the D9 sign occupied by `L10(ref)`, where ref = the strongest of lagna, Moon, Sun
    (by `str` of lagna lord, Moon, Sun [A]).
  - Answer with the fields of `p2`; add `p1` if present and different. Fields (modern wording of PD 5 is [S];
    unsavoury items of the text are dropped):

    | planet | fields |
    |---|---|
    | Sun | public service and administration, medicine and health products, metals, textiles of wool |
    | Moon | trade in goods connected with water, farming and dairy, hospitality and travel service, clothing |
    | Mars | metals, land and construction, engineering, food and cooking, defence and protective services |
    | Mercury | writing, accounts and clerical work, study of texts, teaching, analysis and astrology |
    | Jupiter | teaching and guidance, law and scripture, counselling, finance and lending |
    | Venus | arts, music and dance, fashion, dairy, fragrance, ornaments, work beside decision makers |
    | Saturn | work of physical effort, wood and craft, managing teams of workers, agriculture produce, logistics |

- S: S1 `well(L10)`; S2 `good(L10)`; S3 L10 with a benefic or aspected by Jupiter (BPHS 21.4);
  S4 `dv(L10,D10) = up`; S5 D10 lagna lord `up` in D10 or in a D10 kendra [A]; S6 L10 exalted/own or own
  navamsa (BPHS 21.2); S7 `vargottama(L10)`.
- C: C1 `afflicted(L10)` (BPHS 21.3); C2 `bad(L10)`; C3 `dv(L10,D10) = down`; C4 L10 debilitated with
  malefics in H10 (BPHS 21.18).
- Extra core planets: p1, p2. Steps: shortlist two fields, test one with a small project, review in 3 months.

## 2. job_change (tag `job_change`; job change and promotion)

- Houses 10 (primary), 6, 11. Karakas: Saturn, Sun. D10.
  10th profession and authority, 11th income [C BPHS 11.11-12]; 6th as salaried service is [S].
- S: S1 `well(L10)`; S2 `well(L11)` or `hs(11) >= 0.55`; S3 L10 and L11 conjunct in a kendra, or L11 in H10
  (BPHS 21.8-10); S4 L1 in H10; S5 `dv(L10,D10) = up`; S6 benefic occupies or aspects H10 (BPHS 11.14).
- C: C1 `afflicted(L10)`; C2 `bad(L10)`; C3 transiting Saturn in 8 or 12 from the Moon today; C4 `dv(L10,D10) = down`.
- Direct answer. supported: "The chart supports a change or a step up; use the windows below." conditions:
  "A change is possible if <conditions>; have the next role in hand before leaving." prepare: "Strengthen your
  present role first; review at the next window."
- Promotion uses the same data; the classifier only changes the noun. Windows: core adds L10 from the Moon.

## 3. business (tag `business`; start or not, and when)

- Houses 7 (primary: trade, BPHS 11.8), 10 (BPHS 21.4: gain in business), 11, 2, 3 (valour, BPHS 11.4).
  Karaka: Mercury (trade [S]). D10. promise uses primary = [7, 10, 11].
- S: S1 `well(L7)`; S2 `well(L10)` with a benefic or in a good house (BPHS 21.4); S3 `hs(11) >= 0.55`;
  S4 `well(Mercury)`; S5 `hs(3) >= 0.55` or `well(L3)` (initiative); S6 L2 or L11 linked (conjunct, mutual
  aspect, exchange) with L7 or L10; S7 `dv(L7,D10) = up` or `dv(L10,D10) = up`.
- C: C1 `bad(L7)` (BPHS 18.2 context) or `afflicted(L7)`; C2 `bad(L10)`; C3 L10 in 8th with Rahu (BPHS 21.6);
  C4 `afflicted(Mercury)`; C5 L11 in 12th; C6 `hs(2) < 0.45`.
- Also report job vs business lean: `hs(7)+str(L7)` against `hs(6)+str(L6)` [A/S]; a difference under 0.2 is
  "either; a side venture first".
- Direct answer. supported: "Yes, the chart supports a business, provided <C items or 'a written plan and a
  cash reserve'>." conditions: "Possible, start small: <conditions>." prepare: "Not as the only income yet; build
  <weak factor> first."
- Steps: write the plan, keep six months of expenses aside, test with paying customers, take professional advice.
  No promise of profit.

## 4. money (tag `money`)

- Houses 2 (primary), 11, 5, 9. Karaka: Jupiter (BPHS 32.31-34). D9 (dignity check of L2, L11).
  2nd wealth (BPHS 11.3, ch. 13), 11th income (11.12, ch. 22), wealth combinations (BPHS ch. 41).
- S: S1 `well(L2)`; S2 `well(L11)`; S3 L2 and L11 linked; S4 L5 or L9 linked with L2 or L11 (ch. 41);
  S5 `hs(11) >= 0.55`; S6 benefic occupies or aspects H2; S7 a `dhana` yoga present.
- C: C1 `bad(L2)`; C2 `bad(L11)`; C3 `afflicted(L2)` or `afflicted(Jupiter)`; C4 L12 in H2 or H11.
- Direct: supported "Income and savings can grow with a plan"; conditions "Growth comes if <...>"; prepare
  "Secure the reserve first". Trading or speculation questions use this tag with only restraint steps:
  never say a trade will profit.

## 5. marriage (tag `marriage`; partnership)

- Houses 7 (primary), 2, 11. Karaka: Venus (BPHS 32.31-34); Jupiter also for a woman [S]. D9 (BPHS 7:
  spouse). Separate heading from family (A9).
- S: S1 L7 own or exalted (BPHS 18.1); S2 `well(L7)` with a benefic or aspected by one (BPHS 18.4);
  S3 H7 occupied or aspected by L7, L9 or benefics (PD 10.1); S4 `well(Venus)`; S5 `dv(L7,D9) = up` or
  `dv(Venus,D9) = up`; S6 D9 lagna lord `up` or in a D9 kendra [A]; S7 `vargottama(L7)` or `vargottama(Venus)`.
- C: C1 L7 debilitated, combust, in an enemy sign, or in 6/8/12 (BPHS 18.2, 18.5; PD 10.4); C2 malefics
  occupy or aspect H7 with no benefic (PD 10.4); C3 `afflicted(Venus)`; C4 `dv(L7,D9) = down`.
  The texts' wording (loss, sickness) is never printed: C reads "needs patience, clear talk, checking
  expectations".
- Timing: core adds planets in/aspecting/owning H7 (PD 10.13), the D9 and D1 sign lords of L7, and the Moon;
  Jupiter in a trine to the sign or navamsa of L7 sets J = 1 (PD 10.14).
- Mangal dosha is reported only by the B5 section, never inside this answer's verdict.

## 6. education (tag `education`)

- Houses 5 (primary: learning, BPHS 11.6), 4 (schooling [S]), 2. Karakas: Mercury, Jupiter. D24 (BPHS 7:
  learning).
- S: S1 `well(L5)`; S2 `well(Mercury)`; S3 `well(Jupiter)`; S4 `hs(4) >= 0.55`; S5 `dv(L5,D24) = up` or
  `dv(Mercury,D24) = up`; S6 D24 lagna lord `up` or in a D24 kendra [A]; S7 budha_aditya or saraswati-type
  yoga if the engine reports it.
- C: C1 `bad(L5)`; C2 `afflicted(Mercury)`; C3 `dv(L5,D24) = down`; C4 Saturn transiting H4 or H5.
- Direct: supported "The chart supports further study"; conditions "Study goes well with <...>"; prepare
  "Build the study habit and basics first". No promise of passing or admission.

## 7. health_habits (tag `health_habits`)

- Houses 1 (primary: vigour, BPHS 11.2), 6 (BPHS 11.7). Karakas: Sun, Moon [S]. No divisional chart.
- S: S1 `well(L1)`; S2 `hs(1) >= 0.55`; S3 `well(Moon)`; S4 Jupiter occupies or aspects H1.
- C: C1 `bad(L1)`; C2 `afflicted(Moon)`; C3 Sade Sati or Ashtama Shani running; C4 L6 in H1.
- Verdict words only about routine: "steady routine suits you / needs a fixed routine / start with one habit".
  Never name a disease or organ, never predict illness, always "for any symptom see a doctor".
- Windows = good times to start a habit (same function; no care window wording about the body).
  Generic lifestyle tips appear only here, once each (A10).

## 8. property (tag `property`)

- Houses 4 (primary: lands and buildings, BPHS 11.5), 2, 11. Karakas: Mars (land [S]), Moon (BPHS 32: 4th).
  D4. Vehicle questions use this tag with Venus added [S].
- S: S1 H4 occupied by L4 or L1 and aspected by a benefic (BPHS 15.2); S2 L5 own, exalted or own navamsa
  (BPHS 15.3); S3 L10 with L4 in a kendra or trine (BPHS 15.4); S4 `well(L4)`; S5 `well(Mars)`;
  S6 `dv(L4,D4) = up`.
- C: C1 `bad(L4)`; C2 `afflicted(L4)`; C3 `afflicted(Mars)`; C4 `dv(L4,D4) = down`.
- Direct: supported "The chart supports buying or building"; conditions "Go ahead after <...>"; prepare
  "Build savings and check titles first". Always: legal title check, loan capacity.

## 9. foreign_travel (tag `foreign_travel`)

- Houses 7 (primary: travel, BPHS 11.8), 3 (journey, 11.4), 10 (living in foreign lands, 11.11), 9 and 12
  (long journeys, stay abroad [S]). Karaka: Rahu [S], Moon [S]. No divisional chart in the sources.
  promise uses primary = [7, 12, 9].
- S: S1 L7 or L3 linked with L9 or L12; S2 L1 in 7, 9 or 12; S3 L10 in 7, 9 or 12; S4 Rahu in 3, 7, 9 or 12 [S];
  S5 Moon or L1 in a movable sign [S]; S6 `hs(12) >= 0.55`.
- C: C1 `afflicted(L9)`; C2 `afflicted(L12)`; C3 `hs(4)` >= 0.7 (strong home ties [A]).
- Direct: supported "Travel or a stay abroad is supported"; conditions "Possible with <...>"; prepare
  "Keep papers, skills and funds ready first". Never promise a visa.
- Extra core: L12, L9, Rahu.

## 10. children (tag `children`)

- Houses 5 (primary: sons, BPHS 11.6, ch. 16), 9, 2. Karaka: Jupiter (BPHS 32: 5th). D7 (BPHS 7).
- S: S1 L1 and L5 in own sign, kendra or trine (BPHS 16.1); S2 L1 with L5 in a good house (BPHS 16.3);
  S3 `well(Jupiter)`; S4 `hs(5) >= 0.55`; S5 benefic occupies or aspects H5 (PD 12.1); S6 `dv(L5,D7) = up`.
- C: C1 `bad(L5)` (BPHS 16.1; PD 12.1); C2 L5 combust or weak with malefics (BPHS 16.3); C3 `afflicted(Jupiter)`;
  C4 `dv(L5,D7) = down`.
- The texts' wording about denial or loss of children is never printed. Direct: supported "The chart is
  supportive for matters of children"; conditions / prepare "This area asks for patience and care; for family
  planning questions consult a doctor". No conception or birth prediction, no date promise (see COMPLIANCE).
  A question about an existing child (study, behaviour) gets the parenting steps.
- Timing (PD 12.25-28): core = L1, L5, L7, Jupiter, occ(5), asp(5); Jupiter transiting the sign of L5 sets J = 1.
  Label windows "favourable for children's matters".

## 11. Tags, and the old topics

| type / tag | old `TOPICS` value | keywords to add |
|---|---|---|
| career_direction | career | career, field, direction, which work |
| job_change | career | job change, switch, promotion, transfer |
| business | career | business, startup, shop, venture |
| money | money, trading | (existing) |
| marriage | marriage | (existing), partnership |
| education | education | (existing) |
| health_habits | health | (existing) |
| property | home | house, flat, land, vehicle |
| foreign_travel | travel | (existing) |
| children | children | (existing) |

`home` (family), `spiritual` and `timing` keep their present behaviour and tags. Library sentences gain a
`topics:` list; a `career`-tagged sentence may serve the three career tags only if it names none of them
specifically; business answers never use job, health or travel sentences.

## 12. D9 and D10 reading (B4)

- D9: D9 lagna and lord; planets in D9 kendras; vargottama planets; for each planet D1 dignity -> D9 dignity,
  reported only when it moves between `up`, `flat`, `down` ("confirmed", "gains", "asks for effort") [C PD ch. 3
  on navamsa weight; wording [A]].
- D10: D10 lagna and lord; D10 kendra planets; place of L10 (of D1) in D10. Feed types 1-3.
- Unknown birth time: print neither.
