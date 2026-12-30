# Log

Newest first. One entry per working session: what was built, what was decided, what was learned.

## 2026-12-30: Morejón price now names the shoulder
**Changed**
- **The medical review covers the elbow and the shoulder.** The price condition had named only the elbow. Changed in the report, its PDF and one-page data, the bullpen one-page and the offseason page. The price, grade and role are the same.

## 2026-12-29: Morejón report, two corrections
**Changed**
- **Longest 2026 outing: 38 pitches, not 40** (July 5 and Aug. 18, MLB Stats API game log), and 15 of his 76 outings reached 25 pitches, not 17. Fixed in the report, its PDF and one-page data, the portfolio page and the October log entry.
- **Health is now the full big-league injured-list record.** It had left out his shoulder: an impingement in Aug. 2019, inflammation in June 2022, and the stiffness that kept him out of NLDS Game 3 on Oct. 6, 2026. The bullpen memo and its one-page say so too.
- **The earned-run split is through May 9, not May 10,** and the page now says he was tougher on left-handers (.461 OPS, .609 for right-handers).
- **The PDF is the December version,** with command, time to the plate and fielding from video. No grade, price or role changed in this fix.

**Learned**
- **Read the full transaction list for injuries,** and the news from his last month. The injured list alone missed October.
- **Counting Savant rows overstates pitches thrown.** Automatic balls and strikes get rows of their own: his Aug. 12 outing has 40 rows and 35 pitches. Use the game log for pitch counts.

## 2026-12-20: which Triple-A Statcast skills carry to the majors
**Changed**
- **New report:** [which Triple-A Statcast skills carry to the majors](reports/2026-aaa-statcast-translation.md). Every regular-season pitch in Triple-A and MLB for 2023–26 from Baseball Savant's search CSVs, one request per day, pulled 2026-12-21 UTC: 2,709,811 Triple-A pitches (8,911 games) and 2,861,903 MLB pitches (9,718 games).
  - A call-up pair is a player's Triple-A pitches before his first MLB game of a season against his MLB pitches that season: 315 hitter pairs and 306 pitcher pairs with 100 plate appearances (batters faced) before the call-up and 50 after.
  - With sampling noise out, a hitter's whiff rate, EV90, strikeout rate, zone contact and chase carry at 0.89 to 0.94 (whiff 0.94, 0.88 to 0.99); xwOBA at 0.66 and wOBA at 0.36. A pitcher's velocity, extension and ride carry at 0.95 to 0.98, strikeouts at 0.84, xwOBA allowed at 0.39.
  - Shifts for the same hitter: whiff +2.4 points (1.9 to 2.9), strikeouts +5.2, xwOBA −43 points, EV90 −1.0 mph. Pitchers: whiff −3.9, strikeouts −4.2, xwOBA allowed +29, velocity +0.29 mph.
  - Hitters sent back to Triple-A the same season (258) return to their old whiff and strikeout rates (0.0 and +0.2 points), so those shifts are the level. Their EV90 is 1.0 mph lower after the return than before the call-up, so the EV90 shift is mostly a hot stretch ending; 0.19 mph of it is the smaller MLB sample.
  - Fit on 2023–24 call-ups and scored on 2025–26: Triple-A xwOBA, K% and BB% forecast a hitter's MLB xwOBA at 31.9 points of error against 33.7 for wOBA, K% and BB% (gap −1.8, −3.5 to −0.5, p = 0.006 with the fit redrawn; q = 0.11 across 18 comparisons, so borderline). For pitchers no Statcast line beats the stat line, and no Triple-A line forecasts xwOBA allowed better than the MLB average.
  - Raw Triple-A wOBA times one factor misses a hitter's MLB xwOBA by 41.2 points; calling him the average call-up misses by 34.4.
  - Call-ups had been 30 points of wOBA better in Triple-A than the hitters who stayed down (1.2 talent SDs), so the pairs are a chosen group and the report says so.
- **New modules:** `baseball/ingest/savant_minors.py` (day-by-day pulls for both levels, resumable, with `market/savant/minors/manifest.json`) and `baseball/evaluation/aaa_translation.py` (flags, park and league effects, split-half regression constants, call-up pairs, the translation table, the forecast test, the selection table, the checks on the shifts, the plate-depth check). Saved output in `reports/outputs/aaa-statcast-translation-2026.json`; two figures; thirteen tests on made-up data.
- **Linked** from the README table, the department table and the report pages, between outfield defense and the roster engine. The README's test count is 756 on this branch (`uv run pytest -q`).
- **Opened as a pull request,** then revised after one independent review pass (next four points). The revised version has not been reviewed again.
- **Review fix, the regression constants:** my first fit of M ran across players (squared distance from the season mean against 1 / n). Playing time is tied to talent, so that fit read the gap between part-time and full-time players as noise: it put M for a Triple-A pitcher's wOBA allowed near 10,000 batters and pushed the noise-removed correlations to 1.0 and above. M now comes from split halves of each player-season's games. The first write-up's "skills carry at a correlation I can't tell from 1" is withdrawn; it is about 0.9.
- **Review fix, the league gap:** I had used hitters who moved between the two Triple-A leagues to correct pitchers' numbers too. Pitchers now use pitchers who moved (22 points of wOBA from hitters, 11 from pitchers). Pacific Coast League pitchers still lose more in MLB than International League pitchers after it (xwOBA allowed +38 against +24), and the report says the pooled pitcher rows average two numbers.
- **Review fix, the forecast intervals:** the first version redrew only the scored call-ups, which put the hitter xwOBA result at q = 0.02 after correction. Redrawing the training call-ups and refitting puts it at q = 0.11. The report leads with the second and shows both.
- **Review fix, the shifts:** the first version called 1.0 mph the EV90 discount and said the every-pair and by-season rows agreed. The returned-hitter check, the sample-size check and the MLB-floor rows are new, and the EV90 answer changed.

**Learned**
- **Savant's minors search needs `minors=true` and the season in `hfSea`.** Without them it answers 200 with a header and no rows.
- **Statcast measures the plate crossing at mid-plate in Triple-A in all four seasons** and at the front edge in MLB through 2025 (mid-plate in 2026). I checked one day per level and season by flying the fitted path back to the release point: the miss is 0.05 in. at the depth in use and 1.0 in. at the other. The hitter chase shift is −0.2, +1.5, +1.3 and then +4.5 points, but 2026 is also MLB's first season with challenges, so I can't separate the two.
- **Home minus road overstates a park by K / (K − 1)** when a club's road games are spread over the other K − 1 parks of its league; my made-up league caught it (a 0.080 bump read as 0.107). And the two Triple-A leagues never meet, so the gap between them has to come from players who appeared in both: the Pacific Coast League takes 1.2 in. off four-seam ride for the same pitchers.
- **A fit of squared deviations on 1 / n is not safe when the sample is tied to the skill.** Split halves are. The outfield defense study uses the across-player fit; it should be checked the same way.
- **A same-season call-up pair needs a same-level control.** Without the hitters who were sent back I would have published a 1.0 mph EV90 discount that is mostly timing.
- **Bat speed and swing length are empty for every Triple-A pitch** (0 of 2,709,811), so bat tracking at Triple-A is not available publicly.

## 2026-12-19 (later): pitch tunneling, a planned test with 2026 held out
**Changed**
- **New report:** [does tunneling add anything beyond stuff?](reports/2026-pitch-tunneling.md), with its [analysis plan](reports/2026-pitch-tunneling-plan.md). Statcast pitch-level data for the 2024–26 regular seasons from Baseball Savant, pulled 2026-12-19: 2,126,611 pitches with a complete trajectory and 1,577,992 back-to-back pairs.
  - I committed the plan before any outcome was fit (`6b31fbf`), then the 2024–25 results and three amendments (`b140391`), and only then built and fit 2026.
  - On 2026, one SD (5.5 in.) more separation from the previous pitch at the commit point (0.167 s from the plate) goes with 0.33 fewer whiff points on the next, different pitch (95% interval −0.55 to −0.11, p = 0.003; 183,532 swings).
  - The gap over a placebo pitch the hitter never saw is −0.23 (−0.53 to +0.07, p = 0.14): not detected, so the planned rule is not met. Pooled over 2024–26, as description, it is −0.17 (−0.35 to +0.00, p = 0.053).
  - Added to a whiff model fit on 2024–25, the real path makes 2026 log loss slightly worse (+0.00021, +0.00009 to +0.00033; mean of five fits) and is not clearly better than the placebo path (−0.00011, −0.00024 to +0.00002).
  - On chases (−2.50 points per SD) and run value (−0.18 runs per 100) the placebo matches the real partner (differences +0.02 and −0.02), so those describe the pitch's own path.
  - Called strikes in the zone are the one secondary outcome where the real partner differs from the placebo (−1.13 points per SD, −1.50 to −0.75; −0.74 with the previous location held).
  - Same pitch type twice in a row: a wider gap goes with more whiffs (+0.52 points per SD in 2026, +0.20 to +0.85; +0.31 pooled; +0.17, −0.06 to +0.41, in 2024–25; described, not a planned test).
  - A pitcher's average tunnel separation for a pair repeats (0.76 with the pair's league average out) but pitchers differ by only 1.05 in., worth 0.04 to 0.06 whiff points.
- **New module:** `baseball/edge/tunneling.py` (`uv run bb tunneling build | fit-dev | fit-2026 | describe | save | figure`): flight from Statcast's nine-parameter fit anchored at the plate crossing, pairs with real, placebo and lead partners, the fixed-effects fits with a real-minus-placebo contrast, the forecast test, repeatability and the between-pitcher fit. Saved output in `reports/outputs/pitch-tunneling-2026.json`; one figure; twelve tests.
- **Linked** from the README table, the department table and the report index, between shape exposure and the exposure-aware hook. The README's test count is 743 on this branch (`uv run pytest -q`).
- **Opened as a pull request,** then corrected after one independent review pass (next two points). The corrected version has not been reviewed again.
- **Review fix, the 2026 anchor:** my first 2026 run anchored every path at the front of the plate. In 2026 Statcast's plate crossing is at mid-plate, 8.5 in. deeper (the fitted path misses the listed release point by 0.99 in. with the front-of-plate anchor and 0.05 in. with mid-plate; the reverse in 2024–25). I anchor 2026 at mid-plate and measure everything at the front edge in all seasons. The first run had the placebo gap at −0.28 (p = 0.06) and −0.19 pooled (p = 0.035); the verdict under the rule is the same on both runs.
- **Review fix, the forecast:** one fit per feature set was seed-dependent, so each prediction is now the mean of five fits.

**Learned**
- **A tunnel number needs a placebo.** Taken alone it is one of the strongest predictors of chases in the file, and a pitch the hitter never saw predicts them just as well.
- **A lead placebo does not work inside a plate appearance.** The next pitch's separation from this one has a coefficient of −1.92 whiff points: where the next pitch goes follows what just happened.
- **Statcast's `plate_x` and `plate_z` moved from the front of the plate to mid-plate in 2026.** Flying the fitted path back to the listed release point is the check that shows it; any study that rebuilds trajectories across seasons needs the same check.
- **A threshold I wrote into the plan was mis-sized:** 0.3 whiff points is about a thirtieth of one SD of expected whiff (8.6 points), not a tenth. I kept the threshold and said so in the report.

## 2026-12-19: catcher defense after ABS, framing against blocking and throwing
**Changed**
- **New report:** [catcher defense after ABS](reports/2026-catcher-defense.md), from Baseball Savant's catcher framing, blocking and throwing leaderboards for 2018–26 (pulled 2026-12-19): 981 catcher-seasons with blocking, 927 with throwing, 538 qualified for framing; 1,616,343 block chances and 23,854 steal attempts.
  - Framing was 78% of the spread in qualified catchers' season totals in 2023–25 and 70% in 2026. Throwing went from 13% to 23% (+9.5 points, 95% interval +1.7 to +19.0, borderline); blocking stayed at 9% and 8%.
  - With sampling noise out, framing's real spread fell from 5.4 runs over a regular's season to 3.8; blocking is 1.0 and 0.9, throwing 1.3 and 1.0.
  - M = 887 called pitches for framing, 2,642 block chances for blocking and 65 steal attempts for throwing; persistence a year later 0.62, 0.86 and 1.00 (capped). A regular's season is 86%, 51% and 37% signal.
  - With constants fit only on earlier seasons, framing plus regressed blocking and throwing has an error of 5.56 runs on next season's total against 5.95 for framing alone across 2024–26 (gap −0.39, −0.60 to −0.18). On 2026 alone it is 4.96 against 5.23 (−0.27, −0.67 to +0.16).
  - A forecast run of framing was worth 0.69 runs in 2026, against 1.25 and 1.29 in 2024 and 2025.
- **New data modules:**
  - `baseball/ingest/savant_catching.py` pulls the three leaderboards for each season into `market/savant/catching/`, with a manifest of URLs, pull dates and row counts.
  - `baseball/ingest/catcher_pitches.py` reads MLB Stats API play-by-play and box scores (7,288 games, 2024–26, pulled 2026-12-19) into one row per pitch that was taken or swung through, with the catcher behind the plate, the bases before the pitch, and whether it was a wild pitch or passed ball.
- **New study module:** `baseball/evaluation/catcher_defense.py`: the three parts on one runs scale, shares of the spread by era with catcher-bootstrap intervals, a variance model with the sampling noise taken from the expected counts, forecasts scored on 2024, 2025 and 2026, a 2027 line for 56 catchers, and my own blocks above average from play-by-play. Tests in `tests/test_catcher_defense.py`.
- **Check against Savant:** my blocks above average match Savant's at r = 0.93, 0.94 and 0.92 for 2024, 2025 and 2026 (64, 65 and 68 catchers with 1,000 or more chances); my block chances per catcher match at 0.9996 or better.
- **Linked** from the [catcher framing report](reports/2026-catcher-framing.md), the README table and the report index. The README's test count is 731 on this branch (`uv run pytest -q`).
- **Opened as a pull request** for review.
- **Review pass (same day):** it recomputed the counts, the run value per block, the shares table, the year-to-year correlations, the constants and the forecast errors from the raw files and they matched. I made these changes:
  - The change in shares between eras now resamples the same catchers in both eras, and the report calls throwing's rise and framing's fall both borderline.
  - Framing's signal share and persistence are given as a range (86% and 0.62 with my noise constant, 72% and 0.75 fitted from Savant's list), since the constant is not pinned down.
  - The play-by-play parser takes a replaced runner off his base when a pinch runner moves; I pulled the games again. Block chances moved by about 300 a season and the agreement with Savant did not change (0.93, 0.94, 0.92). Eleven tests now.
  - I withdrew my explanation for counting 3% fewer chances than Savant (bases-empty third strikes); the gap is unexplained.
  - The club section now says a typical catcher moves about 5 places, not ten.

**Learned**
- **Statcast's pitch file doesn't mark a wild pitch or passed ball in the middle of a plate appearance;** the league's play-by-play does, as a runner movement tied to the pitch.
- **Savant's framing list is too narrow to fit a noise model on:** every catcher on it has 2,500 or more called pitches, so noise and talent can't be separated from it alone. My own framing file, which has part-time catchers, gives the noise.
- **Blocking has about 29% more scatter than rare-event counting explains,** most likely the pitching staff.

## 2026-12-18 (later): the outfield defense study is merged
**Changed**
- Merged the outfield defense pull request (#20) into main. The README's test count is now 720 (`uv run pytest -q` on the branch, 2026-12-18: 720 passed, 3 skipped because they need the pitch data).

## 2026-12-18: what outfield defense repeats, and how it ages
**Changed**
- **New report:** [what outfield defense repeats, and how it ages](reports/2026-outfield-defense.md), from Baseball Savant's catch probability, outfield jump, Outs Above Average and sprint speed leaderboards for 2016–26 (pulled 2026-12-18): 3,232 outfielder-seasons, 107,318 starred opportunities.
  - One season of OAA per 100 opportunities is half signal at M = 39 opportunities (95% interval 28 to 54), so a regular's season is about 72% the player.
  - Sprint speed (r = 0.91), reaction (0.82) and route (0.82) repeat better for regulars than OAA itself (0.68).
  - Age takes sprint speed (0.18 ft/s a year against the league, 0.15 in absolute terms, at every age) and burst; reaction and routes change little. At 30 OAA falls about one out per 100 opportunities a year (0.8 with year one regressed toward its age band, 1.1 without). The loss does not measurably speed up with age.
  - Fit through 2023 and scored on 2024–26, three-year OAA plus the parts and age has an error of 6.27 per 100 against 6.59 for three-year OAA alone (gap −0.32, −0.56 to −0.10). Across years one of any length, last season's OAA taken as is (9.38) is worse than calling everyone average (8.88); after 75 or more opportunities it is 6.41 against 6.01 regressed.
  - Savant's fielding runs prevented is 0.89 runs per out above average for outfielders (r = 0.996).
- **New data module:** `baseball/ingest/savant_fielding.py` pulls the four leaderboards for each season into `market/savant/fielding/`, with a manifest of URLs, pull dates and row counts.
- **New study module:** `baseball/evaluation/outfield_defense.py`: a method-of-moments variance model (talent spread, M and year-to-year persistence from season totals), delta-method aging with year one regressed first, forecasts with a 2024–26 holdout, a 2027 projection for every 2026 outfielder, and the runs check. Eleven tests.
- **Review pass (same day):** it recomputed the sample, the year-to-year correlation, the variance model and the test-set errors from the raw files and they matched. I made these changes:
  - Year one is regressed toward its age band's mean, not the league mean; regressing toward the league mean had manufactured a loss that grew with age.
  - The speed loss is given in absolute terms as well as against the league.
  - The raw-rate result is shown by the size of year one.
  - Took out two sentences the data did not test, and added the limits on who gets a second season, model choice and multiple comparisons.
- **Opened as a pull request** for review.

**Learned**
- **Reaction is nearly all signal from the first few plays** (M under 4), and it trades off with route (r = −0.84 among regulars).
- **What year one is regressed toward decides the shape of an aging curve.** Toward the league mean, the yearly OAA loss grew by 0.23 per year of age; toward the age band's mean it is 0.09 with an interval that includes zero.

## 2026-12-16: swing kinematics, filtered the lab way
**Built**
- `baseball/video/kinematics.py`: gap fill (PCHIP, up to 5 frames), a zero-lag fourth-order Butterworth low-pass, Winter's residual analysis for the cutoff by joint and axis, events by the rules of `measure.py`, shoulder-line and hip-line separation and rates, the lead-knee angle, hip-to-shoulder peak timing, curves on a foot-plant-to-contact swing cycle, and typical error from two passes. `baseball/video/retrack.py` finds each measured swing's clip again from its play id and tracks it twice, the second time on mirrored frames. `bb swing-kinematics [--track]` runs it.
- Report `reports/2026-swing-kinematics.md` with one figure, on the 59 measured home-run swings of Arozarena (23), Chisholm (12) and Lowe (24) from MLB's highlight clips (MLB Stats API content feed, found and tracked Dec. 16, 2026). 14 new tests: the filter math on made-up signals and the report's tables against `reports/outputs/swing_kinematics_summary.json`.

**Found**
- Residual analysis sets cutoffs of 3.6 to 4.7 Hz. Filtering cuts the pose model's wobble (peak shoulder-line rate: typical error 2.4 to 0.7 torso lengths a second; hip-to-shoulder timing 26.5 to 17.2 ms) and takes 40% off the peak shoulder-line rate.
- Every single-swing measure has a smallest real change larger than the spread between a hitter's swings. Hip-to-shoulder timing needs 47.6 ms, close to three frames, so one camera at 60 frames a second can't grade one swing's sequence. The lead-knee angle at foot plant repeats best (typical error 3.1 degrees).
- Gap-filled only, the contact frame matches my first study's on 58 of 59 swings, so the tracking was reproduced before anything was filtered.

**Decided**
- The report opens on what this is not: 2D, one broadcast camera, about 60 frames a second, blind to depth, and never to be set beside lab or in-stadium values.
- Residual analysis runs on the stride and swing only (1.3 s before contact to 0.2 s after). On the whole shot, the seconds of standing still pulled the cutoffs lower.

## 2026-12-15: the README says "passing tests"
**Changed**
- The README called the tests "hand-checked" and counted 710. My wording is "passing tests". The line now reads "708 passing tests" from the full run on main (`uv run pytest -q`, 2026-12-15: 708 passed, 3 skipped because they need the pitch data), and the pipeline diagram's label matches.

## 2026-12-14: how bat speed ages
**Changed**
- **New report:** [how bat speed ages](reports/2026-bat-speed-aging.md), the part of the bat-tracking work the Atlas and `bat_power.py` did not cover.
  - 724 pairs of consecutive seasons from 432 hitters with 150+ competitive swings in each (Baseball Savant bat-tracking leaderboard and MLB Stats API, 2024–26, pulled 2026-12-14).
  - Hitters aged 20–23 add 0.65 mph a year; hitters 32 and older change by -0.12 (-0.26 to +0.01). The yearly change falls 0.06 mph per year of age (0.04 to 0.08), 0.035 from age 26 up.
  - Survivor bias: weighting for who came back, a looser second-season bar and a pessimistic 25th-percentile scenario for the missing hitters leave the slope between 0.057 and 0.064; the scenario moves the 34-and-older band from -0.04 to -0.32 mph a year.
  - A mph of bat speed goes with 13 points of ISO the same year (9 to 17); 0.83 of a bat-speed change is still there a year later; two years on the ISO link is +4.7 points per mph (-1.1 to +10.5); a drop does not predict a second power drop (-2.6, -7.9 to +2.6).
  - The 15 largest 2025-26 drops and the free agents on the saved top-50 list, with ISO in both seasons and the ISO change the bat-speed change accounts for.
- **New data module:** `baseball/ingest/savant_bat_tracking.py` saves one hitter-season panel (`reports/outputs/bat-speed-aging-panel.json`, 1,981 rows) with a manifest of URLs and pull dates in `market/savant/bat_tracking/`.
- **Tests:** `tests/test_bat_speed_aging.py`, the math on made-up hitters and the report's numbers against the saved output.
- **Review pass (same day):** every number matched the saved output except four table cells rounded twice. I made these changes:
  - Withdrew the reading that a bat-speed drop makes the lower ISO a hitter's new level. Bat speed accounts for a slice of a drop (Daulton Varsho: about 35 of 176 points), and I added the two-year ISO check, which is weaker than the bat-speed persistence.
  - Reported the slope from ages 24 and 26 up and unweighted, since the youngest hitters carry much of it; dropped the claim of a decline after 30 from the figure title; pooled ages 32 and up.
  - Said what the survivor weights can't correct, added the hitters who came back part-time, and called the 25th-percentile column a scenario, not a bound.
  - Added 2025 PA and a small-sample mark to the drops table, wrote tables from unrounded values, and gave signing lines in full.
- **Opened as a pull request** for review.

**Learned**
- Swing-to-swing noise is the wrong bar for a season-over-season bat-speed change: it is about 0.25 mph for the median hitter, while real changes spread with a standard deviation of 1.05 mph.
- The paired hitters as a group gained bat speed in both pairs of seasons, so with three seasons I can report the age slope but not a peak age.
- A change that persists in the input (bat speed) does not mean the output that moved with it (ISO) persists; that has to be tested on its own.

## 2026-12-14 (earlier): the README's test count
**Changed**
- The README said "About 650" hand-checked tests. I counted them on main (`uv run pytest --collect-only -q`, 2026-12-14): 710. The line now gives the count.

## 2026-12-09: stolen bases in the pitch-timer era
**Changed**
- **New report:** [stolen bases in the pitch-timer era](reports/2026-stolen-bases-pitch-timer.md).
  - Attempts per team-game rose from 0.68 (2016–22) to 0.91 (2023–26) and success from 73.5% to 78.5%.
  - Among Savant's qualified runners, the success gain at the same sprint speed is +5.1 points (+3.9 to +6.3), against +0.6 from who ran.
  - The break-even speed for stealing second fell from 27.8 to 25.3 ft/s.
  - The league has given part of it back since 2023.
  - Attempt rate repeats year to year (r = 0.77); success rate barely does (r = 0.15).
- **New data module:** `baseball/ingest/savant_running.py` saves Savant's runner, sprint speed and pop time leaderboards and the MLB Stats API team totals for 2016–26 in `market/savant/running/`, with a manifest of URLs and pull dates.
- **New shared function:** `baseball/stats.py` gets `binomial_glm` (logistic regression on counts with runner-clustered standard errors), with tests.
- **Review pass (same day):** the numbers all matched the saved output. I made these changes:
  - Named the population behind each rate.
  - Marked the speed curves as rates of chosen attempts, and added bootstrap intervals to the break-even speeds.
  - Called Savant's leaderboard "qualified runners".
  - Added leads on attempts.
  - Stopped crediting falling pop times to the rules, since they were already falling before 2023.
  - Took extra innings out of run expectancy because of the automatic runner.
  - Added the 2024 timer change.
- **Opened as a pull request** for review.
## 2026-12-06: the hierarchical whiff model, refit in brms
**Built**
- **`reports/r/whiff_brms.R`:** the PyMC study's models in R with brms on Stan (cmdstanr), with the same counts, priors and 2026 holdout: pooled, no pooling, hierarchical, and two-season with the year-to-year correlation rho. It runs the prior and posterior predictive checks, PSIS-LOO and exact 10-fold cross-validation. `reports/r/brms_compare.py` scores the forecasts with the PyMC script's own code. `reports/r/renv.lock` pins the R packages; `tests/test_brms_whiff.py` checks the page against the saved output.
- **What it found:** brms and PyMC give the same forecasts. RMSE is 4.93 against 4.94 with 2025 plus rho, and 4.69 against 4.69 with two seasons. The paired bootstrap intervals cover zero, and the 95% intervals make the same call on 519 of 520 hitters. rho is 0.917 against 0.918. There's a page section on when I'd use each on a staff.

**Learned**
- **The two-season model's league means mix slowly.** At 1,000 draws per chain R-hat was 1.020, and 1.017 at 2,000. At 4,000 it is 1.005.
- **PSIS-LOO breaks with one parameter per hitter:** 605 of 672 hitters have Pareto k above 0.7. It called hierarchical against no pooling a near tie (11 points of elpd, SE 13). Exact 10-fold CV puts the gap at 812 (SE 48).
- **The model fits regulars and misses part-timers.** The posterior predictive spread matches the 471 hitters with 166 or more swings (p = 0.76), but not all 672 (none of 200 replicated seasons spread as wide). It's the same model in PyMC, so the miss is shared.
- **The PyMC counts file labels hitters with the pitcher's name**, because Savant's pitch rows name the pitcher. No published number or page uses the name, so I compare by MLBAM id.

## 2026-12-04: IL early warning, the same question as a survival model
**Changed**
- **Finding 9 (new section of the IL early-warning page):** a discrete-time hazard on pitcher-outing intervals. Each interval ends at the next outing, 14 days or the season's end, and is censored at a non-arm IL placement. It uses a complementary log-log with days at risk as the offset, is fit on 2024–25 and scored on 2026. Code `baseball/health/il_survival.py`, `bb il-survival 2026`; saved output `reports/outputs/il-survival-2026.json`; tests `tests/test_il_survival.py`.
- **What it found:** the 2 mph flag is 6.87 times the daily hazard (4.14 to 11.40) on 2024–25. On 2026 it adds a small ranking gain (AUC +0.007, +0.001 to +0.014) and no accuracy. Every drop together makes log loss worse (+0.0035), and the hazard doesn't beat the logistic model. At a budget of five alerts a week set on 2024–25, the flag model ran 6.4 a week on 2026, right 11.6% of the time, catching 16 of 173 stints. There's also a one-week watch list with the inputs behind each risk, and a comparison with the 2025 matched case-control study of UCL surgery. No earlier number on the page changed.
- **Opened as a pull request** rather than pushed to main, for review.

## 2026-12-03: a daily Statcast pipeline (Airflow, dbt, DuckDB or BigQuery)
**Built**
- **`pipeline/` and `baseball/pipeline/`:** one game date per run, through five stages:
  - extract from Savant and the MLB Stats API, landing the file untouched with a SHA-256 manifest
  - validate
  - load, replacing that date's partition
  - `dbt build` over staging, intermediate and marts, with tests on every model, plus source freshness
  - a run report and a `run_log` row
- **Two ways to run it:** an Airflow 3.4 DAG (retries with backoff, timeouts, catchup for backfills, a manual date via params) and `bb pipeline run --date [--to]`, which run the same stage functions. DuckDB by default; BigQuery with `GCP_PROJECT` and application-default credentials, using WRITE_TRUNCATE load jobs to the date's partition, so nothing needs DML and it fits the sandbox.
- **Data-quality checks** with a warning level and a failure level: schema, games against the schedule, nulls, physical ranges, duplicate pitch keys. On all 626 regular-season and postseason days of 2024-26 the failure levels stop none and the warnings flag 21 (`scripts/pipeline_dq_backtest.py`).
- **Two saved fixture days** (Sept. 27, 2026: 3,928 pitches, 14 games; Dec. 1, 2026: none) keep tests, CI, `make demo` and the Docker demo offline.
- **Tests:** 15 in `tests/test_pipeline.py`, with the fixture day's mart numbers pinned. 4 in `tests/test_pipeline_dag.py`, which run under Airflow, including a full `dag.test()` of the fixture day. A new CI workflow runs the dbt build, the Airflow tests and a Docker build.
- **dbt docs** published at `docs/dbt/`. Terraform for the BigQuery datasets, with the sandbox's 60-day expiration stated.

**Learned**
- **Savant's export names the batter in `player_name`** unless the request says `player_type=pitcher`. The first fixture pull had hitters at the top of the whiff list.
- **Single thresholds were too tight.** They would have stopped 21 real days (tracking outages, and the 18-inning World Series Game 3), so I split the checks into warn and fail levels.

## 2026-12-02 (later): market board, Soroka and Pivetta signed (28 of 38)
**Changed**
- **New signings before the lockout:** Michael Soroka with the Brewers (one year, $16.5M) and Nick Pivetta with the Nationals (one year, $10M). My call was closer on both. Hiromi Itoh's line now carries terms (Cubs, one year, $8M), so he is off the terms-pending list. He was never a call, because he has no MLB record.
- **Score (28 of 38):** my average AAV miss is $3.36M against MLBTR's $2.57M, mine is closer on 10, and the over/under Brier is 0.266. The packet's board is rebuilt; its labs are unchanged.

## 2026-12-02: the Dec. 1 deadline, written into the pieces that ran up to it
**Changed**
- **Outcome sections (as of Dec. 2):** the Skenes memo, and the Smith and Varland arbitration briefs. The agreement expired Dec. 1 and MLB locked out the players Dec. 2. No Skenes extension was signed. Smith and Varland were tendered and are unsettled, and arbitration is on hold. Varland qualified as a Super Two at the 2.133 cutoff. Nothing above the new sections was edited.
- **Skubal's $50M AAV is the new pitcher record,** so the Skenes memo's believability check now reads 8-28% above the record, not 25-50%. The band doesn't move.
- **Dated notes on the pages written toward Dec. 1:** README rows, the bullpen memo and the one-page, Morejón's report, Torres' evaluation and the draft memo. Morejón signed with Toronto (5 years, $115M, Nov. 29), Abreu with San Diego (3 years, $37.5M, Nov. 30) and Torres with Philadelphia (1 year, $12M, Dec. 1), all before the lockout.

## 2026-11-29 (later): both video studies through three outside review passes before sending
**Changed**
- **IL early warning, finding 8:** one rule for "raised out loud" (health or velocity raised by broadcasters, manager, club or a beat writer, that day or the next), applied to all 34. Castillo and Pérez (June 5) moved in, Aleman's trainer visit moved out (game-day evidence ties it to a batter). The split is now 4 visibly hurt, 6 raised out loud, 7 quiet against 0, 3 and 14; per stint 4, 5 and 6 of 15.
- **What the per-pitch video can and can't see:** my label-blind reads of every pitch called only 1 of the 17 true flags hurt; the exits happen between pitches. The reads are described as label-blind, not outcome-blind, and my two passes as consistency with myself.
- **The quiet flags:** about 5 to 6% were followed by an arm stint (2.5% to 12% with the projection from 17 coded false alarms to 147 carried), probably a little above the 3.6% base rate but not confirmed. The earlier "real, and small" claim is gone.
- **Fixed:** a parsing error that showed "release" as a delivery change in 19 outings (no read logged one); Statcast's first-versus-last release check is now saved (`scripts/il_video_statcast_check.py`); counts are computed in `scripts/il_video_summary.py`; sources now list Savant's per-pitch clips, MLB.com, Film Room, X, Instagram and Facebook.
- **Arozarena:** "late" is now set by contact point within his own height band (2026 tally 3/7/11, 2025 0/3/3; unbanded 4/7/10 and 1/3/2 reported too); swing 9 and swing 15 overturn both reads, and the report says so. Added the ISO + EV90 and ISO-alone projections (.188 and .193; range now .169 to .188), competitive-swing bat speed on high fastballs (−2.6 mph, against −4.7 on all swings), the Savant leaderboard file behind the percentile table, and `scripts/arozarena_review_checks.py`. Corrected two counts (balls in play, pitches under 3 ft), the "up and in" summary line, and the swing figure's posture note.

## 2026-11-29: IL early warning, every pitch of the 34 flagged outings
**Changed**
- **Every pitch, every frame, read twice blind:** all 1,555 pitches of the 34 outings from MLB's per-pitch clips (823,173 frames stepped), plus game-day video and posts for exits, mound visits and what was said that day. The two reads agreed on 33 of 34 outings.
- **Finding 8 rewritten:** 4 of the 17 true flags visibly left hurt and 4 more were flagged out loud that day (8 of 17 known or suspected on game day, up from 4); 9 looked normal on every frame. No delivery change in any outing on either read. The flag's value beyond game-day video is about 6%, 1.7 times the base rate (was 8%, 2.3 times).
- **Then X, Instagram and Facebook** (game day and the next day, all 34 outings): one more true flag was known by the next day (Burch Smith, a reported cortisone shot), so 9 of 17 were known or suspected and 8 looked normal everywhere; three false alarms were flagged in words (a trainer visit, illness, a grip explanation).
- `reports/outputs/il-video-every-pitch-2026.json` holds every outing's two reads and the game-day evidence; `tests/test_il_followup.py` checks the new table.

## 2026-11-28: Arozarena breakdown, a second independent read of all 41 swings
**Changed**
- **Every swing read twice.** The second read used every frame of MLB's 60 fps clip of each pitch (92 to 140 frames a swing, cropped to the hitter, with foot and contact close-ups) without seeing the first. The two reads agreed on 32 of 41 (78%, kappa 0.70).
- **Disagreements settled from the frames and Statcast's contact point.** On fastballs, "late" now means the deepest quarter of his own contact points; the camera can't see depth. The 2026 failure tally moves from 6 late, 7 fooled, 8 wrong path to 4, 7 and 10; 2025 from 3, 3, 0 to 1, 3, 2.
- **Swing 23 is a mis-hit, not a roll-over:** level path and a high two-hand finish on the first-base replay. The good-swing foot-down gap (133 vs 167 ms) shrinks to under a frame on the second read and is dropped as a finding.
- The swing table shows both reads, the contact-point percentile and the final call; `tests/test_approach_splits.py` checks the new tallies and the agreement count.

## 2026-11-28: IL early warning rerun, the run-up, two new signals, repeat flags and 34 outings on MLB.TV
**Rerun**
- **The Nov. 24 fixes are in the numbers now** (five missed arm wordings, pitch-clock automatic balls and strikes). 2026 arm stints in the main row 175 to 176; AUC 0.571 and 0.576 to 0.568 and 0.574; the 2026 refit 1.18 to 1.17 (p = 0.001); the 2 mph rule unchanged at 164 flags, 10.4%. Figures redrawn on white.

**Added**
- **"Why public data, and what this can't see":** what a club's own data would add, and why I did this as a public-data project anyway.
- **"How to read these numbers":** the baseline and z, the outcome, AUC, log loss, Brier, calibration, odds ratios, precision, lift, false alarms, recall, lead time and the interval and correction methods.
- **The run-up** (`baseball/health/il_followup.py`, figure `2026-il-run-up.png`): the mean drop is +0.43 mph in the last outing before a 2026 arm stint and about a tenth before that, against 0.78 mph of outing-to-outing noise.
- **Two new signals,** the in-game fade and breaking-ball and changeup velocity, scored like the tracking terms: neither adds anything (q = 0.92 for both).
- **Repeat flags:** two straight 2 mph outings went 8 of 20 on 2024–25 and 2 of 14 on 2026.
- **34 flagged 2026 outings coded blind from the MLB.TV broadcasts,** 17 followed by an arm stint and 17 false alarms matched on role: 4 of the 17 looked hurt on TV (all placed the next day), none of the false alarms did. Saved in `reports/outputs/il-video-coding-2026.json`.
- `tests/test_il_followup.py`; `tests/test_report_outputs.py` now reads the refit's p as 0.001.

**Decided**
- **No conclusion changed.** The flag is a same-day trainer check, the forecast gain isn't detected, and earlier warning needs a club's own data.

## 2026-11-27: Arozarena breakdown, second video study and the approach splits
**Added**
- **41 of his swings watched frame by frame on MLB.TV's archived broadcasts,** 28 from eight failure groups chosen before watching, each logged with release, foot down and contact times, a read (late, fooled, or on time with the wrong bat path) and a link to its Savant video page. Five have a second camera angle.
- **The approach splits** (`baseball/evaluation/approach_splits.py`): plate discipline, two-strike outcomes, batted-ball mix, high fastballs, soft stuff low and away, attack-region run value and a 13-zone hole map, with 17 season-over-season tests and Benjamini-Hochberg q-values. The strikeout drop is contact on two-strike chases (57.1% to 74.4%, q < .001); the swing got shorter, slower and met the ball 2.3 inches deeper; high-fastball bat speed fell 4.7 mph and launch angle on those balls from 25.6° to 8.6°; wOBA on contact ran .060 above expected, about 70% of it on line drives and fly balls.
- **A "How to read these numbers" section** defining every metric the report uses, a percentile table, and the hole-map figure (`scripts/arozarena_approach_figures.py`, Roboto Condensed added to `assets/fonts`).
- `tests/test_approach_splits.py`: the definitions on a hand-built season and the report's numbers against the saved outputs.

**Decided**
- **Tracking over the camera on timing.** By eye, his 2025 high-fastball misses looked later than 2026's; bat tracking on 305 swings says 2026's contact point was 3 inches deeper. That gap is about 2 ms, under one frame, so the report goes with the tracking.
- **The conclusion and the projection are unchanged:** .169 to .180 ISO for 2027, and call 6 stands.

## 2026-12-01: Ty France's terms; the board at 26 of 38
**Scored: market board** (MLB Trade Rumors' signing line, pulled Dec. 1, 2026)
- **Ty France:** Padres, six years and $45M, with a player option after each year, $7.5M a year. Under the board's rule a player option's years count as MLBTR states them. My call and MLBTR's were both $16.0M, so it is a tie and counts for neither side; my over/under was 0.50. He agreed Nov. 29, so his first-seen date stands.
- **So far (26 of 38):** my average miss $3.41M against MLBTR's $2.52M; mine closer on 8 of 26; over/under Brier 0.271 (coin flip 0.250).

**Fixed**
- **Signing lines that cite a source:** MLBTR's France line ends with a linked source, and reading the page left a bare "(" at the end of the line. The pull now drops it (`market._signing_line`, with a test). France also comes off the list of signings awaiting terms.

## 2026-11-30: Five more signed; the board at 25 of 38
**Scored: market board** (MLB Trade Rumors' signing lines, pulled Nov. 30, 2026)

  | Player | Deal | AAV | My call | MLBTR | Closer | My over/under |
  |---|---|---|---|---|---|---|
  | Clay Holmes | Dodgers, two years, $34M | $17.0M | $12.7M | $15.0M | MLBTR | 0.30, signed above |
  | Daulton Varsho | Phillies, one year, $12M | $12.0M | $12.2M | $10.0M | mine | 0.75, signed above |
  | Paul Blackburn | Yankees, two years, $12M | $6.0M | $8.8M | $7.5M | MLBTR | 0.70, signed below |
  | Steven Okert | Twins, one year, $7M | $7.0M | $7.5M | $7.0M | MLBTR | 0.60, at MLBTR's number (counts as not above) |
  | Matthew Boyd | Rays, one year, $13M | $13.0M | $9.6M | $13.0M | MLBTR | 0.15, at MLBTR's number (counts as not above) |

- **So far (25 of 38):** my average miss $3.20M against MLBTR's $2.28M; mine closer on 8 of 25; over/under Brier 0.272 (coin flip 0.250). MLBTR hit Okert and Boyd to the dollar. Ty France's terms are still unreported.

**Fixed**
- **Arozarena breakdown:** the opening line had lost its subject in the Nov. 30 edit ("Read twice frame by frame..."); it now reads "I read 41 of his swings, mostly failures, twice frame by frame...". Nothing else in the line changed.

## 2026-11-29: Toronto announces Morejón and Chisholm; four prediction calls resolved; the board at 20 of 38
**Scored: prediction log**
- **Call 1 (Morejón above $18.0M a year) is yes; call 5 (Chisholm over $87M) is no.** The Blue Jays announced both on Nov. 29 (MLB.com, Nov. 29, 2026): Morejón five years and $115M, $23.0M a year; Chisholm one year and $18.5M with a $16M player option for 2028, $34.5M with the option at face value. I had them at 0.55 and 0.30, both on the right side. With Skubal and Rogers, 4 of 15 have resolved: Brier 0.253, at the no-skill line.

**Scored: market board** (MLB Trade Rumors' signing lines, pulled Nov. 29, 2026)

  | Player | Deal | AAV | My call | MLBTR | Closer | My over/under |
  |---|---|---|---|---|---|---|
  | Seiya Suzuki | Padres, five years, $110M | $22.0M | $33.2M | $26.25M | MLBTR | 0.80, signed below |
  | Michael King | Padres, four years, $108M, opt-out after year two | $27.0M | $26.4M | $23.0M | mine | 0.70, signed above |
  | Luis Arraez | Yankees, three years, $45M | $15.0M | $17.3M | $16.0M | MLBTR | 0.60, signed below |
  | Shota Imanaga | Rangers, three years, $51M | $17.0M | $18.4M | $20.0M | mine | 0.40, signed below |
  | Alex Vesia | Mets, three years, $39M | $13.0M | $16.2M | $13.0M | MLBTR | 0.75, at MLBTR's number (counts as not above) |
  | Bryan Abreu | Padres, three years, $37.5M | $12.5M | $15.4M | $11.0M | MLBTR | 0.85, signed above |

- **So far (20 of 38):** my average miss $3.44M against MLBTR's $2.58M; mine closer on 7 of 20; over/under Brier 0.269 (coin flip 0.250). Suzuki is my worst miss ($11.2M): the extra fifth year spread his money thinner than either of us called.
- **Ty France** agreed with the Padres; no terms have been reported (The Athletic, Nov. 29, 2026). He is a called player, so he is scored once MLBTR's line carries terms; until then he sits in `market.TERMS_PENDING`.
- **Correction to last night's entry:** Chisholm's second year is a player option, not a club or mutual one (MLB.com, Nov. 29, 2026). The board's two years and $34.5M stand under its rule.
- **The bullpen memo's two targets are both gone:** Morejón to Toronto, and Abreu, the fallback, to San Diego at $12.5M a year. The memo's dated post-Dec. 1 update will say what that leaves the Rangers.

## 2026-11-28: Morejón to Toronto; two prediction calls resolve; the board at 14 of 38
**Scored: prediction log**
- **Call 2 (Skubal over $365M) is yes; call 3 (Rogers above $29.5M a year) is no.** The Mets made Skubal's nine years and $450M official on Nov. 25; the Cubs announced Rogers' five years and $120M ($24.0M a year) on Nov. 27 (MLB.com, Nov. 26 and Nov. 27, 2026; both figures from sources, and MLB's transactions list both signings on Nov. 25). I leaned the wrong way on both (0.40 and 0.60), so the log opens at a Brier score of 0.360 on 2 of 15 calls, worse than the 0.25 no-skill line so far.
- **Call 1 (Morejón above $18.0M a year)** waits on the club: he agreed with the Blue Jays on Nov. 28 to five years and $115M with a $15M signing bonus, $23.0M a year (MLB.com, Nov. 28, 2026, from a source; Toronto hasn't confirmed). It resolves yes once Toronto announces it.

**Scored: market board** (MLB Trade Rumors' signing lines, pulled Nov. 28, 2026)

  | Player | Deal | AAV | My call | MLBTR | Closer | My over/under |
  |---|---|---|---|---|---|---|
  | Adrián Morejón | Blue Jays, five years, $115M | $23.0M | $24.8M | $16.0M | mine | 0.95, signed above |
  | Tyler Mahle | Braves, two years, $40M | $20.0M | $15.9M | $18.0M | MLBTR | 0.35, signed above |
  | Nick Martinez | White Sox, two years, $44M | $22.0M | $20.1M | $21.0M | MLBTR | 0.45, signed above |
  | Jazz Chisholm Jr. | Blue Jays, two years, $34.5M, second year an option | $17.25M | $25.5M | $20.0M | MLBTR | 0.80, signed below |
  | Mauricio Dubón | Braves, three years, $30M | $10.0M | $9.3M | $9.0M | mine | 0.55, signed above |

- **So far (14 of 38):** my average miss $3.37M against MLBTR's $2.70M; mine closer on 5 of 14; over/under Brier 0.253 (coin flip 0.250).
- **Morejón is the board's best call yet:** $1.8M off against MLBTR's $7.0M. It is also the bullpen memo's outcome. My walk-away for the Rangers was four years, $64M; Toronto paid $115M over five, a record for a reliever, so the memo's no-bid above the walk-away is what a club following it would have done, and Abreu, the fallback, is still unsigned.
- **Chisholm is scored as MLBTR writes it,** two years and $34.5M, by the board's rule (MLBTR's stated years and guarantee). MLB.com calls it "a one-year deal" (Nov. 28, 2026), so the second year is probably a club or mutual option. If MLBTR's line changes, the next pull revises it. Prediction-log call 5 waits on the club's announcement and its terms.
- **Hiromi Itoh** signed with the Cubs, with no terms on MLBTR's line yet (ESPN, Nov. 27, 2026: terms not disclosed). I made no call on him.

**Changed**
- **A signing with no reported terms no longer stops the build.** The board's check lists any signing line it can't read; Itoh's has no terms because none have been reported. `market.TERMS_PENDING` names lines I've checked by hand, each with its source, and they stay unscored until MLBTR's line carries terms. Any other unreadable line still fails the test.

## 2026-11-27: The Levonas amateur report, my first public amateur sample
**Added**
- **[Chris Levonas (RHP, Wake Forest, 2027 draft)](reports/amateur/2027-draft-chris-levonas.md)**, with its [one page](reports/amateur/2027-draft-chris-levonas.pdf): OFP 55, a No. 3-4 starter if the fastball command gets to average, high-leverage reliever as the fallback; 1st round, picks 10-20, at full slot. Graded from public data only, with the look still needed written out. The README has a new "Amateur scouting" section for it, and the "What a club gets" row links it.

**Changed**
- **Report pages can live in a subfolder.** `docs/build_pages.py` writes the header and footer links relative to the report's own folder, so `reports/amateur/` pages link back correctly, and the link test now reads `reports/amateur/` too.

## 2026-11-26: README links for the R and Bayes studies; small fixes
**Added**
- **The R rebuild and the PyMC model are linked from the README** (a research-table row and the R&D row), with numbers copied from their own READMEs: M = 54.5 swings in R vs 54.7 in Python, 79 of 79 checks; RMSE 4.94 vs 4.95 on 520 hitters, 95% coverage 95.8% for both.

**Fixed**
- **README:** the bullpen memo row is dated Nov. 24, 2026 (the $64M walk-away's update), not Nov. 18. The test count reads about 650 (649 passed on this commit), not more than 400.
- **Morejón report:** the title and citation say "free agent", not "pending free agent"; he declined the qualifying offer Nov. 17. No grade changed.
- **Market pull:** a signing line's revision date stayed only on the night MLBTR changed the line; the next pull dropped it. It now stays (Loáisiga's Nov. 25 revision). No signings were new on the Nov. 26 pull; the board stands at 9 of 38.

## 2026-11-25: Six more signed; the board at 9 of 38
**Scored**
- **Six called players signed** (MLB Trade Rumors' signing lines, pulled Nov. 25, 2026):

  | Player | Deal | AAV | My call | MLBTR | Closer | My over/under |
  |---|---|---|---|---|---|---|
  | Kevin Gausman | Tigers, one year, $25M | $25.0M | $16.9M | $22.0M | MLBTR | 0.20, signed above |
  | Foster Griffin | Guardians, three years, $48M | $16.0M | $12.5M | $13.0M | MLBTR | 0.45, signed above |
  | David Peterson | Rockies, two years, $32M | $16.0M | $11.2M | $12.0M | MLBTR | 0.40, signed above |
  | Tyler Stephenson | Reds, three years, $30M | $10.0M | $9.0M | $7.5M | mine | 0.75, signed above |
  | Luis Robert Jr. | Orioles, one year, $12M | $12.0M | $14.3M | $14.0M | MLBTR | 0.55, signed below |
  | JoJo Romero | Padres, three years, $21M | $7.0M | $8.8M | $6.5M | MLBTR | 0.85, signed above |

- **So far (9 of 38):** my average miss $3.39M against MLBTR's $2.67M; mine closer on 3 of 9; over/under Brier 0.219 (coin flip 0.250). The night went to MLBTR: five of six went its way, and Gausman's one-year $25M is my worst miss yet ($8.1M). I had him falling at 35; the market paid for one year instead of discounting two.
- **Five of the six signed above MLBTR's AAV.** Short, rich deals (Gausman, Peterson) and an extra year (Griffin, Stephenson, Romero) both pushed AAV up. My over/under said above on three of those five.
- **Loáisiga's line changed** from two years, $18M to two years, $19M. I made no call on him, so nothing scored moved.

## 2026-11-24: Peralta and Bubic signed; the board at 3 of 38
**Scored**
- **Three called players have signed** (MLB Trade Rumors' signing lines, pulled Nov. 24, 2026):

  | Player | Deal | AAV | My call | MLBTR | Closer | My over/under |
  |---|---|---|---|---|---|---|
  | Trevor Rogers | Cubs, five years, $120M | $24.0M | $29.0M | $23.0M | MLBTR | 0.80, signed above |
  | Freddy Peralta | Orioles, five years, $125M | $25.0M | $24.6M | $22.0M | mine | 0.65, signed above |
  | Kris Bubic | Guardians, one year, $17.5M | $17.5M | $13.9M | $12.5M | mine | 0.65, signed above |

- **So far:** $3.00M average miss each; mine closer on 2 of 3; over/under Brier 0.095 (coin flip 0.250).
- **No call:** Teruaki Sato (Cubs, six years, $120M) and Kaima Taira (Blue Jays, five years, $80M) also signed. I made no call on either, because neither has an MLB record.

**Fixed**
- **Packet builder:** a full rebuild dropped any swing lab whose clips weren't on the machine. It now keeps the previous build's lab.

## 2026-11-24: Five sweeps through the repo, catcher photos, the $64M walk-away
**Fixed: numbers a reader sees**
- **Morejón's walk-away is $64M, not $60M.** My house draft-pick values (`acquisition.PICK_VALUE_OWN`) were read from a column of my draft table that floors each season at zero, so they ran about 1.4 times too high. The unfloored, equally weighted column puts pick 55 at $6.70M after its slot; with $0.5M of pool the QO costs $7.2M, not $10.6M, and the walk-away with the QO is $16.0M a year. The odds of landing him at that price are 33% on the memo's market line (7% on the board's). Memo (dated Nov. 24 update; older updates kept as history), one-page, scouting report and its PDF, packet, portfolio, README, at-a-glance image, market board and prediction-log note all changed. `bullpen-2026.json` got the new QO cost and a $16.0M landing row; nothing else in it was rerun.
- **Contrast and focus:** percentile bubbles and club chips now darken until white text reaches 4.5:1; sorting, row toggles, the Edge Board's pitcher panel (Escape closes it) and "Show more" keep keyboard focus. Print styles on the Edge Board and postseason page.
- **Names:** Blas Castaño and Elmer Rodríguez had lost their accents on the Edge Board.
- **Text that didn't match its source:** framing discount 10-23% (not 25%), the familiarity share (42%, 0.79 / 1.87), the roster engine's 23.3% (309 of 1,327), the Varland range (54% to 69%), the Morejón slider row, the Torres injury link (a dead SI link replaced by MLB.com), bat-tracking start years in the data dictionary and glossary, the GM tree's research cutoff (Oct. 13, with five later hires named).
- **The Rogers signing** (Cubs, reported Nov. 23, after my calls) is on the market board; call 3 resolves no once it's announced. Call 8's wOBA is .323 / .270 on Savant, not .328 / .277; my own wOBA sum over the pitch files runs a few points above Savant's, so a basis that quotes wOBA should cite Savant.

**Fixed: code (saved outputs need the pitch files to rerun; each report says so)**
- **IL early warning:** the arm classifier missed "ulna," "brachialis," "AC joint" and MLB's own misspellings "elnow" and "unar"; pitch counts included pitch-clock automatic balls and strikes. Same pitch-count fix in the exposure-aware hook.
- **Reliever innings:** an inning-ending `truncated_pa` is now an out.
- **Bunts:** swing and bat-tracking leaders drop bunts and sacrifice bunts (Python and SQL).
- **Ages:** swing decisions use the June 30 baseball age.
- **TrackMan PDF parser** kept the sign on only part of a negative length; **the tracking loader** flipped horizontal break in the wrong frame. Both fixed with tests.
- **CLI:** a missing file or bad argument now exits with a message, not a traceback; error messages no longer say "on the Mac"; Statcast pulls start Feb. 15 (spring games).
- **CI:** installs from the lockfile and runs the browser tests (Node 22, Playwright Chromium); a browser test now fails instead of skipping when it breaks for any reason but a missing browser. Dependencies match the imports (seaborn out; numpy, scipy, requests, joblib, pillow in; video tools in their own group). `.gitignore` covers env files, R files and video.

**Built**
- **Headshots for all 104 catchers** in the packet's Catchers view.
- **Photo credits reworded:** the photos are of me, taken by family and teammates, used with their permission.

**Reviewed**
- **IL early warning and development plan,** separate review passes. Both now marked reviewed. What changed: the IL report no longer says "not early" flatly (2024-25 did show an early signal, about twice the base rate, that 2026 didn't confirm), the specificity check is called mixed, a 7-day release-height lead is named, the starter split is read as 7 stints, and the refit compares like with like (1.28, not 1.29). The development plan now reads velocity as late and season-to-date (by segment he was near target from mid-May), shows the slider drop fading after July, says most of the whiff target was expected regression, and says the usage guard's floor held back a May warning.

**Learned**
- **Read the column definition before trusting a value table.** One floored column moved a recommendation by $4M.
- **A season-to-date verdict lags.** For anything that should move early, read a recent window too.

## 2026-11-24: Packet fixes: plate appearances, role filters, the swing-lab timeline
**Fixed**
- **Plate appearances counted a truncated PA** (`baseball/evaluation/bat_power.py`). Statcast logs an at-bat cut short when the inning ends on the bases as `truncated_pa`; MLB doesn't count it as a plate appearance, and my season tables did. At-bats, ISO and every rate on contact were already right. The swing-lab PA column now matches MLB's counts: Arozarena 648, 709 and 670 (was 650, 712, 671), Chisholm 532 in 2026 (534), Lowe 553 in 2025 (556), so Lowe's card now reads 656 against 553 and 425. Arozarena's 2025 strikeout rate is 26.9% (was 26.8%) and 2024's 26.1% (26.0%), in the report, the README and the packet.
- **The saved season tables** (`reports/outputs/bat_power_seasons.json`) were rebuilt from the pitch files with the extra rows in; I corrected them with MLB Stats API season totals (pulled Nov. 24, 2026), lowering the count only where it was higher than MLB's (659 hitter-seasons, by 1 to 6), with each strikeout rate recomputed. The next full run from the pitch files recomputes them. No hitter crosses the 300-PA line, so the bat-tracking models, the projections and their tests are unchanged. Four drop under 502 PA, so my own percentile rows rank against 135 qualified 2026 hitters (was 137) and Ty France, at 500, no longer gets one.
- **Starters, Relievers and Hitters hid everyone who signed before my calls.** Relievers plus Signed showed no one, with Bednar, Phillips, Pagán and Loáisiga signed. The role filters now keep them; the two Japanese pitchers with no MLB record stay out of the role filters, since neither has a starter or reliever label yet.
- **"Unsigned" showed only my unsigned calls** (38); it now shows every unsigned player (41, with Sato, Taira and Itoh).
- **The swing-lab timeline put "Contact" in the middle of the slider.** Contact is 60 of 72 frames in, so the label now sits under that point with a tick, and the labels sit under the slider instead of across the whole panel. The slider reads its time to a screen reader ("667 ms before contact"), and the frame label under the skeleton no longer says "-667 ms before contact".
- **A home run with no pitch type** showed an empty cell; it shows a dash like the others.
- **Tests:** a truncated PA isn't counted, the swing-lab PAs equal MLB's, and in a browser the role and status filters return the right players and the Contact tick sits at contact (`tests/test_offseason_filters.py`).

## 2026-11-23: Savant's type and hover cards in the packet
**Changed**
- **Type:** I measured Baseball Savant's fonts on Randy Arozarena's player page and the percentile-rankings leaderboard (computed styles and `document.fonts`, Nov. 23, 2026). Tables, cells, navigation and the player bio are Roboto Condensed (400 and 700, from Google Fonts). Headings name `mlb-primary`, MLB's own face, which Savant never serves, so they render in Helvetica Neue, Helvetica or Arial; the leaderboard's rank column is the same stack. The packet now uses that: Roboto Condensed for text, tables and tiles, Savant's Helvetica Neue stack for headings, in place of Be Vietnam Pro and Bricolage Grotesque. Tables keep tabular numerals. The link preview (`docs/offseason/og.png`), which the portfolio's featured card shows, is re-rendered from the new board; the portfolio page itself keeps its own fonts.

**Built**
- **Hover cards, the pattern from my snippets pages:** point at a number, focus it, or tap it on a phone and a card breaks it down. The card opens below or above what it explains (beside it when neither fits), stays inside the window, never covers the target, pins on a click or tap, and closes on Escape, the close button or a tap outside. On phones it is a sheet at the bottom, moved to the top when the tapped row sits under it.
- **Where:** every board row and its MLBTR, my-AAV and signed marks (MLBTR's call, both AAVs, the gap, each season's WAR with its weight, age, role, the chance above MLBTR and how it's computed, the signing line); my AAV term by term from the model's coefficients; the chance bubble with last winter's Brier check; every percentile bubble on the cards (value, rank, season, pool, source, 2025 value and rank); the decision-card tables; catcher rows, bars and scatter dots (three seasons of takes, my runs, raw runs, Savant's runs, percentile, club); every swing-lab home run (date, park by home club, pitch, exit velocity, launch angle, bat speed, each measured value, the clip); the measures table with each test; the Statcast seasons with the change from the year before; the median skeleton at the frame on screen; the tiles on the board, swing lab and catchers; and the backtest, framing and bat-tracking numbers on the method view.
- **New fields in data.json, nothing else changed:** Savant's 2025 value beside each 2025 rank, my 2025 EV90 value and rank (146 qualified hitters), and the home club of each home run, joined from the pitch files on batter, date, exit velocity and launch angle (Arozarena's match his saved swing table on all 73). The rest of data.json is identical to the previous build.
- **Tests:** `tests/test_offseason_hover.py` checks the fonts, the hover targets on board rows, bubbles, catcher rows and swing rows, the new fields against their sources, and, with a browser, that the cards' numbers equal data.json for a sample.
- **Checked:** every hover target in every view at 1280 pixels (no card off screen or over its target) and a tap on each kind at 390 pixels with touch emulation.

## 2026-11-23: Jazz Chisholm Jr. and Brandon Lowe in the swing lab
**Built**
- **Two more hitters, the board's next-largest gaps with MLBTR among hitters** (`docs/offseason/data.json`): Chisholm, my $25.5M a year against MLBTR's $20.0M, and Lowe, $27.5M against $23.0M. Both through the same pipeline as Arozarena and Suzuki: MLB's own highlight clip of every 2024-26 home run, found by Statcast play id in the MLB Stats API content feed (pulled Nov. 23, 2026; no bot check), pose tracking on the center-field pitch view, the same measurements, and contact read by eye. Clips and pose files stay off the repo; what's committed is `reports/outputs/{chisholm,lowe}_swings.json`, `_swing_summary.json`, `_contact_by_eye.json` and `_excluded_by_eye.json`.
- **Removed by eye:** I drew the tracked joints over the contact frame of every measured swing. Chisholm loses 2 (the tracker followed the Rays' pitcher at Steinbrenner Field on one, the catcher on the other). Lowe loses 9: six at Steinbrenner Field in 2025 where the center-field camera puts the pitcher in front of the batter and the tracker followed the pitcher, one more there that ended on the home-plate umpire, one in St. Louis on the pitcher, and one at Camden Yards where the shoulders-square frame came about 8 frames late, so the contact frame was his follow-through.
- **Contact by eye:** 4 to 7 frames after the shoulders square on 7 Chisholm swings (median 6), 5 to 7 on 7 Lowe swings (median 6), in line with Arozarena and Suzuki.
- **ISO projections:** the same three league fits, run on the saved season tables (`bat_power.add_projections`). On those tables the stored Arozarena and Suzuki projections come back to three places. I didn't refit: the pitch files on this machine differ from the fit's in a handful of batted balls, which would move the stored league numbers in the fourth place.
- **Decision cards and What I'd do:** a card for each in the Decisions view, built from the evidence, and both in the opening paragraph. The method view gives their clip counts.

**Learned**
- **Chisholm:** 12 of 74 clips measurable, but only 4 in 2026, fewer than the five a test needs, so the video can't say whether his swing changed, and the card says so. His home-run contact held (median exit velocity 104.9, 105.7, 105.3 mph; bat speed 74.8, 76.8, 75.5), while his ISO fell from .238 to .168 and barrels from 15.0% to 8.2%. The league model puts his 2027 ISO at .160-.167, near 2026. My price stays at four years and $87M (prediction-log call 5), below the board's $25.5M a year.
- **Lowe:** 24 of 87 clips measurable. No significant change in foot-down timing, leg lift, head drop or shoulder tilt. His hips square one frame (17 ms) less ahead of his shoulders in 2026 (p 0.045; 0.047 by exact enumeration), which is the camera's resolution and doesn't hold up once five measures are tested. Smallest changes the sample could detect: 74 ms at foot down, 20 ms for hip lead, 0.13 torso lengths of head drop, 8.3 degrees of shoulder tilt. His power barely moved (ISO .229, .221, .233; barrels 12.4%, 13.0%, 12.4%), and the model puts his 2027 ISO at .194-.210. The board's call leans on a 5.3-WAR platform year against 1.8 and 2.4 before it; I haven't priced him for a buyer.
- **Checked twice:** a separate script recomputed every new figure from the saved outputs with its own medians, permutation tests, least squares and the Savant CSVs, and read the rendered page: all match. Every home run's exit velocity also matches the MLB Stats API game feed to the tenth.

## 2026-11-23: The postseason page and the Edge Board on white
**Changed**
- **White pages:** the postseason page and the Edge Board moved off their warm paper (#f7f4ec ground, #fffdf8 controls, #efe9dc tint, #ebe7dd and #ddd8cc rules) to the packet's Baseball Savant look: a white ground, cool gray rules (#cfd8dc, #e7ebee) and cool gray secondary text. The selected row on the Edge Board is a light red instead of a pink-tan.
- **Same numbers:** both pages were rebuilt through their own builders with a new `--restyle` option that re-wraps the published page's own data in the new template, so no pull or edge run was needed. The embedded data on both pages is identical before and after (compared object for object).
- **One filter row:** the postseason page's filter bar (rounds, innings, count) now fits one row on a desktop; it wrapped to two at 1280 pixels.
- **Test:** `tests/test_no_tan_boxes.py` now covers every page in `docs/` (the packet, the portfolio, the postseason page, the Edge Board) and the template each is built from, and fails on any warm tint or the old paper colors.

## 2026-11-23: Two Suzuki swings removed by eye
**Fixed**
- **Two home runs where the tracker followed the umpire:** two of Suzuki's measured 2025 swings had numbers no swing produces (May 1, his 8th: head drop 1.39, hips 334 ms ahead, foot down 0 ms; July 1, his 23rd: head drop -0.65). I pulled both clips again, reran the tracker and drew the joints over the frames. On May 1 it sat on the home-plate umpire through the swing and only found Suzuki as he ran out of the box, so the "contact" frame (267) is him running to first, about 75 frames after the real one. On July 1 it sat on the umpire for the whole shot, and the "contact" frame (42) comes before the pitch is thrown. Both are center-field clips that start before his load, so the camera wasn't the problem; the measurement never saw his swing. I removed them by eye along with the earlier two (`reports/outputs/suzuki_excluded_by_eye.json`). His other May 1 home run tracks him cleanly and stays, and the other 15 measured swings show the joints on him at contact. Rerunning the tracker reproduced all 17 stored measurements.
- **What changed:** 15 of 78 clips measurable, four removed by eye. The 2024-25 group drops from 10 swings to 8 (2025 from 6 to 4), and the 2024-25 median skeleton from 7 swings to 6. The 2026 vs 2024-25 tests: head drop -0.09 (p 0.46 before, 0.42 now), shoulder tilt +2.7° (p 0.14) now +2.2° (p 0.23), hips ahead of shoulders 0 ms (p 1.00) both ways, and foot down, which the page doesn't show for him, +184 ms (p 0.18) now +167 ms (p 0.21). His 2025 median shoulder tilt moves from 22.9° to 23.5°; head drop stays 0.31.
- **The conclusion holds with or without them:** no measure differs significantly either way, so "no significant change in his swing" stands. His home-run exit velocity (104.9, 105.7, 105.0) uses every home run and doesn't change.
- **Builder:** `docs/build_offseason.py` in refresh mode now applies clips removed by eye since the last full build and recomputes the swing lab's counts, medians and tests (and the median skeleton, given the pose files). Seasons that lost no clip keep their rows. The packet's Suzuki card now reads its clip count from the data.

## 2026-11-23: Savant's own percentiles in the packet, and the packet ready to hand a club
**Built**
- **Baseball Savant percentile rankings, pulled Nov. 23, 2026** (`baseball/ingest/savant_percentiles.py`, saved in `market/savant/` with each file's URL, date and row count in `manifest.json`):
  - Savant's percentile-rankings CSVs for pitchers and hitters, 2025 and 2026, as Savant sends them (`leaderboard/percentile-rankings?type=pitcher&year=2026&csv=true` and the batter and 2025 versions).
  - The season rows from the Savant player pages of the 47 board players Savant ranks (`savant-player/<id>`): the values behind each rank, plus the three ranks the CSV leaves out (GB %, Extension, LA Sweet-Spot %). On all 1,080 ranks the two share, the CSV and the player pages agree.
- **Pitcher cards with Savant's card:** Morejón, Gausman and Abreu now show Savant's own percentile bubbles under Savant's names (xERA, xBA, xwOBA, Fastball Velo, Avg Exit Velocity, Chase %, Whiff %, K %, BB %, Barrel %, Hard-Hit %, GB %, Extension), each with its value and the 2025 rank beside it. Savant ranks 339 pitchers on xERA in 2026; Morejón is in the 99th percentile on xERA (2.34) and chase (38.6%), Abreu in the 1st on walks (15.3%).
- **Hitters:** the cards and board details use Savant's ranks now. My computed ranks among the 137 hitters with 502+ PA stay only for EV90, which Savant doesn't rank, and the card says so.
- **Every board detail** for a player Savant ranks opens his Savant card.
- **What I'd do:** the Decisions view opens with one paragraph built from the six cards' verdicts.
- **Turn-in polish:** a byline with LinkedIn and the portfolio in the footer; a title, description, link-preview tags and a 1200x630 preview image (`docs/offseason/og.png`, rendered from the board); a favicon; a print layout that puts all five views in order with a running header and page numbers, keeps table rows whole and drops the navigation; arrow keys move between the views; headshots carry alt text; club chips and bubbles pick white or dark text by contrast, and the green text now passes AA on its tint. The swing lab's two wide tables fit a phone.
- **The portfolio page leads with the packet:** a featured card in the page's own card style, above the bullpen memo, and a link under the opening paragraph.

## 2026-11-23: Bullpen memo figure from the saved run, and one grade corrected

- I reran `bb bullpen-case` on the saved Oct. 17 Edge Board run and the 2024-26 pitch files. 29 of 30 grades match the memo. Morejón's slider present grade comes out 45, not 50: its regressed whiff rate (31.3%) sits at the 40.0th percentile of 279 slider-group pitches, just under the 45/50 line. The 50 came from an earlier fit that wasn't saved.
- The memo now prints 45, says why in a dated correction, and the figure is drawn from the saved run, so every marker matches the tables. His OFP, role, ranking, price and the recommendation don't change.

## 2026-11-23: The packet in a Baseball Savant layout
**Built**
- **A Savant-style packet:** a white page with the five views in a light band, the board as a sortable leaderboard (Savant table styling, a search box, a text line of the two calls under each name on phones), player cards with Savant's header and percentile bubbles, and the framing leaderboard as a Savant table with red and blue run bars.
- **Percentiles only where a rank is real:** hitters' 2026 Statcast numbers ranked against the 137 hitters with 502+ PA in `reports/outputs/bat_power_seasons.json`, catchers' framing runs against that season's catchers with 1,500+ takes, and each card's WAR, salary and chance ranked among this winter's 38 called players.

## 2026-11-23: Packet corrections
**Fixed**
- **Brier label:** the board tile now says what the 0.218 means: a backtest Brier score (lower is better) on "signs above MLBTR's salary", where always guessing last winter's 64% base rate scores 0.231 and a coin flip 0.250 (`market/calls_2026-27.json`).
- **Catcher year-to-year:** the tile now uses the paired number, 0.34 on the same 37 catchers, down from 0.61; the drop's 95% range (-0.07 to +0.55) includes zero (`reports/outputs/framing_summary.json`). The pricing discount now reads 10-23%, the two measured drops.
- **Rounding:** 5/4/3 WAR is stored to three places, so Kevin Gausman shows 2.1 (2.051). Contract AAVs print one decimal when exact and two otherwise, rounded half up, on the page and in the board report: Suzuki's MLBTR call is $26.25M (it read $26.2M in the report), accepted qualifying offers $23.15M. Bat speed's share of the ISO error is 0.6% (0.57%), not 0.5%. Suzuki's median home-run exit velocity in 2025 is 105.7 (105.65), not 105.6; the page now computes all three from the clips.
- **Skubal:** agreed with the Mets on Nov. 22, nine years and $450M, official after his physical (MLB Trade Rumors, Nov. 22, 2026; MLB.com). The packet row, its detail and the board report say so.
- **Club chips:** a player who signed shows his new club, read from MLBTR's signing line (Skubal NYM, Gray MIN, May CWS, Phillips ATL, Bauers BOS, Pagán DET, Loáisiga NYY; Jeffers and Bednar stay with the clubs whose offers they accepted). "Signed first" now reads "Signed before my call".
- **Swing lab:** Suzuki's per-swing table drops the foot-down column, since his toe tap can't be read from this camera; unmeasured cells show a dash. The method view gives each hitter's clip counts: Arozarena 23 of 73, Suzuki 17 of 78 after two removed by eye, eye offsets 6-7 frames on five of his swings.
- **Plain English:** each view ends with a one-line glossary, the probability column is "Chance above MLBTR", and probabilities from my log read "I give it 40%".
- **Builder:** `docs/build_offseason.py` can now refresh the packet without the league files. It keeps the last build's ids, 2026 clubs, headshots and swing figures, and rebuilds everything that comes from `market/` and `reports/outputs/`.

## 2026-11-23: The 2027 Offseason Decision Packet
**Built**
- **An interactive packet** (`docs/offseason/`, built by `docs/build_offseason.py` from this repo's outputs) with five views. Every chart is drawn from the data in the page, and no MLB video frame is reproduced.
  - The market board, scored live as players sign.
  - Buyer cards for the biggest disagreements with MLBTR.
  - The swing lab: Arozarena's and Suzuki's median home-run swings animated from the measured joints.
  - The framing leaderboard.
  - How each number was made and checked.
- **Kept current:** when a called player signs, I re-pull the board, score it, rebuild the packet and push it.

## 2026-11-23: Seiya Suzuki in the swing lab
**Built**
- **Suzuki's 78 home-run clips** through the same video pipeline: 17 measurable after I removed two by eye (a side replay and an off-axis camera; `reports/outputs/suzuki_excluded_by_eye.json`). Contact read by eye on five swings came 6-7 frames after the shoulders square, in line with Arozarena's offset.

**Learned**
- His home-run swing shows no significant change in sequence or posture, and his home-run contact held steady (median exit velocity 104.9, 105.7, 105.0). His toe-tap load barely lifts the front foot, so foot-down timing can't be read from the center-field camera for him. His ISO still projects down (.179-.191 against .204), which is regression rather than a warning sign.

## 2026-11-23: Randy Arozarena, frame by frame
**Built**
- **Video lab** (`baseball/video/`, `bb swing-video`): it finds MLB's own highlight clip of every play through the MLB Stats API content feed (matched by Statcast play id). It cuts the clip into camera shots, finds the center-field pitch view, and tracks the batter frame by frame with a pose model at 59.94 fps. Then it measures timing and posture from the big joints, and draws the figures from the measured joints, so no MLB frame is reproduced.
- **Arozarena breakdown** (`reports/2026-arozarena-swing-breakdown.md`): all 73 of his 2024-26 home-run clips, 23 measurable. Contact is timed from the moment his shoulders square, with the offset read by eye on seven swings (5 to 7 frames, median 6).
- **Bat tracking vs power** (`bb bat-power`): fit on 2024 to 2025, scored on 2025 to 2026, with the batted-ball model chosen by cross-validation on the training pairs (ISO + barrel rate). Bat speed and swing length add about 1% of the error; nothing moves it by 0.001 ISO.

**Learned**
- His 2026 ISO rise is fewer strikeouts (26.8% to 21.6%) with flat damage per contact at-bat (.272 both years), while barrels, hard-hit exit velocity and bat speed fell. The league model puts his 2027 ISO at .169-.180, which supports prediction-log call 6. The video found no timing change larger than it could detect (78 ms at foot down). Head drop differs, but the parks are too lopsided to say whether it's him or the cameras.
- Savant's own clip host sits behind a bot check, so I didn't use it. MLB's content feed serves the same broadcast clips openly.

## 2026-11-23: Catcher framing after the ABS challenge system
**Built**
- **Framing study** (`reports/2026-catcher-framing.md`, `bb framing`): a called-strike model on every 2024-26 take (1.11 million), fit out of fold by game; extra strikes valued count by count from run expectancy; a pitcher- and park-adjusted version. It matches Baseball Savant's framing runs at r 0.97, 0.98 and 0.92.
- **League data on the cloud machine:** I pulled 2024-26 Statcast and wrote the sequence files there too, so studies that need every pitch no longer wait for the Mac.

**Learned**
- In 2026, the first ABS challenge season, calls got clearly more predictable: the uncertain band shrank from 21% of takes to 15%, and called balls well inside the zone nearly disappeared. Framing's spread per pitch fell 23% on my model and 10% on Savant's, after a 8-10% drop the year before, so I can't separate an ABS effect from the trend on one season. Patrick Bailey went from +27.6 to +3.3. Framing still repeats within a season (0.73). The year-to-year drop (0.61 to 0.34 on the same 37 catchers) isn't significant.
- Baseball Savant's leaderboard CSV ignores `year=` and returns the current season; the season has to go in `seasonStart` and `seasonEnd`. A test keeps it that way.

## 2026-11-23: The 2026-27 market board
**Built**
- **Market board** (`reports/2027-market-board.md`, `bb market`): 38 dated calls on this winter's open free agents, each an average salary and a probability of signing above MLB Trade Rumors' predicted salary, scored against MLBTR's Nov. 2 calls as players sign. The calls are frozen in `market/calls_2026-27.json`.
- **The model:** it starts from MLBTR's number and moves it on Baseball-Reference WAR (three seasons, weighted 5/4/3), platform-season WAR, age and role. It is fit on the 2025-26 class, the one past winter whose signings MLBTR records on its list page. In the leave-one-out backtest my average error was $3.24M a year against MLBTR's $3.79M (95% range of the edge -$0.66M to +$2.05M; closer on 21 of 44), and the over/under Brier score was 0.218 (coin flip 0.250).

**Learned**
- Last winter's free agents took shorter deals at higher salaries than MLBTR predicted: salaries $2.0M a year low, years 0.8 long, total guarantees $10.6M high. Relievers beat their predictions most.

**Not done**
- MLBTR's 2022-23 to 2024-25 lists don't record the signings, and news posts word the terms too inconsistently to use as one answer key, so the backtest is one winter.

## 2026-11-18: Morejón declined the qualifying offer
**Built**
- **Bullpen memo, one-page and Morejón report:** he turned down the Padres' $23.15M qualifying offer on Nov. 17 and is a free agent (MLB.com, AJ Cassavell; NBC Sports; both Nov. 17, 2026). The pages now say so, the memo has a dated Nov. 18 update, and the "if he accepts" branch is marked as not having happened. The price, grades, ranking and recommendation did not change: the Nov. 14 numbers already assumed the offer was attached.

- **Prediction log:** a dated Nov. 18 note records that Morejón, Rogers and Arozarena (calls 1, 3 and 4) all declined, so none of the three calls can resolve false through an accepted offer; Bednar and Jeffers accepted (MLB.com; NBC Sports; Nov. 17, 2026). The calls and probabilities are unchanged.
- **Morejón one-page PDF (Nov. 19):** the status line now reads that he declined the Padres' $23.15M qualifying offer on Nov. 17 and is a free agent (MLB.com, Nov. 17, 2026). Nothing else on the page changed.

## 2026-11-18: TrackMan loader keeps contact point, hang time and catcher throws
**Built**
- **Loader:** `baseball/ingest/tracking.py` now keeps TrackMan's contact point (`contact_depth` from ContactPositionX, feet in front of the plate; `contact_height` and `contact_side` from Y and Z), hang time, bearing and peak height, and the catcher-throw fields (pop time, exchange time, throw speed). On a public college export (Mendeley Data, CC BY 4.0) contact depth runs -1.4 to 4.7 ft with a 2.2 ft median, and 76 throws carry a pop time (median 2.07 s). A test covers the mapping; the sample generator's column list carries the three throw fields.
- **Sequence files keep the catcher:** `fielder_2` joins the columns the monthly update writes, so a framing method can be checked against MLB catchers.

## 2026-11-15: Skenes checks sourced, first-person rule, one index row
**Built**
- **Skenes memo, the three open items:** I read the published surgery rates and set them beside the 20% stress chance (`skenes_injury_check()`, saved in `reports/outputs/skenes-checks-2026.json`). 25% of major league pitchers (96 of 382; Conte et al., AJSM 2015) and 33.0% of 2011-20 top-five-round draftees (281 of 851; Kriz et al., JSES International 2026) have had an elbow ligament reconstruction; a surgery costs a mean 470 days (Meta et al., OJSM 2025). None is a forward eight-year chance, and the stress path (44% of his wins lost in every season) is harsher than one surgery, so each share is read two ways: time missed only (9% and 12% stress chance, break-even $230M and $227M) and as the stress chance itself (25% and 33%, $213M and $204M). The headline keeps 20% and about $215M, now inside a sourced bracket of 9% to 33% and $204M to $230M; "no sourced injury rate" is gone. The cap chance stays a scenario because no source prices it; the memo now cites the Nov. 3 offer (cap from 2028 at $258.2M; MLB.com and AP, Nov. 4), which is 2.2% above the memo's cap path and moves the MLB-plan ceiling from $198M to about $201M if the 16% share holds (not re-priced, because neither article states the maximums). Win curve: `skenes_win_curve_check()` and `club_ceiling_own_value()` apply the shape of Gennaro's 2006 revenue curves (five wins worth $4.2M at 78 wins and $11.7M at 86) under one stated anchor: a contender walks away at $218M, a club near .500 for all eight years at $109M to $144M. It is a labeled sensitivity, and a current curve (marginal revenue per win at 70 to 100 wins, current playoff format, 2026 dollars) is still open. Six new tests in `tests/test_roster_money.py` and one in `tests/test_report_outputs.py`; a note in `docs/valuation-conventions.md`.
- **First person, checked by a test:** `tests/test_voice.py` fails if any page refers to me in the third person or shows a scratch path or tool name. The rule is in `docs/report-standard.md`.
- **Saved outputs index:** a row for `edge-shift-null-2026.json`.
- **Edge Board, an outside benchmark against Baseball Savant (not Stuff+):** `baseball/edge/savant_benchmark.py` matches my pitch tables for 2024-2026 to Savant's Pitch Arsenal Stats and Swing Timing + Miss Distance leaderboards on MLBAM pitcher ID and pitch type (each page's CSV download, pulled Nov. 15; 60-swing floor on my side; knuckle curves matched to Savant's curveball row). Pipeline: my whiff rate from the pitch files sits 0.03 to 0.04 points from Savant's whiff% on average, and Savant counts foul tips as whiffs as I do. Same season: expected whiff against miss distance is r = 0.71 across all pitches and 0.25 within pitch type (4,964 pitches); against run value per 100 it is 0.04 and 0.11. Next season, weights fit on 2024 → 2025 and scored on 2025 → 2026 (1,040 pitches): last season's whiff rate wins alone (RMSE 5.57, expected whiff 6.37, miss distance 6.97). My expected whiff beats raw miss distance and ties it once pitch type is known (6.18 vs. 6.03). Added to last season's whiff rate, mine cuts error 6.5% and miss distance 4.2%, a tie given pitch type (7.2% and 7.3%); all three together cut 7.6%, so miss distance holds something my model lacks. The page now says my model is about as good as miss distance and no better. Saved in `reports/outputs/edge-savant-benchmark-2026.json`, with a check in `tests/test_report_outputs.py` and 15 logic tests in `tests/test_edge_savant_benchmark.py`. The "No outside benchmark yet" bullet is replaced; the Stuff+ comparison stays open and still needs the FanGraphs members-only export.
- **Edge Board, the Stuff+ benchmark:** `baseball/edge/stuffplus_benchmark.py` sets my expected whiff beside FanGraphs Stuff+ by pitch type for 2025 and 2026 (the public leaderboard page as read Nov. 15, 2026: 734 of 873 pitchers for 2025, 597 with 15+ innings for 2026), with Savant miss distance and run value on the same pitches. IDs go through the Chadwick register (734 of 734 rows for 2025, 514 of 597 for 2026; the 83 without a link are left out, no one matched by name). Pitch-type rule, from the counts: sweepers read FanGraphs' SL column (filled for 94 of 95 and 79 of 79 pitchers with a sweeper and no slider) and slurves its CU column; a pitch sharing a column must be 90% of the pitcher's pitches there. Same season: r = 0.35 across all pitches and 0.47 within pitch type (2,948 pitches). Against Savant's run value per 100, within type: Stuff+ 0.26, mine 0.11. Pitcher level: 0.29 (1,059 pitcher-seasons). Next season's whiff rate, 2025 → 2026 only, five-fold cross-validation by pitcher (966 pitches): given the pitch type, Stuff+ beats my model alone (RMSE 5.89 vs. 6.10, difference 0.21, interval 0.03 to 0.39); added to last season's whiff rate and pitch type the two tie (8.1% and 7.9% cut in error). The page says so. It also found a weakness: on 174 sweepers my expected whiff does not track the actual whiff rate (r = 0.07) and Stuff+ does (0.44). Saved in `reports/outputs/edge-stuffplus-benchmark-2026.json`, with a check in `tests/test_report_outputs.py` and 13 logic tests in `tests/test_edge_stuffplus_benchmark.py`. Limits on the page: one season pair, no 2024 table, only the pitch types FanGraphs lists.
- **Stuff+ benchmark, now held out:** with the 2024 FanGraphs table (588 pitchers with 15+ innings, read from the public page Nov. 15), every model's weights are fit on 2024 → 2025 (918 pitches) and scored on 2025 → 2026 (963 pitches, 388 pitchers, 15+ innings in each earlier season). Given the pitch type, Stuff+ beats my expected whiff alone (RMSE 5.84 vs. 6.05; difference 0.21, interval 0.05 to 0.37). Added to last season's whiff rate and pitch type they tie (7.7% and 7.8% cut in error; difference -0.01, interval -0.05 to 0.04). Each adds 0.04 of RMSE to the other's blend, a clear gain held out that was not clear cross-validated. The cross-validated numbers stay on the page beside these. Only 3 of 966 scored pitches come from the under-15-inning rows the 2025 table kept, so the innings floor changes nothing.
- **Sweepers diagnosed, no fix adopted (`baseball/edge/stuff_checks.py`, `reports/outputs/edge-stuff-checks-2026.json`):** expected against actual whiff rate on sweepers is r = 0.23, 0.14 and 0.14 in 2024-26, the weakest type every season. It is not a sign, label or pooling error: the average is right, the model sorts sweeper swings as well as slider swings (AUC 0.56 inside each type), and pitch type as an input changes nothing. Sweeper whiffs follow usage: chase share r = 0.62 on 431 sweeper seasons, against 0.28 for the best physical measure (fastball velocity). I set the rule first (lower held-out sweeper error with an interval off zero, no type clearly worse) and tried pitch type, fastball velocity, and fastball velocity plus shape as inputs, and a sweeper-only model. None passed, so `stuff.py` is unchanged and no published number moved. No report quotes a sweeper grade from the model.
- **Refit noise measured:** the same swings in another row order move a pitch's expected whiff 0.64 to 0.65 points on average (6.5 to 8.2 on the worst pitch), because the cross-fit folds and the binning follow row order. Same rows, same order, same machine agree exactly. The 6.4% against 6.5% gap between the saved tables and my refit (0.5 points per pitch) is smaller than that. I cannot say whether the saved run differed in row order or in library version.
- **Quoted pitch grades now carry their refit range (`baseball/edge/grade_noise.py`, `reports/outputs/edge-grade-noise-2026.json`):** the bullpen memo and the Morejón report quote stuff and 2027 grades for ten pitches (Morejón, Abreu, Fairbanks) from one fit. I fit the same swings ten times in different row orders and regraded each pitch. Nineteen of the twenty grades stayed within 5 points of the printed one. Fairbanks's slider stuff grade did not (printed 40, 35 to 50 across fits, expected whiff 27.7% to 32.7%), so the memo now prints 35-50 and says the physics grade is not stable; the results beat it in every fit. Morejón's slider stuff grade (70) runs 70 to 75, so "physics far ahead of results" holds. No role, OFP or ranking moved. A test keeps the noise lines on both pages. The Morejón PDF still says "a 70 stuff grade" without the range and needs a rebuild.
- **The bullpen memo's model numbers now come from the saved run (`reports/outputs/bullpen-grades-2026.json`):** the Oct. 14 memo printed stuff and 2027 numbers from a fit that was never saved. Every stuff grade, 2027 grade, expected whiff, gap and engine whiff projection in it now equals the saved Nov. 14 run, written by `grade_noise.py --saved` and held by a test. Four grades moved 5 points (Abreu slider stuff 60 to 65 and 2027 60 to 65, Fairbanks four-seamer stuff 65 to 60, Fairbanks slider stuff 40 to 45, Morejón slider 2027 55 to 50), Morejón's three gaps and all nine by-season lines moved, and nine of thirteen engine whiff projections moved 0.1 or 0.2. One read changed: Fairbanks's physics did not improve every year (28.3%, 26.6%, 30.8%). The ranking, roles, OFPs, prices and recommendation did not move. The memo's figure still shows the earlier fit and needs `bb bullpen-case` rerun.
- **Location-aware expected whiff, a second measure (`baseball/edge/stuff_location.py`, `reports/outputs/edge-stuff-location-2026.json`):** the stuff model plus where the pitch crossed the plate and the count, cross-fit the same way. It is not stuff, and the stuff grade keeps its meaning. On sweepers it tracks the actual whiff rate at r = 0.75, 0.71 and 0.71 in 2024-26 (physics: 0.23, 0.14, 0.14) and sees next season's rate at 0.61 (physics 0.14, last season's rate 0.65). Held out (weights from 2024 → 2025, scored on 2025 → 2026), used alone it beats the physics number on all pitches (-0.65 RMSE, -0.87 to -0.44) and on sweepers (-1.71, -2.54 to -0.82), with no type worse, so by the rule it is the model read for sweepers, changeups, curveballs and sinkers. Added to last season's whiff rate it is no better than the physics number (+0.04, -0.02 to 0.10) and clearly worse on sliders, so the projection is unchanged. It does not beat last season's whiff rate alone (5.70 vs. 5.56). The Stuff+ benchmark carries it as extra rows; no existing row changed.
- **Morejón one-page PDF rebuilt:** the status line and the price now match the report (qualifying offer made Nov. 2; at or under 4/$60M, was 4/$72M), and the slider line carries the refit range (70-75). Nothing else on the page changed. Its input is saved in `reports/onepage/2026-morejon-pro-scouting-report.json`. The report's status paragraph no longer says the offer is still the Padres' call.
- **Edge Board, a dashboard:** `docs/edge-board.html` puts every pitch of the Oct. 17 run in one table a reader can search, filter and sort (1,889 pitches, 599 pitchers): whiff rate, expected whiff, location-aware expected whiff, the gap, the 2027 projection and 20-80 stuff and 2027 grades, with two charts that follow the filters and a click-through to each pitcher's arsenal. Built by `bb board-web 2026` (`baseball/edge/board_web.py`) from the saved run; nothing is refit. The build stops if a grade differs from one already printed (20 checked) or if the saved tables disagree. Pitch types with fewer than 25 pitches get no grade. Club and usage are counted from the 2026 pitch files. The limits are on top of the page. `tests/test_edge_board_web.py` checks the logic and that every embedded row equals the saved run.
- **Torres one-page PDF:** `reports/2026-hitter-evaluation-torres.pdf`, the hitter evaluation's grades on the 20-80 form beside the Morejón page. Every grade and number is copied from the evaluation (hit 55/50, raw power 35/40, game power 40/40, swing decisions 70/70, run 35/30, field 40/40, OFP 50). Arm, the body, and the swing and glove items that need eyes are NG: there has been no live or video look. Its input is saved in `reports/onepage/2026-hitter-evaluation-torres.json`.
- **Development plan page for player-development readers:** `reports/2026-development-plan.md` puts the hypothetical 2026 plan for Logan Gilbert on one page: three priorities with metric, baseline, target, date, floor, mechanism, process goal, owner, checkpoints, risk and guard, the engine's verdicts as of Sept. 27 (velocity and slider depth on track; slider whiffs inconclusive with the usage guard breached), the power check, and what I would do next. I re-ran the engine and it matches the levers report. The plan is retrospective and finished; no 2027 plan is written. Its checkpoint table is saved (`reports/outputs/idp-gilbert-2026.json`, `bb idp --json`) and held to the page by `tests/test_development_plan.py`. The plan figure was redrawn with its current label.
- **`docs/build_pages.py --only <slug>`:** stamps only the named reports.

**Not done**
- A physics-only fix for sweepers. None of three passed, so my stuff grade on a sweeper stays unproven; the location-aware number is the model read there, and the actual whiff rate comes first.
- A location-aware number that beats last season's whiff rate, or adds to it. This one does neither on sweepers (-0.27 RMSE, -0.61 to 0.07, when added).
- Redrawing the bullpen memo's figure from the saved run (three hollow markers sit 5 points from the tables). It needs the Atlas league means, which are not in this copy.
- Present grades in the bullpen memo are not regenerated by the new check, for the same reason. They do not use the model.
- A second held-out year for the Stuff+ comparison (2027).
- Averaging several cross-fits so one pitch's expected whiff stops moving between fits (0.65 points on average, up to 8 on one pitch). It would move every number built on the model, so it waits for the next full run.
- A register link for the 83 FanGraphs IDs new in 2026.
- A forward eight-year injury rate by age and velocity band, and a current win curve (marginal revenue per win from 70 to 100 wins, 2026 dollars). Nothing published gives either.

## 2026-11-15: Velocity drops as an injured-list warning
**Built**
- **`baseball/health/il_warning.py`, `bb il-warning 2026`:** every pitcher outing of 2024–26 with its fastball velocity, spin, ride, extension, release height and arm angle against his own regressed baseline (the Atlas's two-level noise model and a month-of-season curve, both re-fit on 2024–25), matched to every IL placement in the MLB Stats API transactions. A naive model (role, age, IL history, workload, rest, month) and a tracking model, both fit on 2024–25 and scored on 2026, plus alert rules with false alarms per club-season.
- **`reports/2026-il-early-warning.md`** with its figure, a README row, a "What a club gets" row and a `Health` toolkit row. Status: awaiting its separate review.
- **`reports/outputs/il-warning-2026.json`** and a check in `tests/test_report_outputs.py`; 30 hand-checked tests in `tests/test_il_warning.py`.

**Decided**
- **The alert threshold was set on 2024–25 by a stated rule** (the lowest on a 0.5 mph grid with at most 10 false alarms per club-season): 2.0 mph. 2026 kept the training numbers: 164 flags, 10.4% followed by an arm IL placement within 14 days (base rate 3.6%), 4.9 false alarms per club-season.
- **The starter and reliever split is reported as exploratory.** It came after the first scoring of 2026 and rests on 24 starter flags.

**Learned**
- The association is real and replicates (odds ratio 1.18 per SD on 2026), but it lives in the last outing before the stint. With that outing left out, it is not detected in 2026 (1.02, 0.91 to 1.14).
- Replicating an association is not the same as improving a forecast: the tracking model's AUC gain on 2026 is +0.005 (−0.022 to +0.031).
- Spin, ride, extension, release height and arm angle add no confirmed signal once velocity is in.

**Not done**
- The separate review pass. In-game velocity paths, secondary-pitch velocity and pitch-mix changes as earlier signs. A second held-out season (2027).

## 2026-11-14: Audit fixes: qualifying offers, availability, one valuation table, held-out stuff test
**Built**
- **Bullpen memo and one-pager:** the Nov. 2 qualifying offers entered as facts (AP, CBS Sports): Morejón and Bednar have one, Abreu does not. The memo's own rule now sets the walk-away at four years, $60M, the same as the opening offer, and the landing odds there are 26% (47% at $72M). Abreu is the likely signing. The Fairbanks line now says he is priced for a third of 2027.
- **`baseball/roster/acquisition.py`, `bullpen_case.py`:** `workload_retention()` and `availability_path()`. The 170 relievers with 800+ relief pitches in 2024 kept 63% of that workload in 2025 and 48% in 2026. On that path four years of Morejón are worth $51.5M at the market line ($12.9M a year), not $72M.
- **`docs/valuation-conventions.md`:** one table for the four prices of a win and the one discount convention (10% on dollars, 3% growth, about 7% net). The Torres module now imports growth and discount from `baseball/roster/money.py`.
- **`skenes_flat_price_check()`:** the Skenes grid at one flat price of a win. The break-even at 20% stress and q = 0.25 is about $202M, against $218M on the tiers.
- **`validate_holdout()` in `baseball/edge/stuff.py`:** blend weights fit on 2024 → 2025 and scored on 2025 → 2026. 6.4% less error than a regressed baseline (4.9% to 8.0%; RMSE 5.20 vs. 5.56 on 1,040 pitches).
- **`reports/outputs/` and `tests/test_report_outputs.py`:** small saved tables for the bullpen memo, the Edge Board and pitch familiarity, and a test that checks each report's headline numbers against them.
- **Wording and dates:** pitch familiarity is now "in association, yes" with its placebo stated up front; pitch changes on the Edge Board are candidates; arbitration odds carry their ranges (Smith 49% to 71%, Varland 40% to 77%); the tender deadline is Nov. 20; the draft table says average where it meant average; front-office ties say how the dating rule moves p; the Atlas lists three gaps; the Skubal page is marked as not updated for 2026; two ambiguous lines on the Spanish coach page now carry a subject.
- **README:** the blanket claims are replaced with what was tested and how. The test count is no longer a hard number. "Run it" says what compare-relievers needs.

- **Pitch familiarity, the two open checks:** Pitch familiarity: ran the two open checks on the 2024-26 pitch data (`baseball/edge/familiarity_checks.py`, results in `reports/outputs/familiarity-checks-2024-26.json`, 2,141,219 pitches). Shuffle null, 1,000 shuffles per design and pitch group, seed 20261114: with pitch types scrambled inside the plate appearance the whiff coefficient falls to −0.08 / +0.07 / −0.13 (fastballs / breaking / changeups and splitters) against −0.70 / −0.91 / −1.87 real, and no shuffle reached the real number; about half survives a swap of counts across hitters facing the same pitcher, so that half can't be assigned to the hitter's own exposure. Leave-own-game-out: −0.68 / −0.87 / −1.83 under fixed effects, −0.44 / −0.55 / −1.47 under season levels, all p < 0.001, so the published sizes are now stated as the top of a 60% to 100% range. Downgraded: cutters are unconfirmed (p = 0.09 with the own game left out, p = 0.19 across hitters), and "probably not overstated" is gone because the fixed effects tilt the estimate 3% to 4% away from zero. Fixed two cutter cells that didn't match the saved table (−0.50 to −0.49 whiff; +0.45 (0.23), p = 0.06 to +0.46 (0.24), p = 0.05 chase).
- **The Edge Board's pitch-change detector has a measured chance rate.** `baseball/edge/shift_null.py` puts each pitcher's games in random order and reruns the detector (200 shuffled seasons, seed 20261114, 868 pitchers, 2,144 pitcher-pitch series): about 33 candidates per shuffled season against the 292 found (11%; range 20 to 50), saved in `reports/outputs/edge-shift-null-2026.json`. The report drops "has not been measured" and says about nine in ten are more than chance order. They stay leads: the shuffle cannot tell a deliberate change from drift, and a straight line fits 43 of the 292 as well as the step. The public Stuff+ comparison was tried Nov. 15 and is still not done (the pybaseball pull came back empty); it needs the FanGraphs Stuff+ CSV export for 2025 and 2026.
**Decided**
- **The prediction log's calls are not edited.** The qualifying offers and the held-out result are in a dated notes section above the calls.
- **The Skenes headline keeps the tiered price,** because that is what the cited study reports, and shows the flat-price answer beside it. A club that prices every player at one rate should walk away at about $200M.
- **The Edge Board page is reset to the saved run's table.** Four numbers moved in the last digit (292 candidates, not 291; 8.2% and 2.7, not 8.1% and 2.6; tells +0.19 controlled, not +0.18; portable AUC 0.631).

**Learned**
- The new outputs test caught two of my own numbers the day it was written: the two-season workload figure is 47.5%, which I had written as 47%, and the Edge Board page was one run behind its saved table.
- A walk-away at the market's expected price is not a surplus. Once the offer was made on Nov. 2, the memo's headline ($72M) and its own qualifying-offer rule ($60M) disagreed until this revision.
- Leave-one-out inside the fitting seasons is not a held-out season. The held-out gain is smaller (6.4% against 8.2%).

**Not done**
- A Stuff+ benchmark (the FanGraphs table would not load as data on Nov. 15; it needs a CSV export with player IDs); a sourced injury rate and cap probability for Skenes; a club win curve for any contract price. Each needs the pitch-level data or an outside table, and each report now says so.

## 2026-11-09: Postseason page filters, new palette and display face
**Built**
- **`docs/postseason.html`:** one filter row above every chart (round range, inning, count, reset; sticky, and one line on a phone), so all ten charts re-cut to the same slice. The page carries additive cells per player or club, round, inning group and count, and re-ranks from them; with every filter on "All" it matches the published charts exactly (tested in Python and in the browser). Minimum samples scale with the cut. Charts a filter can't apply to say so. Marks keep the club colours (main colour fill, second colour border); bars rounded at the data end with value labels measured clear of the right-hand column; velocity and exit velocity as dots, since their axis can't start at zero. New palette on warm paper (ink, blue #285d9e, stitch red #c8392b; checked for colour-blind separation and contrast), light only; Be Vietnam Pro for headings in place of Syne.
- **`baseball/house.py`, `baseball/postseason.py`:** the same palette and display face for the static charts and report figures (series: blue, red, green, ochre, validated); the ten postseason charts and the Skenes, Smith and Varland figures redrawn (same numbers).

## 2026-11-08: House chart style for the whole package
**Built**
- **`baseball/house.py`:** one chart style loaded with the package, matching the interactive pages: Syne titles where they fit their panels (one title face per figure), Bricolage Grotesque text, paper and plate surfaces, and a blue, magenta, orange, teal series order checked with the dataviz validator. `baseball/viz.py` takes its tokens from it. Every study picks it up the next time it runs.
- **Redrawn now:** the Skenes extension band and the Smith and Varland arbitration figures, whose numbers come from tables in the code (Smith files $4.65M, 23 comps; Varland files $3.65M; unchanged).

**Not redrawn, and why**
- **Trade network:** a re-pull through Oct. 13, 2026 returns 3,291 trades rather than the report's 3,290 (MLB Stats API revision); the rival rate ratio holds at 0.56 (0.49-0.65), but a figure is only replaced when every number matches, so the reviewed figure stays.
- **GM tree, front-office ties, bullpen memo and the pitch-level studies:** they need hundreds of rate-limited Baseball-Reference pages or the full Savant pull; they take the house style on their next run.

## 2026-11-08: Postseason charts restyled to match the page
**Built**
- **`baseball/postseason.py`:** the ten charts now share the page's design: Syne and Bricolage Grotesque (in `assets/fonts/`, OFL), numbered plates with the number printed in two offset inks, crop marks, the title set left, a plain footer in place of the dark band, names in ink with club colours on the marks, and no bar-end badges or shadows. Same pull and code; `findings.json` and the README are unchanged.

## 2026-11-08: Postseason page redesigned
**Built**
- **`docs/postseason.html`:** set as a long-form essay (Syne and Bricolage Grotesque, risograph pink and blue on off-white), with the 4-1 Series as the one oversized numeral and each chart's takeaway in the margin. Charts redraw at the screen's width so phone text stays readable; a dark mode with its own colors; names in ink with club colors on the marks; a table under every chart, including the World Series game by game; the provenance line at the top.

## 2026-11-08: Numbers on the portfolio page open their breakdowns
**Built**
- **`docs/portfolio.html`:** all 34 number labels on the study cards open a card on hover, tap or keyboard focus: the number's pieces (splits, samples, intervals, the placebo or holdout result, what it's worth), a plain note on what it means, and a link to the report section it comes from. The breakdowns live in `docs/num-details.json`; `docs/build_portfolio.py` puts them in the page. The test count at the top now reads 423.
- **`tests/test_num_details.py`:** every label has a breakdown, every number in a breakdown appears in the report it cites, and every link points at a real heading.

## 2026-11-08: Postseason snippets, interactive
**Built**
- **`docs/postseason.html`** ([live](https://iforsurei.github.io/Dylan-Fanelli-Baseball-Analytics-Portfolio/postseason.html)): the ten snippets as one self-contained web page. Hover, tap or tab to any point for its breakdown: hitters (slash line, wOBA and xwOBA, WPA by round, biggest swing, chase, zone-swing and whiff rate by pitch group, exit velocity, hard-hit rate, barrels), pitchers (WPA by round, biggest out, arsenal with usage, velocity and whiff rate), clubs (record and path, xwOBA for and against, every start from the box scores, top bats and arms) and every pitch of the World Series (count, pitch, speed, result, win-probability change; arrow keys step through a game).
- **`baseball/postseason_web.py`:** builds the page from the same pull and data steps as the charts. The build stops if any headline number (games, pitches, plate appearances, league xwOBA, every club's xwOBA for and against, the top five by WPA, the charted player counts, league chase, velocity and exit velocity, the World Series winners) differs from `findings.json`.
- **`tests/test_postseason_web.py`:** the page's numbers match `findings.json`, every charted player has a breakdown, and the page loads nothing from outside.

**Fixed**
- **`baseball/postseason.py`:** a Nov. 8 re-pull from Savant returned 557 pitch rows twice, verbatim (12,070 thrown pitches instead of 11,513). The pull now keeps one row per pitch, so a refresh reproduces the published numbers.

## 2026-11-08: 2026 postseason snippets
**Built**
- **`reports/2026-postseason-snippets/`:** ten charts on all 40 games of the 2026 postseason (World Series win probability pitch by pitch, team contact quality, hitter and pitcher WPA leaders, results vs. contact, swing decisions, whiffs vs. damage, velocity and exit-velocity leaders, starter depth), with a README written from `findings.json`.
- **`baseball/postseason.py`:** pulls Savant day by day for game types F, D, L and W, names from the MLB Stats API, and draws every chart.
- **`tests/test_postseason_snippets.py`:** the World Series result, the 40-game count and Houston's starter line are pinned to the official record.

**Checked**
- All 40 completed games in the official schedule are in the pull; every game's win-expectancy changes sum to its result.
- Starter depth is read from the official MLB box scores (Houston's starters: two outs in each of two games).

**Review** (separate pass, every number recomputed and checked against MLB Stats API box scores and linescores for all 40 games)
- The World Series result, all 40 final scores and every player's club confirmed.
- Changed: starter depth now comes from the box scores (computing it from pitches gave a starter the out on a plate appearance a reliever finished, and counted intentional-walk placeholders as pitches); `truncated_pa` rows dropped (2,928 plate appearances, not 2,933); automatic balls kept out of pitch counts; the World Series shading is described as "favored", not "ahead"; the win-probability note now says between-pitch changes (pickoffs, caught stealings) aren't credited, so a game falls short of its result by up to about 0.06.

## 2026-11-05: The MLB draft project added to the portfolio
**Built**
- **`reports/2026-mlb-draft-analytics.md`:** my summary of my separate draft repository (pick values on 17 drafts, the college-stat model and its recent-class failure, 2026 bonus pools, amateur pitch shapes graded by this portfolio's whiff model).
- **README:** one row in the research table.
- **Voice:** the draft report, the README intro and About now speak in first person.

## 2026-10-28: The atlas's whiff step, rebuilt in R
**Built**
- **`reports/r/`:** hitter whiff per swing, split-half reliability by game, the fit r(n) = n/(n + M), and `regress()` with intervals, in R (tidyverse, DuckDB through DBI). Data: every 2026 regular-season swing, pulled from Baseball Savant into DuckDB by `pull_swings.R`.
- **A cross-language check:** `python_reference.py` runs `baseball/evaluation/reliability.py` on the same DuckDB file; `check_against_python.R` compares the two. 79 of 79 checks pass.

**Answered**
- **R matches Python.** On the same 20 splits, r(n) agrees to 1e-14; on the same curve, M agrees to within 1e-6 swings; `regress()` agrees exactly. Independent runs: M = 54.5 (R) vs 54.7 (Python) swings, inside Python's own seed-to-seed range (54.2-54.8).
- **2026 alone gives M = 54.5 swings (48.6-61.2),** next to the atlas's pooled 55.4 (49.0-62.7).
- **Splitting by swing instead of by game** gives M = 46.9, the same 1.16 ratio the atlas found.
- **By pitch group (first read, one season):** hitters' whiff rate on offspeed reads fastest (M = 35 swings), fastballs slowest (52).

## 2026-10-20: A second arbitration case, Louis Varland (Toronto)
**Built**
- **`baseball/roster/arbitration.py`:** the case is now data. A `Target` record holds the player, club, seasons, MLB Trade Rumors projection, free-agent year, Super Two cutoff and figure layout; `case(target)` works any of them, and `smith_case()` is a wrapper that returns exactly what it did before (the Smith brief's numbers and figure are unchanged).
- **`bb arb-case varland`** (`smith` stays the default).
- **Report:** [Louis Varland's 2027 arbitration case](reports/2027-arbitration-brief-varland.md), worked from the club side as an independent exercise naming the Toronto Blue Jays.
- **Tests:** 6 in `tests/test_arbitration_varland.py`; the 19 Smith tests are untouched.

**Answered**
- **File $3.65M, settle at $3.8M or less, walk above $3.8M.** The same 23-closer pool puts him at $3.58M; A.J. Ramos's 2016 salary, restated to $3.63M, sets the floor.
- **The club is favored under every weighting:** 61% at a $3.85M midpoint in the base case, 69% reading the comps, 54% reading MLBTR's $3.8M. The two views sit only $0.22M apart, against $0.92M for Smith.
- **Super Two money:** four arbitration years (2027-30), so losing at $4.05M costs $1.39M in present value.
- **His side's best route:** the 2020-26 market alone puts him at $4.40M and drops the club to 40%. The answer is career saves: 35, all from 2026.
- **A 2027 stoppage doesn't move his free agency** (6.111 after 2030); for Smith it adds a year.

## 2026-10-20: The GM tree, built in Neo4j
**Built**
- **`baseball/roster/gm_tree.py`** (`bb gm-tree`): who worked under whom in every front office, from the graph tables `bb front-office` exports.
  - **Outputs:** which bosses had future heads of baseball operations working under them, which clubs future heads came through, PageRank on the tree, and the path today's heads took to the chair.
  - **Neo4j:** `gm_tree.cypher` loads 927 `LEARNED_UNDER` relationships and a `first_head` year beside the trade graph. Graph Data Science's PageRank gives the same top-12 order as the Python version.
  - **Report:** [the GM tree](reports/2026-gm-tree.md).
- **Tests:** 13 in `tests/test_gm_tree.py`, on a fictional front office.

**Answered**
- **More future heads came through Cleveland than any other club.** 15 worked there before their first head job, and 9 hold a top baseball-operations job today.
- **John Hart's tree is the largest across generations and on PageRank.** It has 40 heads, including 21 of today's 38. Directly, he and Epstein are tied at 10, counting people who shared two or more seasons with them.
- **The path to the chair, since 2009:**
  - a median of 14 years from the first recorded front-office job (10-17 for the middle half);
  - 75% held an assistant GM title first;
  - 58% were promoted from inside the club they then ran.

**Changed (same day, after a separate review pass)**
- **Interim GMs:** Baseball-Reference lists interim GMs as plain "General Manager", so eight interims had counted as heads. They're out, using the decision-maker list's interim flags plus four documented pre-2009 interims.
- **"Interim, then permanent" tenures:** Rizzo, Terry Ryan and Gillick had been dropped whole, which left Washington and Minnesota without a boss for several seasons. They now count from their start.
- **GMs before 2009:** they're filled in by person, so a GM working beside a president counts as a co-boss.
- **Corrected numbers:**
  - Cleveland 16 to 15; Hart's tree 43 to 40.
  - Heads who got the job at the only club they'd worked for: 15. The first version said 30, which is the number who had worked for only one club, before the interim fix.
  - Scouting director split into amateur (12) and pro (9).
- **Wording:**
  - "Trained" became "came through" and "worked under", because the data record shared employment.
  - "Heads" means the 38 people in a club's top baseball-operations job, a GM under a president included.

**Learned**
- **"Today's heads" needs a departure date.** Counting everyone who ran a club at any point in 2026 included four people who had already left (Forst, Brown, Perry Minasian and Fuld) and two interims.
- **Title matching needs care, in both directions.** A first Cypher prototype treated "Vice President of Baseball Operations" as running the club. The first Python version then counted Baseball-Reference's interim GMs as heads. Both are now tested.

## 2026-10-18 (later): Four pieces of everyday department work, a prediction log, and five commands
**Built**
- **Advance packet** (`baseball/advance/packet.py`, `bb advance TB 2026 --name Rays`): hitter cards for an opponent's lineup from Statcast. Swing decisions, whiff and damage by zone and pitch group, first-pitch and two-strike tendencies, bat tracking, platoon split and a plan line, every rate with its n and regressed to the league rate for the same zone or pitch group. Switch-hitters are drawn from the side they bat on most. Reports: the [analyst packet](reports/2026-advance-packet-tb.md), a [one-page coach version](reports/2026-advance-packet-tb-coach.md) and the [same page in Spanish](reports/2026-advance-packet-tb-coach-es.md).
- **Arbitration case** (`baseball/roster/arbitration.py`, `bb arb-case`): Cade Smith's first arbitration year, worked from the club side. A comp pool built by a stated rule (`POOL_RULE`, 23 fit rows after the comps were confirmed, exclusions listed with reasons in `SCREENED_OUT`), a comp line restated to 2027 dollars, the club's filing, the player's likely number, hearing odds at the midpoint, the walk point, the cost of losing, and a second-year exhibit. The brief cites the 2022-26 agreement's Article VI(E)(10) criteria, including what a panel can't hear. [Brief](reports/2027-arbitration-brief-smith.md).
- **Swing-decision study and hitter evaluation** (`baseball/evaluation/swing_decisions.py`, `bb swing-decisions`): decision value for every regular from 2024-26, tested for year-to-year repeatability (r 0.80) and for predicting next season, then a card and a price for Gleyber Torres. [Evaluation](reports/2026-hitter-evaluation-torres.md).
- **SQL module** (`sql/*.sql`, `baseball/sqlkit.py`, `bb sql list|show|run`): twelve named DuckDB queries over the pitch files, each with a header stating the question, inputs, output columns and definitions. [README](sql/README.md), with eight interview-style questions answered.
- **Prediction log** (`predictions/2027.yaml`, `baseball/predictions.py`, `bb predictions check|score|render`): fifteen calls for 2027 with probabilities, dated Oct. 18, 2026, scored with the Brier score after the season. [Log](reports/2027-prediction-log.md).
- **Tests:** new test files for all five, with the arithmetic in comments.

**Changed**
- **Torres:** the first draft priced him on FanGraphs' WAR tiers, which put a cliff at 2.0 WAR (1.98 WAR was worth $30.3M over two years; 2.00 would have been $39.6M). He is now priced at one rate per win. Adding baserunning (7th-percentile sprint speed in 2026) took the base case from 1.98 to 1.54 WAR. Later that evening Savant's own leaderboards loaded: −5 outs above average in each of 2024-26 (−3, −4 and −3 fielding runs), which replaced the secondary readings, including a 2026 "+3 runs" claim Statcast doesn't support. Field is now graded 40 from data; the base case is 1.50 WAR and $29.6M over two years, and the fielding range narrowed from $23.4-44.1M to $25.0-34.2M. The recommendation didn't change.
- **Arbitration:** the review pass rebuilt the comp pool from a rule instead of a hand list, added the second-year closers his side would cite, removed evidence a panel can't hear (Statcast, pre-arbitration bonus-pool pay), and retitled the brief as an independent exercise. The filing stayed at $4.8M; the walk point moved from $5.25M to $5.20M.
- **Advance packet:** the review pass fixed the changeup exception (it's left-handers' changeups away from right-handed hitters), replaced "avoid" lines the data didn't support with "nothing stands out", and corrected the Spanish.
- **Wording:** the Skubal summary no longer uses a "him, not the cameras" construction.

- **Arbitration comps confirmed (same evening):** the ten 2023-26 candidates and three older exclusions were checked against MLB Trade Rumors' service lists and Baseball-Reference salaries. Soto (2023), Alzolay (2024), Foley (2025) and Megill (2025) meet the pool rule and joined it; the rest were in a second arbitration year or still pre-arbitration. All four were paid less than the first 19 comps predicted, so the line fell from $4.82M to $4.58M, leave-one-out error rose from 8% to 16%, and the filing moved from $4.8M to $4.65M (settle $5.0-5.1M, club wins at the midpoint about 60%). Leaving unconfirmed candidates out had kept the line high.

**Learned**
- **Statcast's 2026 strike zone is the challenge-system zone.** From 2026, `sz_top` and `sz_bot` sit at 53.5% and 27% of the batter's height (MLB, Sept. 23, 2025), so 2026 zones don't compare with 2024-25 stance zones. A model that ignores this concludes the whole league got worse at swing decisions. The swing-decision study gives every batter one fixed zone in all three seasons.
- **Tiered prices manufacture precision.** A quarter of a run moved Torres's value by $9M on the tiers; one rate removes the cliff.

## 2026-10-18: Shape exposure study (pre-registered), one pick value, and consistency fixes
**Built**
- **`baseball/edge/shape_exposure.py`** (`bb shape-exposure`): does a hitter miss a pitch less when he has recently seen similar shapes from other pitchers?
  - The plan was committed before any fit; development results, then the 2026 results, were each committed before the next step.
  - The planned test replicated on 2026 and failed its lead placebo. Two exploratory follow-up designs, committed before they ran, separate recent exposure from season-level selection: [report](reports/2026-shape-exposure.md). A separate review pass then caught run-value numbers that no committed code produced; the run-value check, the translation and two-way errors are now in `fit_followup` and `translate`.
- **`baseball/evaluation/grades.py`** (`bb grade velo`, `bb grade ofp`): the velocity grades and OFP roll-up the Morejón report uses, now in the repo with tests, so its grades reproduce from here.
- **House pick value:** `acquisition.PICK_VALUE_OWN`, picks 45-60 from my 2000-2016 draft backtest less the 2026 slot. `qo_cost` uses it by default; Edwards (2019) stays available for comparison.

**Changed**
- **Bullpen memo:** the qualifying-offer walk-away is about $60M, not $66M, on the house pick value; the 2027 QO amount is $23.15M (reported Oct. 8). Marked as an update in the memo.
- **Morejón report:** the changeup grade's reason no longer docks the pitch for its usage against left-handers (that's a role question); FIP is shown both ways; the one-page PDF is rebuilt.
- **Wording:** "independently reviewed" became "a separate review pass", which is what the reviews were. The familiarity summary now says the 1.87 is against an earlier pitch of another type. The Atlas states that 147 of its 157 groups could be scored, and why its pitch count differs.

**Learned**
- **An exposure effect without a lead placebo overstates.** Here the raw estimate was about two and a half times the one that survived the placebo.

## 2026-10-15: Pro scouting report on Adrián Morejón, and the delivery module
**Built**
- **`baseball/evaluation/delivery.py`** (`bb delivery <season> <pitcher> [--figure PATH --title TEXT]`): the tracking evidence behind a report's delivery notes. It does seven things:
  - **Exact VAA** from Statcast's kinematics at the front of the plate.
  - **A pitch profile:** velocity band and top, shape, extension, release point, arm angle, release scatter, VAA overall and upper third, zone and low rates, whiffs.
  - **A slot check** against the primary pitch.
  - **Release and arm-angle offsets** against each game's own fastballs.
  - **League percentiles** for extension and arm angle (same hand), plus the median release scatter.
  - **Primary-pitch velocity** by pitch number within the outing.
  - **Usage by count state, and first-pitch strikes** against the league.
- **Report:** `reports/2026-morejon-pro-scouting-report.md`, a one-page PDF and its figure. It has 20-80 present and future grades, OFP, a B1 role, risk, delivery, makeup (observed / reported / unknown), a preference statement against Abreu, and the look to take before the bid. Independently reviewed twice (Oct. 14–15), with every finding addressed.
- **Tests:** 12 in the new `tests/test_delivery.py`.

**Answered**
- **Morejón grades out as an OFP 60 reliever.** Sinker, changeup and four-seamer are 70 / 70; the slider is 50 / 55; control is 60; command is NG.
  - **The roll-up:** 64 as a starter, graded down to the reliever. He doesn't throw the changeup to left-handers, his longest outing was 38 pitches, and he has an elbow history.
- **The 2026 changeup isn't new.** It matches the low-spin pitch Statcast labeled a knuckleball in 2024 (86.2 mph, 843 rpm, 51% whiffs on 35 swings). The bullpen memo's history line missed this.
- **The slider's decline goes with a shape change, not its release.**
  - **Shape:** 86.0 → 89.4 mph and −3.2 → −0.5 in IVB from 2024 to 2026.
  - **Release:** it separated from the fastballs as much in 2024, his best slider year (tell AUC 0.990, 0.991, 0.997).
- **Runners attempted 1.9 steals per nine innings against him**, against a league rate of 0.9. His FIP is 2.15, against a 2.83 ERA.

**Decided**
- **Fastball base grades** use the 2026-starter reading from `bb grade velo`, and every move off the base is stated.
- **Command is NG without a look.** Location data isn't intent.
- **Data-only reports name the look and when it happens.** Here that's before the money: the bid's deadline is the QO decision and the Dec. 1 expiration.

## 2026-10-14: Front-office ties and trade partners, across all 30 clubs
**Built**
- **`baseball/roster/front_office.py`** (`bb front-office [--no-pull] [--permute N]`). It does six things:
  - **Pulls the listings:** Baseball-Reference team pages, 1998–2026 (president, GM, farm and scouting directors). Pages are cached and merged into `data/raw/front_office/staff_panel.csv`.
  - **Builds the decision-maker panel** from researched, dated roles.
  - **Turns careers into seasons:** person-club-seasons, with business-side jobs dropped and consultants flagged.
  - **Scores three ties per pair-season:** former employer, former colleagues and protégé.
  - **Fits the models:** a Poisson model with pair and club-season fixed effects, standard errors clustered by pair (optionally with a stricter correction), and an event study.
  - **Tests and outputs:** a rotation permutation test, the Neo4j tables and the figure.
- **`baseball/roster/executive_careers.json`:** 115 decision-makers, 181 dated decision roles and 825 front-office stints. Each stint has a source URL; inferred years are flagged.
- **`baseball/roster/front_office.cypher`:** loads the executives into Neo4j:
  - `Executive` nodes
  - `WORKED_FOR` relationships (club, seasons, role)
  - `RAN` relationships (decision roles)
- **Report:** `reports/2026-front-office-ties.md` and its figure, put through three separate review passes (Oct. 13–14), with every finding addressed. The rivals report's front-office lines were updated to match.
- **Tests:** 14 in the new `tests/test_front_office.py`.

**Answered**
- **Front-office ties go with about 14–18% more trading within the same pair of clubs. Confirmed.**
  - **The estimate:** 1.18 (1.04–1.34), p = 0.009; permutation p = 0.015 (1,000 rotations).
  - **Robustness:** it holds without the Angels and Braves (1.16, p = 0.020), across pairs (1.15, p = 0.004), on stated-year stints only (p = 0.015) and under the earlier and an August dating rule (p = 0.023, 0.044).
- **The protégé tie (a decision-maker facing his old boss) is borderline.**
  - **The estimate:** 1.19, p = 0.054. The permutation test doesn't confirm it (p = 0.11).
  - **Variants:** stronger with Baseball-Reference's listings (p = 0.013) and on stated-year stints (p = 0.029).
  - **Without the Angels and Braves:** not significant (p = 0.15).
- **No detected rise before a protégé tie forms** (leads 0.80–1.08). The kinds of tie can't be separated in a joint model.
- **For scale:** division rivalry is −45%.

**Decided**
- **One season calendar:** October 1 starts the next season for trades and jobs alike.
  - **Hires:** in September or later count from the next season, since 2.5% of trades fall in September.
  - **Departures:** before April don't count that season.
  - **Offseason-only roles** count for no season.
- **Decision-makers** are researched, dated presidents of baseball operations and GMs. Baseball-Reference's listings are a sensitivity check, because they include business-side presidents and one owner.
- **Protégé** means worked below the president/GM level in a season the other ran that front office. A GM under his own president doesn't count, and neither do successors, consultants or the same person at both clubs.
- **Main test** is within-pair (pair and club-season fixed effects), backed by an event study and a rotation permutation test. Nested before/after windows were dropped.

**Learned**
- **Season alignment decides the answer.** Dating trades by calendar year scored a new decision-maker's first offseason deals with his old club as untied and hid the effect. The September-hire rule also moved results near 0.05, so three dating rules are reported (any tie 1.14–1.18, p = 0.009–0.044).
- **Baseball-Reference team pages** list several people per role with notes in nested parentheses, and some names differ (Dave/David Dombrowski, Doug/Douglas Melvin, Mike/Michael Hill). They match the researched decision-makers in 532 of 540 club-seasons.
- **Permutation runs** need single-threaded BLAS (`OMP_NUM_THREADS=1`). Two parallel jobs contending for threads ran several times slower.
- **Stricter small-sample correction:** for this design, (N−1)/(N−K) widens standard errors by about 7%. It moves former employer in the main data (0.042 to 0.057) and three variant any-tie results across 0.05, but not the main any-tie result (0.014).

## 2026-10-13: The MLB trade graph in Neo4j, and the report on who trades with whom
**Built**
- **Neo4j:** Neo4j Desktop with a local `baseball` instance (Neo4j 2026.09.0, APOC and Graph Data Science). Its import folder (`server.directories.import` in neo4j.conf) is `~/Baseball/data/graph`.
- **`baseball/roster/trades.py`** (`bb trades [--no-pull] [--refresh] [--report]`): pulls every MLB trade from the MLB Stats API (the feed starts in 2009), Baseball-Reference WAR and, once, Retrosheet's transaction file. It writes the graph tables to `data/graph/`.
  - **Size:** 3,290 trades, 6,163 player moves, 4,110 players, 6,597 club sides, 1,369 trade-tree links.
  - **Value rule:** the WAR the acquiring club got from the player, from the trade through his continuous tenure there.
  - **Tree value:** follows every flip of an acquired player. Each flip's return is shared by the number of players sent in it.
  - **Pair analysis:**
    - observed vs expected counts for all 435 pairs (configuration model, exact Poisson intervals, Benjamini-Hochberg q)
    - a Poisson model with club effects and quasi-Poisson errors (`rivalry_model`)
    - windows, eras and subsets (`breakdown`)
    - pair periods (`pair_by_period`)
    - a sliding-window burst scan (`burst_scan`)
    - a random-trade baseline for WAR gaps (`side_gap_baseline`)
    - the Retrosheet cross-check (`retrosheet_check`)
- **`baseball/roster/trade_graph.cypher`:** loads `data/graph/` into Neo4j and is rerunnable.
  - Nodes: `Team`, `Player`, `Trade`.
  - Relationships: `MADE`, `MOVED`, `LED_TO`, `TRADED_WITH`.
- **`baseball/roster/trade_patches.json`:** documented repairs for trades the MLB feed records incompletely.
- **Report:** `reports/2026-trade-network-rivals.md` and its figure, put through two separate review passes on 2026-10-13, with every finding addressed.
- **Monthly update:** `bb trades` added to `scripts/automation/update.sh`.
- **Tests:** 12 new in `tests/test_trades.py`.

**Answered**
- **Division rivals trade with each other at 0.56 times the rate of other pairs.**
  - **The model:** club effects, quasi-Poisson, 95% interval 0.49–0.65, p < 1e-10.
  - **Raw counts:** 270 rival trades against 454.7 expected.
  - **Breadth:** every division on its own, and 52 of 60 rival pairs below expectation, plus one tie.
  - **It's the division, not the league:** same-league pairs are no different from interleague pairs (1.03, p = 0.53).
  - **Never traded since 2009:** Dodgers-Giants, Guardians-Royals and Cubs-Cardinals. Retrosheet agrees through Dec. 2021.
- **The deadline is the one window where rivals come closer to normal.** 0.73 vs 0.49 in the offseason (p = 0.010). The offseason and the rest of the season can't be told apart.
- **Rival trades are no more lopsided than other trades.** The median realized-WAR gap is 0.28 for both (p = 0.79).
- **Angels-Braves is the strongest burst of any pair in a scan of 435 pairs x 48 windows.**
  - **The share:** Angels trades made with Atlanta rose from 7.2% to 22.0% (13 of 59) during Perry Minasian's tenure (Nov. 12, 2020 - June 26, 2026). Minasian had been Anthopoulos's assistant GM in Atlanta.
  - **Not unique:** Dodgers-Phillies (2011-16) and Rangers-White Sox (2015-21) had bursts of similar size with no tie offered.
  - **The WAR gap is ordinary:** in those 13 trades the Braves got 8.8 WAR and the Angels -2.4, almost all of it Iglesias. A gap that size turns up in 14% of random 13-trade sets.

**Decided**
- **Tracked files:** the graph tables live in `data/graph/` and are never committed. Neo4j reads them there.
- **Coverage:** starts in 2009 because the MLB feed does. Retrosheet (deals through Dec. 2021, no longer maintained) is the route to earlier seasons.
- **Headline estimate:** the club-effects model's rival contrast. The raw observed-to-expected ratio pushes non-rival pairs slightly above 1.0 because each club's total is fixed.

**Learned**
- **Feed quality:** the MLB feed leaves a club blank on some 2019-23 trade records and files 15 moves twice.
  - **Duplicates:** the fuller record is kept.
  - **Blanks:** filled from the player's last Baseball-Reference stint.
  - **Missing players:** the Lindor trade's missing players are patched by hand, documented.
- **Early coverage:** 2009-11 records far fewer minor-league deals than later seasons (1.15-1.34 feed trades per Retrosheet trade, vs 1.46-1.78).
- **Exact intervals:** `poisson.interval` gives a distribution's quantiles, not a confidence interval for a rate. Use exact (Garwood) intervals.
- **Overdispersion:** pair counts vary about 21% more than Poisson. State the dispersion and scale errors by it.
- **Post hoc splits:** a split chosen after a scan finds a pair needs a scan-wide comparison, not a Bonferroni bar.
- **Team codes:** Baseball-Reference uses OAK through 2024, ATH from 2025, and FLA through 2011.

## 2026-10-13 (late morning): Published for viewing
**Decided**
- The repository goes public so clubs can read it, as **IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio**: a fresh repository holding only the cleaned history (the original repository is kept private as an archive). All rights reserved: `LICENSE` permits viewing only; copying, modifying or reusing the code, reports or figures needs written permission.
- `CITATION.cff` puts a "Cite this repository" button on the page. Every report and the README end with a copyright line.
- `main` is protected by a ruleset: no force-pushes, no deletion.

## 2026-10-13 (morning): A claims audit of the summaries
**Checked**
- Every summary number in the README, the portfolio page and this log was re-read against its full report. Four summaries said more than their reports do, and were tightened:
  - Fairbanks: "not a 2027 option" (the memo assumes about a third of 2027), not "out for 2027."
  - Bat speed: r = 0.5 after about 3 swings and r = 0.7 after about 6. "Reliable" at r = 0.5 overstated it.
  - wOBA's r = 0.5 at about 500 PA is an extrapolation past the largest measured sample (256 PA).
  - The expected-whiff vs. lever comparison holds pooled across pitch types, given the realized shape, against the full lever model. By type only sinkers separate.

**Answered**
- **Skubal's slider in 2026:** 28.8% whiffs on 146 swings (42 whiffs), between 2024 (34.4%) and 2025 (25.5%) and not distinguishable from either (p = 0.52 vs. 2025, p = 0.27 vs. 2024; two-proportion tests, regular season, `data/seq`). Over 2025-26: 27.0% on 307 swings, below the league's 33% for sliders. The 2025 drop is neither confirmed nor reversed.

**Learned**
- **Summaries drift stronger than reports.** A one-line answer drops the qualifier ("extrapolated," "pooled," "borderline"). Check every summary against its report, not only the report against its data.

## 2026-10-13: The capstone. A bullpen acquisition memo for the Rangers (closes #13 and #8)
**Built**
- **`baseball/evaluation/reliever.py`** (`bb compare-relievers <season> <id> ...`): one comparison table for any list of pitchers. It covers:
  - regressed whiff, chase, CSW, zone, xwOBA on contact, hard-hit, ground-ball and run value
  - stuff vs results by season, and the engine's 2027 whiff projection
  - primary-fastball velocity against the league's change, and early vs late season against league relievers
  - workload: back-to-backs, multi-inning outings, velocity on no rest, a leverage proxy
  - platoon and usage by hand
  - familiarity exposure, priced
  - 2025 → 2026 lever changes with the study's evidence and year-two labels
  - xwOBA difference tests (`xwoba_diff_test`)
  - 20-80 grades per pitch (present, 2027, stuff), a control grade (unintentional walks, a stand-in for command) and a reliever OFP
  - intentional walks and pitch-clock calls count as plate appearances, not pitches
- **The 20-80 mapping** (`grade_from_percentile`): 50 + 10z of the percentile among MLB pitches of the type, documented and tested.
- **`baseball/roster/acquisition.py`:** reliever pricing.
  - **Projection:** relief run value weighted 5/4/3 and regressed, with replacement from fringe arms.
  - **The 2025-26 reliever market line:** fit on 21 signings, with the comps and candidates projected the same way, a 95% prediction interval and the odds that a walk-away lands the player.
  - **Contracts:** value at the market line (the engine's $/WAR is shown on a different, uncalibrated scale), partial-season availability, break-even AAV, qualifying-offer cost and a tax table.
- **`baseball/roster/bullpen_case.py`** (`bb bullpen-case`): the memo's numbers and figure.
- **Report:** `reports/2026-bullpen-acquisition-memo.md`, put through a separate review pass on 2026-10-13 and revised.
- **Tests:** 228 (up from 187).

**Answered**
- **Rangers need:** late-inning run prevention.
  - **The fall:** the bullpen went from 4th in run value per 100 pitches (2025) to 24th (2026), and from 6th to 26th in late, close spots.
  - **The departures:** Junis (mutual option) and Alexander (free agent) threw 27% of the late, close PAs; with Martin and Beeks, 35%.
  - **Not a platoon need:** the xwOBA gap against right-handers (.318 vs .306) is not significant (p = 0.25).
- **Recommendation:** bid on Adrián Morejón to his value.
  - **Morejón:** four years, open at $60M, walk away above $72M (about $66M with a qualifying offer). Expect to land him about half the time; his expected price is $18.4M a year, with a 95% band of $7.4–29.3M, extrapolated past every comp.
  - **Abreu:** the plan above that (two years, walk away above $25M).
  - **Fairbanks:** not a 2027 option after thoracic outlet surgery (MLB.com, Sept. 19, 2026).
- **Projected 2027 wins in the role each would fill** (rate-only intervals, which understate): Morejón 2.3 (B1), Abreu 1.5 (B2; 1.6 as B1), Fairbanks 0.24 (a third of a season).
- **Where the tools disagree:**
  - The engine's whiff projection ranks Abreu first (walks are invisible to it).
  - The engine's $/WAR is on a different win scale than the memo's projection, so only the market line prices.
  - The levers study likes Fairbanks's slider changes; the physics model doesn't.

**Learned**
- **The reliever market prices loosely on run value.** The 2025-26 line has R² 0.27 and a residual SD of $4.2M, so treat a reliever's "market price" as a band.
- **The engine's $/WAR tiers aren't built for relievers** (FanGraphs' study excludes them), and a run-value win scale with a fringe-arm replacement level isn't fWAR. Price relievers on their own market line, with the comps and the player projected the same way.
- **A walk-away at value is a coin flip on landing the player.** Say so, and price each step above it.
- **Statcast intentional walks are "automatic_ball" rows with no pitch.** Dropping no-pitch rows silently loses every intentional walk (545 in 2026). Count them as plate appearances, not pitches.
- **Health facts change a case.** Fairbanks's surgery (announced Sept. 19) wasn't in the first draft. Check public IL and surgery history for every candidate, with one rule for all.
- **A source error:** Friars on Base (Sept. 9) lists Robert Suarez's Braves deal as four years and $60M, against three and $45M in the NBC/Yahoo tracker and amNY (Dec. 11, 2025). The tracker is used.

## 2026-10-13 (overnight): Four studies, reviewed: reliability, the hook, pitch-design levers, the roster engine
Each study was built and integrated, then put through a separate review pass against its own outputs, fixed and re-checked.

**Built**
- **Reliability Atlas** (`baseball/evaluation/reliability.py`, `bb reliability`, `bb regress`):
  - 29 metrics in 157 groups (hitters including bat tracking and swing path; pitchers overall and by pitch type)
  - split-half by game; year-to-year rho; in-season drift with intervals
  - a two-level noise model for pitch physics (day and pitch)
  - `regress()` with intervals for this season, the rest of it, and next season; constants ship in `reliability_params.json`
- **The exposure-aware hook** (`baseball/edge/hook.py`, `bb hook`, `bb hook-card`): a per-hitter exposure index from the familiarity costs, 2026 calibration out of sample, the starter-removal model, and a hook card against a reliever baseline.
- **Pitch-design levers and development plans** (`baseball/development/levers.py`, `idp.py`, `bb levers`, `bb idp`):
  - **Levers:** league-net shape changes, noise thresholds, payoff per unit with regression to the mean handled, matching, placebo, persistence and validation.
  - **Development plans:** written as YAML, with a progress engine that issues verdicts (including "inconclusive") and checks power when the plan is written.
- **Roster and CBA engine** (`baseball/roster/`, `bb cbt`, `bb cbt-check`, `bb service`, `bb roster-cases`; closes #12):
  - service time, Super Two, options, Rule 5, outright and 10-and-5 rights
  - a luxury-tax engine validated on the real 2025 bills
  - arbitration paths, surplus value, extension bands with labor-rule and injury scenarios, qualifying offers
  - the Paul Skenes extension memo
- **Data:** wider sequence copy (base/out state, score, launch angle, spray, woba values, swing path); `bb people` (Chadwick register names).
- **Tests:** 187 (up from 66).

**Answered**
- **Regressing beats raw numbers out of sample.**
  - **2026 halves:** 135 of 147 metrics better, median error cut 27%.
  - **2025 → 2026:** 91 of 96 better.
  - **Clean replication** (fit 2024, test 2025): 140 of 145 better.
  - **Speed of stabilizing:** bat speed reaches r = 0.5 after about 3 competitive swings and r = 0.7 after about 6; wOBA's fitted curve reaches r = 0.5 at about 500 PA, an extrapolation past the largest measured sample (256 PA).
- **The familiarity cost doesn't carry to plate-appearance runs.** The 2026 calibration slope is −0.28 (SE 0.37). Managers show no response to it (MDE about 0.75 points). Keep exposure for pitch selection, not the hook.
- **Pitch design:**
  - **Four-seam ride:** +1.62 whiff points per 2 in, the best-supported lever.
  - **Velocity:** pays in the data but fails the placebo (recovery not ruled out).
  - **Slider levers:** pay but aren't shown to last.
  - **Expected whiff:** the single change in expected whiff predicts better than any lever list.
- **Skenes:** open at about $200M present value and walk away above about $215M, given illustrative odds of a major arm injury and of MLB's cap plan passing. His Rookie of the Year credit cost Pittsburgh a year of control.

**Decided**
- **Physics metrics are regressed by games, not pitches.**
- **Exposure stays out of the hook.**

**Learned**
- **Independent review earned its keep on every study.**
  - **Roster:** a ceiling defined one way and computed another changed the Skenes recommendation.
  - **Reliability:** a noise model held for outcomes but broke for pitch physics.
  - **Hook:** outcome noise was described as attenuation.
  - **Levers:** a lever that fails its placebo was ranked first.
- **A significant per-pitch effect isn't a plate-appearance forecast.** For small signals, use calibration slopes.
- **"No sign" needs an interval narrower than the effects you care about.** Otherwise say "not detected", with the bound.

## 2026-10-12 (overnight): Does a pitch wear out? Pitch-type familiarity
**Built**
- **Sequence copy of the league data** (`bb seq`, `data/seq/`, about 3 MB parts): regular season with batter ids, plate location, run value and bat tracking. The slim engine copy has no batter ids.
- **`baseball/edge/familiarity.py`** (`bb familiarity 2026`):
  - per-pitch exposure counts: same type vs. other types; earlier PAs, this PA and earlier games; and from other pitchers
  - the same-minus-other contrast, with two-way fixed effects and pitcher-clustered SEs
  - placebo, robustness, dose-response, per pitch type, carryover between pitchers, TTO decomposition, a trait screen with BH correction, persistence, and a usage break-even formula
  - the exposure ledger for a start
  - page and figure builders
- **`baseball.stats.absorb()`** for multi-way fixed effects. `clustered_wls` is now a one-pass sum, fast on a million rows.
- **The Familiarity page** (`bb familiarity` writes it to `data/edge/familiarity/`).
- **Report:** `reports/2026-league-pitch-familiarity.md`.
- **Monthly update:** now writes the sequence copy and reruns the study.
- **Tests:** 65 (up from 55).

**Answered (two separate review passes)**
- **A pitch type loses whiffs the more of it a hitter has seen from the pitcher.** Per earlier same-type pitch in earlier PAs today, relative to another type: −0.70 (fastballs), −0.91 (breaking balls), −1.87 (changeups/splitters) whiff points per swing, all p < 0.001 and in every season. After 4+ changeups/splitters: −8.2 points.
- **It carries across games and across pitchers.**
  - After 1–3 of this pitcher's changeups in earlier games this season: −3.5 points.
  - Same-hand changeup carryover from another pitcher today: −0.79 per earlier changeup.
- **Familiarity shows up as contact, not discipline.** Chase rises on familiar fastballs and breaking balls.
- **Changeup exposure accounts for part of the third-time-through decline on changeups/splitters:** −3.5 gross, −2.3 net, against −4.6 total.
- **Usage break-even with all three windows priced:** about −0.18 to +0.43 runs per 100 pitches for starters, about 0 for relievers. Repetition alone is a weak reason to hold back a better pitch.

**Learned**
- **Placebo before claims.** Pitchers throw more of what's working (future-exposure coefficient +2 to +3 points). A like-for-like comparison showed the placebo-adjusted numbers moved because of the smaller sample, not the control.
- **A null persistence test can be a power problem.** Each pitch-season slope carries 3–4 points of noise, so per-pitch wear-out can't be graded from a season of data. Say "can't measure", not "doesn't exist".
- **Compare like with like.** In carryover tables, say what the reference group is. A coefficient relative to another pitch isn't an absolute effect.
- **Keep reviewed snapshots separate from automated output.** Monthly runs write their figure to `data/`, so they never touch a reviewed report.
- **Moving data:** staging two ~3 MB parts per call works; parallel staging calls fail.

## 2026-10-12 (late): Tracking data pipeline (public loader, private repo)
**Built**
- `baseball/ingest/tracking.py`: the TrackMan / Rapsodo / Savant loader, with tests. It tests the horizontal sign on the data itself and flags QC problems.
- Portable stuff model (`bb stuff-model`). It uses only features TrackMan and Rapsodo also measure, so there's no arm angle. Cross-fitted AUC is 0.630, against 0.633 for the full model, so device data gets essentially the same model. It's saved with MLB percentile references by pitch type.
- Release tells now take any feature set and session column, so they work on pen and game files.
- Private repo `bbp` commands: `ingest` (inbox, QC, deduplicated store), `report` (shape per device, MLB-equivalent expected whiff% with percentile, game results, release consistency, velocity by session), and `demo` on fictional files.
- The monthly update now pulls the private repo, processes its inbox, and commits and pushes.

**Decided**
- The loader code is public. Team files, stores and reports stay private.
- Pen files never produce whiff%, CSW% or chase%.

## 2026-10-12 (night): The edge engine, automation, the Edge Board
**Built**
- League-wide data for 2024, 2025 and 2026 (2.14 million regular-season pitches): `bb pull-league`, slim copies, `bb slim`.
- The edge engine (`bb edge`):
  - **Release tells:** release-only AUC per pitch, with release measured relative to that game's fastballs.
  - **Hidden changes:** dated in-season changes, with checks for whether a change is isolated to one pitch or is a relabel, judged on expected whiffs at a fixed batter-hand mix.
  - **Stuff model:** expected whiffs, cross-fitted by pitcher, with persistent gaps and a validated 2027 projection.
  - **League baselines.**
- The Edge Board (`bb board`): an interactive page with the findings, five lists, and a lookup for any 2026 pitcher.
- **Automation:** a monthly LaunchAgent (1st of the month, 6 AM) that updates the code, pulls new pitches, runs the engine and rebuilds the board.
- **Private repo** IForSureI/Baseball-private (~/Baseball-private) with inbox folders for team data and scouting notes.
- 44 tests.

**Answered**
- **Skubal 2024 → 2025: it was him, not the cameras.** The league didn't move (median spin change +21 rpm on four-seamers, extension about 0). Skubal sat at the 80th–98th percentile on velocity, spin, extension and arm angle. He raised his arm slot on everything except the changeup, which is why his changeup's release tell jumped (0.81 → 0.95).

**Findings (after a separate review pass)**
- **Results beyond stuff persist.** The gap between actual and expected whiffs carries over year to year: r = 0.56 and 0.53. With location, count, role and pitch type removed, it's still about 0.45.
- **No sign that release tells cost whiffs.** Pooled 2024–26 with SEs clustered by pitcher: +0.44 per 0.1 AUC (CI +0.08 to +0.80). That falls to about +0.2, not significant, once usage is controlled. Changeups show nothing either way.
- **Projection.** Two seasons of results plus expected whiffs cut next-year error about 8% out of sample against a regressed last-season baseline. Most of that comes from the second season; physics adds about 2.5%.

**Learned**
- **Pooling seasons.** You can't pool seasons as independent samples, because the same pitchers recur. Cluster by pitcher.
- **The right baseline.** A forecast comparison against raw last season flatters any regressed model. Compare against a regressed baseline, out of sample.
- **Batter-hand mix.** An expected-whiff change can come from who the pitch is thrown to (the model knows batter hand). Hold the mix fixed.
- **Duplicate changes.** One real change trips several metrics a few days apart. Show one row per pitch.
- **What Hawk-Eye can see.** It can tell most secondaries from the fastball by release (median AUC 0.90). A high tell score alone means nothing.

## 2026-10-12 (evening): Skubal 2024 vs 2025, issue #2
**Built**
- `bb compare <last> <first> <season_a> <season_b>`: one pitcher's arsenal in two samples side by side. It shows shape changes, whiff% with 95% intervals, and a verdict on each change (real change, noise, or small sample).
- `baseball/stats.py`: Wilson intervals and a two-proportion test, kept in one shared place for every tool.
- `arsenal_counts()`: the arsenal with the swing and whiff counts kept, so other tools can build intervals and tests on it.
- 19 tests (up from 12).

**Answered**
- Skubal's changeup whiff rate is his real level: 46.4% in 2024 and 46.8% in 2025, or 46.6% on 997 swings across both (95% interval 43.6–49.7%).

**Decided**
- Every finished report gets a separate review pass before it's final.
- A change counts as confirmed at p < 0.05 with at least 30 swings in each sample. Anything near 0.05 is called borderline, because many tests run at once.

**Learned**
- A separate review pass caught three wrong claims and several sentences that went stale once the 2024 data arrived. Examples: "a full mph harder from the first month" was really +0.7 for the season, and "fewest misses" was wrong because the sinker has fewer.
  - Lesson: when new data comes in, re-check every earlier claim, not just the new section.
- Use one evidence standard throughout. I had called a non-significant rise in four-seamer damage noise, then presented an equally non-significant changeup improvement as a gain.
- Velocity, spin, extension and arm angle all rose on every pitch in 2025. The same rise on every pitch in one year can be a change in how Statcast measured him, so season-to-season comparisons need league-wide changes as a baseline (issue #3).
- Statcast's "splitters" from Skubal (3 per season) spin at 882–995 rpm, about half his changeup. They're either mislabels or a rare separate grip, so don't assume either.

## 2026-10-12: Foundation and first real analysis
**Built**
- Set up the tools on the Mac: Homebrew, uv, DuckDB, Git, GitHub CLI, R, Positron, RStudio, Tableau Public, DBeaver Community, DB Browser for SQLite, plus the VS Code extensions.
- Organized the repo by front-office job: `ingest/`, `evaluation/`, `development/`, `roster/`, `business/`.
- Added the DuckDB warehouse. Loads skip pitches already stored, add any new Statcast columns automatically, and log every load in `pulls`.
- Added the `bb` command line (`pull`, `arsenal`, `db`).
- Arsenal tables now run in both pandas and SQL, plus outcome metrics (zone%, chase%, xwOBA on contact, hard-hit%, runs saved per 100) and usage by batter handedness.
- Added the shared chart style with fixed pitch colors (checked for colorblind separation).
- Wrote the first report: `reports/2025-skubal-arsenal.md`.
- 12 tests.

**Decided**
- This repo is the long-term operations workspace and will eventually go public as a portfolio. Team data stays out of it.
- Analyses use the regular season by default.

**Learned**
- A Statcast pull from March 1 includes spring training: 252 of Skubal's 3,404 pitches, 84 of them with no pitch type recorded. Filter by `game_type` before any season analysis.
- Pandas rounds a trailing 5 to the even digit (33.25 → 33.2) while DuckDB rounds it up (33.3). Compare the two with a tolerance, not exact equality.
- Statcast's `delta_run_exp` is from the offense's point of view, so a pitcher's runs saved is its negative.
- Skubal's changeup gets whiffs on 46.8% of swings (95% interval 42.7–51.1%) against about 31% for changeups overall. The postseason rate of 70.5% came on only 44 swings.
- 2026-11-09: Postseason page: player headshots on the three player scatters (linked from MLB's image server, with MLB's generic silhouette when a player has none), shown only where the faces fit without pushing players off their spots; on a phone the club-colour dots stay.
