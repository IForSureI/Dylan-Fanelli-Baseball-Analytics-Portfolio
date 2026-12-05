<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Development plan](2026-development-plan.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>
<!-- /portfolio:header -->

# Velocity drops as an injured-list warning: what public pitch data can tell a medical staff (MLB 2024–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-reviewed-1d5c3f" alt="status: reviewed"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Medical%20and%20performance%20staff-6b6b6b" alt="for: Medical and performance staff"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"> <img src="https://img.shields.io/badge/method-alert%20rule-b4532a" alt="method: alert rule"> <img src="https://img.shields.io/badge/method-every%20pitch%20on%20video,%20label--blind%20reads-b4532a" alt="method: every pitch on video, label-blind reads"></p>

**At a glance**

- **The question:** Does a drop in a pitcher's velocity or stuff, against his own regressed baseline, warn of an injured-list stint?
- **The answer:** Mostly late. A fastball 2+ mph below his baseline was followed by an arm IL stint within 14 days 10.4% of the time in 2026 (base rate 3.6%). The drop shows up in the last outing before the stint; two or three outings back it averages about a tenth in 2026, inside one outing's noise. On every pitch of 34 flagged outings, read twice without the outcome label, the clips showed only 1 of the 17 flags that ended in an arm stint as hurt; game-day video and posts showed 4 leaving hurt and 6 more raised out loud by the next day (3 of them about his velocity), and 7 that looked normal. As a forecast, tracking data adds no detectable gain to role, workload and IL history (AUC +0.006, −0.021 to +0.032); the in-game fade and secondary-pitch velocity add nothing either, and a repeat-flag rule fell from 40% to 14% on 2026.
- **For a club:** A same-day trainer check that costs about five false alarms per club-season, that mostly confirms what the staff can already see or hear (on flags that look normal, the stint rate can't yet be told apart from the base rate), and a reason not to buy an injury forecast built on public pitch data. A public-data passion project; a club's own data would do better.
<!-- /portfolio:glance -->

**League study from public pitch data, public transactions and the game broadcasts.**
- **Scope:** every regular-season outing by a pitcher in 2024–26 (Statcast), matched to every IL placement in the MLB Stats API transactions, plus every pitch of 34 flagged outings on MLB's per-pitch video, with game-day video and posts.
- **Out of sample:** every parameter of the first study (noise model, month curve, the three forecasting models, the alert threshold) is fit on 2024–25 only. 2026 is the test.
- **Observational:** a velocity drop and an IL placement can share a cause the data can't see. Nothing here says a drop causes an injury.

*Written 2026-11-15; updated 2026-11-24 after a separate review pass; rerun and extended 2026-11-28 (the injury-wording and pitch-clock fixes, the run-up, two new signals, repeat flags and the broadcast study); finding 8 rebuilt Nov. 29 (every pitch of the 34 outings, game-day posts, two review passes); finding 9, the survival model, added Dec. 4; Dylan Fanelli; Data: Statcast via Baseball Savant, 2,141,219 regular-season pitches, 7,288 games, 62,361 pitcher outings, 1,310 pitchers; MLB Stats API transactions 2023–26; Baseball Savant per-pitch video, MLB.TV, MLB.com and Film Room video, and X, Instagram and Facebook posts (finding 8); Code: `baseball/health/il_warning.py` (`bb il-warning 2026`), `baseball/health/il_followup.py`, `scripts/il_figures.py`, `scripts/il_video_summary.py`, `scripts/il_video_statcast_check.py`, `baseball/health/il_survival.py` (`bb il-survival 2026`); Saved outputs: [`il-warning-2026.json`](outputs/il-warning-2026.json), [`il-survival-2026.json`](outputs/il-survival-2026.json), [`il-followup-2026.json`](outputs/il-followup-2026.json), [`il-video-coding-2026.json`](outputs/il-video-coding-2026.json), [`il-video-every-pitch-2026.json`](outputs/il-video-every-pitch-2026.json); Builds on [the Reliability Atlas](2026-reliability-atlas.md)*

## Why public data, and what this can't see

A club would run this study better than I can. Its medical and performance staff see bullpen and catch-play velocity, strength and range-of-motion screens, workload from every throw, minor-league outings and what the pitcher tells the trainer. I see the pitches thrown in major-league games, the transaction wire and the TV broadcast. So I don't expect public data to beat a club's own injury model, and the answer below is mostly that it can't.

I did it anyway, as a passion project: to see whether I, with public data of all places, could find something about pitcher injuries that nobody had pinned down. What I found is not a forecast. It's a clear picture of where the public signal lives and why it rarely comes earlier:
- **The velocity drop shows up in the last outing before the IL, not the weeks before.** Two and three outings back, the average drop is about a tenth of a mph in 2026 (one to two tenths in 2024–25). One healthy outing moves around by about 0.78 mph, so a shift that size is invisible for any one pitcher. The flag on outings before the last one still ran about twice the base rate in both periods, but that wasn't confirmed on 2026.
- **Per-pitch video alone almost never shows the injury; the game around it often does.** I read every pitch of all 34 outings twice from a case list with no outcome label: only 1 of the 17 flags that ended in an arm stint looked hurt on the pitch clips (Curvelo), because the clips end seconds after each pitch and exits happen between pitches. Game-day video and posts, which can't be blind, show more. Of the 17 flags (15 pitchers), 4 left visibly hurt; in 2 the club raised the IL or the injury that night; 1 had a cortisone shot reported the day his placement took effect; and in 3 the broadcasters talked about his velocity. The other 7 looked normal on every pitch and in every post. On flags like those, my estimate of the stint rate is about 5 to 6% (roughly 2.5% to 12%) against a 3.6% base rate: probably a little above it, not confirmed on this sample.
- **None of the extra signals I could build from public data adds a confirmed signal:** not spin, shape or release (one release-height lead aside), not the velocity fade within a game, not breaking-ball or changeup velocity, and not a flag that repeats.

## Answer
- **A big velocity drop is a real warning sign, but it comes late.**
  - **The association replicates on 2026.** After an outing whose fastball sat 2–3 mph below the pitcher's own regressed baseline, 9.4% went on the IL for an arm injury within 14 days (14 of 149; 95% interval 5.7% to 15.2%). The 2026 base rate is 3.6%.
  - **Refit on 2026 alone,** each standard deviation of this outing's drop goes with 1.17 times the odds of an arm IL placement within 14 days (1.07 to 1.29, p = 0.001). In the 2024–25 fit the same velocity-only model gave 1.29.
  - **It is mostly the last outing before the IL.** Leave out each stint's final outing and the 2026 association is not detected: 1.01 (0.90 to 1.13). On 2024–25 the same check did find it (1.15 per SD, p = 0.002), and the early version of the flag held its lift in both periods (2.07 times the 2.5% base rate of outings that aren't a stint's last on 2024–25, 1.94 times 2.7% on 2026, p = 0.07). So the drop mostly flags an injury that is already happening; an early signal of about twice the base rate is possible but not confirmed on 2026.
  - **The run-up shows the same thing in mph** (finding 2). The last outing before an arm stint averaged 0.43 mph below his baseline in 2026 (0.49 in 2024–25). Two outings back it was 0.06 (0.21), and four to six back it was within noise of outings with no injury (six back it was 0.22 mph faster than his baseline, which I read as noise in the baseline, not a signal).
- **As a forecast, tracking data adds no detectable gain to what a club already knows.**
  - **The naive model** uses role, age, an IL stint in the last year, pitches thrown, the outing's length against his norm, rest and month. It has a 2026 AUC of 0.568.
  - **The tracking model** adds the drops in velocity, spin, ride, extension, release height and arm angle. AUC 0.574. The gain is +0.006, 95% interval −0.021 to +0.032. Log loss is no better (+0.0002, −0.0014 to +0.0017).
  - **Velocity alone** does the same: +0.009 (−0.013 to +0.032).
  - **Both models are too spread out on 2026** (calibration slopes 0.62 and 0.55, where 1 is calibrated). They rank risk weakly and overstate the gap between high and low.
- **Nothing else I built from public data adds a confirmed signal.**
  - **Spin, ride, extension, release height and arm angle:** none survives the Benjamini–Hochberg correction across its eight tracking terms in the main row; the closest is release height (p = 0.033, q = 0.13). In the 7-day row, release height over the last three outings passes its own row's correction (1.20 per SD, p = 0.002, q = 0.008). Corrected across all 36 non-velocity terms in the six rows it doesn't (q = 0.069), and it isn't tested on 2026, so I treat it as a lead.
  - **The velocity fade within a game** (finding 6): 0.99 per SD on 2024–25 (p = 0.92), 1.15 refit on 2026 (0.99 to 1.32); no AUC gain (−0.0004).
  - **Breaking-ball and changeup velocity** (finding 6): 0.99 per SD on 2024–25 (p = 0.79), 1.01 refit on 2026 (0.87 to 1.17); no AUC gain (−0.0000).
  - **A flag that repeats** (finding 7): two straight outings 2+ mph down hit 8 of 20 (40.0%) on 2024–25 but 2 of 14 on 2026 (14%, no better than one flag), and it caught 1 stint.
- **A simple rule works as a same-day check.**
  - **The rule:** flag any outing whose fastball is 2.0 mph or more below his regressed baseline. The 2.0 was chosen on 2024–25 as the lowest threshold with no more than 10 false alarms per club-season.
  - **2026:** 164 flags, 5.5 per club-season. 17 were followed by an arm IL placement within 14 days: 10.4% (6.6% to 16.0%), 2.9 times the base rate (p < 0.001). False alarms: 4.9 per club-season (0 to 12 by club, median 4).
  - **What it misses:** it caught 15 of 176 arm IL stints (8.5%). The true flags came a median 2 days before the placement took effect and 3 days before it was announced.
- **On game-day video and posts, 4 of the 17 flags that ended in an arm stint (15 pitchers) left visibly hurt and 6 more had their health or velocity raised out loud by the next day; none of the 17 false alarms left hurt** (finding 8). My label-blind reads of every pitch called only 1 of the 17 hurt. The other 7 looked normal everywhere and were placed a median 6 days later. Neither read saw a delivery change in any of the 34 outings (4 reads unclear), and Statcast's release data agrees.

## How to read these numbers

**The baseline and the drop**
- **Regressed baseline:** my estimate of a pitcher's true fastball velocity before this outing. It starts from last season's mean (or the league mean for a new pitcher) and moves toward what he has thrown this season, more as the games add up. "Regressed" means a few hot or cold games don't drag it far: each game counts by how noisy it is (Method).
- **The drop:** baseline minus this outing's fastball mean, in mph, after taking out the league's normal rise in velocity from April into summer. Positive means slower than his own normal. "2.0+ mph down" is a drop of 2.0 or more.
- **z-score and "per SD":** the drop divided by how much it would move around by chance, from the league's day-to-day and pitch-to-pitch noise for that fastball type, the number of fastballs in the outing and how settled his baseline is. So a 2 mph drop over 40 fastballs late in the season counts more than over 8 in April. For the velocity terms, an odds ratio "per SD" is the change in odds for a z one unit bigger. The two Nov. 28 signals (finding 6) are scaled by their own spread across outings instead, so their odds ratios aren't on the same scale.

**The outcome**
- **Arm IL within 14 days:** an injured-list placement for an arm injury (elbow, forearm, shoulder, lat and similar; full list in Method) that takes effect in the 14 days after the outing. **Base rate:** the share of all scored outings that were followed by one, 3.6% in 2026. Every rate in this report reads against that number unless it names another (the early rule in finding 4 uses the base rate of outings that aren't a stint's last).
- **Stint:** one IL placement. A pitcher can have several outings in the 14 days before one stint, so outings and stints are counted separately.

**How good is a forecast?**
- **AUC:** the chance that the model gives a random outing that was followed by an arm stint a higher risk than a random one that wasn't. 0.5 is a coin flip, 1.0 is perfect.
- **Log loss and Brier score:** how far each forecast probability is from what happened (Brier is the mean squared error). Lower is better. Log loss punishes confident mistakes most; both catch a model that ranks well but states the wrong probabilities.
- **Calibration slope:** whether a model's forecasts are too spread out. 1 is right; below 1 means its high forecasts are too high and its low ones too low.
- **Odds ratio:** how much the odds of an arm stint change with a term. 1.17 means 17% higher odds; 1 means no change. Odds and probability are close at a 3.6% base rate.

**How good is a flag?**
- **Precision:** of the outings flagged, the share followed by an arm stint within 14 days. **Lift:** precision divided by the base rate. **False alarms per club-season:** flagged outings with no arm stint, per club per season, the trainer's real cost.
- **Stints caught (recall):** the share of arm stints with at least one flagged outing in the 14 days before. **Lead time:** days from the flagged outing to the placement's effective date (backdated when the club backdates the move) and to the day it was announced.

**Is a difference real?**
- **Out of sample:** fit on 2024–25, scored on 2026, a season the fit never saw. **Bootstrap interval:** the range of the AUC or log-loss difference across 1,000 resamples of pitchers. If it includes zero, the gain isn't detected.
- **Clustered by pitcher:** a pitcher's outings aren't independent, so the standard errors treat each pitcher as one unit.
- **Wilson interval:** a 95% range for a rate that behaves well when the count is small. **Benjamini–Hochberg q:** a p-value corrected for running many tests at once; I call a term confirmed when q is below 0.05.

![IL rate by velocity drop, and 2026 calibration of the two models](figures/2026-il-early-warning.png)

## What a club can do with it
1. **Use the 2 mph flag as a same-day trainer check, not a forecast.**
   - When a pitcher's fastball sits 2+ mph below his regressed baseline, the athletic trainer talks to him before his next throwing day.
   - Expect about five flags per club-season. About one in ten will end in an arm IL stint within two weeks. Nine in ten won't.
   - Of 2026's 17 true flags, 4 left hurt, 3 had the IL or an injury raised by the club or a reporter by the next day, and in 3 more the broadcasters talked about his velocity. The other 7 looked normal on every pitch, and on flags like those the stint rate (about 5 to 6%) is probably a little above the base rate but not confirmed. Expect the flag mostly to put a number on what the staff can already see or hear, and sometimes to catch a pitcher who looks fine.
   - In 2026 the flag was sharpest for starters: 9 of 24 flags (37.5%; 21.2% to 57.3%), which were 7 stints, against 8 of 140 for relievers (5.7%; 2.9% to 10.9%). That split was added after the main results and rests on 7 starter stints, so treat it as a lead, not a rule. Relievers make most of the flags (about 4.7 of the 5.5 per club-season), and their 2026 precision wasn't distinguishable from their base rate.
2. **Don't build or buy an injury forecast on public pitch data like these.** On a season it never saw, a model with every velocity, spin, shape and release drop ranked risk no detectably better than one built on role, workload and IL history. Gains up to about 0.03 AUC aren't ruled out, and at the top 1% it caught 20 stints to the naive model's 19; that is too small a gain to build or buy on.
3. **Don't treat a spin, ride, release, fade or secondary-pitch change as an injury sign on its own.** None carries a confirmed association once velocity is in the model; a release-height drop is the one lead worth scoring on 2027.
4. **Don't wait for a flag to repeat.** Two straight flagged outings hit 40% on 2024–25, but on 2026 they hit 2 of 14 (14%, no better than one flag) and caught 1 stint.
5. **For weeks-ahead warning, look past game data.** The public signal lives in the outing where something already went wrong. Earlier warning needs what the club has and the public doesn't: bullpen and catch-play velocity, strength and range-of-motion screens, and what the pitcher reports.

## Findings

### 1. IL rate by this outing's velocity drop (arm injuries, within 14 days)

| Fastball vs his baseline | 2024–25 outings | IL rate (95% interval) | 2026 outings | IL rate (95% interval) |
|---|---|---|---|---|
| 1+ mph above | 3,515 | 2.2% (1.8–2.8%) | 1,791 | 2.7% (2.1–3.6%) |
| 0–1 mph above | 15,708 | 2.8% (2.6–3.1%) | 7,784 | 3.6% (3.2–4.0%) |
| 0–1 mph below | 14,155 | 3.8% (3.5–4.1%) | 7,296 | 3.3% (3.0–3.8%) |
| 1–2 mph below | 2,904 | 5.4% (4.7–6.3%) | 1,596 | 5.0% (4.0–6.2%) |
| 2–3 mph below | 292 | 9.6% (6.7–13.5%) | 149 | 9.4% (5.7–15.2%) |
| 3+ mph below | 39 | 23.1% (12.6–38.3%) | 15 | 3 of 15 (7.0–45.2%) |

- **Reading the table:** the drop is this outing's fastball mean against his regressed baseline, adjusted for the league's month-of-season curve (Method). Intervals are Wilson intervals on outings.
- **The pattern holds on 2026:** for drops of 1 mph or more, the 2026 rates match 2024–25 within their intervals. In 2026, drops under 1 mph sat at the base rate.
- **Outings are not independent:** a pitcher's several outings before one stint all count. The model tests below cluster by pitcher.

### 2. The run-up: when does the drop show up?

![His velocity drop in each of the last six outings before an arm IL stint](figures/2026-il-run-up.png)

| Outing before the stint | Median days before (2024–25, 2026) | 2024–25: stints, mean drop (95% interval), flagged | 2026: stints, mean drop (95% interval), flagged |
|---|---|---|---|
| Last outing | 1, 1 | 344, +0.49 mph (+0.38 to +0.59), 6.1% | 177, +0.43 mph (+0.28 to +0.58), 5.1% |
| 2 before | 6, 6 | 318, +0.21 mph (+0.12 to +0.30), 2.5% | 167, +0.06 mph (−0.06 to +0.19), 2.4% |
| 3 before | 9, 9 | 298, +0.13 mph (+0.04 to +0.21), 1.3% | 153, +0.11 mph (−0.02 to +0.24), 2.0% |
| 4 before | 13, 12 | 273, +0.07 mph (−0.02 to +0.16), 1.1% | 142, +0.02 mph (−0.10 to +0.15), 0.7% |
| 5 before | 15, 14.5 | 243, +0.00 mph (−0.09 to +0.09), 1.6% | 126, −0.02 mph (−0.15 to +0.11), 0.8% |
| 6 before | 17, 16 | 183, +0.04 mph (−0.08 to +0.15), 2.7% | 97, −0.22 mph (−0.35 to −0.08), 0.0% |
| Outings with no arm stint in the next 30 days | | 34,387, −0.04 mph, 0.8% | 17,454, −0.02 mph, 0.8% |

- **The cliff is the last outing.** In both periods the mean drop jumps in the outing right before the stint, a median one day before it takes effect.
- **Before that it's a drift, not a drop.** Two and three outings back, the mean sits a tenth or two above the no-injury level in 2024–25, an average shift whose intervals clear zero across about 300 stints. In 2026 it's about a tenth, and those intervals include zero. One healthy outing moves around by about 0.78 mph, so for any one pitcher it's invisible.
- **The flag rate tells the same story.** 5.1% of last outings were 2+ mph down in 2026, against 0.8% of no-injury outings. Two outings back it was 2.4%.
- **The window:** this table uses every arm stint with scored outings in the 30 days before it (344 in 2024–25, 177 in 2026), so its counts differ slightly from the 14-day tables.
- **Descriptive, added Nov. 28:** this table shows when the drop shows up, not whether it predicts; the models in finding 3 do that.

### 3. Does tracking data improve the forecast? (2026, models fit on 2024–25)

| Outcome | Outings (events) | AUC naive | AUC tracking | Tracking − naive, AUC (95% interval) | Velocity only − naive, AUC | Velocity drop, 2026 refit, odds ratio per SD |
|---|---|---|---|---|---|---|
| **Arm IL within 14 days (main)** | **18,631 (668)** | **0.568** | **0.574** | **+0.006 (−0.021 to +0.032)** | **+0.009 (−0.013 to +0.032)** | **1.17 (1.07 to 1.29)** |
| Arm IL within 7 days | 18,631 (395) | 0.568 | 0.598 | +0.030 (−0.005 to +0.065) | +0.028 (−0.002 to +0.060) | 1.36 (1.18 to 1.55) |
| Arm IL within 30 days | 18,631 (1,177) | 0.578 | 0.584 | +0.005 (−0.015 to +0.026) | +0.012 (−0.005 to +0.028) | 1.09 (1.03 to 1.15) |
| Arm IL within 14 days, stint's last outing left out | 18,455 (492) | 0.564 | 0.556 | −0.009 (−0.031 to +0.014) | −0.003 (−0.022 to +0.016) | 1.01 (0.90 to 1.13) |
| Any IL within 14 days | 18,631 (1,170) | 0.563 | 0.564 | +0.001 (−0.013 to +0.015) | +0.004 (−0.010 to +0.018) | 1.10 (1.02 to 1.19) |
| Lower-body or illness IL within 14 days (specificity check) | 18,631 (253) | 0.624 | 0.624 | −0.000 (−0.014 to +0.013) | −0.001 (−0.006 to +0.003) | 1.00 (0.86 to 1.17) |

- **Intervals:** 1,000 bootstrap resamples of pitchers on the 2026 outings.
- **Log loss** (the tracking model against the naive one) is not better in any row. Across the six rows the smallest Benjamini–Hochberg q is 0.87.
- **The 7-day row is the closest** (+0.030, p = 0.10). It is not confirmed, and it is the row most dominated by the last outing before the stint.
- **The specificity check is mixed:** on 2026 the drop has no association with lower-body or illness placements (1.00, 0.86 to 1.17, 253 events), but in the 2024–25 fit it had one (1.12 per SD, p = 0.029). So part of the signal may be a general "something is off" marker, which is one more reason to treat a flag as a question for the trainer, not an arm diagnosis.
- **The last column** refits the velocity model on 2026 alone. It shows the association is there; the AUC columns show it doesn't rank enough outings to matter as a forecast. Fewer than 200 outings a season have a drop of 2 mph or more (164 in 2026).
- **Calibration on 2026** (main row): slope 0.62 (SE 0.10) naive, 0.55 (SE 0.08) tracking; mean predicted 3.5% and 3.5% against 3.6% observed.

**The tracking model's terms, fit on 2024–25** (main outcome; odds ratio per standard deviation of the drop, clustered by pitcher):

| Term | Odds ratio | p | BH q (8 tracking terms) |
|---|---|---|---|
| **Velocity, this outing** | **1.29** | **< 0.001** | **< 0.001** |
| Release height, last three outings | 1.11 | 0.033 | 0.13 |
| Velocity, last three outings | 1.08 | 0.122 | 0.33 |
| Extension, last three outings | 0.96 | 0.411 | 0.82 |
| Arm angle, last three outings | 0.97 | 0.614 | 0.98 |
| Spin, last three outings | 1.01 | 0.921 | 0.99 |
| Spin, this outing | 1.00 | 0.924 | 0.99 |
| Ride (induced vertical break), last three outings | 1.00 | 0.991 | 0.99 |

- **The naive terms, for scale** (naive covariates in the tracking model): a starter 2.91 times the odds of a reliever, an IL stint in the last 365 days 1.62, and each 100 pitches in the outing 0.23. Fewer pitches go with more risk, so the naive model already catches some injury exits.

### 4. Alert rules on 2026 (arm IL within 14 days)

| Rule (threshold set on 2024–25) | Flags per club-season | Precision (95% interval) | Lift over 3.6% | False alarms per club-season | Stints caught (of 176) | Median days to effective date |
|---|---|---|---|---|---|---|
| Fastball 1.0+ mph below | 58.7 | 5.5% (4.5–6.7%) | 1.5 | 55.4 | 67 | 3 |
| Fastball 1.5+ mph below | 18.1 | 6.1% (4.4–8.4%) | 1.7 | 17.0 | 26 | 2 |
| **Fastball 2.0+ mph below (chosen)** | **5.5** | **10.4% (6.6–16.0%)** | **2.9** | **4.9** | **15** | **2** |
| Fastball 2.5+ mph below | 1.4 | 14.6% (6.9–28.4%) | 4.1 | 1.2 | 6 | 1.5 |
| Fastball 3.0+ mph below | 0.5 | 3 of 15 (7.0–45.2%) | 5.6 | 0.4 | 3 | 1 |
| Tracking model, top 1% of 2024–25 risk | 7.6 | 11.0% (7.6–15.8%) | 3.1 | 6.7 | 20 | 1 |
| Naive model, top 1% of 2024–25 risk | 8.2 | 9.4% (6.3–13.7%) | 2.6 | 7.4 | 19 | 1 |
| Tracking model, top 5% | 34.7 | 6.9% (5.5–8.6%) | 1.9 | 32.3 | 49 | 2 |
| Naive model, top 5% | 36.7 | 6.8% (5.5–8.5%) | 1.9 | 34.2 | 45 | 6 |

- **The chosen rule held its training numbers:** on 2024–25 it gave 5.5 flags and 4.9 false alarms per club-season at 11.2% (8.2% to 15.0%). On 2026: 5.5, 4.9 and 10.4%.
- **At the very top, the tracking list is the velocity flag again.** Its top 1% caught 20 stints against the naive list's 19, a median 1 day before the placement. That comparison is descriptive; the two lists weren't tested against each other.
- **Lower thresholds don't buy warning, they buy noise.** At 1.0 mph a club gets 59 flags a season to catch about 2 of its own arm stints (67 of 176 league-wide), with 1 in 18 flags followed by an arm IL placement.

**Splits of the chosen rule** (exploratory: added after the main results):

| Split | 2024–25 flags, precision | 2026 flags, precision (95% interval) | 2026 median days to effective date |
|---|---|---|---|
| Starters | 64, 17.2% | 24, 37.5% (21.2%–57.3%) | 2 |
| Relievers | 267, 9.7% | 140, 5.7% (2.9%–10.9%), p vs base rate 0.16 | 2.5 |
| Normal-length outing (75%+ of his recent pitch count) | 181, 12.2% | 93, 12.9% (7.5%–21.2%) | 4.5 |
| Short outing | 150, 10.0% | 71, 7.0% (3.0%–15.4%), p vs base rate 0.11 | 1 |
| Stint's last outing left out | 310, 5.2% | 155, 5.2% (2.6%–9.9%), p vs base rate 0.07 | 7 |

- **Starters:** a possible reason, not tested here: a starter's fastball mean comes from more pitches, and his rest is regular, so a drop is less often noise. The starter base rate is 4.0% in 2026.
- **Relievers:** a reliever's drop is noisier (fewer fastballs, back-to-back days), and in 2026 the flag was not distinguishable from his base rate.
- **The flag is not just an injury exit:** in a normal-length outing it ran 12.9% in 2026. It isn't only the pitcher who left the game hurt.
- **Without the last outing,** the rule is borderline on 2026 (p = 0.07), a median 7 days ahead, after 5.2% (lift 2.07, p = 0.006) on 2024–25. Against the base rate of outings that aren't a stint's last (2.5% on 2024–25, 2.7% on 2026), that's about twice in both periods, on 7 stints in 2026 and 14 in 2024–25.

### 5. Who the study can see
- **2026 arm placements:** 206 took effect between the first and last game of the season for pitchers who pitched in the majors that year. 176 (85%) had a scored outing in the 14 days before. 2024: 175 of 242. 2025: 168 of 232.
- **The rest** were optioned or hurt in the minors, had too few outings for a baseline, or had last pitched more than 14 days earlier.

### 6. Two more signals from the pitch data (added Nov. 28)

Both were written into `baseball/health/il_followup.py` before I computed them and scored the same way as the tracking terms: added to the velocity-only model, fit on 2024–25, scored on 2026, and refit on 2026 alone for the association. I had already seen the first study's 2026 results, so this isn't as clean a held-out test as the first one.

| Signal | What it measures | 2024–25 fit, odds ratio per SD (p) | 2026 refit, odds ratio per SD (95% interval) | 2026 AUC, velocity model vs with the signal |
|---|---|---|---|---|
| In-game fade | Last 10 fastballs minus first 10, against his usual fade | 0.99 (p = 0.92) | 1.15 (0.99 to 1.32) | 0.629 vs 0.629 |
| Secondary-pitch velocity | Breaking-ball and changeup velocity against his earlier outings | 0.99 (p = 0.79) | 1.01 (0.87 to 1.17) | 0.578 vs 0.578 |

- **The fade:** his fastball over the last 10 fastballs of an outing minus the first 10, against his own usual fade this season (league mean by role until he has three outings). Only outings with 20+ fastballs count, so it's mostly starters (10,347 outings in 2024–25, 5,471 in 2026). The idea: a pitcher who's fine early and loses velocity late may be getting hurt during the game. In 2024–25 it carried nothing. In 2026 it leaned the right way but didn't clear the noise, and it barely correlates with the outing's mean drop (r = 0.04).
- **Secondary pitches:** breaking-ball and changeup velocity in the outing against his earlier outings this season, weighted by how many of each he threw. Nothing in either period.
- **Corrected across the two:** q = 0.92 and 0.92.

### 7. Does a flag that repeats mean more? (added Nov. 28)

The broadcast study (finding 8) had Dylan Cease flagged in four of his last five starts before his shoulder stint. So I set three repeat rules before scoring them:

| Rule | 2024–25 flags per club-season, precision (95% interval) | 2026 flags per club-season, precision (95% interval) | 2026 stints caught (of 176) |
|---|---|---|---|
| This outing and his last both 2.0+ mph down | 0.3, 8 of 20 (21.9–61.3%) | 0.5, 2 of 14 (4.0–39.9%) | 1 |
| This outing and his last both 1.5+ mph down | 2.3, 12.5% (8.0–19.1%) | 2.6, 6.5% (2.8–14.3%) | 3 |
| 1.5+ mph down in 2 of his last 3 | 4.6, 8.6% (5.9–12.5%) | 5.8, 5.2% (2.7–9.5%) | 5 |
| One outing 2.0+ mph down (the chosen rule, for scale) | 5.5, 11.2% (8.2–15.0%) | 5.5, 10.4% (6.6–16.0%) | 15 |

- **Two straight 2 mph flags looked like the best rule in the study on 2024–25** (8 of 20) and **didn't hold its 40% on 2026** (2 of 14, 14%: 4.0 times the base rate, p = 0.09, no better than the single flag's 10.4%). It also caught 1 of 176 stints. Twenty flags in two seasons is too few to trust, and the 2026 result says so.
- **The looser repeat rules are worse than one flag.** Two of three at 1.5 mph flags about as often as the single 2 mph rule (5.8 a club-season against 5.5) and two straight at 1.5 about half as often (2.6); both are less precise on 2026 (5.2% and 6.5% against 10.4%).
- **Cease prompted the repeat rules and is in the test season.** His Sept. 13 and Sept. 18 starts are the two straight-flag hits on 2026, and his shoulder stint is the 1 stint caught, so the 2026 score of this rule isn't fully independent of why I built it.

### 8. What game-day video shows: every pitch of 34 flagged outings (added Nov. 28–29, revised Nov. 29)

The question I could only answer with video: when the 2 mph flag fires, could someone watching the game already see that something was wrong? If yes, the flag adds nothing a club didn't know. If no, it does.

**What was covered, and what wasn't:**
- **Every pitch:** all 1,555 pitches of the 34 outings come from Baseball Savant's per-pitch clips, which are MLB's broadcast video of each pitch at 60 frames a second. 1,544 had a usable view of the pitcher. The other 11 were replays or wide shots, and each is listed in the saved output.
- **How the clips were read:**
  - A script stepped all 823,173 frames and flagged any frame after the pitch that differed sharply from the ones around it, such as a trainer or coach entering, or the pitcher bending or shaking his arm.
  - For each pitch it built one sheet: six frames of the delivery, six from after the pitch, and any flagged frame. For each outing it built strips of every release frame in pitch order.
  - My reads are of those sheets and strips. So "normal on every pitch" means every pitch's sheet, not each of the 823,173 frames looked at by eye.
- **Read twice, without the outcome label:** I read every sheet and strip twice, in two separate passes, the second without the first pass's notes or calls.
  - Both passes worked from a shuffled case list with no outcome label and no look-up of any pitcher. That makes them label-blind, not outcome-blind: these are major-league pitchers, the IL moves were public by late November, and I had already unblinded my first broadcast coding of these same 34 outings on Nov. 28.
  - My two passes agreed on the overall call for 33 of the 34 outings. That is my consistency with myself, not agreement between two raters.
- **Game-day video and posts, for exits, mound visits and what was said:**
  - Video: MLB.com game videos and press conferences (read from their captions), the MLB Stats API play log (mound visits, injury delays, substitutions), MLB Film Room and team YouTube channels.
  - Posts: X, Instagram and Facebook posts from teams, broadcasters, beat writers and MLB, read only.
  - I counted only posts dated the day of the game and the day after. Instagram and Facebook searches can't filter by date, so later posts that came up were skipped by their date.
  - These searches go by pitcher and date, so they can't be blind.
  - A completion pass rechecked the 16 outings whose first game-day search had skipped sources (Film Room, team channels, condensed games): 6 arm-stint flags and 10 false alarms. The post search on X, Instagram and Facebook then covered all 34.
- **Full broadcasts:**
  - My first coding watched each outing's first and last innings on MLB.TV. A full start-to-finish watch reached only 1 outing (Cease, Sept. 13) before I lost access to MLB.TV's archive, which makes coverage uneven on one arm-stint case (see below).
  - The per-pitch clips end a few seconds after each pitch, so exits and most of what happens between pitches come from the game-day video and posts above, which were searched the same way for all 34.
- **Sample:** all 17 flagged 2026 outings that were followed by an arm stint within 14 days, and 17 flagged outings that weren't, drawn at random with the same split of starters and relievers.
  - The false alarms aren't all healthy pitchers. Cease on Aug. 28 went on the IL 23 days later, and Martín Pérez on June 5 about 31 days later, both outside the 14-day window.
- **Unblinded spot check:** with the outcome known, I watched four exits again: Woodruff's, Quantrill's, Curvelo's and Cease's Sept. 18 start. What I saw matches the coding. All four are arm-stint cases, so this check doesn't cover the false alarms.
- **The rule for "raised out loud":** on game day or the next day, his broadcasters, manager, club or a beat writer raised his health or his velocity or stuff as a concern, whatever explanation came with it.
  - "Visibly hurt" means he left with a trainer or walked off after one came out.
  - A trainer visit that game-day evidence ties to another player doesn't count.

**What it found:**

| On game day | Flag followed by an arm stint (17 flags, 15 pitchers) | False alarm (17) |
|---|---|---|
| He visibly left hurt (trainer, walked off) | 4 | 0 |
| Not visibly hurt, but his health or velocity was raised out loud that day or the next | 6 | 3 |
| Nothing on game-day video or posts | 7 | 14 |
| Called hurt on both label-blind reads of every pitch (yes, yes) | 1 | 0 |

- **The label-blind reads of every pitch saw only one of them.** Curvelo dropped his glove on his second pitch, and both reads called him hurt. Burch Smith was a "maybe" on one read. Buttó, Woodruff and Quantrill left with a trainer, but between pitches, after the clips end. So the per-pitch video doesn't show the injury; the exit and what people said do.
- **Four were obvious, and they were placed the next day:**
  - José Buttó (Apr. 1, arm fatigue).
  - Luis Curvelo (Apr. 14, biceps strain).
  - Brandon Woodruff (Apr. 30, fastball 84-87 from the first pitch, shoulder inflammation).
  - Cal Quantrill (Sept. 19, lat strain).
- **Six more were raised out loud without being visible, and they aren't all the same kind of knowing.**
  - **IL or injury raised by his club that night (2):**
    - Aaron Civale (May 25): his manager said after the game that tests were set and he was likely headed to the IL.
    - Gage Jump (Sept. 12): he left between innings after 44 pitches. Both reads noted him bent over, hands on knees, for about a second and a half after a diving play in the 2nd and called it routine; nothing else was visible. The club and his manager put the exit down to his shoulder that night.
  - **Reported the day his placement took effect (1):** Burch Smith (May 21). A beat writer reported a cortisone shot in his shoulder the next day, so this is close to the announcement itself.
  - **Broadcasters talking about his velocity (3):**
    - Dylan Cease, Sept. 13: before the first pitch his broadcasters discussed his velocity in recent starts and a possible dead-arm phase (in the game itself his velocity held). A comebacker in the 3rd also brought his manager and a staff member out; he stayed in.
    - Dylan Cease, Sept. 18: the Texas broadcast said "at a minimum this guy's really tired", and the recap video "clearly something going on".
    - Luis Castillo (Sept. 12, a bulk reliever behind an opener): on my first broadcast coding, his broadcasters noted his velocity down from his usual 94-95 and his command off. The game-day clips and recap I found mention nothing physical.
- **Cease on Sept. 13 counts only because of the one full broadcast.** Its pregame segment is where the dead-arm talk was. On the first-and-last-innings coding the other 33 outings got, he would be quiet, and the true-flag split would be 4 / 5 / 8.
- **Per stint, not per flag:** the 17 flags are 15 stints, because three of Cease's flags came before one stint. Counting each stint once at its most visible flag: 4 visibly hurt, 5 raised out loud, 6 quiet.
- **Three false alarms were raised out loud too:**
  - J.T. Ginn on July 7: the club said illness, and a beat writer noted his velocity.
  - Aroldis Chapman on Apr. 7: a velocity question his manager put down to grip in the cold.
  - Martín Pérez on June 5: his broadcasters said his pitches were down about 2 mph early.
- **One trainer visit isn't counted.** My first coding logged a trainer coming out after a walk in Franco Aleman's July 24 outing. The play log puts an injury delay in that half-inning, and both game-day searches tie it to a Rays batter, though they differ on which: one has Yandy Díaz bent over at the plate after ball four, the other names Jonathan Aranda. Nothing that day mentions Aleman, and he finished the inning at 94-97, so I don't count it as his.
- **The other seven looked normal on every pitch and in every post.** They were placed a median 6 days later (2 to 13): Hunter Dobbins, Pete Fairbanks, Victor Vodnik, Martín Pérez (June 30), Jeremiah Estrada, Dylan Cease (Sept. 7) and Ken Waldichuk.
- **The delivery never visibly changed.** Neither read saw an arm-slot, trunk, stride or finish change from first pitch to last in any of the 34 outings. Four second-pass reads (four outings) were "unclear", because the camera changed between innings or there were too few pitches.
- **Statcast's release data agrees: no metric differs between the groups.** From the first third of his fastballs to the last, averaged within each group (17 that ended in a stint against 17 false alarms):

  | Metric | Stint | False alarm | Permutation p |
  |---|---|---|---|
  | Arm angle | +0.79° | +0.79° | 1.00 |
  | Release height | −0.005 ft | −0.018 ft | 0.63 |
  | Extension | +0.03 ft | +0.04 ft | 0.72 |
  | Velocity | −0.48 mph | −0.15 mph | 0.55 |

  Single outings do move, up to +6.1° of arm angle, but as much in the false alarms as in the stints.
- **Dylan Cease is the case that made me test repeat flags.** His fastball was flagged on Aug. 28, Sept. 7, Sept. 13 and Sept. 18, four of his last five starts (Sept. 2 wasn't flagged). Every pitch of Aug. 28 and Sept. 7 looks normal; by Sept. 13 his own broadcasters were talking about his velocity. He went on the IL with right shoulder inflammation, effective Sept. 20. One pitcher is a story, not a rule, and finding 7 shows the rule didn't hold.
- **Small sample:** 17 against 17, so I read the table for what it says about these 34 outings, not as a rate.
  - The 4-to-0 split on visible injuries has a Fisher exact p of 0.10.
  - The quiet row, 7 against 14, has p = 0.03: false alarms were more often quiet.
- **What it implies for the rule:** the 17 true flags are all of 2026's. Projecting the 17 coded false alarms onto all 147 takes three steps.
  1. **Project by role.** The sample matched the true flags' roles, so it holds more starters than the false alarms do. I apply the coded share that showed nothing by role: 7 of 9 coded starters onto 15 starter false alarms, and 7 of 8 coded relievers onto 132 reliever false alarms. That gives about 127 quiet false alarms.
  2. **The point estimate.** About 7 of 134 quiet flags were followed by an arm stint: 5.2%, 1.5 times the 3.6% base rate.
  3. **Carry the projection's uncertainty.** I draw each role's share from what was coded. The median rate is then about 6% (2.5% to 12%), with about an 88% chance that it is above the base rate.
  - **Two versions, the same conclusion:**
    - As coded (Cease on Sept. 13 raised out loud): about 6% (2.5% to 12%).
    - Counting Cease on Sept. 13 as quiet, as the first-and-last-innings coding the other 33 outings got would: about 6.6% (3% to 13%).
    - Either way, the flag's lift on game day comes mostly from outings where something could be seen or heard. On the quiet ones it is probably a little above the base rate, and confirming that needs more seasons.

<details>
<summary>All 34 outings, with what game-day video showed</summary>

| Case | Date | Pitcher | Role | Drop (mph) | Outcome | What the first watch showed | Final game-day read | Every-pitch reads (1, 2) | Game |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-09-07 | Dylan Cease | starter | 2.3 | arm IL in 13 days (right shoulder inflammation) | Five innings, fastball 94-96 start to finish; no trainer, nothing physical said. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824958) |
| 2 | 2026-04-01 | José Buttó | reliever | 2.4 | arm IL in 1 days (right arm fatigue) | Rough 8th, sinker sagging to 90-91; trainer and manager came out and he walked off with the trainer. | visibly hurt | no, no | [Gameday](https://www.mlb.com/gameday/823321) |
| 3 | 2026-04-06 | Ken Waldichuk | reliever | 2.6 | arm IL in 7 days (left forearm tightness) | Pulled after a homer in the 8th, a routine change; fastball 89-92 late against 91-93 earlier. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/822755) |
| 4 | 2026-08-28 | Dylan Cease | starter | 2.0 | no arm IL within 14 days | Six strong innings, 7 strikeouts, fastball 93-96; praised on air. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/822769) |
| 5 | 2026-07-24 | Franco Aleman | reliever | 2.8 | no arm IL within 14 days | Trainer came out after a walk; he stayed in and finished the inning at 94-97. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/822952) |
| 6 | 2026-09-19 | Cal Quantrill | starter | 2.1 | arm IL in 1 days (right lat strain) | Fastball 87.8 on his first pitch of the 2nd, shoulder stretching drew the trainer, and he left. | visibly hurt | no, no | [Gameday](https://www.mlb.com/gameday/822843) |
| 7 | 2026-09-12 | Pete Fairbanks | reliever | 2.1 | arm IL in 3 days (right median nerve irritation) | Closed the game at 94-95; no concern. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/823819) |
| 8 | 2026-08-25 | Colin Holderman | reliever | 2.0 | no arm IL within 14 days | Routine one-inning outing at 94-97. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/823989) |
| 9 | 2026-09-18 | Dylan Cease | starter | 3.3 | arm IL in 2 days (right shoulder inflammation) | Pulled in the 3rd on pitch count after five walks; announcers called his low early velocity a concern after recent starts. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/822847) |
| 10 | 2026-08-10 | Hunter Dobbins | starter | 2.2 | arm IL in 12 days (right forearm tightness) | Five innings, fastball about 1 mph down late; nothing said about health. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/823018) |
| 11 | 2026-05-12 | Joel Peguero | reliever | 2.5 | no arm IL within 14 days | Routine matchup exit at 96-100. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/823951) |
| 12 | 2026-07-07 | J.T. Ginn | starter | 3.4 | no arm IL within 14 days | Four innings, sinker already below his usual in the 1st; nothing said. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/824254) |
| 13 | 2026-09-26 | Cade Smith | reliever | 2.3 | no arm IL within 14 days | Two-out appearance at 94.5-95.6, under his usual, not mentioned. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824057) |
| 14 | 2026-05-25 | Aaron Civale | starter | 2.5 | arm IL in 1 days (right shoulder tendinits [sic, MLB]) | Announcers noted velocity a tick or two down but talked about home runs; finished his inning. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/825005) |
| 15 | 2026-04-04 | Jeremiah Estrada | reliever | 2.3 | arm IL in 6 days (right elbow tendenitis [sic, MLB]) | A 1-2-3 inning at 93-95, under his usual, not mentioned. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824782) |
| 16 | 2026-06-15 | J.T. Ginn | starter | 2.3 | no arm IL within 14 days | Six innings at 91-93; nothing physical. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824993) |
| 17 | 2026-04-21 | Joel Payamps | reliever | 2.0 | no arm IL within 14 days | Rough 8th at 91.5-93.3; nothing physical said. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/822747) |
| 18 | 2026-04-30 | Brandon Woodruff | starter | 6.4 | arm IL in 1 days (right shoulder inflammation) | Fastball 84-87 from the first pitch; trainer came out in the 2nd and he left. | visibly hurt | no, no | [Gameday](https://www.mlb.com/gameday/823795) |
| 19 | 2026-09-12 | Luis Castillo | reliever | 2.7 | arm IL in 12 days (right shoulder impingement) | Velocity noted as down from his usual 94-95, command off; finished the inning. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/823009) |
| 20 | 2026-09-15 | Kyle Freeland | starter | 2.2 | no arm IL within 14 days | Pulled after a leadoff homer in the 5th; routine. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824307) |
| 21 | 2026-07-27 | Eddy Yean | starter | 2.1 | no arm IL within 14 days | Opener pulled in the 3rd after three hits; routine. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/822705) |
| 22 | 2026-06-30 | Martín Pérez | starter | 2.2 | arm IL in 6 days (left forearm contusion) | Finished the 5th with sinkers at 87-88; nothing said. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824907) |
| 23 | 2026-06-27 | Kai-Wei Teng | starter | 2.3 | no arm IL within 14 days | Pulled in the 4th the second time through the order; routine. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824257) |
| 24 | 2026-06-05 | Martín Pérez | starter | 2.5 | no arm IL within 14 days | Announcers said his pitches were down about 2 mph early; he finished the 5th 1-2-3. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/824914) |
| 25 | 2026-04-22 | Andrew Nardi | reliever | 2.1 | no arm IL within 14 days | Pulled after a leadoff double on a hung slider; routine. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/823878) |
| 26 | 2026-09-13 | Dylan Cease | starter | 2.3 | arm IL in 7 days (right shoulder inflammation) | Five innings with velocity steady; a liner knocked his glove off for the last out; no reaction. The full broadcast adds a 3rd-inning visit by the manager and a staff member after a comebacker; he stayed in. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/822764) |
| 27 | 2026-05-21 | Burch Smith | reliever | 2.2 | arm IL in 1 days (right shoulder inflammation) | Pulled after a long at-bat in the 8th; velocity steady, below his usual. | raised out loud that day or the next | no, maybe | [Gameday](https://www.mlb.com/gameday/824274) |
| 28 | 2026-05-18 | Victor Vodnik | reliever | 2.2 | arm IL in 2 days (right ulnar nerve inflammation) | Pulled after a double and two walks in the rain, looking down at the mound; no trainer. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824357) |
| 29 | 2026-04-14 | Luis Curvelo | reliever | 4.8 | arm IL in 1 days (right biceps strain) | Two pitches, a 90.2 sinker against a usual 95; dropped his glove and left with the trainer. | visibly hurt | yes, yes | [Gameday](https://www.mlb.com/gameday/825022) |
| 30 | 2026-04-26 | Sam Bachman | reliever | 2.8 | no arm IL within 14 days | Outing ended by a rain delay. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824122) |
| 31 | 2026-04-07 | Aroldis Chapman | reliever | 3.2 | no arm IL within 14 days | Closed the game in the cold, fastball a bit below his usual. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/824780) |
| 32 | 2026-08-31 | Clay Holmes | starter | 2.0 | no arm IL within 14 days | Six innings in control; no fastball reading caught. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824635) |
| 33 | 2026-09-12 | Gage Jump | starter | 2.6 | arm IL in 1 days (left shoulder impingement) | Two innings and 44 pitches, not brought back; no reason given on air. | raised out loud that day or the next | no, no | [Gameday](https://www.mlb.com/gameday/824955) |
| 34 | 2026-05-23 | Grant Holmes | starter | 2.2 | no arm IL within 14 days | Came back from a rain delay, finished five innings with 10 strikeouts. | nothing on game-day video or posts | no, no | [Gameday](https://www.mlb.com/gameday/824920) |
</details>

### 9. The same question as a survival model (added Dec. 4)

The models above treat every outing as its own yes-or-no trial: an arm IL placement in the next 14 days or not. A medical staff thinks about it the other way round: given what we know after tonight, how likely is he to go down before he pitches again? That is a time-to-event question, so I refit the study as a discrete-time hazard. It uses the same outings, the same inputs, 2024–25 to fit and 2026 to score, and it leaves every number above as it was.

**How it's built** (`baseball/health/il_survival.py`, `bb il-survival 2026`)
- **One row per scored outing, as an interval:** it starts on the outing's date and ends at his next outing, 14 days later or the last day of the regular season, whichever comes first. If an arm IL placement takes effect inside it, that's the event and the interval stops there. If a non-arm placement takes effect first, he leaves the risk set for another reason, and the interval is censored at that date. Every input is known by the end of the outing, and each new outing brings new inputs (time-varying covariates in counting-process form).
- **The model:** complementary log-log with the interval's length as an offset, so P(event) = 1 − exp(−daily hazard × days). The month terms let the hazard rise and fall over a season. Standard errors are clustered by pitcher.
- **Three versions:** the baseline (role, age, IL history, pitches, outing length against his norm, rest, month: the naive model's inputs); the baseline plus the 2.0 mph flag; and the baseline plus every velocity, spin, ride and release drop.
- **Sample:** 36,613 intervals on 2024–25 (913 pitchers, 137,261 pitcher-days, 339 arm placements) and 18,631 on 2026 (176 arm placements). The 2026 intervals ended at the next outing 17,378 times, after 14 days with no outing 383 times, at the season's end 558 times and at a non-arm placement 136 times.
- **Scoring on 2026:** the 14-day risk after each outing, holding the daily hazard at that outing's level, against what happened. The outcome is the same as the first study's: an arm placement within 14 days. Scored outings are the 16,549 whose 14 days fit inside the season and weren't cut short by a non-arm placement first. They hold 639 outings followed by an arm placement, from 173 stints. The other 2,082 are left out because their outcome isn't known. Keeping only the late-season outings that ended in a placement would pick rows by their outcome.

**What the hazard says, fit on 2024–25**
- **The 2 mph flag:** in the interval after a flagged outing, the daily hazard of an arm placement is 6.87 (4.14 to 11.40) times that after an unflagged one. Only 331 of the 36,613 training intervals carry the flag, so the hazard is high but the flag is rare.
- **With every drop in:** each standard deviation of this outing's velocity drop is 1.62 (1.38 to 1.91) on the hazard. Release height over the last three outings is 1.22 (1.08 to 1.37, p = 0.001). That is the same release-height lead as in the Answer, now from a second model. Spin, ride, extension and arm angle all have intervals that include 1.
- **IL history:** an IL stint in the last year is 1.66 (1.32 to 2.09).

**Does it forecast better? (2026, scored outings)**

| Model | AUC (14-day) | Brier | Log loss | Calibration slope | Calibration intercept |
|---|---|---|---|---|---|
| Hazard: baseline | 0.549 | 0.0373 | 0.1648 | 0.41 | +0.10 |
| Hazard: baseline + 2 mph flag | 0.556 | 0.0373 | 0.1645 | 0.47 | +0.11 |
| Hazard: baseline + every drop | 0.560 | 0.0376 | 0.1682 | 0.32 | +0.11 |
| Logistic, the first study's naive model (refit, same rows) | 0.560 | 0.0371 | 0.1633 | 0.56 | +0.09 |
| Logistic, the first study's tracking model (refit, same rows) | 0.565 | 0.0371 | 0.1638 | 0.49 | +0.08 |

- **The flag adds a small, detectable gain in ranking and nothing in accuracy:** AUC +0.007 (+0.001 to +0.014), log loss −0.0002 (−0.0013 to +0.0007), Brier −0.0000 (−0.0002 to +0.0002) against the hazard baseline (bootstrap over pitchers, 1,000 draws).
- **Every drop together ranks no better and predicts worse:** AUC +0.011 (−0.023 to +0.040); log loss +0.0035 (+0.0007 to +0.0064), which is worse than the baseline with an interval that excludes 0. Its calibration slope of 0.32 says the extra terms spread the forecasts further than 2026 supports.
- **The hazard doesn't beat the logistic model:** the hazard baseline against the logistic naive model on the same rows is AUC −0.011 (−0.027 to +0.007) and log loss +0.0014 (+0.0003 to +0.0024), so the logistic model is slightly better. On the first study's own 2026 rows (18,631 outings, saved 2026-11-28) the logistic AUCs were 0.568 and 0.574. The rows here differ because the season's last two weeks and the outings cut short by a non-arm placement are left out.
- **Calibration is poor for every model:** slopes of 0.32 to 0.47 for the hazard, where 1 is calibrated, and positive intercepts: 2026 had more arm placements than 2024–25 predicts (3.9% observed, 3.5% predicted).

![2026 calibration of the hazard models by decile](figures/2026-il-survival.png)

**The decision view: a weekly alert budget**

A staff would set the cutoff by how many alerts it can act on, not by a probability. I set each cutoff on 2024–25 to give 5, 10 or 20 alerts a week league-wide and applied it unchanged to 2026 (24.1 scored weeks; 173 arm stints).

| Model | Budget (per week, set on 2024–25) | 2026 alerts per week | True alerts | Precision (95% interval) | Stints caught | False alarms per week |
|---|---|---|---|---|---|---|
| Baseline | 5 | 8.9 | 18 of 216 | 8.3% (5.3% to 12.8%) | 18 of 173 | 8.2 |
| Baseline | 10 | 14.3 | 25 of 346 | 7.2% (4.9% to 10.4%) | 24 of 173 | 13.3 |
| Baseline | 20 | 23.1 | 43 of 557 | 7.7% (5.8% to 10.2%) | 36 of 173 | 21.3 |
| Baseline + 2 mph flag | 5 | 6.4 | 18 of 155 | 11.6% (7.5% to 17.6%) | 16 of 173 | 5.7 |
| Baseline + 2 mph flag | 10 | 13.4 | 31 of 324 | 9.6% (6.8% to 13.3%) | 29 of 173 | 12.1 |
| Baseline + 2 mph flag | 20 | 23.7 | 49 of 571 | 8.6% (6.6% to 11.2%) | 42 of 173 | 21.6 |
| Baseline + every drop | 5 | 6.5 | 17 of 158 | 10.8% (6.8% to 16.6%) | 16 of 173 | 5.8 |
| Baseline + every drop | 10 | 12.8 | 31 of 309 | 10.0% (7.2% to 13.9%) | 28 of 173 | 11.5 |
| Baseline + every drop | 20 | 24.3 | 55 of 586 | 9.4% (7.3% to 12.0%) | 44 of 173 | 22.0 |

- **At five alerts a week** the flag model was right 11.6% of the time, against 8.3% for the baseline, and caught 16 of 173 stints. Every budget ran over in 2026, because 2026's risk ran higher than 2024–25's. A staff would re-set the cutoff during the season.
- **Most stints are never flagged at any budget:** even at 20 a week, the best model caught 44 of 173.

**What a staff would read: one week's watch list.** This is the last 2026 week whose 14 days fit inside the season, 2026-09-07 to 2026-09-13: 745 scored outings, 24 followed by an arm placement within 14 days. The 15 highest risks, from the model with every drop, are below. "Pushing it up" lists the inputs that raise his hazard most against the average 2024–25 outing, as hazard ratios.

| Pitcher | Team | Date | Role | Pitches | 14-day risk | Baseline risk | Velocity drop (mph) | Pushing it up | Arm IL within 14 days |
|---|---|---|---|---|---|---|---|---|---|
| Gage Jump | ATH | 2026-09-12 | SP | 44 | 39.9% | 9.8% | 2.6 | velocity drop, this outing ×5.6; starter ×4.4; age ×1.2 | yes |
| Erik Miller | BOS | 2026-09-13 | RP | 16 | 31.4% | 4.6% | 2.7 | velocity drop, this outing ×6.2; pitches this outing ×1.7; IL stint in the last year ×1.4 | no |
| Zac Gallen | AZ | 2026-09-09 | SP | 68 | 30.5% | 10.8% | 1.9 | starter ×4.4; velocity drop, this outing ×3.4; days of rest ×1.7 | no |
| Brant Hurter | DET | 2026-09-08 | RP | 12 | 24.0% | 9.0% | 1.9 | velocity drop, this outing ×2.9; pitches this outing ×1.9; days of rest ×1.7 | no |
| Miguel Ullola | HOU | 2026-09-11 | SP | 13 | 22.4% | 24.7% | 0.3 | starter ×4.4; pitches this outing ×1.9; velocity drop, this outing ×1.2 | no |
| Tim Mayza | PHI | 2026-09-12 | SP | 31 | 21.4% | 11.5% | 1.2 | starter ×4.4; velocity drop, this outing ×2.3; velocity drop, last 3 ×1.1 | no |
| Pete Fairbanks | MIA | 2026-09-12 | RP | 22 | 20.5% | 5.4% | 2.1 | velocity drop, this outing ×3.6; pitches this outing ×1.4; IL stint in the last year ×1.4 | yes |
| Dylan Cease | TOR | 2026-09-07 | SP | 94 | 17.9% | 3.3% | 2.3 | velocity drop, this outing ×5.0; starter ×4.4; velocity drop, last 3 ×1.5 | yes |
| Dylan Cease | TOR | 2026-09-13 | SP | 94 | 17.8% | 3.4% | 2.3 | velocity drop, this outing ×4.9; starter ×4.4; velocity drop, last 3 ×1.5 | yes |
| Bryan Baker | TB | 2026-09-08 | RP | 9 | 17.7% | 3.0% | 2.0 | velocity drop, this outing ×3.6; pitches this outing ×2.1; velocity drop, last 3 ×1.6 | no |
| Juan Mejia | COL | 2026-09-12 | RP | 34 | 17.7% | 2.1% | 2.4 | velocity drop, this outing ×5.4; release height drop, last 3 ×1.5; velocity drop, last 3 ×1.5 | no |
| Daniel Espino | CLE | 2026-09-12 | SP | 26 | 16.8% | 15.7% | 0.3 | starter ×4.4; velocity drop, this outing ×1.3; pitches this outing ×1.3 | no |
| Riley O'Brien | STL | 2026-09-11 | RP | 11 | 16.4% | 3.1% | 2.6 | velocity drop, this outing ×4.8; pitches this outing ×2.0; velocity drop, last 3 ×1.4 | no |
| Daniel Palencia | CHC | 2026-09-09 | RP | 19 | 16.3% | 5.0% | 1.1 | velocity drop, this outing ×2.0; release height drop, last 3 ×1.9; pitches this outing ×1.6 | no |
| Bryan Baker | TB | 2026-09-12 | RP | 20 | 15.2% | 2.3% | 2.2 | velocity drop, this outing ×4.7; pitches this outing ×1.5; velocity drop, last 3 ×1.4 | no |

- **4 of the 15 were followed by an arm placement** (26.7%, against 3.2% for the week's outings). They came from three pitchers: Gage Jump, Pete Fairbanks and Dylan Cease, twice. The velocity drop is the top input on most rows, so the list mostly repeats the 2 mph flag.
- **Across the whole season, the 25 highest risks were followed by an arm placement 3 times.** The top of the list is mostly openers and short starts (23 of 25 threw their team's first pitch, median 17 pitches). There the starter term, 6.8 times on the daily hazard and set by full starts, meets a low pitch count. That's a gap in the role inputs, not a velocity signal. The full 2026 list, with every outing's risk under all three models, is in `data/edge/il_survival/scores_2026.csv` after a run.

**Against the published work.** Mastroianni and colleagues (Orthopaedic Journal of Sports Medicine, 2025; senior author Christopher Ahmad) compared 117 MLB pitchers who had UCL surgery between April 2018 and November 2023 with 234 matched controls, using season-level t-tests and logistic regression. Pitchers headed for surgery threw harder, used their fastball less, and had better Pitching+ and Location+. That design asks who gets hurt over a career, from season averages. It doesn't model risk that changes outing to outing, and it doesn't test the model on a later season. This section asks when: whether an outing's numbers move the risk over the next two weeks, fit on two seasons and scored on a third. The answers fit together. A pitcher who throws harder may carry more risk over a career, while a drop against his own baseline is a late sign of an injury already under way.

**What this adds to the answer.** The survival framing gives the same conclusion with a cleaner unit, the daily hazard between outings, and a weekly alert budget a staff can use. The 2 mph flag is a large hazard ratio on a rare event. It makes a small, real difference to ranking on 2026 (AUC +0.007) and none to accuracy. Adding every other drop makes the forecast worse, and the hazard model doesn't beat the logistic one. It's still a same-day check, not a forecast. I built this section after seeing the first study's 2026 results, so it isn't a clean held-out test the way the first study was. The flag's threshold and every input were fixed on 2024–25 before that, though.

## Method
**Grain.** One row per pitcher outing (pitcher, game), regular season. Fastball physics are computed per fastball type (four-seamer, sinker, cutter) per game, then combined by pitch count. Pitch-clock automatic balls and strikes aren't pitches and aren't counted.

**The baseline: his own, regressed** (per pitcher, season, fastball type and metric):
- **Month curve:** each game mean is first adjusted by the league's month-of-season curve for that type and metric, fit on 2024–25. The normal rise in velocity into summer isn't counted as a change.
- **Noise per game:** day-to-day plus pitch-to-pitch, γ² + σ²/n. This is the [Reliability Atlas](2026-reliability-atlas.md)'s two-level physics model, re-estimated here on 2024–25 only.
  - Four-seam velocity: σ = 0.94 mph pitch to pitch, γ = 0.65 mph day to day. The Atlas, on all three seasons, has 0.94 and 0.67.
- **Prior:** last season's mean for the type, with variance (its own noise + δ², the year-to-year change in true level; δ = 0.80 mph for four-seam velocity). With no last season, the league mean with the spread between pitchers.
- **Baseline before a window:** the normal–normal posterior from the prior and every earlier game of that type this season.
- **Windows:** this outing (k = 1) and his last three outings with the type (k = 3).
- **The drop:** baseline minus window, in the metric's units, and as z = drop / √(baseline variance + window variance).
- **Metrics:** velocity, spin, induced vertical break, extension, release height and arm angle, each from the fastballs.
- **Model inputs:** the z values, clipped at ±5 (a handful of tracking errors reach 15+). A missing spin or arm-angle reading is set to 0, i.e. at his baseline.

**Scored outings.** 18,631 of 20,800 in 2026 (17,919 in 2024; 18,694 in 2025). An outing is scored when:
- he threw a fastball in it, and in at least two earlier outings this season with that fastball type;
- his baseline has last season as its prior or at least three earlier fastball games this season;
- his fastball baseline is 85 mph or more (this drops position players pitching).

**IL placements.** Every "placed ... on the N-day injured list" record in the Stats API transactions, 2023–26 (2023 for the one-year IL history only).
- **Dropped:** transfers from the 15-day to the 60-day list, and activations.
- **The date:** the effective date, which is the retroactive date when a club backdates the move.
- **Category:** from the reason text.
  - **Arm:** elbow, UCL, ulnar, ulna, Tommy John, forearm, flexor, pronator, extensor, shoulder, rotator cuff, labrum or labral (not hip), capsule, lat or latissimus, teres, biceps, brachialis, triceps, "arm", thoracic outlet, scapula, median or radial nerve, subscapularis, AC joint or acromioclavicular, plus the misspellings in MLB's own text ("should" for shoulder, "elnow", "unar").
  - **The other categories:** hand and finger, trunk, lower body, illness, other, and unspecified (no reason given).
  - **2026 placements by pitchers who pitched in the majors that year, calendar year:** arm 250, lower body 88, trunk 56, unspecified 22, hand 17, other 16, illness 8.

**The label.** 1 if a placement of the category takes effect in the 14 days after the outing's date (from the day after through day 14). A placement effective the same day doesn't count.

**Models.** Logistic regression fit on 2024–25 outings, standard errors clustered by pitcher.
- **Naive:** starter, age, an IL placement effective in the 365 days up to the outing, pitches (per 100), pitches against the mean of his previous five outings in the same role this season, log days of rest, month.
- **Tracking:** the naive model plus the eight drop terms in finding 3.
- **Velocity only:** the naive model plus the two velocity terms.

**Scoring on 2026.**
- **Measures:** AUC, log loss and Brier score.
- **Model differences:** a bootstrap that resamples pitchers (1,000 draws).
- **Calibration:** the slope of the observed outcome on the logit of the forecast.
- **Rules:** Wilson intervals, and an exact binomial test against the base rate (the base rate taken as known). Both treat flags as independent; several flags can precede one stint (the 17 true flags were 15 stints), so these intervals and p-values are somewhat too narrow.
- **Multiple tests:** Benjamini–Hochberg across the six outcome rows and across the eight tracking terms.

**Fixed before the test season was scored (Nov. 15):** the specifications, the 14-day main horizon, the six outcome rows and the threshold rule (lowest threshold on a 0.5 mph grid with at most 10 false alarms per club-season on 2024–25). Added after the first scoring of 2026: the 2026 refit of the velocity term (a check on the association, not a forecast), the rule on the early sample, and the starter, reliever and outing-length splits. Added Nov. 28, after all of that: the run-up, the fade and secondary-pitch terms, the repeat rules and the broadcast study. Added Nov. 28–29: finding 8's every-pitch reads, game-day posts, the Statcast first-versus-last check and the projection to all flags. Everything added after the first scoring is labeled.

**The Nov. 28 rerun.** The Nov. 24 code check found two problems; both are fixed and every number on this page is from the rerun:
- **Five injury wordings were missed** ("brachialis," "ulna," "AC joint," "elnow," "unar"), so those placements were filed as "other." One was a 2026 arm stint (Matt Waldron, May 15).
- **Pitch counts included pitch-clock automatic balls and strikes.**

What moved: 2026 arm stints in the main row went from 175 to 176, the naive and tracking AUCs from 0.571 and 0.576 to 0.568 and 0.574, the 2026 refit from 1.18 to 1.17, the calibration slopes from 0.63 and 0.56 to 0.62 and 0.55, and the naive model's top 1% from 15 stints caught to 19, which narrows the tracking list's edge at the top to 20 against 19. The 2 mph rule's 2026 flags, precision and false alarms didn't change; it caught 15 of 176. No conclusion changed.

**Tests.** `tests/test_il_warning.py` (36 tests on hand-built fictional data with the arithmetic in comments) covers the injury categories, pitch-clock pitches, placements and dates, the baseline by hand, the label window, the logistic fit, AUC, log loss, Brier, recalibration, the bootstrap and the alert rules. `tests/test_il_followup.py` covers the fade, the secondary-pitch drop, the run-up index and the repeat rules on hand-built data, and checks this page's follow-up and broadcast numbers against the saved outputs. `tests/test_il_survival.py` covers finding 9's intervals and censoring, the complementary log-log fit, the 14-day risk, the alert budget and the input breakdown on hand-built data, and checks the section's numbers against the saved output. `tests/test_report_outputs.py` checks the headline numbers.

## Limits
- **Observational.** A drop and a placement can share a cause the data can't see, and clubs may place a pitcher on the IL partly because they saw the drop.
- **The IL date is the club's choice.** Retroactive dates, roster needs and the 15-day minimum all move it. Some placements may be roster decisions with a mild injury attached, and the data can't tell which.
- **The public sees only major-league games.** Bullpen sessions, catch play, minor-league rehab games and the trainer's notes are where a club would see a problem first. Pitchers optioned and hurt in the minors never get a label here.
- **Lead time is measured to the placement, not to when the club knew.** The flag's median 3 days to the announcement is not 3 days of new information. The club may have known as soon as the outing ended.
- **The video study is small, and the per-pitch clips miss most of what happens between pitches.** 34 outings; the only split under p = 0.05 is the quiet row (7 against 14, p = 0.03, uncorrected), and the visible split is p = 0.10. Game-day video and posts on X, Instagram and Facebook filled most of the gaps; Instagram and Facebook searches can't filter by date, so older outings were harder to cover. A viewer's call isn't what the club's own staff saw.
- **The 2024 baselines are weaker.** There's no 2023 pitch data in the study, so 2024 baselines start from the league mean and need three games.
- **One test season.** 176 arm stints in 2026. The starter split rests on 24 flags from 7 stints.
- **Many checks.** Six outcome rows, nine rules, five splits, two new signals and three repeat rules are read off one season; only the model comparisons, the tracking terms and the two new signals carry a multiple-test correction.
- **Nothing here is a diagnosis.** A flag is a reason to ask, and the answer comes from the medical staff.

## Next steps
- **Score 2027 with the rule and the threshold as they stand.** A second held-out season would tighten the 10.4% and test the starter split.
- **Score the release-height lead on 2027,** the one non-velocity term that passed its own row.
- **Score the hazard model and its weekly budgets on 2027 unchanged,** and add an opener term so short starts stop topping the list (finding 9).
- **Watch the 2027 flags on the broadcast as they happen,** to grow the 34-outing sample with the same blind coding.

## Reproduce
```bash
uv run bb il-warning 2026                       # fit on 2024-25, score 2026 -> reports/outputs/il-warning-2026.json
uv run python -m baseball.health.il_followup    # run-up, fade, secondary pitches, repeat rules, broadcast sample
uv run python scripts/il_figures.py             # both figures
uv run python scripts/il_video_statcast_check.py  # finding 8: first vs last fastballs, Statcast release data
uv run python scripts/il_video_summary.py       # finding 8: counts, per stint, implied rate on quiet flags
uv run bb il-survival 2026                      # finding 9: the discrete-time hazard -> reports/outputs/il-survival-2026.json and its figure
uv run pytest tests/test_il_warning.py tests/test_il_followup.py tests/test_il_survival.py tests/test_report_outputs.py
```
The study reads `data/seq/` (`bb seq` for 2024, 2025 and 2026) and pulls the Stats API transactions into `data/raw/transactions/` the first time it runs. The first broadcast coding is in `reports/outputs/il-video-coding-2026.json`; the every-pitch reads, game-day evidence, posts and finding 8's counts are in `reports/outputs/il-video-every-pitch-2026.json`.

## Sources
- **Pitch data:** Statcast, MLB Advanced Media, via [Baseball Savant](https://baseballsavant.mlb.com/) (regular seasons 2024–2026).
- **IL placements:** the MLB Stats API transactions endpoint (`statsapi.mlb.com/api/v1/transactions`), calendar years 2023–2026, pulled 2026-11-28; pulled again 2026-12-04 for finding 9, with the same 2026 outings and arm events.
- **Published comparison (finding 9):** Mastroianni MA, Kunes JA, El-Najjar DB, et al., with Ahmad CS. Advanced Analytic and Pitch-Tracking Metrics Associated with UCL Surgery in Major League Baseball Pitchers: A Case-Control Study. *Orthopaedic Journal of Sports Medicine* 13(2), 2025. [doi:10.1177/23259671241302432](https://doi.org/10.1177/23259671241302432)
- **Per-pitch video:** Baseball Savant's clip of every pitch of the 34 outings (`baseballsavant.mlb.com/sporty-videos?playId=`, play ids from Savant's game feed), read Nov. 28–29, 2026.
- **Broadcasts and game-day video:** MLB.TV archived broadcasts (first and last innings, Nov. 28, 2026), MLB.com game videos and press conferences, MLB Film Room, team YouTube channels and the MLB Stats API play log; each game links to its MLB.com Gameday page.
- **Posts:** X, Instagram and Facebook posts by teams, broadcasters, beat writers and MLB on the day of each game and the day after, read Nov. 29, 2026.
- **The two-level noise model for pitch physics:** this repo's [Reliability Atlas](2026-reliability-atlas.md), re-estimated here on 2024–25.

---
© 2026 Dylan Fanelli. All rights reserved. See [LICENSE](../LICENSE).

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Development plan](2026-development-plan.md) &nbsp;|&nbsp; [Roster and CBA engine →](2026-roster-cba-engine.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Velocity drops as an injured-list warning: what public pitch data can tell a medical staff (MLB 2024–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-il-early-warning.md</sub>
<!-- /portfolio:footer -->
