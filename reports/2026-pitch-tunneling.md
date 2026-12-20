<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Shape exposure](2026-shape-exposure.md) &nbsp;|&nbsp; [Exposure-aware hook →](2026-exposure-aware-hook.md)</sub>
<!-- /portfolio:header -->

# Does tunneling add anything beyond stuff? A planned test with 2026 held out (MLB 2024–26)

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Player%20development%20and%20R&D-6b6b6b" alt="for: Player development and R&D"> <img src="https://img.shields.io/badge/method-pre--registered-b4532a" alt="method: pre-registered"> <img src="https://img.shields.io/badge/method-placebo%20test-b4532a" alt="method: placebo test"> <img src="https://img.shields.io/badge/method-out--of--sample-b4532a" alt="method: out-of-sample"></p>

**At a glance**

- **The question:** Does a pitch do better when it shares a path with the previous pitch until the hitter commits, beyond its own stuff and location?
- **The answer:** Not by the rule I set before fitting. With the plan committed first and 2026 held out, one SD (5.5 in.) more separation from the previous pitch at the commit point goes with 0.33 fewer whiff points on the next, different pitch (95% interval -0.54 to -0.11), but the gap over a placebo pitch the hitter never saw is borderline (-0.28, -0.57 to +0.01, p = 0.06) and the path does not improve a whiff forecast. Pooled over 2024-26 the gap is -0.19 (-0.36 to -0.01): probably real, about a fortieth of one SD of stuff. On chases and run value the placebo matches the real pitch exactly, so a tunnel score without a placebo describes where the pitch was thrown. Repeating the same pitch on the same path costs whiffs (+0.51 points per SD of separation in 2026).
- **For a club:** Don't redesign a pitch to tunnel, move the second one when doubling up, and ask any tunnel metric for its placebo before paying for it.
<!-- /portfolio:glance -->

**League study of every pair of pitches thrown back to back in one plate appearance, from the flight Statcast fits to each pitch.**
- **Scope:** 2,126,611 regular-season pitches with a complete trajectory (2024: 706,909; 2025: 707,865; 2026: 711,837) and the 1,577,992 pairs they form. The planned sample is the second pitch of a pair of two different pitch types: 353,047 swings in 2024–25 and 183,532 in 2026.
- **The plan came first.** I wrote the [analysis plan](2026-pitch-tunneling-plan.md) and committed it before any outcome was set against a separation, fit 2024–25, committed that, and only then built and fit 2026. Section 6 lists every departure.
- **Tunnel separation** is the distance in inches, facing the hitter, between two pitches when each is 0.167 s from the plate, about 20.5 ft out. One SD of it is 5.5 in.
- **The placebo** is the idea the report rests on. For each pitch I also measure its separation from a pitch the hitter never saw: same pitcher, same season, same pitch type and batter side as the real previous pitch, from a different plate appearance. If the tunnel number works through what the hitter just watched, the real separation has to do more than the placebo's.
- **Not in here:** the hitter's view in angles, spin-induced movement the hitter can read off the seams, and pairs split across plate appearances.

*Written 2026-12-19; Dylan Fanelli. Data: Baseball Savant Statcast search, regular seasons 2024–26, pulled 2026-12-19. Every number below is in [`outputs/pitch-tunneling-2026.json`](outputs/pitch-tunneling-2026.json).*

## Answer
- **By the rule I set in advance, tunneling does not clear the bar.** It needed three things on 2026 and got one and a half.
  - **The tunnel number tracks whiffs (passed).** One SD more separation from the previous pitch at the commit point goes with 0.33 fewer whiff points on the next, different pitch (95% interval −0.54 to −0.11, p = 0.003).
  - **It beats the placebo only at the borderline (not passed).** The real separation's coefficient is −0.32 and the placebo's is −0.04; the difference is −0.28 (−0.57 to +0.01, p = 0.06).
  - **It does not improve a forecast (not passed).** Added to a whiff model that already has the pitch's stuff, location and count, the real path changes 2026 log loss by +0.00004 (−0.00012 to +0.00022). It does beat the placebo path (−0.00027, −0.00045 to −0.00007).
- **My read: there is probably a real effect, and it is too small to coach.** With all three seasons pooled, which the plan allows as description only, the difference from the placebo is −0.19 points per SD (−0.36 to −0.01, p = 0.035). One SD of the stuff model's expected whiff is 8.6 points, so a full SD of tunnel separation is worth about a fortieth of that.
- **As a pitch-design lever it is close to nothing.** A pitcher's average tunnel separation for a pair is a real trait (reliability 0.76 with the pair's league average taken out), but pitchers differ by only 1.05 in. Moving one SD among pitchers would be worth about 0.04 to 0.06 whiff points on that pitch.
- **Chases and run value show why the placebo matters.** One SD of tunnel separation goes with 2.43 fewer chase points and 0.18 runs per 100 pitches, both far from zero. The placebo pitch the hitter never saw does the same (difference 0.00 points, −0.26 to +0.26, and −0.02 runs, −0.12 to +0.09). Those numbers describe the pitch's own path, not tunneling.
- **Takes in the zone are the one outcome where the previous pitch clearly shows.** A pitch in the zone on a path close to the previous pitch's is taken for a strike more often: the difference from the placebo is −1.06 points per SD of separation (−1.43 to −0.69), and it holds after the correction for six tests. I trust it less than its p-value; section 3 says why.
- **Doubling up works the other way.** When the same pitch type is thrown twice in a row, a wider gap between the two paths goes with more whiffs: +0.51 points per SD in 2026 (+0.20 to +0.83), +0.30 pooled. A hitter who just saw that pitch on that path misses it less the second time.
- **Across pitchers, tight tunnels do not beat the stuff model.** Pairs that land farther apart at the plate get more whiffs than their stuff predicts (+0.37 points per inch, +0.08 to +0.65); with that in the model, the commit-point separation adds nothing (+0.26, −0.30 to +0.83).

![Left: whiff points per SD of separation for the real and placebo partner, 2024–25, 2026 and pooled. Right: change in 2026 log loss from each added feature set.](figures/2026-pitch-tunneling.png)

## 1. What a tunnel is here

**The flight.** Statcast publishes, for every pitch, its velocity and acceleration in three directions at 50 ft from the plate. With constant acceleration that gives the whole path. I anchor each path at the measured plate crossing and run it backward.

**The check.** Running the path back to the listed release distance should land on the listed release point.

| Season | Pitches | Median miss (in.) | 95th percentile (in.) | Commit point, median ft from the plate (middle 90%) |
|---|---|---|---|---|
| 2024 | 706,909 | 0.05 | 0.07 | 20.5 (17.9 to 22.1) |
| 2025 | 707,865 | 0.05 | 0.07 | 20.5 (17.9 to 22.2) |
| 2026 | 711,837 | 0.99 | 1.57 | 20.6 (17.9 to 22.3) |

- **2026 is different.** The fitted path passes 0.94 in. below the listed release height in every month of 2026, after two seasons at 0.05 in. Either the release point or the fit is being reported differently; I can't tell which from the file.
- **It does not move the result.** I rebuilt each commit point from the other end, starting at the listed release point and flying forward. In 2026 the two versions of tunnel separation correlate at 0.9987 and differ by a median of 0.27 in.; the primary test gives −0.31 (−0.53 to −0.09) with the release-anchored version against −0.33 with the planned one.

**The three separations** on swings at different-type pairs, 2024–25:

| Separation | SD (in.) |
|---|---|
| At the commit point (tunnel) | 5.5 |
| At the plate | 9.6 |
| At release | 2.0 |

- **Most of a tunnel is location.** Tunnel and plate separation correlate at 0.86 (2024): two pitches that end close together were close together 20 ft out.
- **What the test has to work with.** After the fixed effects and controls, 64% of the variation in tunnel separation is left in 2026 (65% in 2024–25). With plate separation also held, 23% is left; that model is the weakest one here.

**The most common pairs,** 2024–26 (previous pitch > this pitch):

| Pair | Pairs | Tunnel (in.) | Plate (in.) | Release (in.) | Plate ÷ tunnel | Whiff% on the second pitch |
|---|---|---|---|---|---|---|
| FF > SL | 73,966 | 11.3 | 20.7 | 2.7 | 1.84 | 29.9 |
| SL > FF | 69,600 | 11.4 | 20.8 | 2.8 | 1.82 | 20.6 |
| FF > CH | 57,978 | 12.0 | 21.4 | 2.9 | 1.79 | 27.7 |
| CH > FF | 54,833 | 12.4 | 22.1 | 3.0 | 1.78 | 19.5 |
| SI > FF | 34,025 | 9.9 | 17.4 | 2.4 | 1.75 | 25.4 |
| FF > SI | 32,406 | 10.1 | 17.7 | 2.4 | 1.74 | 13.5 |
| SI > SL | 31,803 | 10.7 | 19.2 | 2.5 | 1.80 | 31.4 |
| CU > FF | 31,771 | 12.2 | 22.1 | 2.7 | 1.81 | 18.8 |

## 2. The planned test: whiffs

**The model.** Whiff (0 or 100) on the second pitch of a different-type pair, on tunnel separation in SDs. It holds the pitch's own stuff, velocity, movement and spin on that throw, its location, the velocity gap to the previous pitch, what the hitter did with the previous pitch, and pitch number. Fixed effects: pitcher × pair × season, batter × season × pitch family, count, and family × zone. Standard errors are clustered by pitcher. A negative number means a tighter tunnel gets more whiffs.

| Test | 2024–25 (95%) | 2026, the test (95%) | p, 2026 | 2024–26 pooled (95%) |
|---|---|---|---|---|
| H1: tunnel separation | −0.23 (−0.39 to −0.07) | −0.33 (−0.54 to −0.11) | 0.003 | −0.22 (−0.36 to −0.09) |
| H1c: with the previous pitch's location held | −0.28 (−0.46 to −0.09) | −0.38 (−0.63 to −0.13) | 0.003 | −0.26 (−0.42 to −0.11) |
| H2: commit at 0.150 s | −0.22 (−0.37 to −0.06) | −0.33 (−0.53 to −0.12) | 0.002 | −0.21 (−0.34 to −0.09) |
| H2: commit at 0.175 s | −0.23 (−0.40 to −0.07) | −0.33 (−0.55 to −0.11) | 0.004 | −0.23 (−0.36 to −0.09) |
| H3: real partner | −0.22 (−0.38 to −0.06) | −0.32 (−0.54 to −0.11) | 0.004 | −0.22 (−0.35 to −0.08) |
| H3: placebo partner | −0.07 (−0.21 to +0.07) | −0.04 (−0.23 to +0.15) | 0.67 | −0.03 (−0.14 to +0.08) |
| **H3: real minus placebo** | −0.15 (−0.37 to +0.07) | **−0.28 (−0.57 to +0.01)** | **0.06** | −0.19 (−0.36 to −0.01) |

Swings: 353,047 in 2024–25 (1,010 pitchers), 183,532 in 2026 (803), 536,579 pooled (1,174).

- **H1 holds and the commit time doesn't matter.** The estimate is the same at 0.150, 0.167 and 0.175 s.
- **The size sits at my threshold.** I set 0.3 points per SD as the smallest effect that matters. The 2026 estimate is 0.33 and its interval runs from 0.11 to 0.54, so the data neither clear the threshold nor rule it out.
- **H3 is borderline in 2026 and under 0.05 only when pooled.** The rule uses 2026 alone, so it is not passed. The direction is the same in both periods, and the placebo's own coefficient is near zero in each, which is what a real effect of the previous pitch looks like.
- **H1b did not come out as the tunneling story predicts.** With tunnel and plate separation in one model, the story says tight early and far apart late. In 2024–25 tunnel is −0.29 (−0.54 to −0.04) and plate +0.08 (−0.20 to +0.37); in 2026 tunnel is −0.07 (−0.43 to +0.29) and plate −0.34 (−0.72 to +0.05). The two move together too closely for this data to split them.
- **H4, the lead partner, failed the way the plan warned.** The next pitch's separation from this one has a coefficient of −1.92 (−2.32 to −1.51) in 2026 and −2.44 in 2024–25. A pitch the hitter has not seen can't cause a whiff. After a swing and miss, the next pitch is thrown near the same path. I read nothing about hitters from it.

**The forecast test.** A gradient-boosted whiff model on the pitch's own stuff, location, count, pitch families and velocity gap, fit on 2024–25 (356,171 swings) and scored on 2026 (185,218 swings, 811 pitchers). Base log loss is 0.45623, against 0.55552 for the league rate. Each row adds features; intervals come from resampling pitchers.

| Added to the base | Change in log loss, 2026 (95%) | Same test fit on 2024, scored on 2025 |
|---|---|---|
| Placebo path | +0.00031 (+0.00015 to +0.00047) | +0.00083 |
| Real path | +0.00004 (−0.00012 to +0.00022) | +0.00024 |
| Previous pitch's location | −0.00047 (−0.00069 to −0.00026) | +0.00032 |
| Previous location and real path | −0.00064 (−0.00089 to −0.00040) | +0.00040 |
| **Real path minus placebo path** | **−0.00027 (−0.00045 to −0.00007)** | −0.00059 (−0.00085 to −0.00034) |

- **The real path is better than the placebo path in both periods,** which is the same signal H3 shows.
- **It is not better than leaving the path out.** The placebo path makes the forecast worse because it is noise; the real path is about as good as nothing.
- **Where the previous pitch went helps in 2026 and not in 2025,** so I don't lean on it. On top of the previous location the real path adds −0.00017 (−0.00035 to +0.00001), a check I added after the 2026 run.

## 3. The other outcomes

One SD more tunnel separation, different-type pairs, 2026 (2024–25 in brackets). The last column is Benjamini–Hochberg across these six tests.

| Outcome | Tunnel alone (95%) | Real minus placebo (95%) | q, alone | q, difference |
|---|---|---|---|---|
| H5: chase, points | −2.43 (−2.64 to −2.21) [−2.53] | 0.00 (−0.26 to +0.26) [−0.06] | < 0.001 | 0.995 |
| H6: called strike in the zone, points | +0.30 (+0.02 to +0.57) [+0.53] | −1.06 (−1.43 to −0.69) [−0.71] | 0.051 | < 0.001 |
| H7: run value, runs per 100 pitches | −0.18 (−0.25 to −0.11) [−0.18] | −0.02 (−0.12 to +0.09) [+0.06] | < 0.001 | 0.925 |

- **Chase and run value are the trap.** Taken alone, tunnel separation looks like one of the strongest numbers in the study. The placebo matches it almost exactly (chase: real −2.19, placebo −2.20). A pitch far from where that pitcher's other pitch usually travels is a pitch far from the zone, and hitters don't chase those. The hitter's memory of the last pitch has nothing to do with it.
- **Takes in the zone pass the planned test.** In the same model the placebo's coefficient is +1.28 and the real partner's is +0.22: against what the pitch's own path predicts, being close to the path the hitter just saw goes with more called strikes.
- **Why I hold it loosely.**
  - The placebo's coefficient is large, which means my location controls leave something out for this outcome, and what they leave out need not fall equally on the real and placebo partners. A pitcher working one side of the plate to one hitter puts both of his pitches there; the placebo pitch comes from another hitter's plate appearance.
  - With the previous pitch's location also held, a check I added after the run, the difference shrinks to −0.71 in 2026 (−1.13 to −0.29) and −0.35 in 2024–25 (−0.63 to −0.07). It is still there, at half to two thirds the size.
  - It does not show up in runs. If frozen hitters were worth much, H7's difference would not be −0.02.
- **Whiffs don't have that problem.** The placebo's coefficient on whiffs is −0.04, so there is little left over for the real partner to pick up by accident.

## 4. Throwing the same pitch twice

The plan lists this as described, not tested. The real-against-placebo row is a check I added after the 2026 run.

| Whiff, same pitch type twice in a row | 2024–25 (95%) | 2026 (95%) | Pooled (95%) |
|---|---|---|---|
| Tunnel separation | +0.17 (−0.06 to +0.41) | +0.51 (+0.20 to +0.83) | +0.30 (+0.11 to +0.49) |
| Real minus placebo | +0.35 (+0.05 to +0.65) | +0.66 (+0.24 to +1.07) | +0.45 (+0.21 to +0.69) |

Swings: 198,249 in 2024–25, 92,738 in 2026.

- **The sign flips.** When the pitch is the same, a second one on the same path gets fewer whiffs, and one moved 5.5 in. off that path gets about a third to half a point more.
- **It fits what I found before.** My [pitch familiarity study](2026-league-pitch-familiarity.md) found a pitch type loses whiffs the more of it a hitter has seen that day. This is the same effect at the scale of one pitch: he has just seen it, on that path.
- **It is also why "every pair" shows nothing.** On all pairs together the difference from the placebo is −0.01 (−0.25 to +0.22) in 2026: a small gain from matching paths on different pitches and a loss from matching them on the same pitch cancel.

## 5. Is it a skill, and does it pay across pitchers?

**Repeatability.** For each pitcher, season and pair of different pitch types with 100 or more pairs (2,018 rows, 437 pitchers, median 133 pairs), I compare his average tunnel separation in odd-numbered and even-numbered games.

| | Split-half r | Full sample |
|---|---|---|
| Average tunnel separation | 0.70 | 0.82 |
| With the pair's league average taken out | 0.61 | 0.76 |

- **It is a real trait with a narrow range.** Inside a pair, pitchers' averages have an SD of 1.05 in.
- **What that is worth:** 1.05 in. is 0.19 of a pitch-level SD. At the pooled and 2026 estimates of 0.22 and 0.33 points per SD, a pitcher one SD tighter than his peers gains 0.04 to 0.06 whiff points on the second pitch of that pair.

**Across pitchers.** For 1,935 pitcher-pair-seasons with 50 or more swings (431 pitchers, 159,563 swings), whiff points above the stuff model's expectation on the pair's average separations, with the league pair and season taken out, weighted by swings and clustered by pitcher.

| Model | Term | Whiff points over expected per inch (95%) | p |
|---|---|---|---|
| Tunnel only | Tunnel | +0.78 (+0.45 to +1.10) | < 0.001 |
| All three | Tunnel | +0.26 (−0.30 to +0.83) | 0.36 |
| All three | Plate | +0.37 (+0.08 to +0.65) | 0.012 |
| All three | Release | −0.04 (−0.32 to +0.25) | 0.80 |

- **The sign is the opposite of the tunneling pitch.** Pitchers whose pairs are farther apart beat their stuff, and it is the distance at the plate that carries it.
- **This is description.** The stuff model has no location in it, so a pitcher who commands two pitches to opposite edges beats it for that reason alone.

**The tightest pairs of 2026** (150 or more pairs; 220 pitcher-pairs qualify), to show what the number picks out. Not a grade.

| Pitcher | Pair | Pairs | Tunnel (in.) | Plate (in.) | Swings | Whiff% | Expected from stuff |
|---|---|---|---|---|---|---|---|
| Nick Martinez | SI > FC | 163 | 8.5 | 14.2 | 93 | 11.8 | 20.1 |
| Drew Rasmussen | FC > SI | 197 | 8.8 | 18.6 | 111 | 16.2 | 17.5 |
| Cam Schlittler | FF > SI | 154 | 8.8 | 15.0 | 89 | 13.5 | 16.2 |
| Cam Schlittler | FF > FC | 240 | 8.9 | 15.1 | 144 | 22.2 | 24.8 |
| Bryan Woo | SI > FF | 155 | 8.9 | 15.9 | 85 | 32.9 | 26.5 |

- **The tightest tunnels are fastball variants thrown to the same area.** Four of the five got fewer whiffs than their stuff predicts, on fewer than 150 swings each, which is no evidence either way.

## 6. The plan and where I left it

**Decision rule, as frozen** ([plan](2026-pitch-tunneling-plan.md), first commit `6b31fbf`; development results and amendments, `b140391`; both before 2026 was built):

| Leg | Needed on 2026 | Result |
|---|---|---|
| H1 | Negative, p < 0.05 | −0.33, p = 0.003: passed |
| H3 | Real minus placebo negative, p < 0.05 | −0.28, p = 0.06: borderline, not passed |
| Forecast | Real path better than the placebo path and, by amendment, better than the base | Better than the placebo; not better than the base: not passed |

That is the plan's middle verdict: the tunnel number tracks whiffs, and it is not shown to work through the previous pitch.

**Departures**
- **Amendments before 2026 was built** (in the plan file): the forecast leg must also beat the base model; H4 is read as the plan's stated weakness; a pooled estimate is reported as description.
- **Checks added after the 2026 run,** marked X1 to X4 in the saved output and labeled where they appear above: the path rebuilt from the release point (section 1); real against placebo with the previous location held, for whiffs (−0.34 in 2026, −0.67 to −0.02; −0.20 in 2024–25, −0.44 to +0.04) and for takes (section 3); real against placebo on repeated pitches (section 4); and what the path adds to the forecast beyond the previous location (section 2). None of them enters the decision rule.
- **A number in the plan was wrong.** I wrote that 0.3 whiff points is about a tenth of what one SD of expected whiff is worth. One SD is 8.6 points, so 0.3 is about one thirtieth. The threshold stays where I set it.
- **Rerun.** I rebuilt all three seasons once after the 2026 run to add the release-anchored path. Every planned row matched the first run to the last digit.

## What a club does with it
- **Player development:** don't redesign a pitch to tunnel. The gain I can measure from a full SD of tighter tunneling is a fifth to a third of a whiff point, and pitchers differ from each other by a fifth of an SD. Shape, velocity and command move whiffs by whole points ([pitch-design levers](2026-pitch-design-levers.md)).
- **Sequencing:** when a pitcher doubles up on a pitch, move it. The same pitch on the same path is the one case where a matching path costs whiffs in both periods.
- **Vendors and internal models:** ask for the placebo before buying a tunnel score. On chases and runs, a tunnel number with no placebo looks strong and is describing where the pitch was thrown.
- **Advance scouting:** nothing here supports a hitter-facing plan built on tunnels.

## Limits
- **Observational.** Pitchers choose where to throw the next pitch, and the lead test shows that choice follows what just happened. The placebo removes the pitch's own path; it can't remove a plan that is specific to one hitter.
- **Straight-line view.** Separation is measured in inches across the plane facing the hitter, not in the angle his eye sees, and not at each pitch's actual distance from him.
- **Constant acceleration.** Statcast's fit smooths the flight. The release check shows it is good to a twentieth of an inch in 2024–25 and an inch in 2026.
- **One commit time for everyone.** Hitters differ, and a slow bat commits earlier. I tested three times, all the same for every hitter.
- **Labels.** Statcast's pitch types decide what counts as a different pitch. A cutter labeled as a slider changes which sample a pair lands in.
- **Power.** One season detects a real-minus-placebo difference of 0.3 points per SD about half the time. A fourth season would settle H3.
- **No separate review yet.** This report has not had an independent review pass.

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
