<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Shape exposure](2026-shape-exposure.md) &nbsp;|&nbsp; [Exposure-aware hook →](2026-exposure-aware-hook.md)</sub>
<!-- /portfolio:header -->

# Does tunneling add anything beyond stuff? A planned test with 2026 held out (MLB 2024–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Player%20development%20and%20R&D-6b6b6b" alt="for: Player development and R&D"> <img src="https://img.shields.io/badge/method-pre--registered-b4532a" alt="method: pre-registered"> <img src="https://img.shields.io/badge/method-placebo%20test-b4532a" alt="method: placebo test"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"></p>

**At a glance**

- **The question:** Does a pitch do better when it shares a path with the previous pitch until the hitter commits, beyond its own stuff and location?
- **The answer:** Not by the rule I set before fitting. With the plan committed first and 2026 held out, one SD (5.5 in.) more separation from the previous pitch at the commit point goes with 0.33 fewer whiff points on the next, different pitch (95% interval -0.55 to -0.11), but the gap over a placebo pitch the hitter never saw is not detected (-0.23, -0.53 to +0.07, p = 0.14) and the path makes a whiff forecast slightly worse. Pooled over 2024-26 the gap is borderline (-0.17, -0.35 to +0.00), near a fiftieth of one SD of stuff if it is real. On chases and run value the placebo matches the real pitch almost exactly, so a tunnel score without a placebo describes where the pitch was thrown. Statcast moved its plate crossing 8.5 in. deeper in 2026, which the release-point check caught.
- **For a club:** Don't redesign a pitch to tunnel, move the second one when doubling up, and ask any tunnel metric for its placebo before paying for it.
<!-- /portfolio:glance -->

**League study of every pair of pitches thrown back to back in one plate appearance, from the flight Statcast fits to each pitch.**
- **Scope:** 2,126,611 regular-season pitches with a complete trajectory (2024: 706,909; 2025: 707,865; 2026: 711,837) and the 1,577,992 pairs they form. The planned sample is the second pitch of a pair of two different pitch types: 353,047 swings in 2024–25 and 183,532 in 2026.
- **The plan came first.** I wrote the [analysis plan](2026-pitch-tunneling-plan.md) and committed it before any outcome was set against a separation, fit 2024–25, committed that, and only then built and fit 2026. Section 6 lists every departure, including one correction to the 2026 data made after an independent review.
- **Tunnel separation** is the distance in inches, facing the hitter, between two pitches when each is 0.167 s from the front of the plate, about 20.5 ft out. One SD of it is 5.5 in.
- **The placebo** is the idea the report rests on. For each pitch I also measure its separation from a pitch the hitter never saw: same pitcher, same season, same pitch type and batter side as the real previous pitch, from a different plate appearance. If the tunnel number works through what the hitter just watched, the real separation has to do more than the placebo's.
- **Not in here:** the hitter's view in angles, spin-induced movement the hitter can read off the seams, and pairs split across plate appearances.

*Written 2026-12-19; Dylan Fanelli. Data: Baseball Savant Statcast search, regular seasons 2024–26, pulled 2026-12-19. The results below are in [`outputs/pitch-tunneling-2026.json`](outputs/pitch-tunneling-2026.json).*

## Answer
- **By the rule I set in advance, tunneling does not clear the bar.** It needed three things on 2026 and got one.
  - **The tunnel number tracks whiffs (passed).** One SD more separation from the previous pitch at the commit point goes with 0.33 fewer whiff points on the next, different pitch (95% interval −0.55 to −0.11, p = 0.003).
  - **It does not beat the placebo (not passed).** The real separation's coefficient is −0.32 and the placebo's is −0.10; the difference is −0.23 (−0.53 to +0.07, p = 0.14). Not detected.
  - **It does not improve a forecast (not passed).** Added to a whiff model that already has the pitch's stuff, location and count, the real path makes 2026 log loss slightly worse (+0.00021, +0.00009 to +0.00033), and it is not clearly better than the placebo path (−0.00011, −0.00024 to +0.00002).
- **Three seasons together leave it borderline.** Pooled, which the plan allows as description only, the difference from the placebo is −0.17 points per SD (−0.35 to +0.00, p = 0.053). If there is an effect of the previous pitch's path on whiffs, it is near a fiftieth of one SD of the stuff model's expected whiff (8.6 points).
- **As a pitch-design lever it is close to nothing either way.** A pitcher's average tunnel separation for a pair is a real trait (reliability 0.76 with the pair's league average taken out), but pitchers differ by only 1.05 in. Even at the full H1 size, moving one SD among pitchers would be worth about 0.04 to 0.06 whiff points on that pitch.
- **Chases and run value show why the placebo matters.** One SD of tunnel separation goes with 2.50 fewer chase points and 0.18 runs per 100 pitches, both far from zero. The placebo pitch the hitter never saw does almost exactly the same (difference +0.02 points, −0.25 to +0.29, and −0.02 runs, −0.13 to +0.09). Those numbers describe the pitch's own path, not tunneling.
- **Takes in the zone are the one outcome where the previous pitch clearly shows.** A pitch in the zone on a path close to the previous pitch's is taken for a strike more often: the difference from the placebo is −1.13 points per SD of separation (−1.50 to −0.75), and it holds after the correction for six tests. I trust it less than its p-value; section 3 says why.
- **Doubling up points the other way** (described, not a planned test). When the same pitch type is thrown twice in a row, a wider gap between the two paths goes with more whiffs: +0.52 points per SD in 2026 (+0.20 to +0.85) and +0.31 pooled; in 2024–25 it was +0.17 (−0.06 to +0.41), same sign, not clear.
- **Across pitchers, tight tunnels do not beat the stuff model.** Pairs that land farther apart at the plate get more whiffs than their stuff predicts (+0.37 points per inch, +0.10 to +0.65); with that in the model, the commit-point separation adds nothing (+0.26, −0.30 to +0.81).

![Left: whiff points per SD of separation for the real and placebo partner, 2024–25, 2026 and pooled. Right: change in 2026 log loss from each added feature set.](figures/2026-pitch-tunneling.png)

## 1. What a tunnel is here

**The flight.** Statcast publishes, for every pitch, its velocity and acceleration in three directions at 50 ft from the plate. With constant acceleration that gives the whole path. I anchor each path at the measured plate crossing and run it backward.

**The check, and what it caught.** Running the path back to the listed release distance should land on the listed release point. The table gives the median miss when the plate crossing is taken to be measured at each depth.

| Season | Pitches | Miss if measured at the front of the plate (in.) | Miss if measured at mid-plate, 8.5 in. back (in.) |
|---|---|---|---|
| 2024 | 706,909 | 0.05 | 0.99 |
| 2025 | 707,865 | 0.05 | 0.99 |
| 2026 | 711,837 | 0.99 | 0.05 |

- **Statcast moved the plate crossing in 2026.** Through 2025 the fitted path meets `plate_x` and `plate_z` at the front of the plate. In 2026 it meets them at mid-plate, 8.5 in. deeper, to the same twentieth of an inch.
- **I anchor each season where its data says,** and measure everything at the front of the plate in all three seasons: the commit point is 0.167 s before the front edge, and plate separation and location are taken where the path crosses the front edge. With that, the commit point rebuilt from the release end agrees with the planned one at r = 0.99997 in every season.
- **My first 2026 run used the front of the plate for 2026 as well.** An independent review found the shift. Section 6 gives the before and after; the verdict did not change, and the placebo comparison got weaker.
- **The commit point** is a median of 20.5 ft from the plate in 2024 and 2025 and 20.6 ft in 2026 (17.9 to 22.3 for the middle 90%).

**The three separations** on swings at different-type pairs, 2024–25:

| Separation | SD (in.) |
|---|---|
| At the commit point (tunnel) | 5.5 |
| At the plate | 9.6 |
| At release | 2.0 |

- **Most of a tunnel is location.** On these swings tunnel and plate separation correlate at 0.83: two pitches that end close together were close together 20 ft out.
- **What the test has to work with.** After the fixed effects and controls, 65% of the variation in tunnel separation is left in both periods. With plate separation also held, 26% is left in 2026 (25% in 2024–25); that model is the weakest one here.

**The most common pairs,** 2024–26 (previous pitch > this pitch):

| Pair | Pairs | Tunnel (in.) | Plate (in.) | Release (in.) | Plate ÷ tunnel | Whiff% on the second pitch |
|---|---|---|---|---|---|---|
| FF > SL | 73,966 | 11.2 | 20.6 | 2.7 | 1.84 | 29.9 |
| SL > FF | 69,600 | 11.3 | 20.7 | 2.8 | 1.83 | 20.6 |
| FF > CH | 57,978 | 11.9 | 21.3 | 2.9 | 1.79 | 27.7 |
| CH > FF | 54,833 | 12.3 | 22.0 | 3.0 | 1.79 | 19.5 |
| SI > FF | 34,025 | 9.8 | 17.3 | 2.4 | 1.76 | 25.3 |
| FF > SI | 32,406 | 10.0 | 17.5 | 2.4 | 1.75 | 13.5 |
| SI > SL | 31,803 | 10.6 | 19.0 | 2.5 | 1.80 | 31.4 |
| CU > FF | 31,771 | 12.1 | 21.9 | 2.7 | 1.81 | 18.8 |

## 2. The planned test: whiffs

**The model.** Whiff (0 or 100) on the second pitch of a different-type pair, on tunnel separation in SDs. It holds the pitch's own stuff, velocity, movement and spin on that throw, its location, the velocity gap to the previous pitch, what the hitter did with the previous pitch, and pitch number. Fixed effects: pitcher × pair × season, batter × season × pitch family, count, and family × zone. Standard errors are clustered by pitcher. A negative number means a tighter tunnel gets more whiffs.

| Test | 2024–25 (95%) | 2026, the test (95%) | p, 2026 | 2024–26 pooled (95%) |
|---|---|---|---|---|
| H1: tunnel separation | −0.23 (−0.39 to −0.07) | −0.33 (−0.55 to −0.11) | 0.003 | −0.22 (−0.36 to −0.09) |
| H1c: with the previous pitch's location held | −0.28 (−0.46 to −0.09) | −0.38 (−0.63 to −0.13) | 0.003 | −0.26 (−0.41 to −0.10) |
| H2: commit at 0.150 s | −0.22 (−0.37 to −0.06) | −0.33 (−0.54 to −0.12) | 0.002 | −0.21 (−0.34 to −0.09) |
| H2: commit at 0.175 s | −0.23 (−0.40 to −0.07) | −0.33 (−0.56 to −0.11) | 0.004 | −0.23 (−0.36 to −0.09) |
| H3: real partner | −0.22 (−0.38 to −0.06) | −0.32 (−0.54 to −0.10) | 0.004 | −0.22 (−0.35 to −0.08) |
| H3: placebo partner | −0.07 (−0.21 to +0.07) | −0.10 (−0.29 to +0.10) | 0.33 | −0.04 (−0.15 to +0.07) |
| **H3: real minus placebo** | −0.15 (−0.37 to +0.07) | **−0.23 (−0.53 to +0.07)** | **0.14** | −0.17 (−0.35 to +0.00) |

Swings: 353,047 in 2024–25 (1,010 pitchers), 183,532 in 2026 (803), 536,579 pooled (1,174).

- **H1 holds and the commit time doesn't matter.** The estimate is the same at 0.150, 0.167 and 0.175 s.
- **The size sits at my threshold.** I set 0.3 points per SD as the smallest effect that matters. The 2026 estimate is 0.33 and its interval runs from 0.11 to 0.55, so the data neither clear the threshold nor rule it out.
- **H3 is not detected in 2026 and borderline pooled** (p = 0.053). The direction is the same in both periods and the placebo's own coefficient is near zero in each, which is what an effect of the previous pitch would look like, but the difference is not separated from zero in either period alone.
- **H1b did not come out as the tunneling story predicts.** With tunnel and plate separation in one model, the story says tight early and far apart late. In 2024–25 tunnel is −0.29 (−0.54 to −0.04) and plate +0.08 (−0.20 to +0.37); in 2026 tunnel is −0.14 (−0.49 to +0.21) and plate −0.26 (−0.64 to +0.11). The two move together too closely for this data to split them.
- **H4, the lead partner, failed the way the plan warned.** The next pitch's separation from this one has a coefficient of −1.99 (−2.40 to −1.58) in 2026 and −2.44 in 2024–25. A pitch the hitter has not seen can't cause a whiff. After a swing and miss, the next pitch is thrown near the same path. I read nothing about hitters from it.

**The forecast test.** A gradient-boosted whiff model on the pitch's own stuff, location, count, pitch families and velocity gap, fit on 2024–25 (356,171 swings) and scored on 2026 (185,218 swings, 811 pitchers). Each prediction is the mean of five fits with different seeds. Base log loss is 0.45429, against 0.55552 for the league rate. Each row adds features; intervals come from resampling pitchers.

| Added to the base | Change in log loss, 2026 (95%) | Same test fit on 2024, scored on 2025 (95%) |
|---|---|---|
| Placebo path | +0.00032 (+0.00022 to +0.00041) | +0.00064 (+0.00052 to +0.00077) |
| Real path | +0.00021 (+0.00009 to +0.00033) | +0.00023 (+0.00010 to +0.00037) |
| Previous pitch's location | −0.00028 (−0.00044 to −0.00012) | +0.00003 (−0.00012 to +0.00019) |
| Previous location and real path | −0.00006 (−0.00025 to +0.00012) | +0.00019 (+0.00001 to +0.00037) |
| **Real path minus placebo path** | **−0.00011 (−0.00024 to +0.00002)** | −0.00041 (−0.00057 to −0.00026) |

- **The real path makes the forecast worse than leaving it out,** in both periods. That is the leg the amendment added, and it fails plainly.
- **The real path is less bad than the placebo path,** clearly on 2025 and not clearly on 2026.
- **Where the previous pitch went helps in 2026 and not in 2025,** so I don't lean on it. On top of the previous location the real path makes things worse (+0.00022, +0.00010 to +0.00034), a check I added after the 2026 run.
- **Why five fits.** With one fit per feature set, changing only the model's seed moved these differences by about as much as their size. The independent review showed that; the table above averages five seeds, and the intervals still cover only the choice of pitchers.

## 3. The other outcomes

One SD more tunnel separation, different-type pairs, 2026 (2024–25 in brackets). The last two columns are Benjamini–Hochberg across these six tests.

| Outcome | Tunnel alone (95%) | Real minus placebo (95%) | q, alone | q, difference |
|---|---|---|---|---|
| H5: chase, points | −2.50 (−2.72 to −2.28) [−2.53] | +0.02 (−0.25 to +0.29) [−0.06] | < 0.001 | 0.89 |
| H6: called strike in the zone, points | +0.34 (+0.07 to +0.61) [+0.53] | −1.13 (−1.50 to −0.75) [−0.71] | 0.022 | < 0.001 |
| H7: run value, runs per 100 pitches | −0.18 (−0.25 to −0.11) [−0.18] | −0.02 (−0.13 to +0.09) [+0.05] | < 0.001 | 0.89 |

- **Chase and run value are the trap.** Taken alone, tunnel separation looks like one of the strongest numbers in the study. The placebo matches it (chase: real −2.25, placebo −2.26). A pitch far from where that pitcher's other pitch usually travels is a pitch far from the zone, and hitters don't chase those. The hitter's memory of the last pitch has nothing to do with it.
- **Takes in the zone pass the planned test.** In the same model the placebo's coefficient is +1.38 and the real partner's is +0.25: against what the pitch's own path predicts, being close to the path the hitter just saw goes with more called strikes.
- **Why I hold it loosely.**
  - The placebo's coefficient is large, which means my location controls leave something out for this outcome, and what they leave out need not fall equally on the real and placebo partners. A pitcher working one side of the plate to one hitter puts both of his pitches there; the placebo pitch comes from another hitter's plate appearance, in any count, and may have ended it.
  - With the previous pitch's location also held, a check I added after the run, the difference shrinks to −0.74 in 2026 (−1.16 to −0.32) and −0.35 in 2024–25 (−0.63 to −0.07). It is still there, at half to two thirds the size.
  - It does not show up in runs. If frozen hitters were worth much, H7's difference would not be −0.02.

## 4. Throwing the same pitch twice

The plan lists this as described, not tested. The real-against-placebo row is a check I added after the 2026 run.

| Whiff, same pitch type twice in a row | 2024–25 (95%) | 2026 (95%) | Pooled (95%) |
|---|---|---|---|
| Tunnel separation | +0.17 (−0.06 to +0.41) | +0.52 (+0.20 to +0.85) | +0.31 (+0.12 to +0.50) |
| Real minus placebo | +0.35 (+0.05 to +0.65) | +0.69 (+0.26 to +1.11) | +0.46 (+0.22 to +0.70) |

Swings: 198,249 in 2024–25, 92,738 in 2026.

- **The sign flips.** When the pitch is the same, a second one on the same path gets fewer whiffs, and one moved 5.5 in. off that path gets about a third to half a point more. The planned-description row is clear in 2026 and pooled, and not in 2024–25 alone.
- **It fits what I found before.** My [pitch familiarity study](2026-league-pitch-familiarity.md) found a pitch type loses whiffs the more of it a hitter has seen that day. This is the same direction at the scale of one pitch: he has just seen it, on that path.
- **On every pair together nothing shows:** the difference from the placebo is +0.03 (−0.21 to +0.27) in 2026.

## 5. Is it a skill, and does it pay across pitchers?

**Repeatability.** For each pitcher, season and pair of different pitch types with 100 or more pairs and 30 or more in each half (2,018 rows, 437 pitchers, median 133 pairs), I compare his average tunnel separation in odd-numbered and even-numbered games.

| | Split-half r | Full sample |
|---|---|---|
| Average tunnel separation | 0.70 | 0.82 |
| With the pair's league average taken out | 0.61 | 0.76 |

- **It is a real trait with a narrow range.** Inside a pair, pitchers' averages have an SD of 1.05 in., about 0.91 in. once sampling noise is taken out.
- **What that is worth at most:** 1.05 in. is 0.19 of a pitch-level SD. At the pooled and 2026 H1 estimates of 0.22 and 0.33 points per SD, a pitcher one SD tighter than his peers gains 0.04 to 0.06 whiff points on the second pitch of that pair, and H1 is an upper bound on what the previous pitch contributes.

**Across pitchers.** For 1,935 pitcher-pair-seasons with 100 or more pairs and 50 or more swings (431 pitchers, 159,563 swings), whiff points above the stuff model's expectation on the pair's average separations, with the league pair and season taken out, weighted by swings and clustered by pitcher.

| Model | Term | Whiff points over expected per inch (95%) | p |
|---|---|---|---|
| Tunnel only | Tunnel | +0.77 (+0.45 to +1.10) | < 0.001 |
| All three | Tunnel | +0.26 (−0.30 to +0.81) | 0.37 |
| All three | Plate | +0.37 (+0.10 to +0.65) | 0.009 |
| All three | Release | −0.04 (−0.32 to +0.25) | 0.80 |

- **The sign is the opposite of the tunneling pitch.** Pitchers whose pairs are farther apart beat their stuff, and it is the distance at the plate that carries it.
- **This is description.** The stuff model has no location in it, so a pitcher who commands two pitches to opposite edges beats it for that reason alone.

**The tightest pairs of 2026** (150 or more pairs; 220 pitcher-pairs qualify), to show what the number picks out. Not a grade.

| Pitcher | Pair | Pairs | Tunnel (in.) | Plate (in.) | Swings | Whiff% | Expected from stuff |
|---|---|---|---|---|---|---|---|
| Nick Martinez | SI > FC | 163 | 8.4 | 14.0 | 93 | 11.8 | 20.1 |
| Drew Rasmussen | FC > SI | 197 | 8.5 | 18.1 | 111 | 16.2 | 17.5 |
| Cam Schlittler | FF > SI | 154 | 8.7 | 14.8 | 89 | 13.5 | 16.2 |
| Bryan Woo | SI > FF | 155 | 8.7 | 15.6 | 85 | 32.9 | 26.5 |
| Cam Schlittler | FF > FC | 240 | 8.7 | 14.9 | 144 | 22.2 | 24.8 |

- **The tightest tunnels are fastball variants thrown to the same area.** Four of the five got fewer whiffs than their stuff predicts, on fewer than 150 swings each, which is no evidence either way.

## 6. The plan and where I left it

**Decision rule, as frozen** ([plan](2026-pitch-tunneling-plan.md), first commit `6b31fbf`; development results and amendments, `b140391`; both before 2026 was built):

| Leg | Needed on 2026 | Result |
|---|---|---|
| H1 | Negative, p < 0.05 | −0.33, p = 0.003: passed |
| H3 | Real minus placebo negative, p < 0.05 | −0.23, p = 0.14: not detected |
| Forecast | Real path better than the placebo path and, by amendment, better than the base | Worse than the base; not clearly better than the placebo: not passed |

That is the plan's middle verdict: the tunnel number tracks whiffs, and it is not shown to work through the previous pitch.

**Departures**
- **Amendments before 2026 was built** (in the plan file): the forecast leg must also beat the base model; H4 is read as the plan's stated weakness; a pooled estimate is reported as description.
- **A correction to the 2026 flight, after the first 2026 run.** The plan anchors every path at the front of the plate. An independent review of the first write-up showed that Statcast's 2026 plate crossing is measured at mid-plate (section 1). I changed the anchor for 2026 only, rebuilt its pairs with the same placebo draws, and refit. This is a second look at 2026, and the reader should know what it moved:

| 2026 | First run (front-of-plate anchor) | Corrected |
|---|---|---|
| H1 | −0.33 (−0.54 to −0.11), p = 0.003 | −0.33 (−0.55 to −0.11), p = 0.003 |
| H3, real minus placebo | −0.28 (−0.57 to +0.01), p = 0.06 | −0.23 (−0.53 to +0.07), p = 0.14 |
| H3 pooled | −0.19 (−0.36 to −0.01), p = 0.035 | −0.17 (−0.35 to +0.00), p = 0.053 |
| H6, take difference | −1.06 (−1.43 to −0.69) | −1.13 (−1.50 to −0.75) |

  - The rule's outcome is the same on both runs. The correction moved H3 away from the tunneling claim, so it was not made to rescue a result.
  - The 2024–25 results did not change (largest difference in any coefficient 0.000005).
- **The forecast uses the mean of five fits,** changed at the same time for the reason given in section 2. With the single fit of the first run the real path was level with the base (+0.00004, −0.00012 to +0.00022) and beat the placebo path (−0.00027, −0.00045 to −0.00007); the second of those did not survive a change of seed.
- **Checks added after the 2026 run,** marked X1 to X4 in the saved output and labeled where they appear above: the path rebuilt from the release point (−0.33, −0.55 to −0.11, the same as H1 once the anchor is right); real against placebo with the previous location held, for whiffs (−0.29 in 2026, −0.61 to +0.04; −0.20 in 2024–25, −0.44 to +0.04; −0.21 pooled, −0.41 to −0.02) and for takes (section 3); real against placebo on repeated pitches (section 4); and what the path adds to the forecast beyond the previous location (section 2). None of them enters the decision rule.
- **A number in the plan was wrong.** I wrote that 0.3 whiff points is about a tenth of what one SD of expected whiff is worth. One SD is 8.6 points, so 0.3 is about one thirtieth. The threshold stays where I set it.

## What a club does with it
- **Player development:** don't redesign a pitch to tunnel. The most I can attribute to a full SD of tighter tunneling is a fifth to a third of a whiff point, the part that belongs to the previous pitch is not separated from zero, and pitchers differ from each other by a fifth of an SD. Shape, velocity and command move whiffs by whole points ([pitch-design levers](2026-pitch-design-levers.md)).
- **Sequencing:** when a pitcher doubles up on a pitch, there is some evidence for moving it: the same pitch on the same path got fewer whiffs in 2026 and in the three seasons together.
- **Vendors and internal models:** ask for the placebo before buying a tunnel score. On chases and runs, a tunnel number with no placebo looks strong and is describing where the pitch was thrown.
- **Anyone using Statcast trajectories across seasons:** check where the plate crossing is measured. It moved 8.5 in. in 2026.
- **Advance scouting:** nothing here supports a hitter-facing plan built on tunnels.

## Limits
- **Observational.** Pitchers choose where to throw the next pitch, and the lead test shows that choice follows what just happened. The placebo removes the pitch's own path; it can't remove a plan that is specific to one hitter.
- **The placebo pool is wider than the real one.** A real previous pitch is in the same game, to the same hitter, and did not end the plate appearance. The placebo is any pitch of that type from that pitcher to that batter side. A placebo matched on count or restricted to pitches that did not end a plate appearance would be tighter.
- **Straight-line view.** Separation is measured in inches across the plane facing the hitter, not in the angle his eye sees, and not at each pitch's actual distance from him.
- **Constant acceleration.** Statcast's fit smooths the flight. With the right anchor it lands a twentieth of an inch from the listed release point in every season.
- **Statcast's zone column** is taken as published in all three seasons. If the 2026 zone is assigned at mid-plate too, the chase and take samples differ slightly between seasons.
- **One commit time for everyone.** Hitters differ, and a slow bat commits earlier. I tested three times, all the same for every hitter.
- **Labels.** Statcast's pitch types decide what counts as a different pitch. A cutter labeled as a slider changes which sample a pair lands in.
- **Power.** One season detects a real-minus-placebo difference of 0.3 points per SD about half the time. A fourth season would help; it would not be sure to settle a difference near 0.17.
- **Review.** One independent review pass checked the numbers, the code and the wording after the first write-up. It found the 2026 anchor and the forecast's seed dependence, and both are corrected here. The corrected version has not been reviewed again.

## Reproduce
```bash
uv run bb pull-league 2024 && uv run bb pull-league 2025 && uv run bb pull-league 2026
uv run bb tunneling build 2024 2025   # pairs for the development seasons (about two minutes each)
uv run bb tunneling fit-dev           # the plan's tests on 2024-25
uv run bb tunneling build 2026        # after the development run is committed
uv run bb tunneling fit-2026          # the test, and the pooled description
uv run bb tunneling describe
uv run bb tunneling save --pulled 2026-12-19
uv run bb tunneling figure
```
Code: `baseball/edge/tunneling.py`; tests: `tests/test_tunneling.py`.

## Prior work
- Baseball Prospectus introduced public pitch-tunnel measures in 2017, taken at a fixed distance from the plate. I use a fixed time before the plate so fast and slow pitches are compared at the same moment in the hitter's decision.
- My [shape exposure study](2026-shape-exposure.md) is the model for this one: plan first, a held-out season, and a placebo that decides how the headline is read.
- My [pitch familiarity study](2026-league-pitch-familiarity.md) measures the same-pitch effect across plate appearances.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Shape exposure](2026-shape-exposure.md) &nbsp;|&nbsp; [Exposure-aware hook →](2026-exposure-aware-hook.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Does tunneling add anything beyond stuff? A planned test with 2026 held out (MLB 2024–26)*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-pitch-tunneling.md</sub>
<!-- /portfolio:footer -->
