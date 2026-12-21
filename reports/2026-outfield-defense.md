<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Stolen bases](2026-stolen-bases-pitch-timer.md) &nbsp;|&nbsp; [Triple-A translation →](2026-aaa-statcast-translation.md)</sub>
<!-- /portfolio:header -->

# What outfield defense repeats, and how it ages (MLB 2016–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Pro%20scouting%20and%20player%20valuation-6b6b6b" alt="for: Pro scouting and player valuation"> <img src="https://img.shields.io/badge/method-regression%20to%20the%20mean-b4532a" alt="method: regression to the mean"> <img src="https://img.shields.io/badge/method-aging%20curves-b4532a" alt="method: aging curves"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"></p>

**At a glance**

- **The question:** Which parts of outfield defense repeat, how do they age, and what is an outfielder's glove worth next season?
- **The answer:** One season of Outs Above Average is about 72% signal for a regular (M = 39 opportunities). Sprint speed, reaction and route repeat better than OAA itself (r = 0.91, 0.82 and 0.82 against 0.68). Age takes speed (0.15 ft/s a year) and burst, while reaction and routes change little; at 30 the cost is about one out per 100 opportunities a year (0.8 to 1.1). Scored on 2024-26, three-year OAA plus the parts and age beats three-year OAA alone (error 6.27 against 6.59 per 100); regressing matters most on short seasons.
- **For a club:** How far to regress one defensive season, what a year of age costs an outfielder, and a 2027 glove projection for every regular, free agents included.
<!-- /portfolio:glance -->

**League study from Baseball Savant's public fielding leaderboards.**
- **Scope:** 3,232 outfielder-seasons from 978 outfielders, 2016–26, covering 107,318 starred opportunities (catch probability 95% or lower). 2,103 of them are the same outfielder in back-to-back seasons.
- **The rate:** Outs Above Average per 100 starred opportunities. The busiest outfielders see about 90 to 100 of them a season, so a number per 100 is close to a number per season.
- **The parts:** reaction (feet gained in the first 1.5 seconds), burst (the next 1.5 seconds), route, and sprint speed. The first three are feet against the league average on plays of 2 stars or harder.
- **2020** is kept as a short season (3,763 opportunities against about 10,000 in a full year). Every estimate weights by sample, so it counts for less.
- **Range only:** OAA for outfielders does not include the arm.

*Written 2026-12-18, revised the same day after a separate review pass; Dylan Fanelli. Data: Baseball Savant catch probability, outfield jump, Outs Above Average and sprint speed leaderboards, 2016–26, pulled 2026-12-18 (URLs and row counts in [`market/savant/fielding/manifest.json`](../market/savant/fielding/manifest.json)); MLB Trade Rumors' top 50 free agents for the names in section 4 (published 2026-11-02). Code: `baseball/ingest/savant_fielding.py`, `baseball/evaluation/outfield_defense.py` (`uv run python -m baseball.evaluation.outfield_defense`). Saved output: [`outfield-defense-2026.json`](outputs/outfield-defense-2026.json).*

## Answer
- **One season of OAA is about 70% signal for a regular.** OAA per 100 opportunities has M = 39 opportunities: a season of 100 opportunities is 72% the player and the rest sample. The talent itself barely moves from one year to the next (persistence 1.01, 95% interval 0.89 to 1.17), so the regressed number is close to the forecast. A persistence above 1 is not possible; the estimate can't be told from 1.
- **The parts are steadier than the total.** Sprint speed repeats at r = 0.91 for regulars, reaction at 0.82, route at 0.82 and burst at 0.75, against 0.68 for OAA itself.
- **Age takes speed and burst; reaction and routes change little.** Against the league, an outfielder loses 0.18 ft/s of sprint speed a year at every age I can measure (0.15 ft/s in absolute terms, because the league's outfielders got faster over these seasons). Burst falls 0.13 ft a year at 30. Reaction slips 0.05 ft a year at 27 and is flat by 30 (−0.02, interval −0.06 to +0.02); routes improve slightly through the twenties (+0.04 ft a year at 27).
- **At 30 the cost is about one out per 100 opportunities a year.** OAA per 100 changes by −0.8 a year at 30 with year one regressed first (−1.3 to −0.3) and −1.1 without that step. I can't show that the loss speeds up with age: the slope's interval includes zero in both versions.
- **The parts add to the forecast.** Scored on 2024–26, three-year OAA plus the parts and age has an error of 6.27 OAA per 100 against 6.59 for three-year OAA alone (gap −0.32, 95% interval −0.56 to −0.10). Regressing matters most on short seasons: across every outfielder with a year one of any length, last season's OAA rate taken as is (9.38) is worse than calling everyone average (8.88); after a year one of 75 or more opportunities it is 6.41 against 6.01 regressed.
- **What I can't say:** the parts are measured on the same plays that make up OAA, so this is not an independent scouting read. The size of the yearly OAA loss depends on the survivor correction (0.8 to 1.1 per 100 at 30), and section 2 shows both versions.

## 1. What repeats

**The method.** An observed rate is talent plus noise, and the noise shrinks with the sample. Across outfielder-seasons, the squared distance from the season's mean should equal the talent variance plus a noise term divided by the sample. I fit that line (weighted by sample), which gives the talent spread and M, the sample at which a season is half signal. The covariance of back-to-back seasons over the talent variance gives the persistence: how much of the talent is still there a year later. Intervals are from 1,000 bootstrap draws of whole players.

| Measure | M (95% interval) | Persistence a year later | Year-to-year r, regulars | r the model implies | Regular pairs | Talent spread (SD) |
|---|---|---|---|---|---|---|
| OAA per 100 opportunities | 39 (28 to 54) | 1.01 (0.89 to 1.17) | 0.68 (0.60 to 0.75) | 0.72 | 189 | 6.99 outs |
| Reaction (0-1.5 s) | 1 (0 to 4) | 0.78 (0.70 to 0.87) | 0.82 (0.74 to 0.88) | 0.77 | 384 | 1.08 ft |
| Burst (1.5-3 s) | 19 (13 to 28) | 0.95 (0.84 to 1.09) | 0.75 (0.69 to 0.80) | 0.72 | 384 | 0.93 ft |
| Route | 6 (1 to 15) | 0.81 (0.70 to 0.94) | 0.82 (0.74 to 0.88) | 0.74 | 384 | 0.65 ft |
| Jump (reaction + burst + route) | 15 (10 to 21) | 0.87 (0.78 to 0.97) | 0.75 (0.69 to 0.79) | 0.70 | 384 | 1.36 ft |
| Sprint speed | 6 (3 to 10) | 0.90 (0.86 to 0.94) | 0.91 (0.90 to 0.93) | 0.87 | 942 | 1.03 ft/s |

- **Units of M:** starred opportunities for OAA, plays of 2 stars or harder for reaction, burst, route and jump, competitive runs for sprint speed.
- **Regulars** are pairs with at least 75 opportunities (40 jump plays, 75 competitive runs) in both seasons. The plain correlation among them is the check on the model: the two columns are within 0.09 of each other for every measure.
- **How far to regress one season of OAA:** keep n / (n + 39) of the distance from average. That is 56% at 50 opportunities, 72% at 100 and 78% at 140. An outfielder at +15 per 100 over 100 opportunities is a +11 bet for next year before age.
- **Reaction is nearly all signal as soon as Savant lists it** (M under 4 plays; the fitted interval runs from −1.9 to 4.4, and I show it from 0 because M can't be negative). The model fits reaction least well: its year-to-year r among regulars (0.82) is above the fitted persistence (0.78), which the model does not allow, so I would not read the 0.78 as a measurement of how much the skill itself changes.
- **Persistence for OAA is 0.94 on the seasons through 2023** and 1.01 on all of them. Read it as "close to 1", not as a point.
- **Reaction and route trade off.** Among regulars they correlate at −0.84 in the same season: the outfielders who break first give some of it back on the route. Burst goes with sprint speed (r = 0.54); reaction does not (r = 0.04).
- **How much of OAA the parts explain in the same season:** 69% of the spread among regulars (460 outfielder-seasons with 75 or more opportunities); sprint speed alone explains 26%.
- **The noise is about the size a coin-flip model gives.** Treating each starred play as a catch with its band's probability puts the per-opportunity variance at 0.13; the fitted noise is 1.5 times that. The extra is expected: the leaderboard rounds OAA to whole outs, and OAA also counts routine plays that are not in my denominator.

## 2. How it ages

**The method.** For the same outfielder in back-to-back seasons, I take the change in each measure (each season against that season's league mean) and average it by age, weighting each pair by the harmonic mean of its two samples. An outfielder who had a lucky year is more likely to get a second season, and his second season then looks like a decline that age did not cause. So the main version first regresses year one toward the mean of its age band with the M from section 1 (the band means run from +1.5 per 100 for 24 and under to −3.2 for 33 and over), and takes the change from there. The plain version is shown beside it. All changes are against the season's league mean unless I say otherwise.

![What an outfielder loses in a year, by age](figures/2026-outfield-defense-aging.png)

**Change from one season to the next, year one regressed first (age is the first season's age)**

| Measure | 24 and under | 25-26 | 27-28 | 29-30 | 31-32 | 33 and over | At 30, from the fitted line (95% interval) | At 30, plain change |
|---|---|---|---|---|---|---|---|---|
| OAA per 100 opportunities (outs) | 0.0 | −0.5 | −0.9 | −1.1 | 0.0 | −1.3 | −0.8 (−1.3 to −0.3) | −1.1 |
| Sprint speed (ft/s) | −0.23 | −0.15 | −0.17 | −0.20 | −0.14 | −0.16 | −0.17 (−0.20 to −0.14) | −0.17 |
| Reaction (0-1.5 s) (ft) | −0.06 | −0.03 | −0.15 | −0.04 | +0.08 | +0.01 | −0.02 (−0.06 to +0.02) | −0.02 |
| Burst (1.5-3 s) (ft) | −0.08 | −0.10 | −0.20 | −0.20 | +0.03 | −0.13 | −0.13 (−0.18 to −0.07) | −0.14 |
| Route (ft) | +0.05 | +0.06 | +0.06 | +0.03 | −0.01 | 0.00 | +0.02 (−0.01 to +0.05) | +0.02 |

- **Pairs:** 759 for OAA (at least 30 opportunities in both seasons, 256 outfielders), 993 for the jump parts (15 plays), 1,521 for sprint speed (30 competitive runs).
- **Sprint speed falls at the same pace at every age:** −0.18 ft/s a year at 27 (−0.20 to −0.16), and the pace changes by only +0.003 per year of age (−0.003 to +0.008). That is against the league. The league's outfielders got faster from 2016 to 2026, so the same outfielders' speed itself fell 0.15 ft/s a year: about 0.9 ft/s over six years, against a talent spread of 1.03 ft/s.
- **Burst follows speed:** −0.12 ft a year at 27 and −0.13 at 30.
- **Reaction and route change little.** Reaction slips in the late twenties (−0.05 ft a year at 27, −0.08 to −0.01; the 27-28 band is the one clear drop) and is flat by 30: −0.02 (interval −0.06 to +0.02). Routes improve by +0.04 ft a year at 27 (+0.02 to +0.06). The two are not separate skills in this data (they correlate at −0.84), so I read them together: the first step and the path hold up while the legs go.
- **OAA, two readings.** With year one regressed, the yearly change is −0.6 per 100 at 27 and −0.8 at 30. Without that step it is −0.9 and −1.1. Neither shows the loss speeding up with age: the change per year of age is −0.09 (−0.20 to +0.03) regressed and −0.07 (−0.17 to +0.03) plain.
- **What six years cost.** On the fitted lines, an outfielder's level at 33 is 4.8 per 100 below his level at 27 in the regressed version and 6.4 in the plain one. At 0.89 runs per out that is about 4 to 6 runs a season for someone who sees 100 opportunities.
- **Under 27 the bands can't be told from zero** in either version (25-26: −0.5, interval −1.3 to +0.3, regressed).
- **The 31–32 band looks better than its neighbors in several measures** (76 OAA pairs). Its intervals overlap the bands beside it, so I read it as a small sample of survivors, not a pause in aging.
- **Who comes back.** The correction handles luck in year one. It does not handle who gets a year two, and outfielders who fielded badly are less likely to get one, so both versions probably understate the decline.

## 3. Does knowing the parts improve the forecast?

**The test.** Every M was fit on seasons through 2023, and every weight on pairs whose target season is 2023 or earlier (732 pairs). The forecasts were then scored on target seasons 2024–26: 335 outfielder-seasons with at least 30 opportunities, from 183 outfielders. Error is the root mean squared error in OAA per 100 opportunities, weighted by the target season's opportunities. Each input is regressed toward the league mean with its own M before it enters the model; an outfielder with no jump or sprint row gets the league mean.

![Forecasting next season's outfield defense, scored on 2024-26](figures/2026-outfield-defense-forecast.png)

| Forecast | Error (RMSE) | Correlation with what happened |
|---|---|---|
| League average | 8.88 | n/a |
| Last season's OAA, as is | 9.38 | 0.54 |
| OAA alone, regressed | 6.91 | 0.63 |
| Three-year OAA (5/4/3), regressed | 6.59 | 0.67 |
| Parts and age, no OAA | 6.85 | 0.64 |
| OAA plus parts and age | 6.55 | 0.67 |
| Three-year OAA plus parts and age | 6.27 | 0.71 |

**Gaps in error, with 95% intervals from 1,000 paired bootstrap draws of test outfielders (negative = the first forecast is better)**

| Forecast | Against | Gap | 95% interval |
|---|---|---|---|
| OAA plus parts and age | OAA alone, regressed | −0.36 | −0.63 to −0.11 |
| Three-year OAA plus parts and age | Three-year OAA (5/4/3), regressed | −0.32 | −0.56 to −0.10 |
| Three-year OAA (5/4/3), regressed | OAA alone, regressed | −0.32 | −0.53 to −0.10 |
| Parts and age, no OAA | OAA alone, regressed | −0.06 | −0.43 to +0.30 |
| OAA plus parts and age | Three-year OAA (5/4/3), regressed | −0.04 | −0.41 to +0.29 |

- **Regress first, above all on short seasons.** The scored set includes outfielders whose year one was a handful of opportunities, and that is where a raw rate does its damage.

  | Year one had at least | Scored seasons | League average | Last season as is | Regressed | Best model |
  |---|---|---|---|---|---|
  | 1 opportunity | 335 | 8.88 | 9.38 | 6.91 | 6.27 |
  | 10 opportunities | 308 | 8.70 | 7.49 | 6.57 | 5.88 |
  | 30 opportunities | 249 | 8.60 | 6.94 | 6.37 | 5.71 |
  | 75 opportunities | 118 | 8.61 | 6.41 | 6.01 | 5.31 |

  After a full season (75 or more) the raw rate beats average easily, and regressing it is still worth 0.40.
- **Three seasons beat one** by 0.32 (−0.53 to −0.10).
- **The parts add to either.** Adding reaction, burst, route, sprint speed and age lowers the error by 0.36 on top of one season of OAA and by 0.32 on top of three; both intervals exclude zero.
- **The parts alone match one season of OAA** (gap −0.06, −0.43 to +0.30, which covers zero), and one season of OAA with the parts matches three seasons of OAA without them (−0.04, −0.41 to +0.29). That suggests the parts could help most on a player with a short record; I did not test that group by itself.
- **Weights in the best model (fit through 2023), per 100 opportunities next season:** 0.72 per point of regressed three-year OAA; +2.2 per ft/s of sprint speed; +1.3, +0.9 and +0.5 per foot of regressed reaction, burst and route; −0.03 per year of age.
- **The model carries little aging.** The age weight is close to zero, and a year's loss of speed and burst from section 2 moves the forecast by about 0.5 per 100, less than the 0.8 to 1.1 measured at 30. The projections in section 4 are therefore likely a little generous to outfielders past 30.
- **Five comparisons, one window.** I ran five gaps without adjusting for that, and the "best model" is the best on this same test window. Read the three intervals that exclude zero as a set with that in mind: the direction is consistent, and the size of the gain is less certain than any one interval suggests.
- **Not in the intervals:** they resample the test outfielders only. The uncertainty in the weights fit on 2017–23 is not included, and this is one test window.

## 4. What it says for 2027

**The model** is the best one from section 3, refit on every pair through 2026. The projection is OAA per 100 starred opportunities against the average outfielder at any of the three spots; center fielders as a group sit above zero. Runs use Savant's own rate of 0.89 runs per out (below). A projection is a talent estimate: the error on a played season was 6.3 per 100 in the test, and about 4.4 of that is the sample noise in a 100-opportunity season that no forecast can remove.

**Outfielders on MLB Trade Rumors' top 50 free agents (list published 2026-11-02; some have signed since)**

| Player | 2026 primary spot | Age in 2026 | 2026 opportunities | 2026 OAA | Sprint speed (ft/s) | 2027 projection per 100 | Runs per 100 |
|---|---|---|---|---|---|---|---|
| Seiya Suzuki | RF | 31 | 76 | +5 | 28.0 | +2.8 | +2.5 |
| Randy Arozarena | LF | 31 | 95 | −5 | 27.1 | −8.6 | −7.7 |
| Ian Happ | LF | 31 | 109 | +1 | 28.0 | −0.1 | −0.1 |
| Daulton Varsho | CF | 29 | 99 | +7 | 27.4 | +4.8 | +4.3 |
| Mauricio Dubón | SS | 31 | 47 | −1 | 26.8 | −2.9 | −2.6 |
| Luis Robert Jr. | CF | 28 | 38 | 0 | 28.9 | +2.6 | +2.3 |
| Taylor Ward | LF | 32 | 69 | −2 | 27.5 | −2.7 | −2.4 |

- **Randy Arozarena** is in the bottom ten of the 87 regulars below. The projection (−8.6) is lower than his 2026 rate (−5.3 per 100) because of the parts: 27.1 ft/s at 31 is well under the outfield average, and his burst is below average too.
- **Luis Robert Jr.** had only 38 opportunities in 2026 at exactly average. His speed (28.9 ft/s) and earlier seasons keep the projection above average.

**The ten best and ten worst projections among the 87 outfielders with 50 or more opportunities in 2026**

| Player | 2026 primary spot | Age in 2026 | 2026 opportunities | 2026 OAA | Sprint speed (ft/s) | 2027 projection per 100 | Runs per 100 |
|---|---|---|---|---|---|---|---|
| Crow-Armstrong, Pete | CF | 24 | 128 | +26 | 29.5 | +18.2 | +16.3 |
| Rafaela, Ceddanne | CF | 25 | 92 | +16 | 29.0 | +15.2 | +13.6 |
| Young, Jacob | CF | 26 | 94 | +11 | 29.1 | +15.1 | +13.5 |
| DeLuca, Jonny | CF | 27 | 84 | +14 | 29.4 | +12.5 | +11.2 |
| Carroll, Corbin | RF | 25 | 106 | +10 | 29.7 | +9.9 | +8.8 |
| Mitchell, Garrett | CF | 27 | 106 | +7 | 29.8 | +8.3 | +7.4 |
| Simpson, Chandler | LF | 25 | 120 | +9 | 29.5 | +8.2 | +7.4 |
| Straw, Myles | CF | 31 | 62 | +4 | 29.7 | +8.0 | +7.1 |
| Carter, Evan | CF | 23 | 78 | +11 | 28.9 | +7.7 | +6.9 |
| Peters, Tristan | CF | 26 | 93 | +11 | 28.7 | +7.4 | +6.7 |
| … | | | | | | | |
| Thomas, Lane | CF | 30 | 53 | −7 | 29.1 | −7.7 | −6.9 |
| Adell, Jo | RF | 27 | 86 | −6 | 28.3 | −7.8 | −7.0 |
| Tucker, Kyle | RF | 29 | 89 | −8 | 26.7 | −8.6 | −7.7 |
| Arozarena, Randy | LF | 31 | 95 | −5 | 27.1 | −8.6 | −7.7 |
| Wood, James | RF | 23 | 80 | −7 | 27.1 | −8.8 | −7.9 |
| Ramos, Heliot | LF | 26 | 57 | −10 | 27.2 | −8.9 | −8.0 |
| Hernández, Teoscar | LF | 33 | 56 | −6 | 28.4 | −9.0 | −8.0 |
| Larnach, Trevor | LF | 29 | 68 | −5 | 26.7 | −9.6 | −8.5 |
| Caglianone, Jac | RF | 23 | 64 | −9 | 27.0 | −12.7 | −11.4 |
| Acuña Jr., Ronald | RF | 28 | 79 | −10 | 27.2 | −13.7 | −12.2 |

## What a club does with this
- **Pricing a free agent or trade target:** start from three-year OAA regressed with M, then move it for speed and jump. Paying for last season's OAA as it stands is paying for sample noise: on 100 opportunities about 28% of the distance from average is not the player.
- **Reading one strong defensive season:** ask whether the parts moved. A jump in OAA with the same sprint speed, reaction and burst is mostly sample. The parts are steadier than OAA and they add to its forecast.
- **A center fielder past 30:** plan on about one out per 100 opportunities a year (0.8 to 1.1). Speed and burst are the parts that fall; reaction and routes roughly hold, which is not enough to offset them. The busiest center fielders see about 102 starred opportunities a season against 94 in left and 92 in right, so a move to a corner hides little of the loss by itself. The case for moving him is the range of whoever takes center, and this study does not measure the corner-specific skills (the wall, the line, the arm).
- **Arbitration:** one platform season of OAA is a weak exhibit for either side. The regressed three-year number is the one I would bring.

## Checks
- **Savant's runs from Savant's outs.** For 2,539 seasons by primary outfielders, fielding runs prevented is 0.89 runs per out above average (r = 0.996); 99.7% of seasons are within one run of that line, which is the rounding. By spot: 0.88 in left, 0.90 in center, 0.89 in right.
- **Season parameter.** Each season's file holds that season's players and ages (the sprint leaderboard gives Mike Trout as 24 in 2016 and 34 in 2026); row counts by season are in the manifest.
- **The variance model against the plain correlation:** the table in section 1.
- **Totals.** OAA sums to −52 over 107,318 opportunities, as a measure against average should.
- **Tests:** `tests/test_outfield_defense.py` checks the variance model, the aging step, the three-year weights, the bootstrap and the error measures on made-up numbers, and checks the numbers on this page against the saved output.

## Limits
- **Not independent measures.** Reaction, burst and route come from the same tracked plays that produce OAA. They forecast it better because they are less noisy summaries of those plays, not because they are a second look.
- **Leaderboard grain.** I have season totals, not plays. The denominator leaves out routine plays, OAA is rounded to whole outs, and the jump leaderboard lists an outfielder only from 5 plays of 2 stars or harder.
- **One talent spread for everyone.** The variance model assumes part-timers and regulars come from the same spread of talent. Reaction's spread is a little wider among the busiest outfielders, so its M is not pinned down beyond "small".
- **The survivor correction is partial.** It regresses year one toward the mean of the player's age band, which handles luck in year one. It does not handle who gets a year two: in a separate review pass, 54% of bottom-third year-one seasons came back with 30 or more opportunities against 68% of the top third. Both aging versions probably understate decline.
- **Moves between spots.** Outfielders drift from center to the corners with age, which changes the mix of plays they see. I don't model that.
- **Model choice and multiple comparisons** in section 3, as noted there.
- **Positions are pooled.** Catch probability does not know which spot a player is at; I do not adjust for park, positioning or the wall.
- **Review.** A separate review pass recomputed the sample, the year-to-year correlation, the variance model and the test-set errors from the raw files and matched them. Its method points are in this version: year one is regressed toward an age-band mean (it was the league mean), the speed loss is given in absolute terms as well, the raw-rate result is shown by sample size, and the limits above were added.

## Rebuild
```bash
uv run python -m baseball.ingest.savant_fielding       # the 44 leaderboard files (about two minutes)
uv run python -m baseball.evaluation.outfield_defense  # numbers, figures and the saved output (about a minute)
uv run pytest -q tests/test_outfield_defense.py
```

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Stolen bases](2026-stolen-bases-pitch-timer.md) &nbsp;|&nbsp; [Triple-A translation →](2026-aaa-statcast-translation.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *What outfield defense repeats, and how it ages (MLB 2016–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-outfield-defense.md</sub>
<!-- /portfolio:footer -->
