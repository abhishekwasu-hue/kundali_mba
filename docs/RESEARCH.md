# Research log: Vastu module (24-12-2026)

Web and source research for `docs/owner/PROMPT_09_VASTU_MODULE.md`. It is **not** a lawyer's, engineer's or astrologer's opinion. "Read" = the page or scan itself was read; "reported" = known only through a search summary, so reopen the source before relying on it. Open points: `docs/OPEN_QUESTIONS.md` V1-V16.

## V1. Which texts, and how far were they checked?

| Text | Edition and link | Read |
|---|---|---|
| Brihat Samhita, Vastu chapter | N. Chidambaram Iyer 1884 (repository file and [scan](https://archive.org/details/bihatsahitvarah00iyergoog)); Sanskrit on [GRETIL](https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_varAhamihira-bRhatsaMhitA.txt) | All of ch. 53 except verses 99 (end) to 106: page 40 is missing in the scan. No rule uses them. |
| Mayamata | Ganapati Sastri, TSS 65, 1919 ([scan](https://archive.org/details/in.ernet.dli.2015.552465)) | Parts of ch. 2-7, 9, 26-28 and 33, on page images |
| Samarangana Sutradhara, vol. 1 | Ganapati Sastri, 1924 ([scan](https://archive.org/details/in.ernet.dli.2015.486377)) | Parts of ch. 8, 11-14, 20, 26, 35, 39 and 48, on page images. Vol. 2 ([scan](https://archive.org/details/in.ernet.dli.2015.553641)) not read |
| Manasara IX | P. K. Acharya's translation on [wisdomlib](https://www.wisdomlib.org/hinduism/book/manasara-english-translation/d/doc421056.html) | Lines 63-93, web page only: `verified: false`, facts only, no text copied |

- **Numbering.** Iyer counts the chapter as 53; GRETIL as 52, with verse numbers two lower from verse 63 on. The app uses Iyer's numbers.
- **Decision.** `verified: true` only for verses read in the file or on a scan. Meanings from the Sanskrit are our own reading; a Sanskrit scholar should check them. Applied in `content/vastu/`.

## V2. Do the grids and the 45 deities match the texts?

- 81 squares (BS 53.42-50): square 1 is NE, 9 SE, 81 SW, 73 NW. Brahma has 31-33, 40-42 and 49-51, the middle 3 x 3. The shares add up to 81.
- 64 squares (BS 53.55-56): Brahma has 28, 29, 36, 37. The 1884 text prints 23 for 28; the diagram and the Sanskrit give 28. Sixteen deities share corner squares as halves, eight have 1½, the rest two: 64 in total.
- Other texts divide differently: Samarangana 11.1-14 (81 grid) gives the four gods around Brahma 6 squares each; Mayamata 7.43-47 (64 grid) gives them 3 each.
- 81 grid lines and marmas (BS 53.63-64): six lines, nine crossings; coordinates computed from the named squares.
- **Decision.** Brihat Samhita is the default, the others are variants. Applied in `mandala.yaml`.

## V3. Ayadi: formulas, meanings, preferred values

| Value | Manasara IX (default) | Mayamata 9.18-24 | Samarangana 26 |
|---|---|---|---|
| Aya | L x 8 mod 12 | (L + B) x 8 mod 12 | the eight of dhvaja etc. from area mod 8 |
| Vyaya | B x 9 mod 10 | (L + B) x 9 mod 10 | house star mod 8 |
| Star | L x 8 mod 27 | (L + B) x 8 mod 27 | area x 8 mod 27 |
| Yoni | B x 3 mod 8 | (L + B) x 3 mod 8; 26.203-204: B x 3 mod 8 | see aya |
| Weekday | P x 9 mod 7 | from P | - |
| Tithi | P x 9 mod 30 | P mod 30 | - |
| Amsha | P x 4 mod 9 (an alternative to tithi) | 33.58-62: height x 4 mod 9 | three-fold |

| Question | Finding | Decision |
|---|---|---|
| Names of the 12 aya and 10 vyaya values | **Not found** in the texts read | Plain numbers, `favourable: null`; only aya against vyaya counts |
| Yoni | Dhvaja, simha, vrishabha, gaja preferred (Mayamata 9.22, 26.203-204; Samarangana 26.17-23) | 1, 3, 5, 7 favourable |
| Weekday | Harsh weekdays avoided (Mayamata 33.63); Manasara prefers Mon, Wed, Thu, Fri | these four favourable |
| Tithi | Manasara: not the 8th, 9th or new moon | both halves; `verified: false` |
| Amsha | Nine names, 1st, 6th and 8th not preferred (Mayamata 33.58-62, stated for heights) | used for P x 4; Manasara avoids only the 8th |
| Aya and vyaya | More aya preferred (Mayamata 9.24; Samarangana 26.35-37; Manasara) | rule on |
| Owner's star | Must not go against the birth star (Mayamata 9.19). Samarangana 26.40-43: count from birth star to house star in nines; 4, 6, 9 best, 1, 2, 8 middle, 3, 5, 7 avoided | tara method, the same as the muhurta module. No text read mentions the spouse |
| Remainder 0 | Not settled: Manasara 75-77 calls no remainder in aya or in vyaya auspicious; Samarangana 26.51 rejects a house without vyaya | 0 = last value (change order), provisional |
| Unit | 24 angula = hasta/kishku, 25 prajapatya, 26 dhanurmushti (named for buildings), 27 dhanurgraha (Mayamata 5.4-10). Samarangana 26.16 measures with the owner's or mason's hand | hasta; 45.72 cm (an 18 inch cubit) is a modern convention, a setting |

The two answer keys give the expected values: L24 B16 P80 → 12, 4, 3, 8, 6, 30, 5 and L25 B17 P84 → 8, 3, 11, 3, 7, 6, 3. Applied in `ayadi.yaml`.

## V4. Where do the sources disagree?

| Point | Readings | Decision |
|---|---|---|
| Slope, BS 53.91 | English: a low N, E, S or W side harms four groups. Sanskrit 52.89: a fall to those sides is *desirable* for them. Mayamata 3.20 and Samarangana 8.65 prefer N and E | N, NE, E favourable; no rule from the English 53.91 |
| First foundation stone | English 53.112 north-east; Sanskrit 52.110 and Samarangana 35.14, 35.27 south-east | neutral, "ask your family priest" |
| Kitchen | BS 53.118 and Mayamata 26 SE; Mayamata 27.100 NE is good for all | SE favourable, NE neutral |
| Treasury, grain store | BS NW; Mayamata treasury N, grain SE | both favourable |
| Door W3 | Editions differ between gain and lack of wealth and sons | neutral |
| Door S6 (Gandharva) | BS and Samarangana 39.62-66 not favourable; Samarangana 39.60 among the best | neutral |
| BS 53.116-117 | "Raise" in English; GRETIL 52.114-115 reads *gṛha-vṛddhi*, enlarging the house: one-sided growth is a fault (*ekoddeśe doṣaḥ*), east or north if at all, and 52.115 names an ill result for growth on each of the four sides, east and north included | level ground: favourable ("equally on all sides"); every extended corner: needs attention |
| BS 53.68 | English "senses"; Sanskrit 52.66 "feet" | south-west corner |

**No source found** in the texts read for: staircase, overhead tank, septic tank (other than the centre and marmas), living room, study, guest room, parking, balcony, or colours and materials. No rule was written. Rules by caste or about women are left out.

## V5. Compass: World Magnetic Model

- Read: [NCEI](https://www.ncei.noaa.gov/products/world-magnetic-model). Current model WMM2025, released 17-12-2024, valid to 31-12-2029. The page says the source code is "in the public domain and not licensed or under copyright". It asks for a citation: NOAA NCEI Geomagnetic Modeling Team; British Geological Survey (2024), World Magnetic Model 2025, doi 10.25921/aqfd-sd83.
- **Decision.** Bundle `WMM.COF`, keep the citation in the licence list, and warn after 31-12-2029. Applied by the engine agent.

## V6. Map and satellite tiles

| Provider | Finding |
|---|---|
| OpenStreetMap tiles | Read: [policy](https://operations.osmfoundation.org/policies/tiles/). Best effort, no guarantee, attribution required, own User-Agent, no offline use or prefetching. A street map, not satellite. |
| Google Map Tiles | Reported: [policies](https://developers.google.com/maps/documentation/tile/policies). Under a Google agreement; attribution; no caching beyond the terms; no image analysis. |
| Esri World Imagery | Reported: [product terms](https://www.esri.com/content/dam/esrisites/en-us/media/legal/product-specific-terms-of-use/e300.pdf). Commercial use needs a licence. |
| MapTiler, Stadia | Reported: [MapTiler terms](https://www.maptiler.com/terms/cloud/), [Stadia](https://docs.stadiamaps.com/attribution/). Account and attribution; satellite use is a commercial plan. |
| Sentinel-2 cloudless, Bhuvan | Terms not found. |

- **Decision.** `vastu_map` stays off. The user sets north by compass, degrees or the arrow. Any provider needs an agreement and a key from the owner.

## V7. Muhurta for building

| Event | Found | Status |
|---|---|---|
| Start (bhoomi puja) | Auspicious hour from an astrologer (BS 53.98). Bright half of Vaishakha, Shravana, Margashirsha, Pausha, Phalguna; tithis 2, 5, 7, 9, 11, 13; owner's tara and chandra bala (Samarangana 26.1-7; months also 48.6-7) | read |
| Months, other lists | [IGNOU Unit 2](https://egyankosh.ac.in/bitstream/123456789/95448/1/Unit-2.pdf) quotes Vriddha Narada (the same five) and Narada (adds Magha and Kartika, omits Pausha), and a verse avoiding the Sun in Pisces, Sagittarius, Gemini and Virgo | read, second-hand |
| Stars for bhoomi puja | [Published list](https://hindupad.com/auspicious-nakshatrams-bhumi-pooja-shankhu-sthapanagruharambha/); others differ (Pushya, Magha) | reported |
| Door fixing | Same months and tithis (Samarangana 26.7). A separate star list was **not found** | open |
| Entry, new house | Complete house; good star, tithi, weekday, karana, lagna, muhurta (Mayamata 28.1-3; BS 53.125) | read |
| Entry after renovation | Not found. The IGNOU unit quotes a verse allowing Shravana, Kartika and Magha for *rebuilding* | open |
| Sun sign and facing | Samarangana 26.8-12 | read; shown as a note only |

The verses of the Muhurta Chintamani were not found online in readable form. The 9th tithi is left out because the app's engine excludes rikta tithis. Applied in `muhurta.yaml` and `rules/muhurta.yaml`.

## V8. Law

- **Drugs and Magic Remedies (Objectionable Advertisements) Act 1954**, read: [text](https://thc.nic.in/Central%20Governmental%20Acts/Drugs%20and%20Magic%20Remedies%20(Objectionable%20Advertisement)%20Act,%201954.pdf). Section 2(c): a magic remedy includes a talisman, mantra, kavacha or other charm said to have miraculous power to diagnose, cure, mitigate, treat or prevent disease, or to influence the body. Section 5 bars those who administer such remedies from advertising them for the purposes in section 3 (including conception, menstrual disorders, sexual capacity and the listed diseases).
- **Maharashtra Act XXX of 2013**, read: [text](https://cdnbbsr.s3waas.gov.in/s36a4cbdaedcbda0fa8ddc7ea32073c475/uploads/2025/02/20250206348871536.pdf). Section 12(7) says the Act does not apply to "the advice in regard to vastushastra". The offences in the Schedule include earning by so-called miracles, creating fear or threatening evil consequences for not following advice, and stopping medical treatment. "Propagate" includes advertisements (section 2(1)(d)).
- **Decision.** Vastu advice is allowed, but the app never uses fear, miracles or health claims. The list is in `docs/COMPLIANCE.md`. A lawyer should confirm.

## V9. Directions by lagna or dasha

None of the chapters read has such a rule, apart from the owner's birth star (Ayadi, muhurta). Samarangana 26.53-55 compares the signs of house and owner; it is noted in `ayadi.yaml` and not used. **Decision:** not built.

## V10. Engine: declination library, outline corners and grid placement

- **Declination.** `pygeomag` 1.1.0 (MIT) bundles `WMM_2025.COF`. Checked against the NCEI [WMM2025 test values](https://www.ncei.noaa.gov/sites/default/files/2025-02/WMM2025testvalues.pdf) (read; the height 0 km rows are in `engine/tests/test_vastu.py`). **Decision:** pinned; dates outside 2025-2029 are computed with a warning.
- **Brahmasthana and corners (our method, not from a text).** Directions are measured from the area-weighted centroid (shoelace formula) of the outline. The grid fills the bounding rectangle of the outline turned north-up, so it follows the cardinal directions, not the walls. Cut and extended corners are measured against the bounding rectangle aligned with the walls: a gap that takes more than half of one side means the rest of that side is an extension of the far corner; a smaller gap is a cut corner; a narrow middle bay is neither. A square or rectangle has neither.
- **Entrance.** The side is the one the door's wall faces; on the 81 grid the place along it uses `side_padas.cells`.
- **Thresholds (provisional).** A room is in a square when it covers a tenth of it; a marma is covered when its point is strictly inside the room; water inside the Brahmasthana has no direction.

## V11. Fixes after the source review (24-12-2026)

Read on page images for this round: Samarangana 35.1-3 (p.200), 48.43-55 (p.249), 48.70-82 (p.251); Mayamata 4.10-18 (p.8) and the page numbers of 3.1, 3.13-19, 9.21-30 and 26.207-208. Sanskrit of Brihat Samhita from GRETIL.

| Point | Finding | Change |
|---|---|---|
| SS 48.48-51 | The verses speak of a corner running outward *while it is built* (cīyamāna), not of a planned projection | Extended corners now cite BS 53.116-117 (Sanskrit 52.114-115, enlarging a house), with "if only one side, east or north": growth on any one side needs attention, because the next verse names an ill result for each of the four sides. Our reading; see V1 |
| SS 35.1-3 | Stars for the first stone: Pushya, Ashwini, Rohini, the three Uttaras, Revati, Shravana, Hasta; bright half of the Sun's northern course | Recorded as `verified: true`; Pushya added to the bhoomi puja list |
| BS 53.79 (Skt 52.77) | "nīce" answers "mānādhike": a door below the measure. Iyer: "gate in a low ground" | Text says the door is lower than the proportion; the 1884 reading is a variant |
| BS 53.80 and SS 48.77-80 | BS does not favour a door above a door; SS keeps upper doors in line with the main door | BS stays the result; "texts differ" line; own fix text |
| MM 4.16-17 | Water left standing is good; a merely damp pit is not preferred | Variant on the "partial" water result |
| Mayamata pages | 3.1 is p.4, 3.18 p.6, 9.22 p.27, 26.208-209 p.213 | Corrected |

Method choices (not from a text): the wall direction of an outline is taken from the walls that agree within 3 degrees, so a sloping side does not tilt the plan; a room or water over the centroid counts as the Brahmasthana; a door wall within 5 degrees of a diagonal gets no pada ("measure again").


## M1. Lunar months for marriage and griha pravesh (25-12-2026, web search)

Secondary sites only; no primary Muhurta Chintamani text was read, and the sites do not agree with each other.

- **Griha pravesh.** Most lists name Vaishakha, Jyeshtha, Magha and Phalguna; several add Kartika and Margashirsha and
  skip Ashadha to Ashwina, Pausha and Chaitra ([astromedha](https://astromedha.in/insights/vedic/griha-pravesh-muhurat-2027),
  [vaya](https://vaya.so/tools/muhurat/griha-pravesh?m=12)). At least one page praises Chaitra.
- **Marriage.** [Drik Panchang](https://www.drikpanchang.com/shubh-dates/info/choosing-auspicious-marriage-date.html)
  works with the Sun's sign and excludes Adhika, Kshaya and Chaturmas; other pages disagree on Pausha and Chaitra. No
  source gave a clean lunar-month list.
- **Decision.** The traditional lists named in independent review 2 (AST2-1) are used and kept configurable in
  `config/muhurta.yaml`; an astrologer has to confirm them (OPEN_QUESTIONS B162).

## Strength (change order 12 C, 26-12-2026)

Source read: Brihat Parashara Hora Sastra, English text, archive.org item `ParasharaHoraSastra` (djvu text).

| Measure | Verses | Used as | Note |
|---|---|---|---|
| Shadbala ratio | 27.32-33 | `(ratio - 1) / 0.5`, clipped to -1..+1 | The text gives the required virupas only; the 0.5 span is ours |
| Ishta and Kashta phala | 28.2-6, 11-12 | `(Ishta - Kashta) / 60` | A "ray" is 1 + arc/30, so Ishta = half of exaltation plus motional strength. Sun: tropical longitude + 3 signs; Moon: Moon less Sun. Not the geometric mean some later books use |
| Vimshopaka | 7.17-27 | `(points - 10) / 5`, clipped | Sixteen divisions; own 20, great friend 18, friend 15, neutral 10, enemy 7, great enemy 5. The text's bands (under 5, 5-10, 10-15, over 15) give the two ends. An exaltation sign counts by the relation with its lord (7.21) |
| Baladi avastha | 45.3-4 | `2 x share - 1` | "Negligible" for old age is read as 1/8 (ours) |
| Combustion | 45.10, 7.28-29 | -1 | Orbs: Surya Siddhanta ch. 9 |
| Aspects | 26.6-12 | benefic less malefic Drishti / 60, a conjunction counts 1, clipped | Drik bala (27.19) already holds a quarter of the drishti inside Shadbala |

Check: Vimshopaka of the four dummy profiles equals a key built from PyJHora's divisional signs and relations
(`tests/golden/generate_strength.py`). PyJHora's own function differs by taking Ketu or Rahu as a second lord and a
different Hora. Its Ishta phala is another method (marked experimental there), so Ishta is tested by hand from the verses.

Defaults with no number in the text (all in `config/depth.yaml`): the weights (Shadbala and Vimshopaka 2 as the two
complete measures, Ishta 1 because its parts are inside Shadbala, avastha 1, combust 2, aspects 1); house-type points;
Ashtakavarga limits around the average 28; 0.5 for a Dasha inside or outside 90 years; node dignity points (the nodes
have none of the three measures); strong and mild limits 3.0 and 0.4 and care limit 0.25, set so that the shares of
verdicts stay close to the earlier ones. Verdict changes: `docs/review/strength_change_p12.md`.

## Personality chapter (change order 15 K3A, 27-12-2026)

Read on archive.org OCR copies (downloaded for reading only; no text is stored). Records are own-words paraphrases
in `content/rules_personality/`.

| Needed | Read | Used for |
|---|---|---|
| Lagna sign results | Phaladeepika ch. 9 v. 1-13 (V. Subrahmanya Sastri, 2nd ed.) | `lagna_sign.yaml` |
| Moon sign results | Brihat Jataka ch. 17 v. 1-13; ch. 18 v. 20 (same results may be read from the lagna) | `moon_sign.yaml` |
| Birth star | Brihat Samhita ch. 15 (repository file, Iyer 1884): occupations by the Moon's asterism | `nakshatra_work.yaml` |
| Weak-planet rule | BPHS 24.145-148: full, half or quarter result by strength | `strength.yaml` |
| Natural Dasha years | Phaladeepika 22.27 (1, 2, 9, 20, 18, 20, 50 for Moon to Saturn); Saravali 41.21 (order) | `strength.yaml`; confirms `config/karma.yaml` |
| Planet qualities | BPHS 3.12-13 | `planets.yaml` (`quality`; `risk` and `way` are our own advice) |

Not found or not used:
- Character results for the **lagna** nakshatra: none in the texts read (Brihat Jataka 16 and Brihat Samhita 15 speak
  of the Moon's asterism), so none is claimed.
- Character results for the navamsa signs, the arudha beyond the existing BPHS records, and the birth panchang
  (vaara, tithi, yoga, karana, gana, yoni, nadi): not found; nothing is concluded from them.
- Brihat Jataka 18 v. 1-19 (other planets in signs) was not used: Saravali 22-29 already covers it.
- Maturity ages: traditional practice, no verse.
