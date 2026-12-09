<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← IL early warning](2026-il-early-warning.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>
<!-- /portfolio:header -->

# Stolen bases in the pitch-timer era: how much the 2023 rules changed, and for whom (MLB 2016–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Advance%20scouting%20and%20coaching-6b6b6b" alt="for: Advance scouting and coaching"> <img src="https://img.shields.io/badge/method-binomial%20GLM-b4532a" alt="method: binomial GLM"> <img src="https://img.shields.io/badge/method-decomposition-b4532a" alt="method: decomposition"> <img src="https://img.shields.io/badge/method-run%20expectancy-b4532a" alt="method: run expectancy"></p>

**At a glance**

- **The question:** How much did the 2023 rules bring back the stolen base, and for which runners?
- **The answer:** Attempts per team-game rose from 0.68 (2016-22) to 0.91 (2023-26) and success from 73.5% to 78.5%. Among Savant's qualified runners (74.8% to 80.4%), almost all of the success gain is within each speed band: +5.1 points from the rules against +0.6 from who ran. Attempts at the break-even rate for stealing second now come at about 25.3 ft/s, down from 27.8. The league has given part of it back since 2023 (80.2% to 77.0%). Attempt rate repeats year to year (r = 0.77); one season's success rate is mostly noise (r = 0.15).
- **For a club:** A green-light chart by sprint speed for coaches, and a way to price a runner on speed and willingness to run rather than one season's success rate.
<!-- /portfolio:glance -->

**League study from public leaderboards and my own run expectancy.**
- **Scope:** every regular-season stolen-base attempt from 2016 to 2026 (MLB Stats API team totals). Runner-level data covers 4,264 runner-seasons from 1,209 qualified runners (Baseball Savant basestealing run value and sprint speed leaderboards). Run expectancy and break-even rates come from 527,110 plate appearances in 2024–26 Statcast.
- **Eras:** before = 2016–19 and 2021–22; after = 2023–26. The 60-game 2020 season is shown on the chart but left out of every comparison.
- **What changed in 2023:**
  - **The pitch timer:** 15 seconds with the bases empty, 20 with a runner on.
  - **Disengagements:** a limit of two (pickoff throws or step-offs) per plate appearance, reset when a runner advances. A third one that doesn't retire the runner is a balk.
  - **Bigger bases:** from 15 to 18 inches square.
  - **In 2024:** the timer with runners on was cut to 18 seconds, so the after era is not one fixed rule set.
- **Observational:** the rules came in together, so this study can't split their effects. "The rules" below means everything that changed league-wide for runners of the same speed after 2022.

*Written 2026-12-09, revised the same day after a separate review pass; Dylan Fanelli. Data: MLB Stats API team hitting by season; Baseball Savant basestealing run value (runners), sprint speed and catcher pop time leaderboards, pulled 2026-12-09 (URLs and row counts in [`market/savant/running/manifest.json`](../market/savant/running/manifest.json)); Statcast regular-season pitches 2024–26 via Baseball Savant. Code: `baseball/ingest/savant_running.py`, `baseball/evaluation/stolen_bases.py` (`uv run python -m baseball.evaluation.stolen_bases`), `baseball/stats.py` (`binomial_glm`). Saved output: [`stolen-bases-2026.json`](outputs/stolen-bases-2026.json).*

## Answer
- **The running game came back, and most of the gain is within each speed band, not a change in who runs.**
  - **League (MLB Stats API):** teams went from 0.68 steal attempts per game in 2016–22 to 0.91 in 2023–26, 1.34 times as many. Success rose from 73.5% to 78.5%.
  - **Success among Savant's qualified runners:** success went from 74.8% to 80.4%. The after-era runners would have made 75.4% under the before-era fit, so who ran accounts for +0.6 points (95% interval +0.0 to +1.2). The rules account for +5.1 (+3.9 to +6.3).
  - **Attempts among the same runners:** attempts per opportunity went from 1.03% to 1.34%. About 30% of that rise is the mix of runners (+0.09 points, +0.02 to +0.17); about 70% is runners of the same speed going more often (+0.22, +0.14 to +0.31).
- **The rules helped slow runners' attempts most.** These are success rates of runners who chose to run, at moments they chose, not what any runner would make on any pitch.
  - **Speed matters less than it did:** the speed slope is flatter after 2023 (interaction p = 0.015).
  - **Slow runners:** at 25.0 ft/s, attempts succeeded about 61.5% of the time before and 73.4% after.
  - **Fast runners:** at 29.5 ft/s, success went from 80.1% to 82.9%.
  - **Break-even speed:** stealing second with one out breaks even at 74.1%. The speed at which attempts reach that rate fell from 27.8 ft/s (95% interval 27.6 to 28.1) to 25.3 (22.8 to 26.2). The after-era estimate is wide because few slow runners attempt.
- **Since 2023 the league has given part of it back.**
  - **Success:** 80.2% in 2023, then 77.0% in 2026.
  - **Attempts:** peaked at 0.94 per team-game in 2024, then 0.88 in 2026.
  - **Pickoffs:** more runners are picked off per opportunity (0.47 per 1,000 before, 0.60 after).
  - **Pop times:** they kept falling, but they were already falling before the rules (2.02 seconds in 2016, 1.98 in 2022, 1.94 in 2026), so I don't credit that to a response.
  - **Margin left:** as a rough yardstick, the league's 2026 success rate (all bases, all outs) sits about 2.9 points above the one-out break-even for second, against about 6 in 2023.
- **Running is a stable trait; one season's success rate is mostly noise.** For the same runner in consecutive seasons:
  - **Attempt rate:** r = 0.77 (0.75 to 0.80; 2,883 pairs).
  - **Success rate:** r = 0.15 (0.06 to 0.24; 476 pairs with 10+ attempts in both).
  - **Savant's runs per 100 opportunities:** r = 0.28 (0.23 to 0.33).
  - **Sprint speed:** r = 0.95.
  - Speed does predict success: the speed term in the success model has z ≈ 9. A single season's rate on 10 to 40 attempts is mostly binomial noise around that.

![Steal attempts per team-game and success rate, 2016–26](figures/2026-stolen-bases-trend.png)

## What a club does with it
- **Advance scouting and coaching:**
  - Use the after-era curve as the starting point for a green-light chart, not the old one. Runners at 26.5 ft/s who attempt now make it about 76.9% of the time. That is above break-even for second with nobody out (71.4%) or two outs (69.7%), and close to it with one out (74.1%).
  - The chart describes chosen attempts. A coach's read of the pitcher's time to plate and the count still decides the pitch.
  - Stealing third with two outs needs 92.5%. Almost no one reaches that.
- **Pro scouting:**
  - Price a runner on sprint speed and attempt volume, which repeat.
  - Regress one season's success rate hard toward what his speed predicts.
- **Pitching and catching:**
  - The league's success rate has slid every year since 2023, and pickoffs per opportunity are up.
  - This data can't say whether pitchers, catchers or runners drive the slide. The next version would test it (see Limits).

## Findings
### 1. The league's running game
| Era | Attempts per team-game | Success rate |
|---|---|---|
| 2016–22 (2020 out) | 0.68 | 73.5% |
| 2023–26 | 0.91 | 78.5% |

By season (MLB Stats API team hitting, regular season):
- **Attempts per team-game:** 0.68 in 2022, 0.90 in 2023, 0.94 in 2024, 0.88 in 2026.
- **Success:** 75.4% in 2022, 80.2% in 2023, 79.0% in 2024, 77.0% in 2026.

### 2. Break-even rates (my run expectancy, Statcast 2024–26 pooled)
| Steal of | 0 outs | 1 out | 2 outs |
|---|---|---|---|
| Second (runner on first only) | 71.4% | 74.1% | 69.7% |
| Third (runner on second only) | 79.3% | 68.6% | 92.5% |

Break-even = (RE(before) − RE(caught)) / (RE(safe) − RE(caught)), where RE is the mean runs from the start of a plate appearance to the end of the half-inning in that base-out state. Single-season break-evens move by a few points (in the saved output), so read these to the nearest few points.

### 3. Same speed, better results: the decomposition
![Success rate and attempts per opportunity by sprint speed, before and after 2023](figures/2026-stolen-bases-speed.png)

| Among Savant's qualified runners | Before | After | After-era runners under the before-era fit | Who ran | The rules |
|---|---|---|---|---|---|
| Success rate | 74.8% | 80.4% | 75.4% | +0.6 (+0.0 to +1.2) | +5.1 (+3.9 to +6.3) |
| Attempts per opportunity | 1.03% | 1.34% | 1.12% | +0.09 (+0.02 to +0.17) | +0.22 (+0.14 to +0.31) |

For a runner at the average attempting speed (28.16 ft/s), the pooled success model puts the after-era odds of success at 1.34 times the before-era odds (1.25 to 1.44). The attempters themselves are barely faster: their attempt-weighted sprint speed rose from 28.08 to 28.24 ft/s.

| Sprint speed | Success on attempts, before | After |
|---|---|---|
| 25.0 ft/s | 61.5% | 73.4% |
| 26.5 ft/s | 68.5% | 76.9% |
| 28.0 ft/s | 74.7% | 80.1% |
| 29.5 ft/s | 80.1% | 82.9% |

On Savant's 2026 leaderboard, 91.7% of the 435 qualified runners are faster than the after-era break-even speed and 41.1% are faster than the before-era one. Both describe runners who chose to attempt.

### 4. Leads barely moved
Weighted by opportunities, Savant's average primary lead was 11.72 ft before and 11.60 ft after. On steal attempts themselves, weighted by attempts, the primary lead grew from 12.13 to 12.33 ft and the secondary lead from 23.82 to 24.01 ft. A fifth of a foot is small next to the 4.5 inches the bigger bases took off the distance between first and second. So the gain doesn't come mainly from bigger leads. Better jumps under the disengagement limit are a likely candidate, but this data doesn't measure jumps.

### 5. Who repeats
| Runner metric, season to next season | r | 95% interval | Pairs |
|---|---|---|---|
| Sprint speed | 0.95 | 0.94 to 0.95 | 2,883 |
| Attempt rate | 0.77 | 0.75 to 0.80 | 2,883 |
| Savant runs per 100 opportunities | 0.28 | 0.23 to 0.33 | 2,883 |
| Success rate (10+ attempts both years) | 0.15 | 0.06 to 0.24 | 476 |

### 6. 2026 leaders in Savant's basestealing runs
| Runner | Team | Runs | SB | CS | Picked off | Sprint speed |
|---|---|---|---|---|---|---|
| Nasim Nuñez | WSH | 5.5 | 39 | 5 | 0 | 29.7 |
| Bobby Witt Jr. | KC | 4.3 | 36 | 4 | 2 | 30.1 |
| Pete Crow-Armstrong | CHC | 4.0 | 34 | 5 | 1 | 29.5 |
| Bryson Stott | PHI | 3.9 | 22 | 0 | 0 | 28.3 |
| Esteury Ruiz | MIA | 3.5 | 32 | 5 | 1 | 29.9 |

Savant's counts can differ from a runner's season line. The leaderboard's steal and caught-stealing totals are what Savant's run value uses.

## Method
- **Grain:**
  - League: one row per team-season (MLB Stats API team hitting).
  - Runners: one row per runner-season on Savant's basestealing run value leaderboard (type Batter), joined by MLBAM id to Savant sprint speed.
  - The leaderboard lists qualified runners only: about 426 a season, each with at least 162 opportunities.
  - An opportunity is Savant's `n_init`. It runs about 98 per game, close to one per pitch with a runner on and the next base open.
- **Coverage:** the qualified runners hold 73.9% of all attempts before and 72.0% after. The rest belong to runners below the qualifying line. The share is close in both eras.
- **Models:**
  - Both are binomial GLMs (logistic regression on counts), fit by iteratively reweighted least squares in `baseball.stats.binomial_glm`, with standard errors clustered by runner.
  - Success: steals out of attempts, on sprint speed centered at 28.16 ft/s (the attempt-weighted mean outside 2020).
  - Attempts: attempts out of opportunities, on speed and speed squared.
- **Decomposition:**
  - I fit the before-era model and apply it to the after-era runners, weighted by their attempts (success) or opportunities (attempts).
  - "Who ran" = that counterfactual minus the before rate. "The rules" = the after rate minus the counterfactual.
  - Intervals: 1,000 bootstrap resamples of runners, keeping all of a runner's seasons together. The break-even speeds get the same bootstrap.
- **Run expectancy:** mean runs from the first pitch of each plate appearance to the end of its half-inning, by bases and outs, from regular-season Statcast 2024–26. I left out the bottom of the 9th, where walk-offs cut innings short, and every extra inning, where the automatic runner starts on second.
- **Pop time:** Savant's average pop time to second on stolen-base attempts, weighted by each catcher's throws.

## Limits
- **Selection:** success rates are measured on attempts runners chose to make. The after-era curve says how chosen attempts went, not what every runner at that speed would do if sent more often.
- **One package, no control group:** the timer, the disengagement limit and the bigger bases arrived together in 2023, and the timer changed again in 2024. This design can't say which one did it.
- **No pre-2024 run expectancy here:** break-even rates come from 2024–26. The before-era break-even is assumed, not measured.
- **Qualified runners only:** the runner analysis covers about three quarters of attempts. Its "runs" are Savant's own model, which I don't rebuild.
- **The defense's side isn't modeled yet:** the next version would add pitcher time to plate, disengagement counts and catcher arm strength and exchange time by season, to test where the slide since 2023 comes from.
- **Speed is measured on competitive runs, not steals:** a runner's jump and read are not in it, so part of "the rules" in the decomposition may be better jumps that the rules allowed.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← IL early warning](2026-il-early-warning.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Stolen bases in the pitch-timer era: how much the 2023 rules changed, and for whom (MLB 2016–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-stolen-bases-pitch-timer.md</sub>
<!-- /portfolio:footer -->
