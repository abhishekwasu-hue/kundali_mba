# Shadbala: engine vs PyJHora

313 of 469 planet totals differ by more than 2 %. Nothing was forced to match. Causes:

1. **Dig bala:** the oracle returns values above the classical maximum of 60 (the arc is not folded at 180 degrees).
2. **Paksha bala:** the oracle returns negative values in the waning half; BPHS ch. 27 gives 0..60.
3. **Cheshta bala:** the oracle adds none for the Sun and Moon (the engine now agrees); for star planets it uses an epoch
   table and can exceed 60. The engine uses BPHS ch. 27 v. 24 with mean longitudes from Meeus.
4. **Year, month, weekday and hour lords:** different day-count epochs. The engine uses the Surya Siddhanta count and
   sunrise-based hours.
5. **Ayana, Natonnata and Yuddha bala:** different declination formula, noon definition and war rule.

Sthana and Naisargika bala match exactly; Dig bala matches once the oracle value is folded.

| Chart | Planet | Engine | Oracle | Gap | Components (engine/oracle) |
|---|---|---|---|---|---|
| 1850-01-01_pune | sun | 243 | 212 | +14.8% | kala 43/12 |
| 1850-01-01_pune | mars | 447 | 415 | +7.7% | dig 54/66, kala 193/175, cheshta 54/33, drik 2/-3 |
| 1850-01-01_pune | mercury | 330 | 383 | -13.8% | kala 131/189, cheshta 14/8 |
| 1850-01-01_pune | saturn | 374 | 341 | +9.8% | kala 117/99, cheshta 29/14 |
| 1900-07-04_chennai | sun | 565 | 657 | -14.0% | kala 270/362 |
| 1900-07-04_chennai | mars | 327 | 351 | -7.0% | dig 48/72 |
| 1900-07-04_chennai | mercury | 450 | 498 | -9.6% | dig 39/81, cheshta 33/38 |
| 1900-07-04_chennai | venus | 567 | 483 | +17.3% | kala 231/146 |
| 1906-02-11_nagpur | sun | 338 | 396 | -14.5% | dig 31/89 |
| 1906-02-11_nagpur | mars | 429 | 516 | -16.9% | dig 17/103 |
| 1906-02-11_nagpur | jupiter | 430 | 479 | -10.2% | kala 196/197, cheshta 33/86, drik -33/-39 |
| 1908-07-19_pune | sun | 418 | 395 | +5.7% | kala 189/166 |
| 1908-07-19_pune | moon | 443 | 274 | +61.3% | kala 197/23, drik -4/2 |
| 1908-07-19_pune | mars | 304 | 249 | +22.1% | kala 137/82 |
| 1908-07-19_pune | mercury | 469 | 628 | -25.4% | kala 141/258, cheshta 37/87, drik -24/-31 |
| 1908-07-19_pune | jupiter | 381 | 437 | -12.8% | kala 163/216, drik -12/-10 |
| 1908-07-19_pune | venus | 510 | 561 | -9.1% | dig 58/62, kala 180/220, cheshta 54/67, drik -24/-30 |
| 1909-10-25_kolkata | sun | 482 | 418 | +15.1% | kala 235/172 |
| 1909-10-25_kolkata | moon | 438 | 495 | -11.5% | kala 184/241 |
| 1909-10-25_kolkata | saturn | 335 | 281 | +19.1% | cheshta 57/4 |
| 1911-12-12_delhi | moon | 420 | 362 | +16.1% | kala 135/77 |
| 1911-12-12_delhi | mars | 425 | 435 | -2.4% | kala 131/126, cheshta 53/68 |
| 1911-12-12_delhi | mercury | 444 | 476 | -6.8% | kala 153/152, cheshta 41/74 |
| 1911-12-12_delhi | saturn | 240 | 392 | -38.7% | dig 22/98, kala 57/111, cheshta 50/71 |
| 1912-06-04_mumbai | sun | 416 | 386 | +7.8% | kala 174/144 |
| 1912-06-04_mumbai | moon | 386 | 349 | +10.6% | kala 140/103 |
| 1912-06-04_mumbai | mars | 374 | 339 | +10.2% | kala 149/117, drik -25/-27 |
| 1912-06-04_mumbai | mercury | 446 | 420 | +6.2% | dig 41/79, kala 249/189, cheshta 12/8 |
| 1912-06-04_mumbai | jupiter | 398 | 427 | -6.9% | kala 151/180 |
| 1912-06-04_mumbai | venus | 378 | 500 | -24.5% | dig 14/106, kala 143/175 |
| 1912-06-04_mumbai | saturn | 192 | 160 | +20.0% | kala 41/9 |
| 1915-03-03_chennai | sun | 255 | 394 | -35.3% | dig 20/100, kala 66/125 |
| 1915-03-03_chennai | mars | 301 | 424 | -29.0% | dig 26/94, kala 58/112 |
| 1915-03-03_chennai | mercury | 522 | 422 | +23.7% | dig 53/67, kala 274/164, cheshta 55/50 |
| 1915-03-03_chennai | jupiter | 375 | 398 | -5.8% | dig 49/71 |
| 1915-03-03_chennai | saturn | 252 | 323 | -21.9% | dig 48/72, kala 78/76, cheshta 36/84 |
| 1919-09-28_jaipur | moon | 333 | 389 | -14.4% | kala 112/172, drik -14/-18 |
| 1919-09-28_jaipur | venus | 404 | 427 | -5.3% | kala 80/89, cheshta 53/68 |
| 1919-09-28_jaipur | saturn | 526 | 478 | +10.1% | dig 55/65, kala 237/178 |
| 1923-05-06_patna | sun | 545 | 497 | +9.8% | kala 231/182 |
| 1923-05-06_patna | moon | 416 | 239 | +73.7% | kala 202/26 |
| 1923-05-06_patna | mars | 267 | 153 | +74.7% | kala 96/-18 |
| 1923-05-06_patna | mercury | 462 | 540 | -14.4% | dig 48/72, kala 203/252, cheshta 31/36 |
| 1923-05-06_patna | jupiter | 395 | 440 | -10.2% | kala 155/197, cheshta 59/61 |
| 1923-05-06_patna | venus | 367 | 492 | -25.3% | kala 117/224, cheshta 22/39 |
| 1923-05-06_patna | saturn | 326 | 284 | +14.7% | kala 71/30 |
| 1926-11-30_srinagar | sun | 289 | 348 | -16.9% | kala 66/124 |
| 1926-11-30_srinagar | mars | 497 | 516 | -3.8% | cheshta 50/71 |
| 1926-11-30_srinagar | jupiter | 390 | 325 | +19.7% | kala 166/107, drik -33/-38 |
| 1929-02-28_thiruvananthapuram | sun | 354 | 292 | +21.5% | kala 126/65, drik -26/-28 |
| 1929-02-28_thiruvananthapuram | mars | 383 | 547 | -30.0% | dig 25/95, kala 130/187, cheshta 41/79 |
| 1929-02-28_thiruvananthapuram | mercury | 533 | 554 | -3.8% | dig 48/72, kala 229/230, cheshta 40/36 |
| 1929-02-28_thiruvananthapuram | jupiter | 463 | 543 | -14.6% | kala 174/175, cheshta 21/99 |
| 1929-02-28_thiruvananthapuram | venus | 469 | 440 | +6.5% | kala 158/155, cheshta 42/17 |
| 1931-01-17_mumbai | moon | 529 | 620 | -14.7% | dig 42/78, kala 272/326 |
| 1931-01-17_mumbai | mercury | 481 | 421 | +14.3% | kala 246/190, cheshta 48/43 |
| 1931-01-17_mumbai | jupiter | 388 | 420 | -7.8% | dig 48/72, cheshta 55/64 |
| 1931-01-17_mumbai | venus | 299 | 307 | -2.6% | dig 53/67, kala 36/30 |
| 1932-02-29_hyderabad | sun | 499 | 559 | -10.7% | kala 214/273 |
| 1932-02-29_hyderabad | moon | 523 | 457 | +14.4% | kala 244/178 |
| 1932-02-29_hyderabad | mercury | 389 | 482 | -19.3% | kala 133/132, cheshta 10/105 |
| 1932-02-29_hyderabad | jupiter | 472 | 487 | -3.0% | cheshta 52/68 |
| 1932-02-29_hyderabad | venus | 418 | 476 | -12.2% | cheshta 28/91, drik -12/-17 |
| 1932-02-29_hyderabad | saturn | 369 | 381 | -3.1% | dig 54/66 |
| 1934-05-14_kolkata | mercury | 365 | 423 | -13.7% | kala 170/230, cheshta 4/9, drik -3/-10 |
| 1934-05-14_kolkata | jupiter | 404 | 343 | +17.8% | kala 158/97 |
| 1934-05-14_kolkata | saturn | 373 | 434 | -14.2% | kala 153/151, cheshta 28/92 |
| 1936-08-15_ahmedabad | moon | 522 | 458 | +13.8% | kala 204/141 |
| 1936-08-15_ahmedabad | jupiter | 318 | 378 | -15.6% | kala 112/170 |
| 1936-08-15_ahmedabad | saturn | 413 | 453 | -8.8% | dig 48/72, kala 123/120, cheshta 50/70 |
| 1939-10-02_bengaluru | sun | 450 | 390 | +15.4% | kala 241/181 |
| 1939-10-02_bengaluru | moon | 348 | 427 | -18.5% | kala 88/145, drik -21/1 |
| 1939-10-02_bengaluru | mars | 277 | 298 | -7.1% | kala 65/69, drik -28/-10 |
| 1939-10-02_bengaluru | mercury | 315 | 396 | -20.5% | kala 60/137, cheshta 1/5 |
| 1939-10-02_bengaluru | jupiter | 483 | 572 | -15.7% | dig 25/95, kala 191/193, drik -16/2 |
| 1939-10-02_bengaluru | venus | 386 | 342 | +12.8% | kala 176/131, cheshta 4/5 |
| 1939-10-02_bengaluru | saturn | 224 | 280 | -20.0% | dig 44/76, kala 38/34, drik -23/4 |
| 1942-08-31_amritsar | moon | 420 | 537 | -21.8% | dig 28/92, kala 161/214 |
| 1942-08-31_amritsar | mars | 390 | 356 | +9.6% | kala 174/140 |
| 1942-08-31_amritsar | mercury | 432 | 409 | +5.7% | kala 128/100, cheshta 20/25 |
| 1942-09-01_pune | sun | 428 | 411 | +4.1% | kala 110/100, drik -21/-28 |
| 1942-09-01_pune | moon | 420 | 487 | -13.8% | dig 29/91, kala 161/165 |
| 1942-09-01_pune | mercury | 430 | 450 | -4.5% | kala 128/144, cheshta 20/25 |
| 1942-09-01_pune | jupiter | 515 | 504 | +2.1% | kala 205/195 |
| 1942-09-01_pune | venus | 420 | 408 | +3.0% | dig 59/61, kala 153/141, cheshta 13/12, drik -26/-28 |
| 1942-09-01_pune | saturn | 312 | 320 | -2.6% | kala 82/90 |
| 1943-01-23_kolkata | sun | 360 | 389 | -7.4% | kala 135/163 |
| 1943-01-23_kolkata | moon | 360 | 295 | +22.0% | kala 89/28, drik -37/-41 |
| 1943-01-23_kolkata | mercury | 374 | 388 | -3.6% | kala 116/121, cheshta 53/63 |
| 1943-01-23_kolkata | venus | 332 | 304 | +9.1% | kala 149/121, cheshta 10/11 |
| 1943-01-23_kolkata | saturn | 278 | 371 | -24.9% | kala 60/118, cheshta 43/78 |
| 1943-11-07_mumbai | moon | 367 | 390 | -6.0% | dig 47/73, kala 153/150 |
| 1943-11-07_mumbai | mars | 489 | 515 | -5.0% | dig 47/73 |
| 1944-06-21_delhi | sun | 563 | 609 | -7.6% | dig 37/83, kala 227/229 |
| 1944-06-21_delhi | mars | 451 | 463 | -2.6% | dig 53/67, kala 191/190 |
| 1945-10-14_nagpur | sun | 357 | 350 | +2.0% | drik -26/-32 |
| 1945-10-14_nagpur | mercury | 459 | 404 | +13.7% | kala 225/166, cheshta 3/8 |
| 1945-10-14_nagpur | venus | 464 | 523 | -11.2% | dig 59/61, kala 133/191, cheshta 18/16 |
| 1945-10-15_chennai | sun | 302 | 294 | +2.7% | kala 116/115, drik -25/-32 |
| 1945-10-15_chennai | moon | 438 | 493 | -11.3% | dig 32/88 |
| 1945-10-15_chennai | mercury | 438 | 502 | -12.9% | kala 166/226, cheshta 3/8 |
| 1945-10-15_chennai | saturn | 369 | 309 | +19.4% | kala 164/104 |
| 1947-08-15_delhi | moon | 464 | 483 | -4.0% | dig 54/66, kala 162/170 |
| 1947-08-15_delhi | mars | 432 | 497 | -13.1% | kala 169/234 |
| 1947-08-15_delhi | mercury | 470 | 406 | +16.0% | kala 226/166, cheshta 20/16 |
| 1949-04-08_mumbai | sun | 391 | 427 | -8.4% | dig 18/102, kala 120/72 |
| 1949-04-08_mumbai | moon | 362 | 463 | -22.0% | kala 129/231 |
| 1949-04-08_mumbai | mars | 379 | 392 | -3.4% | dig 20/100, kala 162/94 |
| 1949-04-08_mumbai | mercury | 354 | 525 | -32.5% | dig 48/72, kala 148/182, cheshta 1/114 |
| 1949-04-08_mumbai | jupiter | 464 | 452 | +2.8% | kala 224/211 |
| 1949-04-08_mumbai | venus | 360 | 409 | -12.0% | kala 90/140 |
| 1949-04-08_mumbai | saturn | 363 | 352 | +3.1% | dig 58/62, kala 79/33, cheshta 45/76 |
| 1950-01-26_delhi | sun | 337 | 297 | +13.4% | dig 49/71, kala 92/30 |
| 1950-01-26_delhi | moon | 377 | 538 | -29.9% | dig 41/79, kala 82/204 |
| 1950-01-26_delhi | mars | 341 | 278 | +22.6% | kala 100/37 |
| 1950-01-26_delhi | mercury | 524 | 585 | -10.3% | kala 204/268, cheshta 53/48 |
| 1950-01-26_delhi | jupiter | 396 | 517 | -23.4% | kala 207/327 |
| 1950-01-26_delhi | saturn | 332 | 286 | +16.0% | dig 54/66, kala 63/6 |
| 1953-07-04_guwahati | moon | 383 | 337 | +13.6% | dig 54/66, kala 106/36, drik -26/-14 |
| 1953-07-04_guwahati | mars | 388 | 369 | +5.0% | dig 34/86, kala 163/92 |
| 1953-07-04_guwahati | jupiter | 465 | 536 | -13.3% | kala 179/250 |
| 1953-07-04_guwahati | venus | 484 | 612 | -20.8% | kala 112/187, cheshta 35/86, drik -13/-10 |
| 1953-07-04_guwahati | saturn | 404 | 352 | +15.0% | kala 201/133, drik -32/-17 |
| 1956-10-14_nagpur | moon | 414 | 356 | +16.2% | kala 194/140, drik -15/-19 |
| 1956-10-14_nagpur | venus | 339 | 398 | -14.8% | kala 157/217, cheshta 29/28 |
| 1959-03-31_amritsar | mars | 520 | 553 | -6.0% | dig 43/77, kala 271/209, cheshta 30/90 |
| 1959-03-31_amritsar | mercury | 335 | 426 | -21.2% | dig 12/108, kala 142/139, cheshta 56/60, drik -13/-20 |
| 1959-03-31_amritsar | jupiter | 357 | 368 | -3.0% | dig 53/67, kala 112/110 |
| 1959-03-31_amritsar | venus | 403 | 477 | -15.6% | kala 96/156, cheshta 22/37 |
| 1961-07-01_london | sun | 417 | 446 | -6.5% | dig 31/89, kala 194/166 |
| 1961-07-01_london | moon | 412 | 293 | +40.6% | kala 165/46 |
| 1961-07-01_london | mars | 392 | 384 | +2.1% | dig 48/72, kala 88/57 |
| 1961-07-01_london | jupiter | 324 | 410 | -20.9% | dig 41/79, kala 142/172, cheshta 51/69 |
| 1961-07-01_london | venus | 537 | 622 | -13.6% | kala 142/176, cheshta 35/86 |
| 1961-07-01_london | saturn | 467 | 510 | -8.4% | kala 204/235, cheshta 54/66 |
| 1962-02-04_hyderabad | mercury | 510 | 473 | +7.7% | kala 273/226, cheshta 52/63 |
| 1962-02-04_hyderabad | jupiter | 229 | 294 | -22.1% | kala 42/107 |
| 1962-02-04_hyderabad | venus | 275 | 391 | -29.7% | dig 27/93, kala 15/63, cheshta 1/3 |
| 1963-12-12_nairobi | moon | 421 | 430 | -2.2% | kala 188/198 |
| 1963-12-12_nairobi | mars | 397 | 413 | -3.8% | kala 103/119 |
| 1963-12-12_nairobi | mercury | 501 | 490 | +2.1% | kala 212/197, cheshta 29/34 |
| 1963-12-12_nairobi | jupiter | 456 | 394 | +15.6% | kala 215/153 |
| 1963-12-12_nairobi | venus | 361 | 380 | -5.1% | dig 50/70, kala 77/75, cheshta 16/18 |
| 1963-12-12_nairobi | saturn | 376 | 438 | -14.2% | kala 154/216 |
| 1965-08-09_singapore | mars | 397 | 337 | +17.9% | kala 134/74 |
| 1965-08-09_singapore | mercury | 588 | 686 | -14.3% | dig 46/74, kala 223/289, cheshta 58/63 |
| 1965-08-09_singapore | jupiter | 521 | 592 | -12.0% | dig 25/95, kala 213/215 |
| 1965-08-09_singapore | saturn | 355 | 372 | -4.7% | kala 65/62, cheshta 50/70 |
| 1965-12-05_kanyakumari | moon | 475 | 547 | -13.2% | dig 22/98, kala 164/160 |
| 1965-12-05_kanyakumari | jupiter | 464 | 525 | -11.7% | dig 30/90, kala 168/169 |
| 1965-12-05_kanyakumari | venus | 528 | 585 | -9.8% | dig 50/70, kala 170/173, cheshta 42/77 |
| 1968-04-10_mumbai | sun | 521 | 496 | +4.9% | kala 213/188 |
| 1968-04-10_mumbai | moon | 331 | 412 | -19.6% | dig 47/73, kala 111/166 |
| 1968-04-10_mumbai | mars | 428 | 507 | -15.6% | kala 77/50, cheshta 7/113 |
| 1968-04-10_mumbai | mercury | 339 | 290 | +16.9% | kala 179/134, cheshta 8/3 |
| 1968-04-10_mumbai | jupiter | 488 | 547 | -10.8% | kala 214/240, cheshta 43/76 |
| 1968-04-10_mumbai | venus | 439 | 488 | -10.0% | kala 196/245, cheshta 11/10 |
| 1968-04-10_mumbai | saturn | 230 | 255 | -9.9% | dig 33/87, kala 38/8 |
| 1969-07-20_new_york | sun | 566 | 595 | -5.0% | dig 43/77, kala 267/268, drik -24/-29 |
| 1969-07-20_new_york | moon | 393 | 332 | +18.6% | kala 173/112 |
| 1969-07-20_new_york | mercury | 307 | 357 | -14.0% | kala 155/214, cheshta 6/2, drik -24/-28 |
| 1969-07-20_new_york | venus | 490 | 553 | -11.3% | kala 122/126, cheshta 31/90 |
| 1969-07-20_new_york | saturn | 344 | 357 | -3.6% | dig 52/68, kala 128/125 |
| 1971-08-23_kolkata | sun | 499 | 550 | -9.3% | kala 194/251, drik -24/-30 |
| 1971-08-23_kolkata | mars | 296 | 314 | -5.8% | kala 76/87, drik 0/8 |
| 1971-08-23_kolkata | mercury | 533 | 516 | +3.3% | dig 54/66, kala 208/170, cheshta 57/67 |
| 1971-08-23_kolkata | jupiter | 444 | 458 | -3.0% | kala 111/106, drik -17/2 |
| 1971-08-23_kolkata | venus | 280 | 268 | +4.2% | kala 92/87, cheshta 1/0, drik -24/-30 |
| 1971-08-23_kolkata | saturn | 426 | 374 | +13.9% | kala 141/81, drik 4/11 |
| 1974-05-18_jaipur | sun | 456 | 369 | +23.6% | kala 191/104 |
| 1974-05-18_jaipur | moon | 438 | 267 | +64.1% | kala 130/-41 |
| 1974-05-18_jaipur | mars | 482 | 392 | +23.0% | kala 200/111 |
| 1974-05-18_jaipur | mercury | 529 | 458 | +15.7% | dig 53/67, kala 224/134, cheshta 15/20 |
| 1974-05-18_jaipur | jupiter | 320 | 479 | -33.3% | kala 135/225, cheshta 25/95 |
| 1974-05-18_jaipur | venus | 436 | 529 | -17.5% | kala 90/180, cheshta 29/32 |
| 1974-05-18_jaipur | saturn | 394 | 303 | +29.7% | kala 142/52 |
| 1977-11-12_bengaluru | sun | 343 | 397 | -13.6% | kala 112/171, drik -17/-22 |
| 1977-11-12_bengaluru | moon | 247 | 252 | -2.2% | kala 81/87 |
| 1977-11-12_bengaluru | mars | 447 | 387 | +15.7% | kala 189/127 |
| 1977-11-12_bengaluru | saturn | 500 | 533 | -6.2% | dig 44/76, kala 223/224 |
| 1980-02-16_chennai | mars | 321 | 377 | -14.8% | kala 117/172 |
| 1980-02-16_chennai | mercury | 392 | 448 | -12.5% | cheshta 30/86 |
| 1980-02-16_chennai | jupiter | 510 | 448 | +13.7% | kala 211/150 |
| 1980-02-16_chennai | venus | 323 | 386 | -16.2% | cheshta 28/91 |
| 1983-06-25_ahmedabad | sun | 418 | 476 | -12.3% | kala 129/187 |
| 1983-06-25_ahmedabad | moon | 334 | 325 | +2.7% | kala 189/183, drik -27/-30 |
| 1983-06-25_ahmedabad | mars | 370 | 307 | +20.4% | kala 173/110 |
| 1984-12-20_london | sun | 379 | 412 | -8.1% | dig 43/77, kala 94/92 |
| 1984-12-20_london | mars | 336 | 410 | -18.1% | dig 23/97, kala 82/83 |
| 1984-12-20_london | mercury | 504 | 564 | -10.6% | kala 225/290, cheshta 53/48 |
| 1984-12-20_london | jupiter | 522 | 474 | +10.2% | dig 54/66, kala 233/172 |
| 1984-12-20_london | venus | 370 | 422 | -12.4% | kala 87/89, cheshta 32/87, drik -27/-32 |
| 1986-09-09_patna | jupiter | 402 | 343 | +17.3% | kala 190/129, cheshta 60/61 |
| 1986-09-09_patna | venus | 388 | 450 | -13.9% | kala 88/150, cheshta 41/42 |
| 1988-01-26_sydney | sun | 441 | 397 | +11.1% | dig 52/68, kala 154/93 |
| 1988-01-26_sydney | moon | 397 | 562 | -29.3% | dig 39/82, kala 78/200 |
| 1988-01-26_sydney | mars | 401 | 342 | +17.2% | kala 131/71 |
| 1988-01-26_sydney | mercury | 398 | 506 | -21.2% | kala 138/197, cheshta 34/82 |
| 1988-01-26_sydney | jupiter | 514 | 647 | -20.6% | dig 56/64, kala 182/302, cheshta 28/32 |
| 1988-01-26_sydney | venus | 312 | 437 | -28.7% | kala 102/162, cheshta 25/94, drik -31/-34 |
| 1988-01-26_sydney | saturn | 484 | 366 | +32.0% | kala 156/38 |
| 1989-03-23_pune | sun | 413 | 458 | -10.0% | dig 35/85, drik -27/-32 |
| 1989-03-23_pune | moon | 295 | 377 | -21.7% | kala 68/125, drik -11/14 |
| 1989-03-23_pune | mars | 297 | 320 | -7.1% | kala 146/85, cheshta 26/94, drik -16/-1 |
| 1989-03-23_pune | mercury | 398 | 445 | -10.5% | kala 160/212, cheshta 4/0, drik -21/-23 |
| 1989-03-23_pune | jupiter | 552 | 643 | -14.2% | kala 283/284, cheshta 21/98, drik -17/-4 |
| 1990-03-02_singapore | sun | 322 | 302 | +6.9% | kala 89/68 |
| 1990-03-02_singapore | moon | 473 | 579 | -18.4% | kala 172/279 |
| 1990-03-02_singapore | mars | 401 | 331 | +21.2% | kala 85/14 |
| 1990-03-02_singapore | mercury | 386 | 334 | +15.4% | dig 42/78, kala 148/66, cheshta 8/3 |
| 1990-03-02_singapore | jupiter | 475 | 600 | -20.8% | kala 191/273, cheshta 38/82 |
| 1990-03-02_singapore | venus | 482 | 555 | -13.1% | kala 128/201, cheshta 44/43 |
| 1990-03-02_singapore | saturn | 400 | 311 | +28.5% | kala 160/71 |
| 1991-07-11_thiruvananthapuram | moon | 375 | 435 | -13.8% | kala 121/182 |
| 1991-07-11_thiruvananthapuram | jupiter | 602 | 542 | +11.1% | kala 318/257 |
| 1991-07-11_thiruvananthapuram | venus | 355 | 348 | +2.1% | kala 101/92, cheshta 44/45 |
| 1991-07-11_thiruvananthapuram | saturn | 391 | 402 | -2.7% | cheshta 54/65 |
| 1994-10-24_delhi | sun | 399 | 459 | -12.9% | kala 153/212 |
| 1994-10-24_delhi | moon | 348 | 360 | -3.3% | kala 67/63, drik -4/12 |
| 1994-10-24_delhi | mercury | 497 | 460 | +8.0% | kala 178/146, cheshta 51/47 |
| 1994-10-24_delhi | jupiter | 359 | 374 | -3.8% | dig 52/68, kala 143/141 |
| 1994-10-24_delhi | venus | 360 | 376 | -4.3% | kala 75/83, cheshta 55/63 |
| 1996-02-29_srinagar | sun | 398 | 303 | +31.3% | kala 122/27 |
| 1996-02-29_srinagar | moon | 398 | 460 | -13.4% | kala 151/212 |
| 1996-02-29_srinagar | mars | 316 | 282 | +12.0% | kala 93/60 |
| 1996-02-29_srinagar | mercury | 467 | 554 | -15.8% | dig 30/90, kala 154/186, cheshta 18/13 |
| 1996-02-29_srinagar | jupiter | 462 | 589 | -21.6% | dig 43/77, kala 183/277 |
| 1996-02-29_srinagar | venus | 511 | 540 | -5.4% | kala 164/198, cheshta 32/27 |
| 1996-02-29_srinagar | saturn | 316 | 279 | +13.3% | kala 108/71 |
| 1999-08-11_nagpur | mars | 459 | 469 | -2.0% | dig 56/64, kala 151/152 |
| 1999-08-11_nagpur | jupiter | 475 | 463 | +2.5% | kala 171/173, cheshta 37/23 |
| 1999-08-11_nagpur | venus | 309 | 318 | -3.0% | kala 72/80, cheshta 56/57 |
| 1999-08-11_nagpur | saturn | 379 | 420 | -9.6% | dig 38/82, kala 156/152 |
| 2001-01-09_new_york | sun | 325 | 380 | -14.5% | kala 36/91 |
| 2001-01-09_new_york | mercury | 434 | 461 | -6.0% | dig 49/71, kala 206/208, cheshta 16/21 |
| 2001-01-09_new_york | jupiter | 467 | 500 | -6.5% | kala 202/204, cheshta 45/75 |
| 2001-01-09_new_york | venus | 406 | 457 | -11.2% | kala 104/109, cheshta 36/83 |
| 2001-01-09_new_york | saturn | 363 | 354 | +2.5% | dig 49/71, kala 117/53, cheshta 43/77 |
| 2002-12-31_guwahati | sun | 333 | 326 | +2.2% | kala 52/45 |
| 2002-12-31_guwahati | mars | 434 | 383 | +13.2% | kala 203/151 |
| 2002-12-31_guwahati | mercury | 334 | 428 | -22.0% | kala 130/190, cheshta 41/75 |
| 2002-12-31_guwahati | jupiter | 429 | 462 | -7.2% | dig 40/80, kala 127/121 |
| 2002-12-31_guwahati | venus | 448 | 432 | +3.7% | kala 103/88, cheshta 40/39 |
| 2002-12-31_guwahati | saturn | 330 | 343 | -3.7% | kala 106/109, cheshta 56/65 |
| 2005-04-14_hyderabad | moon | 381 | 462 | -17.5% | dig 30/90, drik -3/18 |
| 2005-04-14_hyderabad | mars | 374 | 435 | -14.2% | kala 86/147 |
| 2005-04-14_hyderabad | mercury | 486 | 405 | +20.0% | kala 189/112, cheshta 48/43 |
| 2005-04-14_hyderabad | jupiter | 502 | 527 | -4.8% | kala 219/217, cheshta 57/63, drik -33/-11 |
| 2005-04-14_hyderabad | venus | 388 | 543 | -28.5% | dig 10/110, kala 115/117, cheshta 3/56 |
| 2005-04-14_hyderabad | saturn | 313 | 390 | -19.8% | cheshta 30/90, drik -9/9 |
| 2009-07-22_patna | moon | 568 | 508 | +11.8% | kala 241/181 |
| 2009-07-22_patna | mars | 431 | 443 | -2.7% | kala 159/160, cheshta 25/35 |
| 2009-07-22_patna | mercury | 542 | 609 | -11.0% | dig 58/62, kala 280/338, cheshta 3/7 |
| 2009-07-22_patna | jupiter | 292 | 309 | -5.5% | cheshta 52/68 |
| 2009-07-22_patna | venus | 383 | 450 | -14.7% | kala 89/91, cheshta 29/92 |
| 2012-06-06_mumbai | sun | 467 | 508 | -8.2% | dig 30/90, kala 216/198 |
| 2012-06-06_mumbai | moon | 345 | 306 | +12.8% | kala 134/100, drik -4/-10 |
| 2012-06-06_mumbai | mars | 414 | 393 | +5.3% | kala 78/58 |
| 2012-06-06_mumbai | mercury | 459 | 481 | -4.6% | kala 217/235, cheshta 10/14 |
| 2012-06-06_mumbai | jupiter | 417 | 438 | -4.7% | kala 209/229 |
| 2012-06-06_mumbai | venus | 465 | 487 | -4.4% | kala 138/158, cheshta 60/61 |
| 2012-06-06_mumbai | saturn | 388 | 372 | +4.4% | kala 138/122 |
| 2014-06-15_sydney | sun | 433 | 414 | +4.5% | kala 192/174 |
| 2014-06-15_sydney | moon | 467 | 429 | +8.7% | kala 172/137, drik -30/-32 |
| 2014-06-15_sydney | mars | 427 | 345 | +23.7% | kala 165/83 |
| 2014-06-15_sydney | mercury | 376 | 363 | +3.4% | kala 141/125, cheshta 56/60 |
| 2014-06-15_sydney | jupiter | 379 | 461 | -17.8% | kala 186/267 |
| 2014-06-15_sydney | venus | 438 | 539 | -18.7% | kala 118/143, cheshta 22/99 |
| 2014-06-15_sydney | saturn | 381 | 362 | +5.1% | kala 100/82 |
| 2016-02-29_pune | sun | 514 | 493 | +4.1% | dig 56/64, kala 210/188, drik -27/-33 |
| 2016-02-29_pune | mars | 420 | 441 | -4.7% | kala 50/70 |
| 2016-02-29_pune | mercury | 337 | 330 | +2.3% | kala 146/144, cheshta 14/9, drik -35/-36 |
| 2016-02-29_pune | venus | 399 | 346 | +15.3% | kala 161/109, cheshta 16/15 |
| 2016-02-29_pune | saturn | 404 | 463 | -12.9% | dig 58/62, kala 84/139 |
| 2020-12-21_bengaluru | mars | 473 | 446 | +6.1% | dig 59/61, cheshta 42/19, drik -19/-25 |
| 2020-12-21_bengaluru | jupiter | 173 | 381 | -54.5% | kala -30/177 |
| 2020-12-21_bengaluru | venus | 334 | 270 | +23.4% | kala 117/55, cheshta 15/14 |
| 2020-12-21_bengaluru | saturn | 587 | 446 | +31.8% | dig 57/63, kala 300/153 |
| 2025-05-29_chennai | moon | 378 | 391 | -3.2% | dig 54/66 |
| 2025-05-29_chennai | mercury | 546 | 489 | +11.6% | kala 274/214, cheshta 0/5, drik -15/-16 |
| 2025-05-29_chennai | venus | 356 | 403 | -11.7% | kala 62/125, cheshta 38/23 |
| 2025-05-29_chennai | saturn | 287 | 462 | -37.8% | dig 9/111, kala 128/126, cheshta 22/98 |
| 2149-12-31_delhi | moon | 390 | 410 | -4.8% | dig 50/70, kala 125/124 |
| 2149-12-31_delhi | mars | 296 | 420 | -29.5% | kala -15/109 |
| 2149-12-31_delhi | jupiter | 437 | 312 | +40.1% | kala 211/87 |
| 2149-12-31_delhi | venus | 373 | 366 | +2.0% | kala 110/104, cheshta 48/46 |
| 2149-12-31_delhi | saturn | 376 | 385 | -2.3% | kala 172/169, cheshta 55/66 |
| border_1955-02-22_london | sun | 501 | 477 | +5.2% | dig 42/78, kala 224/164 |
| border_1955-02-22_london | mars | 502 | 578 | -13.1% | cheshta 22/98 |
| border_1955-02-22_london | jupiter | 485 | 511 | -5.2% | cheshta 47/73 |
| border_1955-02-22_london | venus | 363 | 419 | -13.4% | kala 62/120, cheshta 33/32 |
| border_1978-09-03_chennai | sun | 531 | 592 | -10.2% | kala 241/302 |
| border_1978-09-03_chennai | mercury | 493 | 470 | +4.9% | dig 40/80, kala 229/170, cheshta 34/29 |
| border_1978-09-03_chennai | jupiter | 473 | 529 | -10.5% | dig 32/88 |
| border_1987-01-14_pune | sun | 367 | 393 | -6.6% | dig 43/77, kala 52/43 |
| border_1987-01-14_pune | moon | 417 | 371 | +12.2% | kala 191/146 |
| border_1987-01-14_pune | mars | 329 | 407 | -19.2% | dig 19/101, kala 54/47, cheshta 29/32 |
| border_1987-01-14_pune | mercury | 548 | 617 | -11.3% | kala 281/346, cheshta 7/11 |
| border_1987-01-14_pune | jupiter | 453 | 479 | -5.5% | dig 51/69, kala 182/190 |
| border_1993-05-20_delhi | moon | 434 | 534 | -18.8% | dig 10/110, kala 131/134, drik -8/-11 |
| border_1993-05-20_delhi | mercury | 534 | 571 | -6.4% | dig 44/76, cheshta 6/11 |
| border_1993-05-20_delhi | jupiter | 436 | 495 | -11.8% | kala 185/243 |
| border_1993-05-20_delhi | venus | 487 | 405 | +20.4% | kala 147/89, cheshta 43/19 |
| border_1993-05-20_delhi | saturn | 392 | 476 | -17.6% | dig 48/72, kala 145/144, cheshta 29/90 |
| border_2003-11-08_kolkata | sun | 263 | 249 | +5.7% | kala 69/55 |
| border_2003-11-08_kolkata | moon | 397 | 415 | -4.3% | kala 157/175 |
| border_2018-08-30_srinagar | sun | 413 | 385 | +7.1% | kala 143/116 |
| border_2018-08-30_srinagar | moon | 343 | 351 | -2.4% | dig 32/88, kala 68/6, drik -21/-6 |
| border_2018-08-30_srinagar | mars | 311 | 296 | +4.9% | kala 27/3, drik 8/17 |
| border_2018-08-30_srinagar | mercury | 419 | 518 | -19.1% | dig 38/82, kala 183/243, cheshta 28/24 |
| border_2018-08-30_srinagar | jupiter | 478 | 586 | -18.4% | kala 223/309, drik -30/-9 |
| border_2018-08-30_srinagar | venus | 464 | 445 | +4.2% | kala 168/140, cheshta 41/42, drik -38/-29 |
| border_2018-08-30_srinagar | saturn | 425 | 407 | +4.5% | kala 116/89, drik -10/-1 |
