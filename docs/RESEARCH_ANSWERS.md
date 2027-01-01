# Open questions answered by web research (24-12-2026)

The astrology questions left open here were settled later from books: see RESEARCH_ANSWERS_BOOKS.md, which wins where the two differ.

This is web research. It is **not** an astrologer's, lawyer's or accountant's opinion. Many pages were read through a summarising tool, so reopen the source before changing a table. Strength: **settled** (sources agree), **differ** (schools or publishers disagree), **not found**.

## Changed in the code after this research

| ID | Change |
|---|---|
| B40 | Gana koota: groom Deva with bride Manushya now 5 (was 6), the reverse 6; groom Deva with bride Rakshasa 1, the reverse 0. Only the first cell is strongly agreed. |
| B46 | Raksha Bandhan moves to the evening before when less than three muhurtas of the Purnima remain after sunrise (Pune 2023: 30 August). |
| B43 | Matching now warns, on screen and in the PDF, when the birth star or Moon sign is not certain. |
| B87, B146 | A payout reversal reads the transfer first, so a repeat after a lost reply does nothing; `reversed` and `partially_reversed` statuses are handled. |

## Astrology

| ID | Answer | Strength | Sources | Left to do |
|---|---|---|---|---|
| B149 | Favourable from the Moon: Sun 3, 6, 10, 11; Jupiter 2, 5, 7, 9, 11; Saturn 3, 6, 11. The code matches. Vedha is ignored, and "Sun or Jupiter makes a good month" is our own choice. | settled (lists) | [Phaladeepika](https://www.wisdomlib.org/hinduism/book/phaladeepika-by-mantreswara-text-and-translation/ocr/1621570/295), [Brihat Samhita](https://www.wisdomlib.org/hinduism/book/brihat-samhita/d/doc229368.html) | astrologer: the month rule |
| B140 | Reading houses from the Moon sign without a birth time is standard. Ashtakavarga lagna share and 12:00 Shadbala: not found. | differ | [aaps](https://aaps.space/docs/chart-study/birthtime-unknown/), [astromedha](https://astromedha.in/insights/vedic/what-can-be-read-without-a-birth-time) | astrologer |
| B141, ASTRO-6 | No standard width for a lagna-border warning. The lagna moves about 1 degree in 4 minutes, so 1 degree covers about a 4-minute error. | not found | [astromedha](https://astromedha.in/insights/vedic/how-wrong-can-your-birth-time-be) | owner: the width |
| B142 | Ganesh Chaturthi at midday and Vasant Panchami in the forenoon match Drik Panchang; Ganesh dates 2023-2028 match in all six years. Drik's Pune page gives 25 January 2023 for Vasant Panchami, the all-India date was 26. Kept. | settled / differ for 2023 | [Drik Ganesh](https://www.drikpanchang.com/festivals/ganesh-chaturthi/ganesh-chaturthi-date-time.html?year=2027), [Prokerala](https://www.prokerala.com/festivals/ganesh-chaturthi.html) | none |
| B46 Janmashtami | 2027: we give 24 August, Drik and Prokerala 25, others 24. Not changed. | differ | [Drik](https://www.drikpanchang.com/dashavatara/lord-krishna/krishna-janmashtami-date-time.html?geoname-id=1261481&year=2027), [Mahajyotish](https://mahajyotish.com/festival/janmashtami-2027) | check a Date or Kalnirnay calendar |
| B45 | Two sunrises: Smarta fast the first day, Bhagwat the second; we take the second. | differ | [Drik](https://www.drikpanchang.com/vrats/ekadashidates.html) | astrologer |
| B47 | Lakshmi Puja dates match the publisher for 2024-2028; a minority gave 21 October 2025. | settled | [Drik](https://www.drikpanchang.com/hindu-festivals/diwali/diwali.html) | none |
| B48 | Kshaya month rule not found; none until about 2124. | not found | [onlinejyotish](https://www.onlinejyotish.com/articles/kshaya-masa.php) | none |
| B40 | Yoni, Varna, Graha Maitri, Nadi, Bhakoot and gana lists agree with the sources. Vashya differs widely between schools. Tara was not compared cell by cell. | settled / differ (Vashya) | [onlinejyotish gana](https://www.onlinejyotish.com/articles/marriage-matching/english/gana-kootam.php), [astroyogi](https://www.astroyogi.com/blog/gana-koota-in-kundli-matching.aspx), [aaps yoni](https://aaps.space/blog/yoni-matching-chart/) | astrologer |
| B41, B42, B44 | Main Nadi and Bhakoot cancellations confirmed (the different-pada one was not). Manglik houses 1, 4, 7, 8, 12 settled, 2nd optional; several of our cancellations not confirmed; one-sided cancellation not found. | differ | [nadi](https://www.onlinejyotish.com/articles/marriage-matching/english/nadi-kootam.php), [manglik](https://jagannathhora.com/mangal-dosha-cancellation-rules/) | astrologer |
| B37 | We use the traditional disc-centre sunrise; Drik defaults to upper limb with refraction. | differ | [Drik FAQ](https://www.drikpanchang.com/faq/faq-ans2.html) | none |
| B38, B39 | Not researched to two sources. | - | - | astrologer |
| B49 | Marriage nakshatra count and rikta tithis match; Holashtak and Simhastha Guru blocks are missing; griha pravesh lists often also include Hasta and Pushya. | differ | [Drik marriage](https://www.drikpanchang.com/shubh-dates/info/choosing-auspicious-marriage-date.html) | astrologer |
| B50 | Tajika year-lord rule. | not found | - | astrologer |
| B51 | Char dasha: direction partly supported; other details differ. | differ | [ishvaram](https://ishvaram.com/char-dasha/), [vedicastrologer](https://www.vedicastrologer.org/articles/pp_chara_dasa.pdf) | astrologer |
| E6 | Exact end day of Bombay and Calcutta time not found. Kept: ask the user. | not found | [Bombay](https://en.wikipedia.org/wiki/Bombay_Time), [Calcutta](https://en.wikipedia.org/wiki/Calcutta_Time) | none |
| E7 | War time 1942-09-01 to 1945-10-15 settled; the 1941-42 stretch not confirmed. | settled / not found | [timeanddate](https://www.timeanddate.com/time/change/india?year=1941) | none |
| E8 | IST from 1-1-1906. Before that Bombay and Calcutta had their own civil time, which we do not offer (we offer Madras and local mean time). Likely, one source. | differ | [Wikipedia](https://en.wikipedia.org/wiki/Time_in_India) | logged as B152 |
| E12 | Northern planet wins; some use brightness. Kept. | differ | [onlinejyotish](https://www.onlinejyotish.com/astrology-lessons/graha-yuddham.php) | none |
| E13 | Orbs match Surya Siddhanta ch. 9 for five planets; the Moon's 12 degrees was not seen there. | settled / not found | [panchangbodh](https://panchangbodh.com/planets/planets-combustion) | none |
| E14 | Taurus and Scorpio are the most common. Kept. | differ | [jagannathhora](https://jagannathhora.com/?p=1449) | none |

## Payments, stores and calls (checked against official documentation, nothing run against the real services)

- Confirmed: Razorpay webhook signature, event names, orders, refunds, subscriptions and transfer paths; Google Play server endpoints and fields; LiveKit grants, room calls and webhooks; coturn credentials ([Razorpay](https://razorpay.com/docs), [Play](https://developers.google.com/android-publisher/api-ref/rest/v3), [LiveKit](https://docs.livekit.io/home/server/webhooks.md), [coturn](https://github.com/coturn/coturn/blob/master/README.turnserver)).
- **B87 is wrong as built** (logged as B151): astrologer onboarding checks an account status that never becomes "activated", sends no `profile`, and lacks the stakeholder, product and bank steps ([linked account](https://razorpay.com/docs/api/payments/route/create-linked-account.md), [product config](https://razorpay.com/docs/api/payments/route/request-product-config.md)). Razorpay support must also enable Direct Transfers. Payouts stay off.
- B99: TURN over TLS is off, as recorded. B134: that the developer is paid on the listed price was not confirmed. B36/B75: no StoreKit adapter to check.

## Law and tax (needs a CA or lawyer)

| ID | Short answer | Sources | Who decides |
|---|---|---|---|
| New | Amended e-commerce rules apply from 1 January 2027 (prior price on discounts, seller details on invoices, helpline convergence, more). Check before selling anything. | [Khaitan](https://www.khaitanco.com/sites/default/files/2026-09/Ergo_E-Commerce%20Amendment%20Rules_18%20September%202026.pdf) | lawyer |
| B74 | Astrology services SAC 999799 at 18% (secondary sources). A wallet recharge may be a voucher, taxed when spent, not at recharge. Invoices need the buyer's state. | [circular 243](https://gstcouncil.gov.in/sites/default/files/2025-01/circular-no-243-2024.pdf), [circular 242](https://www.gstcouncil.gov.in/sites/default/files/2025-01/circular-no-242-2024.pdf) | CA |
| B86 | TDS 0.1% (Income-tax Act 2025 s.393(1)); GST TCS 0.5%. Both are 0 in the settings. Operator must register for GST. | [income tax](https://www.incometaxindia.gov.in/documents/d/guest/tds-tcs-recent-reforms-provisions-pdf), [TCS](https://gstcouncil.gov.in/sites/default/files/2024-09/central-tax-15-2024-11072024.pdf) | CA |
| B122 | GST rates differ by item, so one store rate will not do. Puja by the performer can be exempt, but rulings denied this to booking platforms. | [exemption](https://gstcouncil.gov.in/sites/default/files/2024-02/12-exemption_cgst-01.04.2019-revised.pdf) | CA |
| B57, B76, B126 | DPDP duties from 13 May 2027: itemised consent, logs and data kept at least 1 year, breach notice to users and the Board (report within 72 hours). Clearing order addresses after 30 days may conflict. CERT-In: report incidents within 6 hours, keep logs 180 days (in force now). | [DPDP Rules](https://www.khaitanco.com/sites/default/files/2025-11/ERGO%20-%20Digital%20Personal%20%20Data%20Protection%20Rules%20-%2015%20November%202025.pdf), [CERT-In](https://pib.gov.in/PressReleasePage.aspx?PRID=1820904) | lawyer |
| B106 | E-commerce: acknowledge in 48 hours, resolve in 1 month. IT Rules: 24 hours and 7 days, some content much faster. A grievance officer must be named. | [IT Rules 2026](https://www.amsshardul.com/wp-content/uploads/2026/02/Legislative-Update-IT-Rules-Amendment.pdf) | lawyer |
| Wallet | A wallet that pays third-party astrologers may not count as a closed prepaid instrument. | [RBI](https://rbi.org.in/scripts/BS_ViewMasDirections.aspx?id=12156) | lawyer |
| B100, B132 | Live 1:1 services need not use Play Billing, digital reports must. No ban on astrology apps; no guaranteed or health claims. Do not ship camera and microphone permissions in a release without calls. In-app account deletion plus a web link is required. | [payments](https://support.google.com/googleplay/android-developer/answer/10281818), [permissions](https://support.google.com/googleplay/android-developer/answer/9888170), [deletion](https://support.google.com/googleplay/android-developer/answer/13327111) | owner |
| B123 | No legally fixed return window found; the terms must be shown. | - | owner, lawyer |
| E1 | Production does not use Swiss Ephemeris (AGPL or paid). | [licence](https://www.astro.com/swisseph/secont_e.pdf) | none |
| E16 | ODbL data: credit OpenStreetMap contributors and link the licence, visibly. | [repository](https://github.com/evansiroky/timezone-boundary-builder), [FAQ](https://osmfoundation.org/wiki/Licence_and_Legal_FAQ) | owner |
| B4 | C-DAC Sakal Marathi is packaged as OFL, but get C-DAC's written confirmation. | [Fedora](https://packages.fedoraproject.org/pkgs/cdac-sakal-marathi-fonts/cdac-sakal-marathi-fonts/) | owner |
