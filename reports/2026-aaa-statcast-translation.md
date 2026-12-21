<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Outfield defense](2026-outfield-defense.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>
<!-- /portfolio:header -->

# Which Triple-A Statcast skills carry to the majors (2023–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Pro%20scouting%20and%20player%20valuation-6b6b6b" alt="for: Pro scouting and player valuation"> <img src="https://img.shields.io/badge/method-regression%20to%20the%20mean-b4532a" alt="method: regression to the mean"> <img src="https://img.shields.io/badge/method-park%20effects-b4532a" alt="method: park effects"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"></p>

**At a glance**

- **The question:** Which Triple-A Statcast numbers carry to the majors, and how far should they be discounted?
- **The answer:** A hitter's swing skills and top-end contact carry at about 0.9 with noise out (whiff 0.94, EV90 0.91); his xwOBA at 0.66 and wOBA at 0.36. The same hitter whiffs 2.4 points more and strikes out 5.2 points more in MLB, and hitters sent back return to their old rates, so that is the level; the 1.0 mph EV90 drop is mostly a hot stretch ending. Scored on 2025-26 call-ups, Triple-A xwOBA forecasts a hitter's MLB xwOBA better than Triple-A wOBA (error 31.9 against 33.7 points; borderline after correcting for 18 comparisons). For pitchers no Statcast line beats the stat line.
- **For a club:** How to read an upper-minors Statcast line for a call-up, a trade target or a minor-league free agent: which numbers to trust, how far to regress them, and what to take off.
<!-- /portfolio:glance -->

**League study from Baseball Savant's public pitch-level data at two levels.**
- **Scope:** every regular-season pitch in Triple-A and MLB, 2023–26: 2,709,811 Triple-A pitches (8,911 games) and 2,861,903 MLB pitches (9,718 games). I start in 2023 because that is the first season Savant's Triple-A file covers every park: 2,224 of the season's games have pitches.
- **A call-up pair:** a player's Triple-A pitches before his first MLB game of a season, against all of his MLB pitches that season. 315 hitter pairs (284 hitters) and 306 pitcher pairs (286 pitchers) have at least 100 plate appearances (batters faced) in Triple-A before the call-up and 50 in MLB after it.
- **Out of sample:** every forecast is fit on the 2023–24 call-ups and scored on the 2025–26 call-ups, and uses nothing from Triple-A after the call-up.
- **Park and league:** every number is corrected for the parks it was measured in, and Triple-A numbers for the gap between the Pacific Coast League and the International League.
- **Not in scope:** bat speed and swing length. The columns exist in Savant's Triple-A file and are empty for all 2,709,811 pitches.

*Written 2026-12-20, revised the same night after a separate review pass (section 8 lists what it changed); Dylan Fanelli. Data: Baseball Savant Statcast Search and Minors Search (Triple-A) pitch-detail CSVs, one request per day, pulled 2026-12-21 UTC (URL patterns, days and pitch counts in [`market/savant/minors/manifest.json`](../market/savant/minors/manifest.json)); player names for section 7 from the MLB Stats API. Code: `baseball/ingest/savant_minors.py`, `baseball/evaluation/aaa_translation.py` (`uv run python -m baseball.evaluation.aaa_translation`). Saved output: [`aaa-statcast-translation-2026.json`](outputs/aaa-statcast-translation-2026.json). The revised version has not been reviewed again.*

## Answer
- **A hitter's skills carry at about 0.9; his results carry at 0.4 to 0.7.** With sampling noise taken out, a call-up's Triple-A whiff rate, EV90, strikeout rate, zone contact and chase rate correlate with his MLB numbers at 0.89 to 0.94 (whiff 0.94, 95% interval 0.88 to 0.99; EV90 0.91, 0.84 to 0.96). xwOBA carries at 0.66 (0.44 to 0.86) and wOBA at 0.36 (0.03 to 0.66).
- **A pitcher's stuff carries nearly whole, his strikeouts at about 0.8, his contact results at 0.3 to 0.4.** Fastball velocity, extension and four-seam ride: 0.97, 0.98 and 0.95. Strikeout rate 0.84 and whiff rate 0.83. xwOBA allowed 0.39 (0.11 to 0.65).
- **The swing-and-miss shifts are the level.** The same hitter whiffs 2.4 points more in MLB (1.9 to 2.9) and strikes out 5.2 points more (4.6 to 5.7); hitters sent back to Triple-A return to their old whiff and strikeout rates (changes of 0.0 and +0.2 points), so those shifts are not a hot stretch ending. Pitchers lose 3.9 whiff points and 4.2 strikeout points.
- **The EV90 shift is not the level, or not mostly.** A call-up's EV90 is 1.0 mph lower in MLB, but the hitters sent back show the same 1.0 mph drop in Triple-A, and 0.2 of it is the smaller sample. Clubs call hitters up while they are hitting the ball hard. I would read a Triple-A EV90 as carrying its order (0.91) and take little or nothing off it for the level.
- **For hitters, Triple-A xwOBA forecasts MLB xwOBA better than Triple-A wOBA, and the evidence is borderline.** Error 31.9 points against 33.7 (gap −1.8, 95% interval −3.5 to −0.5, p = 0.006, with the fit's own uncertainty counted). It holds in both scored seasons (−1.4 and −2.2). It is one of 18 comparisons, and after correcting for that it does not clear the bar (q = 0.11).
- **For pitchers, no Statcast line beats the stat line,** and no Triple-A line forecasts a call-up's xwOBA allowed better than calling him average (34.8 points against 35.9; the gap's interval includes zero).
- **Raw Triple-A wOBA times a factor is worse than calling every hitter the average call-up:** 41.2 points of error against 34.4. The same wOBA regressed for its sample scores 33.7.
- **Two measurement problems sit under any cross-level number.** Statcast measures where a pitch crosses the plate at mid-plate in Triple-A (all four seasons) and at the front edge in MLB through 2025. And the Pacific Coast League takes 1.2 in. off four-seam ride for the same pitchers.
- **What I can't say:** call-ups are chosen, partly on the numbers studied here (section 5), and the pairs need 50 MLB plate appearances, which keeps the call-ups who lasted. With no MLB floor the hitter strikeout shift is 5.8 points, not 5.2. Pacific Coast League pitchers lose more in MLB than International League pitchers even after my correction (section 3). The forecasts cover a call-up's first partial season (about 150 plate appearances).

## 1. What moves, and by how much

**The method.** For each call-up pair I take MLB minus Triple-A for the same player in the same season, and average across pairs with each pair weighted by the harmonic mean of its two samples. Intervals are from 1,000 bootstrap draws of whole players. The last column regresses the Triple-A number toward the Triple-A season mean first (section 4 has the constants).

**Hitters (315 call-up pairs)**

| Measure | Triple-A, before the call-up | MLB, after it | Shift (95% interval) | Shift after regressing Triple-A |
|---|---|---|---|---|
| EV90 (mph) | 104.5 | 103.5 | −1.0 (−1.2 to −0.8) | −0.8 |
| Hard-hit rate (%) | 41.3 | 37.8 | −3.5 (−4.3 to −2.6) | −2.2 |
| Zone contact (%) | 85.4 | 83.0 | −2.4 (−2.9 to −2.0) | −2.2 |
| Whiff per swing (%) | 23.3 | 25.7 | +2.4 (+1.9 to +2.9) | +2.2 |
| Strikeout rate (%) | 20.8 | 26.0 | +5.2 (+4.6 to +5.7) | +4.8 |
| xwOBA | .341 | .298 | −43 points (−48 to −38) | −29 |
| wOBA | .389 | .309 | −80 points (−86 to −74) | −57 |
| Chase rate (%), zone-dependent | 27.4 | 29.3 | +1.9 (+1.4 to +2.4) | +1.8 |
| Walk rate (%), zone-dependent | 12.1 | 7.8 | −4.3 (−4.7 to −3.9) | −3.9 |

**Pitchers (306 call-up pairs; 304 with a fastball in three games at each level, 289 with a four-seamer)**

| Measure | Triple-A, before the call-up | MLB, after it | Shift (95% interval) | Shift after regressing Triple-A |
|---|---|---|---|---|
| Fastball velocity (mph) | 93.6 | 93.9 | +0.29 (+0.21 to +0.36) | +0.29 |
| Four-seam induced vertical break (in.) | 14.7 | 14.9 | +0.26 (+0.15 to +0.37) | +0.27 |
| Fastball extension (ft) | 6.35 | 6.44 | +0.09 (+0.08 to +0.10) | +0.09 |
| Whiff per swing (%) | 25.8 | 21.9 | −3.9 (−4.4 to −3.4) | −3.5 |
| Strikeout rate (%) | 25.1 | 20.9 | −4.2 (−4.8 to −3.6) | −3.3 |
| xwOBA allowed | .296 | .324 | +29 points (+23 to +34) | +20 |
| wOBA allowed | .333 | .338 | +5 points (−3 to +12) | −9 |
| Called strikes plus whiffs (%), zone-dependent | 28.1 | 26.6 | −1.5 (−1.8 to −1.2) | −1.0 |
| Chase rate (%), zone-dependent | 29.4 | 27.7 | −1.7 (−2.2 to −1.2) | −1.3 |
| Walk rate (%), zone-dependent | 9.7 | 8.6 | −1.1 (−1.5 to −0.8) | −1.6 |

- **Fastball** is four-seamers and sinkers together. Velocity, ride and extension count games as their sample, not pitches.
- **Pitcher wOBA allowed looks flat across the jump (+5 points, interval −3 to +12), and xwOBA allowed rises 29.** Triple-A hitters get more out of the same contact: the league's wOBA runs 40 to 45 points over its xwOBA, against under 10 in MLB. xwOBA allowed is the fairer read of what the jump costs a pitcher.
- **A pitcher's velocity, ride and extension read slightly higher in MLB.** I can't separate a real change from a difference between the two levels' tracking or between spring and summer. For scouting, read a Triple-A radar number as is.

**Three checks on these shifts**

| Check | Hitter K% | Hitter whiff | Hitter EV90 | Hitter xwOBA | Pitcher K% | Pitcher xwOBA allowed |
|---|---|---|---|---|---|---|
| Call-up pairs, 50 MLB PA (the tables above) | +5.2 | +2.4 | −1.0 | −43 | −4.2 | +29 |
| Any MLB sample (585 hitters, 542 pitchers) | +5.8 | +2.8 | −1.2 | −47 | −4.5 | +32 |
| 150 MLB PA (117 hitters, 112 pitchers) | +4.6 | +1.9 | −1.0 | −40 | −4.1 | +30 |
| Every same-season pair, either order (643, 778) | +5.0 | +2.3 | −0.6 | −43 | −4.4 | +39 |
| Triple-A one year, MLB the next (513, 577) | +3.9 | +1.5 | −0.4 | −35 | −3.4 | +27 |

- **The MLB floor is a second selection.** Only 315 of the 585 called-up hitters with 100 Triple-A plate appearances reached 50 in MLB. A hitter who struggles is sent back sooner, so a higher floor keeps the ones who did better: the strikeout shift runs from +5.8 with no floor to +4.6 at 150.
- **Every-pair is not the same picture for two numbers:** EV90 (−0.6, interval −0.7 to −0.5, against −1.0) and pitcher xwOBA allowed (+39 against +29). Every-pair includes players sent down and rehab stints, whose Triple-A samples come after their MLB ones.
- **By season,** hitter whiff is steady (+2.5, +2.2, +2.6, +2.2 for 2023 to 2026) and pitcher whiff nearly so (−5.0, −3.6, −3.6, −3.2). Hitter strikeout rate is not: +5.9, +5.6, +5.5 and then +4.0 in 2026. Hard-hit rate moves around (−4.1, −2.9, −1.9, −4.5). The zone-dependent rows are covered in section 3.

**How much of a shift is a hot stretch ending?** Call-ups who went back to Triple-A the same season, with 100 plate appearances before the call-up and 50 after the return (258 hitters, 223 pitchers). Both sides are Triple-A, so the level is held fixed.

| Hitters sent back | Triple-A after minus before (standard error) | What the regression step expected |
|---|---|---|
| Whiff per swing | 0.0 points (0.3) | +0.1 |
| Strikeout rate | +0.2 points (0.3) | +0.2 |
| Zone contact | 0.0 points (0.2) | −0.2 |
| EV90 | −1.0 mph (0.1) | −0.1 |
| Hard-hit rate | −2.9 points (0.5) | −0.8 |
| xwOBA | −12 points (3) | −10 |
| wOBA | −16 points (4) | −16 |

- **Whiff, strikeout and zone-contact shifts are the level.** These hitters come back to the same Triple-A rates they left with, so the +2.4 and +5.2 in MLB are not luck running out.
- **EV90 and hard-hit rate are not.** The same hitters hit the ball 1.0 mph softer at the top end after returning than before leaving, the size of the whole MLB shift. Cutting each hitter's Triple-A batted balls to his MLB count lowers EV90 by 0.19 mph on average (229 pairs), so sample size is a fifth of it. The rest fits hitters being promoted during their best contact stretch, which my regression step does not capture (it expected −0.1). This group was sent back, so it is a chosen group too; I read it as a reason not to take 1.0 mph off a Triple-A EV90 for the level.
- **xwOBA:** the regression step and the returned hitters agree that 10 to 14 of the 43 points are the hot stretch. That leaves about 29 points as the level, on a model I can only check on the hitters who were sent back.
- **Pitchers sent back** show little change in strikeouts (−0.7 points, standard error 0.4) or xwOBA allowed (+1 point, 3), and 0.36 in. less ride (0.06), which the regression step does not expect. The pre-call-up sample is spring and the return is late summer, so I read that as season, not the pitcher.

## 2. What carries

**The method.** The observed correlation between the Triple-A and MLB numbers is held down by the small samples on both sides. Dividing it by the square root of the two reliabilities (each sample's n over n plus that level's M, from section 4) estimates the correlation between the underlying skills. The slope is from a weighted regression of the MLB number on the regressed Triple-A number: 1 means a point of difference between two call-ups in Triple-A is a point of difference in MLB.

![What carries from Triple-A to the majors](figures/2026-aaa-statcast-translation-carry.png)

| Hitters | Observed r | Noise removed (95% interval) | Slope on regressed Triple-A (95% interval) |
|---|---|---|---|
| Whiff per swing | 0.78 | 0.94 (0.88 to 0.99) | 0.99 (0.90 to 1.08) |
| Walk rate, zone-dependent | 0.55 | 0.93 (0.80 to 1.05) | 0.77 (0.64 to 0.89) |
| EV90 | 0.78 | 0.91 (0.84 to 0.96) | 0.92 (0.84 to 1.00) |
| Strikeout rate | 0.68 | 0.91 (0.82 to 0.98) | 1.04 (0.92 to 1.17) |
| Zone contact | 0.68 | 0.90 (0.82 to 0.98) | 0.96 (0.85 to 1.06) |
| Chase rate, zone-dependent | 0.75 | 0.89 (0.83 to 0.95) | 0.93 (0.84 to 1.02) |
| Hard-hit rate | 0.57 | 0.79 (0.69 to 0.89) | 0.86 (0.72 to 0.99) |
| xwOBA | 0.36 | 0.66 (0.44 to 0.86) | 0.70 (0.47 to 0.92) |
| wOBA | 0.13 | 0.36 (0.03 to 0.66) | 0.44 (0.08 to 0.77) |

| Pitchers | Observed r | Noise removed (95% interval) | Slope on regressed Triple-A (95% interval) |
|---|---|---|---|
| Fastball extension | 0.97 | 0.98 (0.97 to 0.98) | 0.98 (0.95 to 1.00) |
| Fastball velocity | 0.96 | 0.97 (0.95 to 0.98) | 0.97 (0.94 to 1.00) |
| Four-seam induced vertical break | 0.94 | 0.95 (0.93 to 0.97) | 0.95 (0.91 to 0.99) |
| Strikeout rate | 0.54 | 0.84 (0.73 to 0.96) | 0.79 (0.65 to 0.93) |
| Whiff per swing | 0.59 | 0.83 (0.74 to 0.92) | 0.82 (0.70 to 0.95) |
| Walk rate, zone-dependent | 0.42 | 0.79 (0.60 to 0.96) | 0.72 (0.52 to 0.91) |
| Called strikes plus whiffs, zone-dependent | 0.49 | 0.79 (0.65 to 0.91) | 0.83 (0.66 to 0.99) |
| Chase rate, zone-dependent | 0.21 | 0.39 (0.19 to 0.58) | 0.36 (0.16 to 0.57) |
| xwOBA allowed | 0.15 | 0.39 (0.11 to 0.65) | 0.47 (0.15 to 0.81) |
| wOBA allowed | 0.09 | 0.32 (−0.04 to 0.62) | 0.34 (0.00 to 0.64) |

- **The intervals are too narrow.** They redraw the players and hold M fixed, so the uncertainty in M is not in them. Treat a noise-removed 0.91 as "about 0.9".
- **Hitters: the swing skills and top-end contact carry at about 0.9, and a point is a point.** The slopes for whiff, strikeout rate, zone contact and chase all include 1. A hitter with 5 more whiff points than another call-up in Triple-A (regressed) has about 5 more in MLB, on top of the shift everyone takes.
- **Part of the gap between 0.9 and 1 is time.** The Triple-A sample is spring and the MLB sample is summer, and M comes from halves of the same months, so a skill that drifts within a season reads as less than a full carry.
- **Hard-hit rate carries less than EV90** (0.79 against 0.91). If I get one batted-ball number from Triple-A I want EV90.
- **Hitter results carry weakly.** A call-up's Triple-A wOBA explains under 2% of the spread in his MLB wOBA as observed (r = 0.13) and about 13% with the noise out. xwOBA does better at both (0.36 and 0.66).
- **Pitchers: stuff carries whole, missing bats at about 0.8 with a slope of 0.8.** A pitcher who strikes out 5 more points than another call-up in Triple-A keeps about 4 of them. Unlike hitters, there is a shrink as well as a shift.
- **The chases a pitcher gets do not carry** (0.39), and neither do his contact results (0.39 for xwOBA allowed; the interval for wOBA allowed includes zero). I would not use a Triple-A pitcher's chase rate.

## 3. Two measurement problems

**Where the plate location is measured.** I flew Statcast's fitted flight for one day of pitches at each level and season back to the listed release point. The depth at which `plate_x` and `plate_z` sit on the fitted flight is the one that brings the miss to zero.

| Level | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| Triple-A | mid-plate | mid-plate | mid-plate | mid-plate |
| MLB | front edge | front edge | front edge | mid-plate |

- **The miss is 0.05 in. at the depth in use and 1.0 in. at the other,** on every one of the eight days (3,416 to 4,781 pitches each; the days are in the saved output).
- **Mid-plate is where the automated zone is judged.** MLB's description of the ABS challenge system says pitch location is measured at the midpoint of the plate. Triple-A called balls and strikes with full ABS or the challenge system in every one of these seasons; MLB added challenges in 2026.
- **So in 2023–25 the two levels' zone, chase and zone-contact rates are measured 8.5 in. apart.** The hitter chase shift is −0.2, +1.5 and +1.3 points in 2023–25 and +4.5 in 2026 (91 pairs, standard error 0.4). The pitcher chase shift is −3.1, −1.8 and −2.1 and then +0.6. MLB's league chase rate reads 28.5, 28.4, 28.1 and then 30.3 while Triple-A's falls from 29.3 to 27.5.
- **I can't separate the measurement from the rule.** 2026 is the first season measured the same way at both levels, and also the first with challenges in MLB, which could change what hitters swing at. One season, two changes. I would not quote a chase translation until 2027 is in.
- **Walks and called strikes carry the zone too.** Triple-A walk rates run 10.8% to 11.9% against 7.9% to 8.6% in MLB, and the hitter walk-rate slope into MLB is the lowest of the hitter skills (0.77).

**Park and league.** A park's effect is the rate in the club's home games minus the rate in the same club's road games (both teams counted, 2023–26 pooled), multiplied by (K − 1) / K because a club's road games are spread over the other K − 1 parks of its league, and centered within the league. The two Triple-A leagues never play each other in the regular season, so the gap between them comes from players who appeared in both, hitters for a hitter's numbers and pitchers for a pitcher's.

| Pacific Coast League minus International League, same players | From hitters who moved | From pitchers who moved |
|---|---|---|
| wOBA | +22 points (312 hitters) | +11 points (440 pitchers) |
| xwOBA | +9 points | −3 points |
| Strikeout rate | −2.0 points | −0.7 points |
| Whiff per swing | −2.1 points (394) | −1.4 points (530) |
| Four-seam induced vertical break | | −1.2 in. (419) |
| Fastball velocity | | +0.2 mph (523) |
| Average exit velocity | 0.0 mph (279) | |

- **The same four-seamer has 1.2 in. less ride in the Pacific Coast League.** The largest park effects are Albuquerque (−2.4 in.), Salt Lake's new park (−2.2) and Reno (−2.0), three of the league's high-altitude parks. A scout comparing ride between a Pacific Coast League and an International League pitcher needs this correction before anything else.
- **Hitters and pitchers who move disagree on the size of the league gap** (22 points of wOBA against 11). A hitter who moves changes parks and the pitchers he faces; a pitcher changes parks and the hitters. I use each role's own movers.
- **The correction works for hitters and not fully for pitchers.** After it, hitters from the two leagues take the same shift into MLB (xwOBA −43 and −43; strikeouts +5.5 and +4.9, standard errors 0.5 and 0.4). Pitchers do not: Pacific Coast League pitchers' xwOBA allowed rises 38 points (standard error 4) against 24 (3) for International League pitchers, and their strikeout rate falls 5.1 points against 3.8. The pooled pitcher rows in section 1 average two different numbers, and I do not know whether the rest is the league or the pitchers clubs keep there.
- **wOBA by park runs from −27 points (Toledo) to +47 (Reno);** the spread across parks is 21 points, close to the talent spread among Triple-A hitters (26). xwOBA's park spread is 8 points.
- **Exit velocity does not depend on the league** (0.0 mph for the same hitters), and its park effects are small (spread 0.5 mph).

## 4. How far to regress a Triple-A number

**The method.** I deal each player-season's games alternately into two halves. The halves share the player's talent and nothing else, so their covariance is the talent variance and the squared difference between them is noise. M is the sample at which a number is half signal; the regressed number keeps n / (n + M) of the distance from the Triple-A season mean.

| Hitters (Triple-A) | M | Sample counted | Talent spread (SD) | Correlation of the two halves |
|---|---|---|---|---|
| EV90 | 18 | batted balls | 2.5 mph | 0.80 |
| Hard-hit rate | 41 | batted balls | 7.3 points | 0.64 |
| Strikeout rate | 57 | plate appearances | 5.6 points | 0.65 |
| Whiff per swing | 62 | swings | 5.7 points | 0.75 |
| Chase rate | 67 | pitches out of the zone | 5.4 points | 0.76 |
| Zone contact | 67 | swings in the zone | 4.5 points | 0.65 |
| Walk rate | 128 | plate appearances | 2.8 points | 0.46 |
| xwOBA | 184 | plate appearances | 26 points | 0.37 |
| wOBA | 386 | plate appearances | 26 points | 0.22 |

| Pitchers (Triple-A) | M | Sample counted | Talent spread (SD) | Correlation of the two halves |
|---|---|---|---|---|
| Fastball extension | under 1 | games | 0.40 ft | 0.99 |
| Fastball velocity | under 1 | games | 2.3 mph | 0.99 |
| Four-seam induced vertical break | under 1 | games | 2.6 in. | 0.98 |
| Strikeout rate | 86 | batters faced | 4.6 points | 0.48 |
| Walk rate | 101 | batters faced | 3.2 points | 0.44 |
| Whiff per swing | 118 | swings | 4.3 points | 0.54 |
| xwOBA allowed | 232 | batters faced | 23 points | 0.25 |
| Chase rate | 277 | pitches out of the zone | 2.8 points | 0.37 |
| wOBA allowed | 359 | batters faced | 27 points | 0.18 |
| Called strikes plus whiffs | 367 | pitches | 2.3 points | 0.45 |

- **A month of Triple-A is enough for a hitter's EV90 and not for his wOBA.** After 100 plate appearances (about 65 batted balls) EV90 is 78% signal; xwOBA is 35% and wOBA 21%.
- **A pitcher's stuff is known in one outing.** His strikeout rate is half signal after about 85 batters and his xwOBA allowed after about 230.
- **These constants are within a season.** They say how well half a season predicts the other half, and they are fit on Triple-A, not borrowed from my MLB Reliability Atlas.
- **My first version fit M across players** (squared distance from the season mean against 1 / n). That reads the gap between part-time and full-time players as noise, and it put M for a Triple-A pitcher's wOBA allowed at about 10,000 batters. The saved output keeps both fits side by side.

## 5. Who gets called up

Triple-A players with 100 or more plate appearances (batters faced) before any call-up, split by whether they reached MLB later that season. The numbers are park-corrected and not regressed.

| Hitters | Called up (585) | Stayed down (1,127) | Gap in talent SDs |
|---|---|---|---|
| wOBA | .374 | .344 | +1.2 |
| xwOBA | .327 | .303 | +0.9 |
| Hard-hit rate | 39.0% | 35.0% | +0.5 |
| EV90 | 103.8 mph | 102.7 mph | +0.4 |
| Strikeout rate | 21.7% | 22.8% | −0.2 |
| Whiff per swing | 23.9% | 24.9% | −0.2 |
| Age | 26.4 | 26.9 | |

| Pitchers | Called up (542) | Stayed down (1,282) | Gap in talent SDs |
|---|---|---|---|
| wOBA allowed | .337 | .365 | −1.0 |
| xwOBA allowed | .299 | .320 | −0.9 |
| Called strikes plus whiffs | 27.7% | 26.2% | +0.7 |
| Strikeout rate | 24.3% | 21.4% | +0.6 |
| Walk rate | 10.0% | 11.6% | −0.5 |
| Whiff per swing | 25.4% | 23.8% | +0.4 |
| Fastball velocity | 93.5 mph | 93.0 mph | +0.2 |

- **Clubs call up results.** For hitters and pitchers alike the largest gap is wOBA, the number that carries least; the smallest are the skills that carry most (a pitcher's velocity, a hitter's whiff rate).
- **This is the survivor problem for everything above.** The pairs are players a club chose, on numbers that were partly luck. Regressing the Triple-A side takes out the luck I can model; section 1 shows it misses the contact-quality part. It does not take out what the club knew and I don't (health, defense, the roster). A translation for a player who was not called up would be less kind than these.

## 6. Does a Statcast line forecast a call-up better than the stat line?

**The method.** Each forecast is a weighted regression fit on the 2023–24 call-ups (146 hitters, 153 pitchers) and scored on the 2025–26 call-ups (169 hitters, 153 pitchers), with every Triple-A input regressed first. Error is the root mean squared error in points, weighted by the MLB sample. Each Statcast line is compared with the regressed stat line; the interval is from 1,000 draws that redraw the training call-ups, refit every forecast, and redraw the scored call-ups.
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
| MLB average | 38.6 | 7.2 | 6.4 |
| Average call-up | 34.4 | 7.0 | 6.2 |
| Raw Triple-A number times one factor | 41.2 | 5.7 | |
| Stat line, regressed | 33.7 | 5.1 | 4.2 |
| xwOBA line, regressed | 31.9 | 5.1 | 4.1 |
| Statcast skills, regressed | 32.6 | 5.3 | 3.8 |
| Stat line plus Statcast skills | 33.4 | 5.0 | 3.7 |
| Sampling noise alone | | 3.5 | 2.6 |

**Pitchers (153 call-ups scored, about 150 MLB batters faced each)**

| Forecast | MLB xwOBA allowed | MLB strikeout rate | MLB whiff per swing |
|---|---|---|---|
| MLB average | 35.9 | 5.2 | 4.7 |
| Average call-up | 36.5 | 5.0 | 4.4 |
| Raw Triple-A number times one factor | 53.0 | 4.9 | |
| Stat line, regressed | 34.8 | 4.3 | 3.6 |
| xwOBA line, regressed | 34.8 | 4.3 | 3.6 |
| Statcast skills, regressed | 35.7 | 4.5 | 3.5 |
| Stat line plus Statcast skills | 35.3 | 4.4 | 3.5 |
| Sampling noise alone | | 3.4 | 2.5 |

- **Hitter xwOBA: the xwOBA line is 1.8 points better than the stat line** (95% interval −3.5 to −0.5, p = 0.006). It is better in 2025 (−1.4) and in 2026 (−2.2). The skills alone are 1.1 points better with an interval that includes zero (−3.4 to +1.6).
- **Hitter whiffs: the skills may add to the stat line.** Stat line plus skills is 0.48 points better (−0.85 to +0.12, p = 0.10), the same size in both seasons (−0.41 and −0.53). Not detected.
- **Hitter strikeouts: Triple-A strikeout rate already has it.** No Statcast line changes the error by more than a quarter of a point, and a perfect forecast would still miss by 3.5 at these sample sizes.
- **Pitchers: nothing beats the stat line.** The six strikeout and whiff gaps run from −0.16 to +0.24 points and the three xwOBA gaps from −0.1 to +0.9 points of xwOBA; every interval includes zero.
- **Pitcher xwOBA allowed is not forecastable here.** The stat line misses by 34.8 points and calling everyone the MLB average misses by 35.9; the difference has an interval of −3.2 to +2.7 points.
- **Eighteen comparisons, one evidence standard.** Three Statcast lines against the stat line, on three targets, for two roles. With the Benjamini-Hochberg correction across the 18, none clears q < 0.10: the hitter xwOBA result is closest (q = 0.11) and the rest are at 0.66 or higher. I call the xwOBA result borderline: p = 0.006 alone, the same direction in both seasons, not through the correction.
- **With the fitted forecasts held fixed** (redrawing only the scored call-ups, which asks how these exact equations would do on other call-ups) the xwOBA gap is −3.0 to −0.7 (q = 0.02) and the whiff gap −0.88 to −0.11 (q = 0.05). The difference between the two versions is how much 146 training call-ups can pin an equation down.
- **21 of the scored hitters and 11 of the scored pitchers were also call-ups in 2023–24.** Their earlier seasons are in the fit.
- **The classic translation fails for the reason section 4 gives.** An unregressed Triple-A wOBA is 20% to 40% signal at call-up sample sizes; multiplying noise by 0.76 leaves noise. Against the average call-up it is 6.8 points worse for hitters (41.2 against 34.4) and against the stat line 7.5 points worse (interval +3.8 to +10.8).
- **What a club does with this:** regress first; read a hitter's Triple-A xwOBA beside or in place of his wOBA; expect about 4.8 more strikeout points and 2.2 more whiff points than his regressed Triple-A line; and for a pitcher, trust the radar, take a fifth off the distance between his strikeout rate and the average, and do not expect any Triple-A number to say what his contact results will be in his first 150 batters.

## 7. The 2026 hitters this points at

Triple-A hitters with 200 or more plate appearances in 2026 before any call-up and fewer than 50 in MLB, ranked by the MLB xwOBA the xwOBA line expects (re-fit on all 315 call-up pairs). The average call-up's MLB xwOBA is .298. I list no pitchers: section 6 gives me no forecast of a pitcher's contact results worth ranking on.

| Hitter | Age | Triple-A PA | Triple-A xwOBA | Triple-A EV90 | Triple-A K% | Expected MLB xwOBA | Expected MLB K% |
|---|---|---|---|---|---|---|---|
| James Tibbs III | 24 | 643 | .368 | 105.0 | 24.9 | .325 | 30.8 |
| Michael Toglia | 28 | 402 | .378 | 105.5 | 25.4 | .324 | 30.5 |
| Bligh Madris | 30 | 378 | .379 | 105.0 | 21.9 | .324 | 26.5 |
| Luke Adams | 22 | 279 | .380 | 105.2 | 13.8 | .318 | 21.4 |
| BJ Murray Jr. | 26 | 516 | .364 | 103.5 | 20.9 | .318 | 26.8 |
| Cooper Ingle | 24 | 221 | .373 | 102.9 | 21.9 | .317 | 27.3 |
| Collin Price | 27 | 200 | .379 | 104.8 | 26.0 | .316 | 29.1 |
| Emmanuel Rodriguez | 23 | 220 | .365 | 109.6 | 25.6 | .316 | 29.3 |
| Yohandy Morales | 25 | 455 | .366 | 106.5 | 23.6 | .315 | 29.1 |
| Marco Luciano | 25 | 376 | .359 | 106.2 | 23.2 | .314 | 28.7 |

- **Read the list as a filter, not a ranking of prospects.** The forecast's error is 32 points of xwOBA on a call-up's first partial season, so the ten are not separable from each other. It has no age, position or defense in it.
- **Triple-A numbers are park-corrected; ages are Savant's season ages.** Some of the ten had a short MLB stint in 2026 (under 50 plate appearances); the Triple-A numbers are from before it.

## 8. What the review pass changed

I had the first write-up checked independently: every number against the saved output, the code, and the wording. These changed results.
- **The regression constants.** My first fit (across players) was biased by playing time. The split-half fit in section 4 replaces it. The noise-removed correlations fell from about 1.0 to about 0.9 for hitter skills and from about 1.1 to 0.8 for pitcher strikeouts and whiffs, and the first version's line that the skills carry "at a correlation I can't tell from 1" is withdrawn.
- **The league gap by role.** The first version used hitters who moved leagues for pitchers' numbers too. Pitchers now use pitchers; the pitcher shift still differs by league and section 3 says so.
- **The forecast intervals.** The first version redrew only the scored call-ups and called the hitter xwOBA result confirmed after correction. With the fit redrawn too it is borderline (q = 0.11). Both versions are in section 6.
- **The EV90 shift.** The first version called 1.0 mph the discount. The returned-hitter check and the sample-size check in section 1 are new, and the answer changed.
- **The MLB floor, the every-pair rows and the by-season rows** are now shown as checks with their numbers instead of described as agreeing.

## Method notes and limits
- **Flags:** a swing is a swinging strike, a foul, a foul tip or a ball in play; bunts are left out; a whiff is a swinging strike (blocked or not). The zone is Statcast's `zone` 1–9. xwOBA uses Statcast's value on contact and the event's wOBA value otherwise.
- **A plate appearance** is any pitch with a final event other than a truncated one.
- **Park correction for EV90** uses the park's effect on average exit velocity. Salt Lake (new park in 2025) and Tampa Bay (a different park in 2025) are split by season.
- **One hitter can be two pairs** (two seasons); the bootstrap draws whole players.
- **Regression is toward the whole Triple-A mean,** not a mean for players who get called up, who are better (section 5). That makes the "after regressing" column a little too large in size.
- **Pooled correlations are not centered by season,** so the 2026 change in MLB's plate-location depth lowers the chase correlations slightly.
- **Triple-A's two formats of 2023–24** (full ABS and challenge games) are pooled. I did not split them.
- **Sources for the rule history:** MLB.com on the 2026 ABS challenge system (zone 17 in. wide, top at 53.5% and bottom at 27% of a batter's height, location measured at the midpoint of the plate); Baseball America on the 2023 and 2024 Triple-A formats. Read 2026-12-20.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Outfield defense](2026-outfield-defense.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Which Triple-A Statcast skills carry to the majors (2023–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-aaa-statcast-translation.md</sub>
<!-- /portfolio:footer -->
