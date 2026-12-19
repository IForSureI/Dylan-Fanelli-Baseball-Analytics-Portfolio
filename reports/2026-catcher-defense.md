<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Catcher framing](2026-catcher-framing.md) &nbsp;|&nbsp; [Swing breakdown →](2026-arozarena-swing-breakdown.md)</sub>
<!-- /portfolio:header -->

# Catcher defense after ABS: framing, blocking and throwing on one scale (MLB 2018–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Pro%20scouting%20and%20player%20valuation-6b6b6b" alt="for: Pro scouting and player valuation"> <img src="https://img.shields.io/badge/method-regression%20to%20the%20mean-b4532a" alt="method: regression to the mean"> <img src="https://img.shields.io/badge/method-benchmark%20vs%20Savant-b4532a" alt="method: benchmark vs Savant"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"></p>

**At a glance**

- **The question:** With framing worth less under ABS challenges, how much of a catcher's defensive value is blocking and throwing?
- **The answer:** Framing is still most of it: 70% of the spread in qualified catchers' season totals in 2026, down from 78% in 2023-25, with throwing up from 13% to 23% and blocking flat at 8%. With sampling noise out, framing's real spread fell from 5.4 to 3.8 runs a season; blocking and throwing are about 1 run each. Those two persist (0.86 and 1.00 a year later) but one season is about half signal or less. Framing plus regressed blocking and throwing forecasts next season's total better than framing alone (error 5.56 against 5.95 runs, 2024-26). My blocking model from play-by-play matches Savant's (r 0.92-0.94).
- **For a club:** Price framing first at its 2026 size, add blocking and throwing regressed hard, and use them as the tiebreaker among catchers with average framing.
<!-- /portfolio:glance -->

**League study from Baseball Savant's public catcher leaderboards, with blocking rebuilt from MLB's play-by-play as a check.**
- **Scope:** 981 catcher-seasons with blocking numbers and 927 with throwing numbers, 2018–26, covering 1,616,343 block chances and 23,854 steal attempts. Savant lists framing only for qualified catchers: 538 catcher-seasons, 2,730,953 called pitches. Anything that needs a catcher's total uses those 538.
- **The three parts, in runs above the season's average:**
  - **Framing:** Savant's framing runs.
  - **Blocking:** blocks above average (expected passed balls and wild pitches minus actual) times 0.247 runs. Savant publishes blocking runs rounded to a whole run; 0.247 is the slope of those on the unrounded blocks.
  - **Throwing:** caught stealing above average times 0.65 runs, Savant's own value.
- **A regular's season** is the median workload of the catchers on all three lists: 5,350 called pitches, 2,769 block chances and 39 steal attempts.
- **2026** is the first season with the ABS challenge system. My [framing report](2026-catcher-framing.md) covers what it did to framing; this one asks what it did to the rest of the job.
- **Not in here:** game calling, fielding bunts and pickoffs, and the run value of a won or lost challenge.

*Written 2026-12-19; Dylan Fanelli. Data: Baseball Savant catcher framing, blocking and throwing leaderboards, 2018–26, pulled 2026-12-19 UTC (URLs and row counts in [`market/savant/catching/manifest.json`](../market/savant/catching/manifest.json)); MLB Stats API play-by-play and box scores for 7,288 regular-season games, 2024–26, pulled 2026-12-19 UTC ([`pitch_manifest.json`](../market/savant/catching/pitch_manifest.json)); my framing model's catcher file from the framing report. Code: `baseball/ingest/savant_catching.py`, `baseball/ingest/catcher_pitches.py`, `baseball/evaluation/catcher_defense.py`. Saved output: [`catcher-defense-2026.json`](outputs/catcher-defense-2026.json). Revised the same day after a separate review pass, which recomputed the tables from the raw files (they matched) and whose points on wording, the bootstrap and the play-by-play parser are applied.*

## Answer
- **Framing is still most of it.** Among qualified catchers, framing made up 78% of the spread in season totals in 2023–25 and 70% in 2026. Throwing went from 13% to 23% and blocking from 9% to 8%.
- **The mix moved toward throwing, not toward blocking, and one season can only half show it.** Throwing's share rose 9.5 points (95% interval +1.7 to +19.0) and framing's fell 8.6 (−17.4 to +0.5). Both are borderline: the low end of throwing's interval moves across zero with the resampling seed. Blocking did not move (−0.9, −8.8 to +6.1).
- **The reason is that framing shrank, not that the other two grew.** With sampling noise taken out, the real spread between catchers in framing fell from 5.4 runs over a regular's season (2023–25) to 3.8 in 2026. Blocking is 1.0 and 0.9; throwing is 1.3 and 1.0. Framing is still about four times either one.
- **Blocking and throwing are small but they are real and they last.** Most of a catcher's blocking and throwing talent is still there a year later (persistence 0.86 and 1.00, against 0.62 for framing). They are measured on few events, so a regular's season is 51% signal for blocking and 37% for throwing, against 86% for framing.
- **The full line forecasts better than framing alone.** With constants fit only on earlier seasons, the error on next season's total is 5.56 runs for the full line against 5.95 for framing alone across 2024–26 (gap −0.39, 95% interval −0.60 to −0.18). On 2026 alone it is 4.96 against 5.23 (−0.27, −0.67 to +0.16): same direction, not clear by itself with 42 catchers.
- **Pre-challenge framing over-forecast 2026.** A run of forecast framing was worth 0.69 runs in 2026, against 1.25 and 1.29 in the two seasons before. Taking a catcher's 2025 line as is did worse in 2026 than calling every catcher average (6.55 against 6.15).
- **For 2027 the full line mostly re-orders the middle.** The order by framing alone and the order by the full line correlate at 0.93. The largest moves are 9 to 13 places out of 56 (section 4).
- **The check holds.** My own blocks above average, rebuilt from play-by-play with my own model of which pitches get away, match Savant's at r = 0.93, 0.94 and 0.92 for 2024, 2025 and 2026.

![Talent spread by part and share of the spread in season totals, by era](figures/2026-catcher-defense-spread.png)

## 1. Where the spread comes from

**The method.** For catchers on all three lists I take each part's runs against that season's average and ask how much of the spread in the total each part accounts for: the covariance of the part with the total, over the variance of the total. The shares add to 100%. Intervals come from 1,000 draws of whole catchers. 2020 is left out of this table (a third of a season).

| Era | Catcher-seasons | SD of total (runs) | Framing SD, share (95%) | Blocking SD, share (95%) | Throwing SD, share (95%) |
|---|---|---|---|---|---|
| 2018–22 | 243 | 8.0 | 6.7, 77% (71 to 83) | 2.0, 14% (10 to 17) | 2.0, 9% (4 to 14) |
| 2023–25 | 178 | 7.7 | 6.6, 78% (72 to 84) | 1.7, 9% (4 to 14) | 2.5, 13% (7 to 18) |
| 2026 | 56 | 6.0 | 4.6, 70% (62 to 77) | 1.5, 8% (1 to 14) | 2.3, 23% (15 to 31) |

- **Throwing's rise began in 2023,** when the pitch timer and larger bases brought the running game back ([stolen bases report](2026-stolen-bases-pitch-timer.md)): its SD went from 2.0 to 2.5 runs before challenges existed. In 2026 its share rose again mostly because framing's spread fell under it.
- **Same answer with my own framing model in place of Savant's.** On every catcher with 1,500 or more takes (not only the qualified list), framing's share is 78% in 2024–25 and 69% in 2026 with my unadjusted runs, and 76% and 66% with my pitcher- and park-adjusted runs. Throwing is 13% then 22% (15% then 25% adjusted); blocking is 8% then 9%.

**Talent, not season totals.** A season total mixes skill and luck, and the three parts carry different amounts of luck. The fairer comparison takes the sampling noise out and puts every catcher on the same workload:

| Era | Framing (95%) | Blocking (95%) | Throwing (95%) |
|---|---|---|---|
| 2018–22 | 6.0 (5.4 to 6.7) | 1.5 (1.2 to 1.7) | 1.3 (0.8 to 1.7) |
| 2023–25 | 5.4 (4.5 to 6.5) | 1.0 (0.6 to 1.3) | 1.3 (0.9 to 1.6) |
| 2026 | 3.8 (2.9 to 4.6) | 0.9 (0.5 to 1.2) | 1.0 (0.3 to 1.4) |

*Talent spread (SD) in runs over a regular's season.*

- **Framing's real spread fell by about 30%** from 2023–25 to 2026. The framing report's 10% to 23% was the observed spread per pitch, noise included; with the noise out the drop is larger.
- **Blocking's real spread has been falling since 2018–22** (1.5 to 1.0 to 0.9), so the league's catchers are closer together on blocking than they were. Challenges did not change it.
- **One standard deviation of blocking or throwing talent is about a run a season.** One standard deviation of framing talent is still 3.8.

## 2. What repeats

**The method.** An observed rate is talent plus sampling noise. For blocking and throwing the noise is known from the leaderboards themselves: a passed ball or wild pitch is a rare event, so the variance of the count is the expected count; a steal attempt is one draw at the expected caught-stealing rate. For framing I take the per-pitch noise from my own framing model's catcher file, which includes part-time catchers (Savant's list has only qualified ones, which is too narrow a range of samples to separate noise from talent). Talent variance is the observed variance minus the noise. M is the sample at which a season is half signal. Persistence is the covariance of back-to-back seasons over the talent variance. Seasons through 2025, so challenges are not in these constants.

| Part | M (95% interval) | A regular's season is | Persistence a year later (95%) | Year-to-year r of runs, qualified |
|---|---|---|---|---|
| Framing, per called pitch | 887 (733 to 1,080) | 86% signal | 0.62 (0.49 to 0.74) | 0.53 |
| Blocking, per block chance | 2,642 (1,931 to 3,933) | 51% signal | 0.86 (0.65 to 1.13) | 0.47 |
| Throwing, per steal attempt | 65 (44 to 111) | 37% signal | 1.00 (0.78 to 1.50) | 0.37 |

- **308 pairs of back-to-back qualified seasons** are behind the last column; the total's year-to-year r is 0.53.
- **Throwing's persistence came out at 1.04** and is capped at 1, since talent can't more than fully carry over. The interval says it is high, not what it is.
- **Framing looks better measured and less steady, but that contrast leans on one constant.** With the noise I took from my own model, a season is 86% signal and 62% of the talent difference is there the next year. Fitting the noise from Savant's qualified list instead gives 1.95 times as much noise, a season that is 72% signal and persistence of 0.75. The truth is somewhere in that range; the noise constant itself is not pinned down (resampling the catchers behind it moves it by a factor of two either way).
- **Blocking and throwing are the reverse:** poorly measured in one season and steady underneath. That is the case for using more than one season of them, and for regressing hard.
- **The same check for the other two.** Fitting the noise from the data (the model in my [outfield defense report](2026-outfield-defense.md)) gives 0.95 times the assumed noise for throwing and 1.29 times for blocking. So blocking has more scatter than rare-event counting alone explains, most likely the pitching staff. With the fitted noise, blocking's M would be 5,389 and a regular's season 34% signal.

## 3. Does the full line forecast better than framing alone?

**The method.** For each target season, M and persistence are fit only on seasons before it. Each part of the catcher's previous season is regressed (persistence × n / (n + M)) and multiplied by his actual workload in the target season, so playing time is given, not forecast. Scored on catchers who are on all three lists in both seasons. Error is the root mean squared error in runs.

| Target season | Catchers | Full line | Framing alone | Last season as is | Everyone average | Full minus framing alone (95%) |
|---|---|---|---|---|---|---|
| 2024 | 46 | 6.05 | 6.38 | 6.75 | 7.97 | −0.33 (−0.64 to +0.03) |
| 2025 | 44 | 5.57 | 6.14 | 5.56 | 8.17 | −0.56 (−0.90 to −0.18) |
| 2026 | 42 | 4.96 | 5.23 | 6.55 | 6.15 | −0.27 (−0.67 to +0.16) |
| All three | 132 | 5.56 | 5.95 | 6.31 | 7.51 | −0.39 (−0.60 to −0.18) |

- **Blocking and throwing add about 0.4 runs of accuracy a catcher.** That is small next to the 7.5-run spread in totals, and it has the same sign in each of the three seasons (clear in 2025 and in the three together).
- **2026 is the season the question is about, and it is the weakest of the three.** The gap is the same sign and about two thirds the size, with an interval that includes zero.
- **2026 broke the old framing constants.** In 2024 and 2025 a forecast run of framing was worth more than a run (1.25, 1.29), so the pre-challenge regression was, if anything, too cautious. In 2026 it was worth 0.69.
- **Sensitivity:** with the noise fitted from the data instead of assumed, the pooled result is 5.56 against 5.92 (gap −0.36, −0.57 to −0.16).

## 4. The 2027 line

**The method.** Each 2026 catcher's three rates are regressed and put on a regular's workload (5,350 called pitches, 2,769 block chances, 39 steal attempts). Blocking and throwing use constants from all nine seasons (M = 2,769 chances and 69 attempts; persistence 0.91 and 1.00). Framing uses 2026's own spread, which makes its M 2,526 called pitches where it was 887 before challenges, with the pre-challenge persistence of 0.62. Catchers on all three 2026 lists with 1,000 or more block chances: 56.

**Top ten by the full line** (runs above average over a regular's season; 2026 season runs in brackets):

| Rank | Catcher | Framing | Blocking | Throwing | Full line | Rank on framing alone |
|---|---|---|---|---|---|---|
| 1 | Brandon Valenzuela | +3.6 (+8.5) | −0.3 (−0.6) | +1.6 (+5.1) | +4.9 | 1 |
| 2 | Dillon Dingler | +2.5 (+8.2) | +1.0 (+2.7) | +1.0 (+3.1) | +4.5 | 6 |
| 3 | Alejandro Kirk | +2.9 (+6.8) | +1.7 (+3.7) | −0.2 (−0.9) | +4.3 | 3 |
| 4 | Adley Rutschman | +2.5 (+6.2) | +0.5 (+1.2) | +1.2 (+3.6) | +4.2 | 7 |
| 5 | Luis Torrens | +2.2 (+5.4) | +0.5 (+1.2) | +1.0 (+2.6) | +3.7 | 9 |
| 6 | Daniel Susac | +3.0 (+5.1) | −0.4 (−0.6) | +1.0 (+2.4) | +3.6 | 2 |
| 7 | Joe Mack | +1.7 (+4.7) | +0.1 (+0.2) | +1.6 (+5.1) | +3.4 | 13 |
| 8 | Freddy Fermin | +1.0 (+2.5) | +1.1 (+2.4) | +1.2 (+4.1) | +3.3 | 17 |
| 9 | Tyler Heineman | +2.6 (+5.5) | −0.1 (−0.1) | +0.7 (+2.1) | +3.3 | 4 |
| 10 | Gabriel Moreno | +1.7 (+5.0) | +0.5 (+1.3) | +0.7 (+2.0) | +3.0 | 12 |

**Bottom five:** Logan O'Hoppe −6.0, Connor Wong −4.1, Salvador Perez −4.0, James McCann −3.4, Edgar Quero −3.3. For all five, framing is most of it.

**Who the full line moves** (rank on framing alone → rank on the full line, of 56):

- **Up:** Elias Díaz 31 → 20, Drew Cavanaugh 46 → 35, Luis Campusano 49 → 38, Henry Davis 28 → 18, Freddy Fermin 17 → 8, Carlos Narváez 22 → 13.
- **Down:** Iván Herrera 33 → 46, Hunter Feduccia 10 → 21, Jonah Heim 37 → 48, Drew Millas 5 → 15, Francisco Alvarez 19 → 29, Christian Vázquez 8 → 17.
- **Fermin** is the clearest case of a catcher framing alone undersells: a little above average at framing (+1.0), and above average at both of the other two. **Herrera** is the reverse: his throwing (−4.6 runs in 2026 on 38 attempts) costs more than his framing does.
- **The whole range is small:** the best full line is +4.9 runs and the worst −6.0.

![2027 line from framing alone against the full line](figures/2026-catcher-defense-2027.png)

## 5. The check: blocking rebuilt from play-by-play

**Why play-by-play.** Statcast's pitch file doesn't mark a wild pitch or passed ball in the middle of a plate appearance, so I read MLB's play-by-play for every regular-season game of 2024–26.

**What I built.**
- **The chance:** every pitch with a runner on base that was taken or swung through (not hit, fouled, or thrown on purpose off the plate), with the catcher behind the plate at that moment. The catcher is the starter from the box score, replaced at each substitution or switch.
- **The outcome:** a wild pitch or passed ball on that pitch.
- **The model:** boosted trees on the pitch's location (mirrored for left-handed pitchers), speed, whether the batter swung, whether pitcher and batter are on the same side, and whether a runner was on third. Each pitch is scored by a model fit on other games (five folds by game).
- **Blocks above average:** expected minus actual, summed by catcher.

| Season | Games | My block chances | Pitches that got away, mine (Savant) | Catchers, 1,000+ chances | r with Savant's blocks above average | Slope |
|---|---|---|---|---|---|---|
| 2024 | 2,429 | 184,625 | 1,628 (1,626) | 64 | 0.93 | 0.97 |
| 2025 | 2,430 | 187,186 | 1,602 (1,616) | 65 | 0.94 | 0.92 |
| 2026 | 2,429 | 189,670 | 1,601 (1,622) | 68 | 0.92 | 0.90 |

- **The catcher assignment is right** (and the base state: a pinch runner no longer leaves the man he replaced on base, a fix from the review pass)**:** my chances per catcher correlate with Savant's at 0.9996 or better each season. I count 3% fewer chances than Savant and can't say why; the pitches that got away match almost one for one with runners on, so Savant's extra chances are not the bases-empty third strikes (50 to 62 pitches a season got away with nobody on, and they are not in Savant's totals either).
- **The model is calibrated where it matters:** on the hardest 5% of pitches in 2024 it expected 11.2% to get away and 11.0% did. Those pitches hold 62% to 66% of everything that got away. Of all the pitches that got away, 53% to 56% were below half a foot at the plate.
- **My blocking repeats about as Savant's does:** year-to-year r = 0.42 per 1,000 chances on 95 pairs with 1,000 or more chances in both seasons.

## What a club does with this

1. **Price framing first, at its 2026 size.** It is still about four times the spread of either other part. Use the 2026 spread, not the 2023–25 one.
2. **Add blocking and throwing, regressed hard.** One season of either is about half signal or less, and the talent underneath persists. Pooling two or three seasons is the natural next step; I have not scored it here.
3. **Use them as a tiebreaker.** The full line moves a typical catcher about 5 places out of 56 and the largest moves are 9 to 13, including three catchers who were top ten on framing alone (Millas, Feduccia, Vázquez).
4. **Don't pay for a catcher's 2025 defensive line as is.** In 2026 that was worse than assuming he was average.

## Limits

- **One challenge season.** Every 2026 number here rests on 56 qualified catchers. The share changes have wide intervals, and framing's persistence under challenges can't be measured until a second season; the 2027 line borrows the old one.
- **Qualified catchers only for totals.** Savant lists framing for about 60 catchers a season, so backups are outside sections 1, 3 and 4. Catchers who keep a job are not a random sample of catchers.
- **Blocking is partly the staff.** Savant's expected count handles the pitch's location, but a staff that is hard to catch in ways location doesn't capture would show up as extra scatter, and section 2's check finds some.
- **The framing noise constant is from 2024–25,** from my model (whose runs run a little larger than Savant's), and is applied to 2018–23 as well. It is treated as exact, so the intervals on framing's M, persistence and talent spread are too narrow; section 2 gives the range. It is also the one number in the 2024 and 2025 forecasts that saw those seasons; the sensitivity run in section 3 does not use it, and the forecasts barely change.
- **Run values are averages.** 0.247 a block and 0.65 a caught stealing are the same in every base-out state here. Throwing also leaves out the attempts a catcher's arm deters.
- **Playing time is given** in the forecasts, so they test the rates, not who plays.
- **My blocking model is a check, not a replacement.** It agrees with Savant's at 0.92 to 0.94; I use Savant's blocks in every other section because they cover 2018–26.

## Rebuild

```bash
uv run python -m baseball.ingest.savant_catching               # the 27 leaderboard files (about a minute)
uv run python -m baseball.ingest.catcher_pitches 2024 2025 2026  # play-by-play for the blocking check (about 5 minutes a season)
uv run python -m baseball.evaluation.catcher_defense           # numbers, figures and the saved output (about 2 minutes)
uv run pytest -q tests/test_catcher_defense.py
```

Without the play-by-play files the study still runs and keeps the saved blocking check.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Catcher framing](2026-catcher-framing.md) &nbsp;|&nbsp; [Swing breakdown →](2026-arozarena-swing-breakdown.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Catcher defense after ABS: framing, blocking and throwing on one scale (MLB 2018–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-catcher-defense.md</sub>
<!-- /portfolio:footer -->
