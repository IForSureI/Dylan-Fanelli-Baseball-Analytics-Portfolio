<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Outfield defense](2026-outfield-defense.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>
<!-- /portfolio:header -->

# Which Triple-A Statcast skills carry to the majors (2023–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Pro%20scouting%20and%20player%20valuation-6b6b6b" alt="for: Pro scouting and player valuation"> <img src="https://img.shields.io/badge/method-regression%20to%20the%20mean-b4532a" alt="method: regression to the mean"> <img src="https://img.shields.io/badge/method-park%20effects-b4532a" alt="method: park effects"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"></p>

**At a glance**

- **The question:** Which Triple-A Statcast numbers carry to the majors, and how far should they be discounted?
- **The answer:** The skills carry almost whole and the results barely carry. With noise out, a call-up hitter's Triple-A EV90, whiff and strikeout rates line up with his MLB numbers at about 1.0; his wOBA at 0.55. The discount is a shift: 1.0 mph off EV90, 2.4 more whiff points, 5.2 more strikeout points, 43 points off xwOBA. Scored on 2025-26 call-ups, Triple-A xwOBA forecasts a hitter's MLB xwOBA better than Triple-A wOBA (error 31.9 against 33.8 points); for pitchers no Statcast line beats the stat line.
- **For a club:** How to read an upper-minors Statcast line for a call-up, a trade target or a minor-league free agent: which numbers to trust, how far to regress them, and what to take off.
<!-- /portfolio:glance -->

**League study from Baseball Savant's public pitch-level data at two levels.**
- **Scope:** every regular-season pitch in Triple-A and MLB, 2023–26: 2,709,811 Triple-A pitches (8,911 games) and 2,861,903 MLB pitches (9,718 games). I start in 2023 because that is the first season Savant's Triple-A file covers every park: 2,224 of the season's games have pitches.
- **A call-up pair:** a player's Triple-A pitches before his first MLB game of a season, against all of his MLB pitches that season. 315 hitter pairs (284 hitters) and 306 pitcher pairs (286 pitchers) have at least 100 plate appearances (batters faced) in Triple-A before the call-up and 50 in MLB after it.
- **Out of sample:** every forecast is fit on the 2023–24 call-ups and scored on the 2025–26 call-ups, and uses nothing from Triple-A after the call-up.
- **Park and league:** every Triple-A and MLB number is corrected for the parks it was measured in, and for the gap between the Pacific Coast League and the International League.
- **Not in scope:** bat speed and swing length. The columns exist in Savant's Triple-A file and are empty for every pitch.

*Written 2026-12-20; Dylan Fanelli. Data: Baseball Savant Statcast Search and Minors Search (Triple-A) pitch-detail CSVs, one request per day, pulled 2026-12-21 UTC (URL patterns, days and pitch counts in [`market/savant/minors/manifest.json`](../market/savant/minors/manifest.json)); player names for section 6 from the MLB Stats API. Code: `baseball/ingest/savant_minors.py`, `baseball/evaluation/aaa_translation.py` (`uv run python -m baseball.evaluation.aaa_translation`). Saved output: [`aaa-statcast-translation-2026.json`](outputs/aaa-statcast-translation-2026.json). This report has not been through a separate review pass.*

## Answer
- **The skills carry almost whole; the results barely carry.** With sampling noise taken out, a call-up hitter's Triple-A EV90, whiff rate, zone contact and strikeout rate line up with his MLB numbers at a correlation I can't tell from 1 (EV90 1.00, 95% interval 0.93 to 1.05; whiff 1.03, 0.97 to 1.09). His Triple-A wOBA lines up at 0.55 (0.04 to 1.02) and correlates with his MLB wOBA at 0.13 as observed.
- **The discount is a shift, not a shrink.** After regressing the Triple-A number for its sample, the slope of MLB on Triple-A is close to 1 for the skills (EV90 1.00, whiff 1.04, chase 0.96, pitcher velocity 1.00). A hitter keeps his place among call-ups and everyone moves together: 1.0 mph off EV90, 3.5 points off hard-hit rate, 2.4 points more whiffs, 5.2 points more strikeouts, 43 points off xwOBA.
- **Pitchers keep their stuff and lose the results.** Fastball velocity, four-seam ride and extension come up unchanged in order (observed r 0.96, 0.94, 0.97) and slightly higher (+0.3 mph, +0.3 in., +0.09 ft). Whiffs per swing fall 3.9 points, strikeouts 4.2 points, and xwOBA allowed rises 29 points.
- **For hitters, Statcast improves the forecast in one place I can confirm.** Replacing Triple-A wOBA with Triple-A xwOBA cuts the error on a call-up's MLB xwOBA from 33.8 to 31.9 points (gap −1.8, 95% interval −3.1 to −0.7; it is the only one of 18 comparisons that survives a correction for making 18). Adding swing-level skills to the stat line improves the MLB whiff forecast (4.21 to 3.73 points; gap −0.49, −0.88 to −0.12), which is borderline after the same correction.
- **For pitchers, the Statcast line does not beat the stat line,** and no Triple-A line forecasts a call-up's xwOBA allowed better than calling him average (34.9 points against 35.9; the gap's interval includes zero). Strikeout and whiff rates are forecastable from either line.
- **Raw Triple-A wOBA times a factor is worse than knowing nothing.** For hitters it misses MLB xwOBA by 41.2 points; calling every call-up the average call-up misses by 34.3. The same wOBA regressed for its sample misses by 33.8.
- **Two measurement problems sit under any cross-level number.** Statcast measures where a pitch crosses the plate at mid-plate in Triple-A (all four seasons) and at the front edge in MLB through 2025, so chase and zone numbers are only like-for-like in 2026. Pacific Coast League parks take 1.2 in. off four-seam ride and add 22 points of wOBA for the same players.
- **What I can't say:** call-ups are chosen, partly on the numbers studied here (section 5), so these shifts describe players a club decided to promote and would be too kind for the ones left down. The forecasts cover a call-up's first partial season (about 150 plate appearances on average), not a career.

## 1. What moves, and by how much

**The method.** For each call-up pair I take MLB minus Triple-A for the same player in the same season, and average across pairs with each pair weighted by the harmonic mean of its two samples. Intervals are from 1,000 bootstrap draws of whole players. The second column regresses the Triple-A number toward the Triple-A season mean first (section 4 has the constants): a hitter is often called up while hot, and part of the raw drop is that luck running out, not the level.

**Hitters (315 call-up pairs)**

| Measure | Triple-A, before the call-up | MLB, after it | Shift (95% interval) | Shift after regressing Triple-A |
|---|---|---|---|---|
| EV90 (mph) | 104.5 | 103.5 | −1.0 (−1.2 to −0.8) | −0.7 |
| Hard-hit rate (%) | 41.3 | 37.8 | −3.5 (−4.3 to −2.6) | −1.9 |
| Zone contact (%) | 85.4 | 83.0 | −2.4 (−2.9 to −2.0) | −2.1 |
| Whiff per swing (%) | 23.3 | 25.7 | +2.4 (+1.9 to +2.9) | +2.2 |
| Strikeout rate (%) | 20.8 | 26.0 | +5.2 (+4.6 to +5.7) | +4.7 |
| xwOBA | .341 | .298 | −43 points (−48 to −38) | −26 |
| wOBA | .389 | .309 | −80 points (−86 to −74) | −54 |
| Chase rate (%), zone-dependent | 27.4 | 29.3 | +1.9 (+1.5 to +2.4) | +1.8 |
| Walk rate (%), zone-dependent | 12.1 | 7.8 | −4.3 (−4.7 to −3.9) | −3.9 |

**Pitchers (306 call-up pairs; 304 with a fastball in three games at each level, 289 with a four-seamer)**

| Measure | Triple-A, before the call-up | MLB, after it | Shift (95% interval) | Shift after regressing Triple-A |
|---|---|---|---|---|
| Fastball velocity (mph) | 93.6 | 93.9 | +0.29 (+0.21 to +0.36) | +0.29 |
| Four-seam induced vertical break (in.) | 14.7 | 14.9 | +0.27 (+0.16 to +0.37) | +0.29 |
| Fastball extension (ft) | 6.35 | 6.44 | +0.09 (+0.08 to +0.10) | +0.09 |
| Whiff per swing (%) | 25.9 | 22.0 | −3.9 (−4.4 to −3.4) | −3.4 |
| Strikeout rate (%) | 25.1 | 20.9 | −4.2 (−4.9 to −3.6) | −2.7 |
| xwOBA allowed | .296 | .324 | +29 points (+24 to +33) | +15 |
| wOBA allowed | .333 | .338 | +5 points (−2 to +12) | −16 |
| Called strikes plus whiffs (%), zone-dependent | 28.2 | 26.7 | −1.5 (−1.8 to −1.2) | −0.8 |
| Chase rate (%), zone-dependent | 29.4 | 27.7 | −1.7 (−2.3 to −1.2) | −1.2 |
| Walk rate (%), zone-dependent | 9.7 | 8.6 | −1.1 (−1.5 to −0.7) | −1.9 |

- **Fastball** is four-seamers and sinkers together. Velocity, ride and extension count games as their sample, not pitches.
- **The hitter's side of the jump is about five strikeout points and 43 points of xwOBA.** Roughly 17 of the 43 are regression (the hitter was above his own level when called); 26 are the level.
- **A pitcher's velocity, ride and extension read slightly higher in MLB.** I can't separate a real change (shorter outings, adrenaline) from a difference between the two levels' tracking; the same pitcher's fastball is 0.3 mph faster and his release 1 in. closer to the plate. For scouting, read a Triple-A radar number as is.
- **Pitcher wOBA allowed looks flat across the jump (+5 points, interval −2 to +12), and xwOBA allowed rises 29.** The two differ because Triple-A hitters get more out of the same contact: the league's wOBA runs about 40 points over its xwOBA, against under 10 in MLB. xwOBA allowed is the fairer read of what the jump costs a pitcher.
- **The shifts are steady by season.** Hitter whiff: +2.5, +2.2, +2.6, +2.2 points for 2023 to 2026. Hitter strikeout rate: +5.9, +5.6, +5.4, +4.0. Pitcher whiff: −4.9, −3.6, −3.7, −3.2. The zone-dependent rows are not steady, and section 3 says why.
- **Every pair, either order** (643 hitter and 778 pitcher player-seasons, including players sent down and rehab stints) gives the same picture: hitter whiff +2.3, strikeouts +5.0, xwOBA −43; pitcher whiff −4.0, xwOBA allowed +39. **Triple-A one year, MLB the next** (513 and 577 pairs) gives smaller hitter shifts (whiff +1.5, strikeouts +3.9, xwOBA −35), as a year of development would.

## 2. What carries

**The method.** Two numbers say whether call-ups keep their order. The observed correlation between the Triple-A and MLB numbers is held down by the small samples on both sides. Dividing it by the square root of the two reliabilities (each sample's n over n plus that level's M) estimates the correlation between the underlying skills. The slope is from a weighted regression of the MLB number on the regressed Triple-A number: 1 means a point of difference between two call-ups in Triple-A is a point of difference in MLB.

![What carries from Triple-A to the majors](figures/2026-aaa-statcast-translation-carry.png)

| Hitters | Observed r | Noise removed (95% interval) | Slope on regressed Triple-A (95% interval) |
|---|---|---|---|
| EV90 | 0.78 | 1.00 (0.93 to 1.05) | 1.00 (0.91 to 1.09) |
| Whiff per swing | 0.78 | 1.03 (0.97 to 1.09) | 1.04 (0.94 to 1.13) |
| Zone contact | 0.68 | 1.05 (0.95 to 1.14) | 1.03 (0.91 to 1.15) |
| Strikeout rate | 0.68 | 1.10 (1.00 to 1.19) | 1.12 (0.99 to 1.26) |
| Chase rate, zone-dependent | 0.75 | 0.94 (0.88 to 1.00) | 0.96 (0.87 to 1.05) |
| Walk rate, zone-dependent | 0.55 | 0.92 (0.79 to 1.04) | 0.75 (0.63 to 0.88) |
| Hard-hit rate | 0.57 | 0.83 (0.72 to 0.93) | 0.93 (0.78 to 1.07) |
| xwOBA | 0.36 | 0.85 (0.58 to 1.11) | 0.84 (0.57 to 1.09) |
| wOBA | 0.13 | 0.55 (0.04 to 1.02) | 0.53 (0.10 to 0.96) |

| Pitchers | Observed r | Noise removed (95% interval) | Slope on regressed Triple-A (95% interval) |
|---|---|---|---|
| Fastball extension | 0.97 | 0.98 (0.97 to 0.99) | 0.99 (0.96 to 1.02) |
| Fastball velocity | 0.96 | 0.98 (0.97 to 0.99) | 1.00 (0.97 to 1.04) |
| Four-seam induced vertical break | 0.94 | 1.12 (1.09 to 1.14) | 1.05 (1.01 to 1.10) |
| Whiff per swing | 0.59 | 1.00 (0.89 to 1.11) | 0.95 (0.81 to 1.12) |
| Strikeout rate | 0.53 | 1.11 (0.95 to 1.26) | 1.10 (0.91 to 1.31) |
| Called strikes plus whiffs, zone-dependent | 0.49 | 1.10 (0.91 to 1.28) | 1.16 (0.93 to 1.39) |
| Walk rate, zone-dependent | 0.42 | 1.38 (1.06 to 1.66) | 0.97 (0.71 to 1.23) |
| xwOBA allowed | 0.12 | 0.77 (0.05 to 1.42) | 0.92 (0.22 to 1.56) |
| Chase rate, zone-dependent | 0.21 | 0.47 (0.25 to 0.69) | 0.42 (0.16 to 0.68) |
| wOBA allowed | 0.08 | not estimable | 0.88 (0.07 to 1.68) |

- **A correlation above 1 is not possible.** Where the noise-removed number is above 1, my noise model overstates the noise and the estimate can't be told from 1. That is clearest for four-seam ride (1.12, with an interval that excludes 1) and pitcher walk rate (1.38): read both as "carries", and trust the observed 0.94 for ride.
- **Hitters: contact quality at the top end, contact and swing-and-miss all carry.** EV90 is the cleanest (observed 0.78 from about 150 batted balls in Triple-A and 100 in MLB). Hard-hit rate carries less than EV90 (0.83, interval below 1), so if I get one batted-ball number from Triple-A I want EV90.
- **Hitter results carry weakly as observed.** A call-up's Triple-A wOBA explains under 2% of the spread in his MLB wOBA (r = 0.13). xwOBA does better (r = 0.36) because it is half the noise: M is 275 plate appearances for Triple-A xwOBA against 578 for wOBA.
- **Pitchers: stuff carries, and so does missing bats.** A pitcher's whiff and strikeout rates carry at about 1 once noise is out, but the observed correlations (0.59 and 0.53) are much lower than for hitters, because a pitcher's rates take about 200 batters to be half signal.
- **The one skill that does not carry is the chases a pitcher gets** (0.47, 0.25 to 0.69). MLB hitters do not chase what Triple-A hitters chase, and section 3's measurement gap sits on this number too. I would not use a Triple-A pitcher's chase rate.
- **Pitcher wOBA allowed has no measurable talent spread among MLB pitchers at these sample sizes,** so the noise-removed number can't be computed. Its observed correlation across the jump is 0.08 with an interval that includes zero.

## 3. Two measurement problems

**Where the plate location is measured.** I flew Statcast's fitted flight for one day of pitches at each level and season back to the listed release point. The depth at which `plate_x` and `plate_z` sit on the fitted flight is the one that brings the miss to zero.

| Level | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| Triple-A | mid-plate | mid-plate | mid-plate | mid-plate |
| MLB | front edge | front edge | front edge | mid-plate |

- **The miss is 0.05 in. at the depth in use and 1.0 in. at the other,** on every one of the eight days (3,416 to 4,781 pitches each; the days are in the saved output).
- **Mid-plate is where the automated zone is judged.** MLB's description of the ABS challenge system says pitch location is measured at the midpoint of the plate. Triple-A called balls and strikes with full ABS or the challenge system in every one of these seasons; MLB added challenges in 2026.
- **So zone, chase and zone-contact rates are like-for-like across levels only in 2026.** The hitter chase shift is −0.1, +1.5 and +1.2 points in 2023–25 and +4.5 in 2026. The pitcher chase shift is −3.1, −1.8 and −2.2 in 2023–25 and +0.6 in 2026. MLB's own league chase rate reads 28.5, 28.4, 28.1 and then 30.3 while Triple-A's falls from 29.3 to 27.5.
- **My read:** a call-up hitter chases about 4.5 points more in MLB on the one season measured the same way (91 pairs, standard error 0.4), not the 1.9 in the pooled table. One season is one season; I would re-fit this after 2027.
- **Walks and called strikes carry the zone too.** Triple-A walk rates run 10.8% to 11.9% against 7.9% to 8.6% in MLB. A Triple-A walk rate is a number about the Triple-A zone and Triple-A pitchers as much as the hitter, and its slope into MLB is the lowest of the hitter skills (0.75).

**Park and league.** A park's effect is the rate in the club's home games minus the rate in the same club's road games (both teams counted, 2023–26 pooled), multiplied by (K − 1) / K because a club's road games are spread over the other K − 1 parks of its league, and centered within the league. The two Triple-A leagues never play each other in the regular season, so the gap between them comes from players who appeared in both.

| Pacific Coast League minus International League, same players | Gap | Players in both |
|---|---|---|
| wOBA | +22 points | 312 |
| xwOBA | +9 points | 312 |
| Strikeout rate | −2.0 points | 313 |
| Whiff per swing | −2.1 points | 394 |
| Four-seam induced vertical break | −1.2 in. | 419 |
| Fastball velocity | +0.2 mph | 523 |
| Average exit velocity | 0.0 mph | 279 |

- **The same four-seamer has 1.2 in. less ride in the Pacific Coast League.** The largest park effects are Albuquerque (−2.5 in.), Salt Lake's new park (−2.2) and Reno (−2.0); the thin air at altitude gives the ball less to push against. A scout comparing ride between an El Paso and a Durham pitcher needs this correction before anything else.
- **wOBA by park runs from −27 points (Toledo) to +47 (Reno);** the spread across parks is 21 points, about the size of the talent spread among Triple-A hitters (23 points). xwOBA's park spread is 8 points.
- **Whiffs and strikeouts run lower in the Pacific Coast League** (Reno −3.3 whiff points, Durham +4.0), which fits less movement at altitude.
- **Exit velocity does not depend on the league** (0.0 mph), and its park effects are small (spread 0.5 mph), which is one more reason EV90 is the number to carry.

## 4. How far to regress a Triple-A number

**The method.** Across Triple-A player-seasons, the squared distance of a player's number from the season mean should equal the talent variance plus a noise term divided by his sample. Fitting that line gives the talent spread and M, the sample at which the number is half signal. The regressed number keeps n / (n + M) of the distance from the Triple-A mean.

| Hitters (Triple-A) | M | Sample counted | Talent spread (SD) |
|---|---|---|---|
| EV90 | 32 | batted balls | 2.4 mph |
| Hard-hit rate | 57 | batted balls | 7.0 points |
| Strikeout rate | 81 | plate appearances | 5.3 points |
| Whiff per swing | 83 | swings | 5.5 points |
| Chase rate | 85 | pitches out of the zone | 5.3 points |
| Zone contact | 92 | swings in the zone | 4.3 points |
| Walk rate | 122 | plate appearances | 2.8 points |
| xwOBA | 275 | plate appearances | 23 points |
| wOBA | 578 | plate appearances | 23 points |

| Pitchers (Triple-A) | M | Sample counted | Talent spread (SD) |
|---|---|---|---|
| Fastball extension | under 1 | games | 0.40 ft |
| Fastball velocity | under 1 | games | 2.3 mph |
| Four-seam induced vertical break | 2 | games | 2.4 in. |
| Whiff per swing | 199 | swings | 3.9 points |
| Strikeout rate | 212 | batters faced | 3.7 points |
| Walk rate | 224 | batters faced | 2.6 points |
| Chase rate | 489 | pitches out of the zone | 2.4 points |
| Called strikes plus whiffs | 797 | pitches | 1.9 points |
| xwOBA allowed | 1,292 | batters faced | 12 points |
| wOBA allowed | 10,772 | batters faced | 6 points |

- **A month of Triple-A is enough for a hitter's EV90 and not for his wOBA.** After 100 plate appearances (about 65 batted balls) EV90 is two-thirds signal; wOBA is 15% signal.
- **A pitcher's stuff is known in one outing; his results are not known in a season.** No Triple-A season is long enough to say much about a pitcher's wOBA allowed (M of 10,772 batters); even xwOBA allowed needs about 1,300.
- **These constants are fit on Triple-A,** not borrowed from my MLB Reliability Atlas, because the spread of talent in Triple-A is its own.

## 5. Who gets called up

Triple-A players with 100 or more plate appearances (batters faced) before any call-up, split by whether they reached MLB later that season. The numbers are park-corrected and not regressed.

| Hitters | Called up (585) | Stayed down (1,127) | Gap in talent SDs |
|---|---|---|---|
| wOBA | .374 | .344 | +1.3 |
| xwOBA | .327 | .303 | +1.0 |
| Hard-hit rate | 39.0% | 35.0% | +0.6 |
| EV90 | 103.8 mph | 102.7 mph | +0.5 |
| Strikeout rate | 21.7% | 22.8% | −0.2 |
| Whiff per swing | 23.9% | 24.9% | −0.2 |
| Age | 26.4 | 26.9 | |

| Pitchers | Called up (542) | Stayed down (1,282) | Gap in talent SDs |
|---|---|---|---|
| Strikeout rate | 24.3% | 21.4% | +0.8 |
| Called strikes plus whiffs | 27.7% | 26.2% | +0.8 |
| Walk rate | 10.0% | 11.6% | −0.6 |
| Whiff per swing | 25.4% | 23.8% | +0.4 |
| Fastball velocity | 93.5 mph | 93.0 mph | +0.2 |
| xwOBA allowed | .299 | .319 | |
| wOBA allowed | .337 | .365 | |

- **Clubs call up results.** Hitters who were promoted had been 30 points of wOBA better, the largest gap in the table and the number that carries least. Pitchers were promoted on strikeouts and walks far more than on velocity (0.8 and 0.6 talent SDs against 0.2).
- **This is the survivor problem for everything above.** The pairs are players a club chose, on numbers that were partly luck. Regressing the Triple-A side takes out the luck I can model; it does not take out what the club knew and I don't (health, defense, the roster). A translation for a player who was not called up would be less kind than these.
- **The gaps for pitcher wOBA and xwOBA have no talent-SD column** because the talent spread is so small that the ratio is not meaningful.

## 6. Does a Statcast line forecast a call-up better than the stat line?

**The method.** Each forecast is a weighted regression fit on the 2023–24 call-ups (146 hitters, 153 pitchers) and scored on the 2025–26 call-ups (169 hitters, 153 pitchers), with every Triple-A input regressed first. Error is the root mean squared error in points, weighted by the MLB sample. The comparison that matters is against the regressed stat line; its interval is from 1,000 bootstrap draws of the scored players with the fitted forecasts held fixed.
- **MLB average:** every call-up gets the MLB mean of 2023–24.
- **Average call-up:** every call-up gets the 2023–24 call-ups' mean.
- **Raw Triple-A number times one factor:** the classic translation, with the factor fit on 2023–24 (0.76 for hitter wOBA to MLB xwOBA, 1.25 for hitter strikeout rate).
- **Stat line:** Triple-A wOBA, strikeout rate and walk rate.
- **xwOBA line:** the same with xwOBA in place of wOBA.
- **Statcast skills:** EV90, hard-hit rate, chase, zone contact and whiff for hitters; fastball velocity, ride, extension, whiff and called strikes plus whiffs for pitchers.

![Forecasting a call-up's MLB line from Triple-A](figures/2026-aaa-statcast-translation-forecast.png)

**Hitters (169 call-ups scored, about 150 MLB plate appearances each)**

| Forecast | MLB xwOBA | MLB strikeout rate | MLB whiff per swing |
|---|---|---|---|
| MLB average | 38.5 | 7.2 | 6.3 |
| Average call-up | 34.3 | 6.9 | 6.1 |
| Raw Triple-A number times one factor | 41.2 | 5.7 | |
| Stat line, regressed | 33.8 | 5.0 | 4.2 |
| xwOBA line, regressed | 31.9 | 5.0 | 4.1 |
| Statcast skills, regressed | 32.6 | 5.3 | 3.8 |
| Stat line plus Statcast skills | 33.4 | 5.0 | 3.7 |
| Sampling noise alone | | 3.5 | 2.6 |

**Pitchers (153 call-ups scored, about 150 MLB batters faced each)**

| Forecast | MLB xwOBA allowed | MLB strikeout rate | MLB whiff per swing |
|---|---|---|---|
| MLB average | 35.9 | 5.2 | 4.7 |
| Average call-up | 36.4 | 5.0 | 4.4 |
| Raw Triple-A number times one factor | 53.7 | 5.0 | |
| Stat line, regressed | 34.9 | 4.3 | 3.7 |
| xwOBA line, regressed | 34.7 | 4.3 | 3.7 |
| Statcast skills, regressed | 35.5 | 4.5 | 3.5 |
| Stat line plus Statcast skills | 35.3 | 4.4 | 3.5 |
| Sampling noise alone | | 3.4 | 2.5 |

- **Hitter xwOBA: the xwOBA line beats the stat line** by 1.8 points (−3.1 to −0.7; none of 1,000 bootstrap draws went the other way, so p < 0.002). The skills alone are 1.2 points better with an interval that includes zero (−3.1 to +0.4).
- **Hitter whiffs: the skills add to the stat line.** Stat line plus skills is 0.49 points better (−0.88 to −0.12, p = 0.01); the skills alone are 0.46 better with an interval that just includes zero (−0.99 to +0.04).
- **Hitter strikeouts: Triple-A strikeout rate already has it.** No Statcast line changes the error by more than a quarter of a point, and a perfect forecast would still miss by 3.5 at these sample sizes.
- **Pitchers: nothing beats the stat line.** The nine pitcher gaps run from −0.15 to +0.67 points and every interval includes zero. The skills are closest on whiffs (3.51 against 3.66; −0.39 to +0.10).
- **Pitcher xwOBA allowed is not forecastable here.** The best Triple-A line misses by 34.7 points and calling everyone the MLB average misses by 35.9; the stat line's edge over the MLB average has an interval of −3.2 to +1.3 points.
- **Eighteen comparisons, one evidence standard.** I compared three Statcast lines with the stat line on three targets for two roles. With the Benjamini-Hochberg correction across the 18, the hitter xwOBA result holds (q below 0.01), the hitter whiff result is borderline (q = 0.09), and the other 16 are not detected (q of 0.43 or higher).
- **The classic translation fails for the reason section 4 gives.** An unregressed Triple-A wOBA is 15% to 30% signal at call-up sample sizes; multiplying noise by 0.76 leaves noise. For pitchers the raw version misses by 53.7 points.
- **What a club does with this:** regress first; read a hitter's Triple-A xwOBA in place of his wOBA; expect about 5 more strikeout points and 2.4 more whiff points than his regressed Triple-A line; and for a pitcher, trust the radar and the strikeout rate and do not expect any Triple-A number to say what his contact results will be in his first 150 batters.

**The 2026 hitters this points at.** Triple-A hitters with 200 or more plate appearances in 2026 before any call-up and fewer than 50 in MLB, ranked by the MLB xwOBA the xwOBA line expects (re-fit on all 315 call-up pairs). The average call-up's MLB xwOBA is .298. I list no pitchers: section 6 gives me no forecast of a pitcher's contact results worth ranking on.

| Hitter | Age | Triple-A PA | Triple-A xwOBA | Triple-A EV90 | Triple-A K% | Expected MLB xwOBA | Expected MLB K% |
|---|---|---|---|---|---|---|---|
| James Tibbs III | 24 | 643 | .368 | 105.0 | 24.9 | .329 | 31.3 |
| Michael Toglia | 28 | 402 | .378 | 105.5 | 25.4 | .326 | 30.8 |
| Bligh Madris | 30 | 378 | .379 | 105.0 | 21.9 | .326 | 26.6 |
| BJ Murray Jr. | 26 | 516 | .364 | 103.5 | 20.9 | .320 | 26.9 |
| Luke Adams | 22 | 279 | .380 | 105.2 | 13.8 | .319 | 21.3 |
| Cooper Ingle | 24 | 221 | .373 | 102.9 | 21.9 | .318 | 27.4 |
| Yohandy Morales | 25 | 455 | .366 | 106.5 | 23.6 | .317 | 29.3 |
| Emmanuel Rodriguez | 23 | 220 | .365 | 109.6 | 25.6 | .316 | 29.4 |
| Collin Price | 27 | 200 | .379 | 104.8 | 26.0 | .316 | 29.1 |
| Marco Luciano | 25 | 376 | .359 | 106.2 | 23.2 | .315 | 28.9 |

- **Read the list as a filter, not a ranking of prospects.** The forecast's error is 32 points of xwOBA on a call-up's first partial season, so the ten are not separable from each other. It has no age, position or defense in it, and Triple-A numbers are park-corrected.
- **Ages are Savant's season ages.** Some of the ten had a short MLB stint in 2026 (under 50 plate appearances); the Triple-A numbers are from before it.

## Method notes and limits
- **Flags:** a swing is a swinging strike, a foul, a foul tip or a ball in play; bunts are left out; a whiff is a swinging strike (blocked or not). The zone is Statcast's `zone` 1–9. xwOBA uses Statcast's value on contact and the event's wOBA value otherwise.
- **A plate appearance** is any pitch with a final event other than a truncated one.
- **Park correction for EV90** uses the park's effect on average exit velocity.
- **One hitter can be two pairs** (two seasons); the bootstrap draws whole players.
- **Same-season pairs mix development into the shift:** a hitter's MLB sample comes after his Triple-A sample, and he may have improved. That works against the drops in section 1, so they are, if anything, understated as pure level effects.
- **MLB rehab assignments** are in the every-pair rows and mostly out of the call-up rows, which need 100 Triple-A plate appearances before the first MLB game of the season.
- **Triple-A's two halves of 2023–24** (full ABS and challenge games) are pooled. I did not split them.
- **Sources for the rule history:** MLB.com on the 2026 ABS challenge system (zone 17 in. wide, top at 53.5% and bottom at 27% of a batter's height, location measured at the midpoint of the plate); Baseball America on the 2023 and 2024 Triple-A formats. Read 2026-12-20.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Outfield defense](2026-outfield-defense.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Which Triple-A Statcast skills carry to the majors (2023–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-aaa-statcast-translation.md</sub>
<!-- /portfolio:footer -->
