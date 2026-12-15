<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Hitter evaluation](2026-hitter-evaluation-torres.md) &nbsp;|&nbsp; [Catcher framing →](2026-catcher-framing.md)</sub>
<!-- /portfolio:header -->

# How bat speed ages: the same hitters a year later, and what a lost mph costs (MLB 2024–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Pro%20personnel%20and%20hitting-6b6b6b" alt="for: Pro personnel and hitting"> <img src="https://img.shields.io/badge/method-delta%20method-b4532a" alt="method: delta method"> <img src="https://img.shields.io/badge/method-survivor%20bias-b4532a" alt="method: survivor bias"> <img src="https://img.shields.io/badge/method-clustered%20errors-b4532a" alt="method: clustered errors"></p>

**At a glance**

- **The question:** How does bat speed age, and does a hitter who loses bat speed lose more power the next year?
- **The answer:** Hitters aged 20-23 add 0.65 mph a year and hitters aged 32-33 lose 0.17; the yearly change falls 0.06 mph for each year of age (724 pairs of seasons, 2024-26). A mph gained or lost moves ISO 13 points the same year, and 0.83 of the change is still there a year later. A drop does not predict a second power drop the year after (-2.6 points per mph, -7.9 to +2.6). Three seasons of data: the slope is solid, the peak age is not pinned down.
- **For a club:** A check to run before pricing a hitter off a down year: if the bat speed fell with the ISO, treat the lower ISO as the new level. With it, the 2026 hitters whose bat speed fell most.
<!-- /portfolio:glance -->

**League study from the public bat-tracking leaderboard. Three seasons of bat tracking exist, so this is a first read of the aging curve, not a settled one.**
- **Scope:** every hitter with 150+ competitive swings in two consecutive regular seasons: 724 pairs of seasons from 432 hitters (362 from 2024 to 2025, 362 from 2025 to 2026).
- **Already in this portfolio:** the [Reliability Atlas](2026-reliability-atlas.md) shows a hitter's bat speed is half signal after about 3 competitive swings, and the [Arozarena breakdown](2026-arozarena-swing-breakdown.md) uses my test of what bat speed adds to a next-season ISO forecast. This report is the part neither covers: how the number moves with age.
- **Observational:** age and calendar year can't be pulled apart with two pairs of seasons. What I can measure is how the yearly change differs between ages, and I say where the level is uncertain.

*Written 2026-12-14; Dylan Fanelli. Data: Baseball Savant bat-tracking leaderboard (regular seasons 2024–26, every hitter with a competitive swing) and MLB Stats API season hitting lines and birth dates, pulled 2026-12-14 (URLs and row counts in [`market/savant/bat_tracking/manifest.json`](../market/savant/bat_tracking/manifest.json)); free-agent names from the MLB Trade Rumors top-50 list saved for my [market board](2027-market-board.md). Code: `baseball/ingest/savant_bat_tracking.py`, `baseball/evaluation/bat_speed_aging.py` (`uv run python -m baseball.evaluation.bat_speed_aging`). Saved output: [`bat-speed-aging-2026.json`](outputs/bat-speed-aging-2026.json); the hitter-season panel is [`bat-speed-aging-panel.json`](outputs/bat-speed-aging-panel.json).*

## Answer
- **Young hitters gain bat speed, and the gain shrinks with every year of age.**
  - **By age:** hitters aged 20-23 added +0.65 mph by the next season (95% interval +0.39 to +0.92). Hitters aged 32-33 changed by -0.17 (-0.35 to +0.01).
  - **The slope:** the yearly change falls by 0.06 mph a year for each year of age (95% interval 0.04 to 0.08), with a term for each pair of seasons and errors clustered by hitter. A curve term adds nothing (coefficient +0.0039, standard error 0.0025).
  - **What that means over a career:** a 23-year-old's yearly change runs about 0.6 mph ahead of a 33-year-old's.
- **The level is less certain than the slope.** The paired hitters as a group gained +0.13 mph from 2024 to 2025 and +0.22 from 2025 to 2026. That could be training, a change in how swings are tracked, or who gets to keep playing. So I don't name a peak age. On the raw numbers the change is positive through the 20s, near zero at 30-31 (+0.04) and negative after.
- **Swing length follows the same pattern, smaller.** It grows by +0.06 ft a year at 20-23 and is flat after 26; the slope is -0.0054 ft per year of age (-0.0080 to -0.0027).
- **Survivor bias moves the old end of the curve, not the slope.**
  - **Who comes back:** 78.4% of qualified hitters qualified again the next season, but only 56.2% of those 34 and older. Playing time and ISO predict coming back; bat speed itself does not once those are known (z = -1.4).
  - **Three corrections:** the slope is 0.057 mph per year of age when each pair is weighted by one over his chance of coming back, 0.060 when the second season needs only 50 swings (790 pairs), and 0.064 when every hitter who didn't come back is given the 25th-percentile change for his age.
  - **Where it bites:** under that last, pessimistic assumption the 34-and-older group goes from -0.04 mph a year to -0.32. The 45 pairs I can see at that age come from hitters who kept their jobs, so the measured number is the best case for the group.
- **A mph of bat speed is worth real power the same year, and most of a change stays.**
  - **Same year:** a hitter who gains 1 mph gains 13 points of ISO (95% interval 9 to 17) in the same pair of seasons, holding age and his starting ISO fixed (528 pairs with 200+ PA in each season; r = 0.37). Swing length adds nothing once bat speed is known.
  - **It sticks:** of each mph gained or lost from 2024 to 2025, 0.83 mph (0.71 to 0.96) was still there in 2026 (229 hitters).
  - **No second drop:** a 2024-25 drop in bat speed did not predict a further ISO drop in 2025-26 beyond age and regression to the mean: -2.6 points per mph (-7.9 to +2.6), 229 hitters, one cohort. The 29 hitters who lost 1+ mph changed ISO by -4.7 points the year after; the other 200 changed by -5.8.
  - **Reading:** the power loss arrives with the bat-speed loss, in the same season. By the time the drop is on the leaderboard the ISO has already moved, so the drop is a reason to believe the lower ISO, not a warning of another one.
- **For 2027:** 47 of 362 hitters lost 1+ mph from 2025 to 2026 and 81 gained 1+. The table below lists the largest drops. On the 2026-27 free-agent list, Daulton Varsho, Randy Arozarena, Joc Pederson, Jazz Chisholm Jr. and Taylor Ward each lost about 1 mph or more.

![Change in bat speed and swing length to the next season, by age](figures/2026-bat-speed-aging-curve.png)

## The aging curve

Change in average bat speed on competitive swings from one season to the next, by age on June 30 of the first season. Weighted by the harmonic mean of the hitter's two swing counts; intervals from 2,000 resamples of hitters.

| Age | Pairs | Change (mph) | 95% interval |
|---|---|---|---|
| 20-23 | 90 | +0.65 | +0.39 to +0.92 |
| 24-25 | 136 | +0.34 | +0.14 to +0.54 |
| 26-27 | 159 | +0.11 | -0.04 to +0.28 |
| 28-29 | 128 | +0.10 | -0.06 to +0.26 |
| 30-31 | 101 | +0.04 | -0.13 to +0.24 |
| 32-33 | 65 | -0.17 | -0.35 to +0.01 |
| 34-41 | 45 | -0.04 | -0.30 to +0.22 |

The same table under each survivor check, and the share who came back:

| Age | As measured | Weighted for who came back | Second season 50+ swings | Missing hitters at the 25th percentile | Came back |
|---|---|---|---|---|---|
| 20-23 | +0.65 | +0.63 | +0.66 | +0.59 | 85% of 106 |
| 24-25 | +0.34 | +0.34 | +0.35 | +0.24 | 82% of 166 |
| 26-27 | +0.11 | +0.14 | +0.12 | +0.03 | 82% of 194 |
| 28-29 | +0.10 | +0.15 | +0.09 | +0.00 | 77% of 166 |
| 30-31 | +0.04 | +0.05 | +0.04 | -0.04 | 79% of 128 |
| 32-33 | -0.17 | -0.20 | -0.15 | -0.25 | 78% of 83 |
| 34-41 | -0.04 | -0.04 | -0.05 | -0.32 | 56% of 80 |

The first two checks barely move anything, because the hitters who drop out differ from the ones who stay mostly in playing time, which the weights account for, and not in bat speed. The last column is a bound, not an estimate: it assumes all 199 missing hitter-seasons would have had a bad year for their age.

## Bat speed and power

![Change in ISO against change in bat speed in the same seasons](figures/2026-bat-speed-aging-power.png)

| Question | Estimate | 95% interval | Sample |
|---|---|---|---|
| ISO change per mph gained, same seasons | +13.2 points | +9.3 to +17.1 | 528 pairs, 324 hitters |
| 2025-26 ISO change per mph gained in 2024-25 | -2.6 points | -7.9 to +2.6 | 229 hitters |
| Share of a 2024-25 change still there in 2026 | 0.83 | 0.71 to 0.96 | 229 hitters |

- **Regression to the mean is in the model.** A hitter's starting ISO carries a coefficient of -0.37: a hitter 50 points above the group gives back about 19 of them the next year whatever his bat does. Without that control a bat-speed drop would look worse than it is for a hitter coming off a career year.
- **Age adds nothing once bat speed is known.** Its coefficient is -0.1 points of ISO per year (-1.0 to +0.9). In these three seasons, older hitters lose power through the bat-speed change and the pull back to the mean, not through a separate age effect I can see.
- **Consecutive changes run slightly opposite** (r = -0.15): a hitter who lost bat speed one year got a little of it back the next. The hitters who lost 1+ mph in 2024-25 gained +0.37 mph in 2025-26 against +0.16 for everyone else.
- **This agrees with my earlier test** in the Arozarena breakdown, which used pitch-level Statcast and a different control set and also found no next-year signal in a bat-speed change.

## The largest drops, 2025 to 2026

Hitters with 150+ competitive swings in both seasons (362 hitters). "Beyond age" is the change minus the change expected at his age from the fit above.

| Hitter | Age in 2025 | 2025 (mph) | 2026 (mph) | Change | Beyond age | ISO 2025 | ISO 2026 | 2026 PA |
|---|---|---|---|---|---|---|---|---|
| Daulton Varsho | 28 | 75.6 | 72.9 | -2.7 | -2.9 | .310 | .134 | 526 |
| Drew Gilbert | 24 | 72.2 | 69.7 | -2.4 | -2.9 | .160 | .156 | 393 |
| Austin Hedges | 32 | 71.5 | 69.1 | -2.4 | -2.3 | .116 | .130 | 247 |
| Jesús Sánchez | 27 | 75.8 | 73.5 | -2.3 | -2.5 | .157 | .148 | 315 |
| Jeff McNeil | 33 | 70.7 | 68.7 | -2.0 | -1.9 | .168 | .105 | 520 |
| Gleyber Torres | 28 | 70.1 | 68.1 | -2.0 | -2.2 | .132 | .103 | 420 |
| Miguel Amaya | 26 | 72.2 | 70.2 | -1.9 | -2.3 | .219 | .140 | 254 |
| Weston Wilson | 30 | 74.0 | 72.1 | -1.9 | -2.0 | .171 | .104 | 183 |
| Vinnie Pasquantino | 27 | 72.5 | 70.6 | -1.9 | -2.1 | .211 | .178 | 481 |
| Isaac Paredes | 26 | 69.0 | 67.2 | -1.8 | -2.1 | .204 | .185 | 659 |
| Adael Amador | 22 | 70.6 | 68.8 | -1.7 | -2.3 | .088 | .205 | 95 |
| Anthony Volpe | 24 | 72.6 | 70.9 | -1.7 | -2.1 | .180 | .091 | 246 |
| Tyler O'Neill | 30 | 74.0 | 72.3 | -1.7 | -1.7 | .193 | .164 | 260 |
| Jorge Polanco | 31 | 71.2 | 69.5 | -1.6 | -1.7 | .229 | .082 | 145 |
| Ceddanne Rafaela | 24 | 71.0 | 69.5 | -1.5 | -1.9 | .165 | .159 | 576 |

Free agents on the MLB Trade Rumors 2026-27 top-50 list with 150+ swings in both seasons, largest drop first (signing lines as saved for my market board):

| Hitter | Age in 2025 | Change (mph) | ISO 2025 | ISO 2026 | Status |
|---|---|---|---|---|---|
| Daulton Varsho | 28 | -2.7 | .310 | .134 | Signed with Phillies for one year, $12MM |
| Randy Arozarena | 30 | -1.4 | .188 | .203 | unsigned |
| Joc Pederson | 33 | -1.0 | .147 | .251 | unsigned |
| Jazz Chisholm Jr. | 27 | -1.0 | .238 | .168 | Signed with Blue Jays for two years, $34.5MM |
| Taylor Ward | 31 | -0.9 | .247 | .086 | unsigned |
| Brandon Lowe | 30 | -0.3 | .221 | .233 | unsigned |
| Seiya Suzuki | 30 | -0.0 | .233 | .204 | Signed with Padres for five years, $110MM |
| Jake Bauers | 29 | +0.1 | .164 | .218 | Signed with Red Sox for four years, $58MM |
| Ian Happ | 30 | +0.1 | .178 | .194 | unsigned |
| Carson Kelly | 30 | +0.2 | .179 | .118 | unsigned |
| J.P. Crawford | 30 | +0.3 | .105 | .131 | unsigned |
| Tyler Stephenson | 28 | +0.5 | .191 | .163 | Signed with Reds for three years, $30MM |
| Luis Arraez | 28 | +0.6 | .100 | .109 | Signed with Yankees for three years, $45MM |
| Ty France | 30 | +1.0 | .104 | .207 | Signed with Padres for six years, $45MM |
| Mauricio Dubón | 30 | +1.0 | .114 | .122 | Signed with Braves for three years, $30MM |
| Ryan Jeffers | 28 | +1.1 | .130 | .205 | Accepted $23.15MM qualifying offer from Twins |
| Luis Robert Jr. | 27 | +1.6 | .141 | .186 | Signed with Orioles for one year, $12MM |

- **What counts as a real change.** Swing-to-swing noise is small: with the Atlas's variance of 19.5 mph² per swing, the noise in a change between two season averages is about 0.25 mph for the median hitter here. Against that bar 112 drops and 111 gains clear a 10% false-discovery rate, so swing noise is not the useful bar. The useful one is the spread of real changes: the standard deviation across hitters is 1.05 mph, so a 2 mph drop is about two standard deviations.
- **How to use the list.** A drop on this list says the lower 2026 ISO is probably the hitter's new level, not bad luck, because about five-sixths of a bat-speed change is still there a year later. It does not say why. An injury played through, a swing change made on purpose (a shorter swing for contact trades bat speed away, as in my Arozarena breakdown) and plain decline all look the same in this table.
- **Arbitration:** I have not matched this list to service time, so I don't say which of these hitters are arbitration-eligible. The same reading applies to any platform-year comparison: check the bat speed before arguing a power drop was noise.

## Method
- **Grain:** one row per hitter-season from Savant's bat-tracking leaderboard (regular season, all hitters with a competitive swing), joined by MLBAM id to the MLB Stats API season line and birth date. 1,981 hitter-seasons; 458, 465 and 476 with 150+ competitive swings in 2024, 2025 and 2026.
- **Bat speed:** Savant's average on competitive swings (the fastest 90% of a hitter's swings, plus any 60+ mph swing that produced 90+ mph off the bat). Swing length is the leaderboard's average, in feet.
- **Age:** age on June 30 of the first season of the pair.
- **Delta method:** the change in the same hitter's average between consecutive seasons, averaged within an age band. It compares each hitter with himself, so differences between hitters drop out.
- **Age fit:** weighted least squares of the change on age (centered at 28) and a term for the 2025-26 pair, weights the harmonic mean of the two swing counts, standard errors clustered by hitter (`baseball.stats.clustered_wls`).
- **Survivor checks:** (1) a logistic model of qualifying again on age, age squared, bat speed, plate appearances and ISO (`baseball.stats.binomial_glm`), with each pair weighted by one over the fitted chance, capped at 5; (2) the second-season bar lowered to 50 swings; (3) every hitter who did not qualify again given the 25th-percentile change of his age band.
- **Power:** least squares of the ISO change on the bat-speed change, age, starting ISO and the pair of seasons, hitters with 200+ PA in both seasons, errors clustered by hitter. The next-year version uses the 2024-25 bat-speed change and the 2025-26 ISO change with age and 2025 ISO. Persistence is 2026 minus 2024 bat speed on the 2024-25 change.
- **Noise:** I did not regress the season averages. At 150 swings a bat-speed average is already 98% signal by the Atlas's constant, so shrinking it would change the third decimal.
- **Tests:** `tests/test_bat_speed_aging.py` checks the pairing, weights, age fit, noise formula, return model and ISO slope on made-up hitters, then checks every headline number in this report against the saved output.

## Limits
- **Three seasons.** Two pairs of seasons give an age gradient, not a career curve. A hitter is followed for two years at most, and the 34-and-older band has 45 pairs.
- **Age and year are confounded in the level.** The whole paired group gained bat speed in both pairs. If that is tracking or league-wide training, the true age curve sits lower than the raw table at every age by the same amount; the slope is unaffected.
- **Leaderboard averages, not swings.** I use Savant's season averages, so I can't hold pitch type, count or location fixed. A hitter who changed his two-strike approach changes his average without changing his top speed.
- **One cohort for the next-year question.** The 2024-25 change against the 2025-26 ISO change is 229 hitters. Its interval rules out a next-year effect larger than about 8 points of ISO per mph, but not a small one.
- **Not causal.** A hitter who is hurt loses bat speed and power together. Nothing here says that training bat speed back would bring the power back.
- **No club data.** Public leaderboards only.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Hitter evaluation](2026-hitter-evaluation-torres.md) &nbsp;|&nbsp; [Catcher framing →](2026-catcher-framing.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *How bat speed ages: the same hitters a year later, and what a lost mph costs (MLB 2024–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-bat-speed-aging.md</sub>
<!-- /portfolio:footer -->
