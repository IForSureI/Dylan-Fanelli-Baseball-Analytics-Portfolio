<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Catcher framing](2026-catcher-framing.md) &nbsp;|&nbsp; [Draft analytics →](2026-mlb-draft-analytics.md)</sub>
<!-- /portfolio:header -->

# Randy Arozarena, frame by frame: is the 2026 power real?

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-reviewed-1d5c3f" alt="status: reviewed"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Pro%20personnel%20and%20hitting-6b6b6b" alt="for: Pro personnel and hitting"> <img src="https://img.shields.io/badge/method-video,%20frame%20by%20frame-b4532a" alt="method: video, frame by frame"> <img src="https://img.shields.io/badge/method-pose%20estimation-b4532a" alt="method: pose estimation"> <img src="https://img.shields.io/badge/method-bat%20tracking-b4532a" alt="method: bat tracking"> <img src="https://img.shields.io/badge/method-MLB.TV-b4532a" alt="method: MLB.TV"></p>

**At a glance**

- **The question:** Is Randy Arozarena's 2026 power real, and did his swing change?
- **The answer:** Not as power. The strikeout drop (26.9% to 21.6%) went with contact on two-strike chases (57% to 74%) and a shorter, slower swing, while hard-hit rate (q = .045) and bat speed fell, barrels and top-end exit velocity fell with them, and his .379 wOBA ran ahead of a .348 xwOBA. The league models put his 2027 ISO at .169-.188. I read 41 of his swings, mostly failures, twice frame by frame from broadcast video; sorted into late / fooled by spin or speed / on time but mis-hit, the 2026 failures were 3/7/11 of 21 (picked by group, so kinds, not frequencies; without the height band in the late rule it's 4/7/10, because swings 9 and 14 sit just outside the cut). On high fastballs his bat got 4.7 mph slower across all swings, 2.6 on competitive ones.
- **For a club:** Price the 2024-25 hitter, pitch him up (fastballs above 3 ft), and make the high fastball the development ask. The video names the move behind each number, and I state what the camera can't show.
<!-- /portfolio:glance -->

Dylan Fanelli. Updated Nov. 27-28, 2026 (first pass Nov. 27, second Nov. 28) with a second video study: 41 of his swings, mostly failures, read twice frame by frame (the first pass on MLB.TV's archived broadcasts for 40 of them, the second on Baseball Savant's per-pitch clips), and a pitch-by-pitch split of his 2025 and 2026 seasons. Data: Statcast pitch and bat-tracking data 2024-26 via Baseball Savant (pulled Nov. 23 and Nov. 27, 2026); MLB.TV archived game broadcasts; Baseball Savant's per-pitch video clips; MLB's highlight clips of all 73 of his 2024-26 home runs (MLB Stats API content feed, 1280x720 at 59.94 frames a second).

**The question:** Arozarena posted a 151 wRC+ in 2026 and is one of this winter's top free agents. My [prediction log](2027-prediction-log.md) says his 2027 wRC+ will be 130 or lower (call 6, 0.70), and my [market board](2027-market-board.md) has him at $33.0M a year against MLB Trade Rumors' $25.0M. Did something change that a club should pay for?

**The answer: he traded damage for contact, and the results ran ahead of the contact.**
- **The strikeouts went away with two strikes.** His strikeout rate fell from 26.9% to 21.6%. Once an at-bat reached two strikes, it ended in a strikeout 36.7% of the time in 2026 against 46.8% in 2025. He chased more with two strikes (33.6% to 44.8%) but made contact on 74.4% of those chases, up from 57.1%. Both changes clear the noise after correcting for the 17 tests in this report.
- **The swing that made that contact was shorter, slower and met the ball deeper.** Across all his swings, bat speed fell 1.5 mph and the contact point moved 2.3 inches closer to his body. With two strikes his bat speed held about the same relative to his other swings: 1.6 mph slower, against 2.4 mph in 2025. Swing length is the exception: the two-strike swing's length gap widened slightly, from 0.11 to 0.16 ft. So the contact gain went with his whole swing getting shorter, not a separate two-strike swing, and chase contact rose in all counts too (56.2% to 68.4%), not only with two strikes. On video, the first read saw a two-strike adjustment on 2 of the 17 two-strike swings where the stride was visible, and the second read on none of them.
- **The contact got weaker.** Hard-hit rate fell from 50.7% to 43.5% (q = .045, just inside the line). Barrels fell from 11.5% to 8.1% of batted balls and 90th-percentile exit velocity from 106.7 to 104.4 mph; I didn't test those two. Popups were cut in half (9.1% to 4.4%), which is the one damage-side gain.
- **The biggest drop is on the high fastball.** On fastballs above 3 feet, his bat speed fell from 69.1 to 64.4 mph, he met them 3 inches deeper, and the balls he put in play left at 8.6° against 25.6°. Half went on the ground. On video the misses are mixed: late, under the ball, or on top of it and rolled over. On competitive swings only (Savant's rule: dropping his slowest tenth), the drop is 70.9 to 68.3 mph, and it's the same before two strikes as with two.
- **The 2026 line ran ahead of its contact.** His wOBA was .379 against an expected .348 (Savant's leaderboard; see the note under the percentile table on other sources). On contact, he got .060 more than expected, about 70% of it on line drives and fly balls, with below-median sprint speed. That gap does not usually repeat.
- **Projection:** the league model chosen on training data alone puts his 2027 ISO at **.169 to .180**, depending on which seasons it's fit on. The model that did best on the test pairs (ISO plus 90th-percentile exit velocity) puts it at .188. Together that's **.169 to .188**, about a 19-35% chance he matches .203.
- **The video:** from the center-field camera, I found no change in his home-run swing's timing or sequence larger than the camera and sample can detect. That limit is about 80 ms at foot down, five frames, on 20 home-run swings, so the video rules out a large change in his home-run swing's foot-down timing. It can't confirm a small one, and it says nothing about his other swings. I read the 41-swing sample twice frame by frame, in two separate passes. Sorted into late / fooled by spin or speed / on time but mis-hit, the 2026 failures were 3/7/11 of 21, and 0/3/3 of 6 in 2025 (picked by group, so kinds, not frequencies). "Late" there is set by Statcast's contact point, on the 22 fastball swings that have one; swing 13, a 2026 miss with no bat-tracking record, is on time by both reads, by eye. Without the height band in the late rule the tallies are 4/7/10 and 1/3/2: swings 9 and 14 sit just outside the band's cut (28th and 31st percentile).

So 2026 reads as a better contact hitter with less damage per swing, whose results beat his contact. Fewer strikeouts are worth something, but they don't make him a .200-ISO hitter. That supports call 6. A club paying for his 2026 line is paying for an ISO and a wOBA his inputs don't back, which is a reason to bid below my board's market forecast, not at it.

![His home-run swings measured frame by frame, 2024-25 against 2026](figures/2026-arozarena-swing.png)

## How to read these numbers

Every number in this report is one of five kinds. Here is what each measures and why I use it.

**Results: what happened**
- **ISO (isolated power):** slugging minus batting average, so extra bases per at-bat. A single adds nothing; a double adds 1, a home run 3. It's the cleanest single number for power, but it divides by all at-bats, so a hitter who strikes out less gets more chances to add extra bases without hitting the ball any harder. That's the trap this report is about.
- **wOBA (weighted on-base average):** one number for a hitter's offense, with each outcome (walk, single, double, home run) weighted by how many runs it's worth. It reads on the on-base scale: league average is usually around .310 to .320.
- **xwOBA (expected wOBA):** the wOBA a hitter "should" have had from how hard and at what angle he hit each ball (exit velocity and launch angle, plus sprint speed on weakly hit balls), with his real strikeouts and walks. When wOBA runs far above xwOBA, defense, parks, placement or luck helped, and most of that gap doesn't carry into the next season.
- **wRC+ (weighted runs created plus):** runs created per plate appearance, adjusted for park and league, with 100 as league average. His 151 means 51% better than average.

**Contact quality: how hard and at what angle**
- **Exit velocity (EV):** the ball's speed off the bat. **EV90** is the 90th percentile of his batted balls: his top-end contact, steadier than his single hardest ball and one of the best public predictors of next season's power.
- **Hard-hit rate:** the share of batted balls at 95 mph or more.
- **Barrel:** a ball hit at 98 mph or more inside a launch-angle window that widens as exit velocity rises (26-30° at 98 mph). The window is set so barrels have historically hit at least .500 and slugged at least 1.500. Barrel rate is per batted ball.
- **Launch angle (LA):** the vertical angle off the bat. Below 10° is mostly ground balls, 10-25° line drives, 25-50° fly balls, above 50° popups.

**Bat tracking: the swing itself** (Statcast, from 2024; measured on every swing, hit or miss)
- **Bat speed:** how fast the sweet spot of the bat (about 6 inches from the end) is moving at contact, or where contact would have been on a miss. Season averages use "competitive" swings: his fastest 90%, plus any swing of 60+ mph that still hit the ball 90+ mph, so checked and defensive swings don't drag it down.
- **Swing length:** how far, in feet, the end of the bat travels from the start of the swing to contact. Shorter swings get to the ball faster and usually make more contact, at the cost of bat speed.
- **Attack angle:** the angle of the bat's path at contact, up or down. Positive is uphill. Pitches come in on a downward angle, and a bat path 5-20° uphill (Savant's "ideal" range) matches it closely enough to lift the ball.
- **Contact point:** how far in front of his body, in inches, the bat meets the ball. On a miss, it's Statcast's estimate of where bat and ball would have met from the bat's path. A smaller number means he lets the ball travel deeper. Deeper contact buys time to read the pitch and costs the leverage that drives the ball; at the very deep end, on a fastball he misses, it means he was late.
- **Squared-up and blast:** a swing is squared up when it gets at least 80% of the exit velocity that bat speed and pitch speed allow. A blast combines the two: squared-up percentage times 100, plus bat speed, adds to 164 or more. Squared-up is contact quality from the bat's side; blast adds power.

**Decisions: when he swings**
- **Zone:** the strike zone Statcast sets for him on each pitch, from his stance. **Chase rate** is swings at pitches outside it divided by pitches outside it. **Zone contact** and **chase contact** are the shares of those swings that touched the ball. **Whiff rate** is misses per swing.
- **Run value:** the change in the inning's expected runs on each pitch, from the hitter's side. Adding it up by location and by swing or take shows where his decisions gained or cost runs. Savant's **attack regions** split locations by distance from the zone's center: heart (the middle two-thirds), shadow (the edges, just in and just out), chase, and waste. I compute them from each pitch's location and his own zone height.

**Evidence: is a change real?**
- **Percentile:** his rank among the hitters on that season's leaderboard, where 90th means better than 90% of them.
- **p and q:** p is the chance of a difference at least this big if nothing had changed. I ran 17 season-over-season tests here, so I use q, the Benjamini-Hochberg corrected version, which keeps the expected share of false findings among the ones I call real under 5%. I say a change clears the noise only when q is below 0.05. The 17 tests: strikeout rate (q = .031); chase rate (q = .003); two-strike chase rate (q = <.001); contact on two-strike chases (q = <.001); contact on two-strike pitches in the zone (q = .46); strikeout rate once at two strikes (q = .008); ground-ball rate (q = .10); popup rate (q = .011); hard-hit rate (q = .045); share of hard-hit balls on the ground (q = .46); high-fastball whiff rate (q = .39); high-fastball bat speed (q = <.001); high-fastball contact point (q = .006); high-fastball launch angle (q = .016); whiffs on soft stuff low and away (q = .029); bat speed, all swings (q = <.001); contact point, all swings (q = <.001). The other p-values in the report (the up-and-in zone and the home-run swing measures) are not part of that correction and are labelled uncorrected.
- **Intervals:** every rate's 95% Wilson interval is saved with the outputs in `arozarena_approach.json`.

## The season in percentiles

Savant's own figures and percentiles, among the hitters on the leaderboards I pulled on Nov. 27, 2026 (461 to 465 a season on the custom leaderboard, 262 to 268 on bat tracking; both pools are larger than the batting-title qualifiers). The pull is saved as `reports/outputs/arozarena_savant_leaderboards.json`. Savant's rates can differ by a tenth from my pitch-level counts elsewhere in the report. Higher percentile is better for each row.

One note on wOBA. Savant's custom leaderboard has him at .332 in 2025 and .379 in 2026, and that's what this report uses. My [prediction log](2027-prediction-log.md)'s call 6 quotes .340 and .384 from the pitch-level data it was built on in October. I can't reproduce those from the files I have now (the check is saved in `arozarena_review_checks.json`), so they come from a different pull. Either way his 2026 wOBA ran 31 to 36 points over the .348 xwOBA, so the conclusion doesn't depend on which one you use.

| | 2025 | Percentile | 2026 | Percentile |
|---|---|---|---|---|
| wOBA | .332 | 72nd | .379 | 97th |
| xwOBA | .327 | 70th | .348 | 89th |
| Hard-hit rate | 50.6% | 92nd | 43.5% | 74th |
| Barrel rate | 11.5% | 76th | 8.1% | 57th |
| Exit velocity, best half of his batted balls (EV50) | 102.5 | 80th | 100.6 | 67th |
| Bat speed, competitive swings | 72.3 | 57th | 70.9 | 31st |
| Squared-up per swing | 25.5% | 48th | 26.1% | 60th |
| Blast per swing | 13.4% | 73rd | 11.1% | 55th |

The pattern is the whole report in eight rows: his wOBA climbed into the top 3% and his xwOBA to the 89th percentile, both helped by fewer strikeouts (26.9% to 21.6%) and slightly more walks (9.0% to 10.1%, Savant's custom leaderboard, saved in `arozarena_savant_leaderboards.json`), while every measure of how hard he swings and hits the ball fell 13 to 26 points. The one swing input that rose, squared-up rate, is a contact measure.

## Where the strikeouts went

All rates from his Statcast pitches, regular season. "Clears the noise" means q below 0.05 across the 17 tests.

| | 2025 | 2026 | Change | q | |
|---|---|---|---|---|---|
| Strikeout rate | 26.9% | 21.6% | -5.3 | .031 | clears the noise |
| Plate appearances reaching two strikes | 57.5% | 59.0% | +1.5 | | not tested; about the same |
| Strikeout rate once at two strikes | 46.8% | 36.7% | -10.1 | .008 | clears the noise |
| Two-strike chase rate | 33.6% | 44.8% | +11.2 | <.001 | clears the noise |
| Contact on two-strike chases | 57.1% | 74.4% | +17.3 | <.001 | clears the noise |
| Contact on two-strike pitches in the zone | 78.7% | 81.0% | +2.3 | .46 | within the noise |
| Chase rate, all counts | 25.1% | 30.5% | +5.4 | .003 | clears the noise |
| Whiffs on breaking and offspeed pitches low and away | 44.4% | 34.0% | -10.4 | .029 | clears the noise |

- **His plate appearances reached two strikes just as often.** The gain is all in what happened next.
- **The key number is contact on chases.** He swung at more bad pitches with two strikes, not fewer, and still struck out less, because he touched 74% of them. In-zone contact barely moved.
- **The contact was not damage.** His two-strike balls in play had an expected wOBA of .347 (.354 in 2025), and chased two-strike balls in play .350. His two-strike balls in play were a little weaker than his contact overall (39.9% hard-hit against 43.5%, 89.7 mph average against 90.8), while the chased ones got harder (31.9% hard-hit in 2025, 40.8% in 2026). He was fouling pitches off and putting them in play without giving up much, which is what a hitter protecting with two strikes should do. It just doesn't add power.
- **Run value on his swings improved.** His swings at chase pitches cost 15.1 runs in 2025 and 6.3 in 2026; his swings in the heart gained 1.7 and 10.4. All his swings together went from -19.7 runs to +0.8. Part of the heart gain is the contact luck in "The results ran ahead of the contact" below.

## The swing behind the contact: shorter, slower, deeper

Statcast bat tracking, all tracked swings.

| | 2025 | 2026 | Change | q |
|---|---|---|---|---|
| Bat speed, all swings | 70.1 mph | 68.6 mph | -1.5 | <.001 |
| Bat speed, competitive swings (Savant) | 72.3 mph | 70.9 mph | -1.4 | |
| Swing length, competitive swings (Savant) | 7.44 ft | 7.21 ft | -0.23 | |
| Contact point, all swings | 30.8 in | 28.5 in | -2.3 | <.001 |
| Attack angle, competitive swings (Savant) | 8.7° | 7.9° | -0.8 | |
| Two-strike swing against his other swings, bat speed | 68.7 vs. 71.1 | 67.7 vs. 69.3 | | |
| Two-strike swing against his other swings, length | 7.33 vs. 7.44 ft | 7.02 vs. 7.18 ft | | |

- **On average his swing got a little shorter and slower, and met the ball 2 inches deeper.** That's the profile of a hitter letting the ball travel, and it fits the contact gain.
- **He did not build a separate two-strike swing.** In 2026 his two-strike swing was 1.6 mph slower than his others; in 2025 it was 2.4 mph slower. The video agrees: of 18 two-strike swings from 2026, the camera was too far to see his stride on one (swing 3; the foot-down frame also wasn't caught on swing 11), and on the other 17 the first read saw the same crouch and toe-tap as in his hitter's counts on 15. It saw two exceptions: on swing 2 (a 2-2 cutter from Aaron Civale) he barely strides, and on swing 26 (a 2-2 cutter from Mason Fluharty) the stride is smaller and later. The second read saw nothing different on either ("nothing visible differs for the 2-2 count" on swing 2, the "same small step as his non-2-strike swings" on 26), so it's 0 to 2 of 17.
- **What it costs:** the swing is now in the 31st percentile for bat speed, and the hard-hit and barrel rates fell with it.

## The holes: high fastballs, and a lead up and in

![Whiff per swing and expected wOBA on contact by Statcast zone, 2025 and 2026](figures/2026-arozarena-holes.png)

**The high fastball** (four-seamers, sinkers and cutters above 3.0 ft):

| | 2025 | 2026 | Change | q |
|---|---|---|---|---|
| Swings | 166 | 158 | | |
| Whiff per swing | 38.0% | 32.9% | -5.1 | .39 |
| Bat speed, all tracked swings | 69.1 mph | 64.4 mph | -4.7 | <.001 |
| Bat speed, competitive swings | 70.9 mph (143) | 68.3 mph (120) | -2.6 | |
| Bat speed before two strikes, with two strikes | 69.5, 68.7 mph | 64.3, 64.4 mph | | |
| Contact point | 23.9 in | 20.7 in | -3.2 | .006 |
| Launch angle on balls in play | 25.6° (43 balls) | 8.6° (38 balls) | -17.0 | .016 |
| Ground-ball share on balls in play | 18.6% | 50.0% | +31.4 | |
| Expected wOBA on contact | .555 | .354 | -.201 | |

- **He misses them a little less, and hurts them far less.** The high fastball was one of his best pitches to hit in 2025: .555 expected wOBA on contact against .395 on all his batted balls (only one zone cell, the top-away corner on every pitch type, was higher, at .597). In 2026 it was .354, below his .388 overall. In 2026 he swung 4.7 mph slower at it, met it 3 inches deeper, and put half of them on the ground. Part of the 4.7 is more slow, defensive swings: on competitive swings (his fastest 90% that season, plus any 60+ mph swing hit 90+ mph, Savant's rule) the drop is 2.6 mph. It isn't a two-strike effect: before two strikes he went from 69.5 to 64.3, with two strikes from 68.7 to 64.4. The competitive and count splits aren't among the 17 tests.
- **On video, the misses are mixed, and the change is speed and depth, not a steeper path.** Of the eight 2026 high-fastball failures I reviewed (swings 9-13, 24, 26, 27; the home run off Ragans, swing 34, is a ninth high fastball, a comparison swing; I picked them as "up" by eye, and two sit just under 3.0 ft, 12 and 24), two were late by Statcast's contact point (11 and 12), three swung through on time (9 and 10 by contact point; 13 by eye, since it has no bat-tracking record), and three were on time but mis-hit (24 and 27 on top of the ball: a 91 mph four-seamer from Jacob Lopez for a 103 mph double-play grounder, and a 95 from Jack Kochanowicz for a -54° roller; 26 a soft flare off a cutter in). Bat tracking doesn't show those two coming down steeper: they were +9.8° and +10.9°, about the same as his 2026 home run off Cole Ragans on a 95.6 mph fastball up (swing 34, +11.5°), and his attack angle on all high fastballs moved only from 8.6° to 7.4°. What the tracking does show is a bat 4.7 mph slower meeting the ball 3 inches deeper. The 2025 version of the pitch, swing 37 (a 92.6 four-seamer from Brandon Walter), went for a 110.5 mph home run.
- **Up and in looks worse, but the sample is thin.** Zone 1 (the top of the zone, inside, all pitch types) went from 40% whiffs to 49% on 65 and 53 swings (p = .32 uncorrected, not significant), and expected wOBA on contact from .412 to .228 on only 11 and 8 balls in play. Above the zone inside (zone 11) rests on 7 and 5. I treat up and in as a lead to watch, not a finding.

One caution on all of these location splits. I chose the high fastball and soft stuff low and away as the standard ways clubs attack a hitter like him, but I computed them in the same pass as the zone map, so I can't show they were fixed before I saw it. Treat them as post hoc: their tests are inside the 17-test correction, but choosing where to look after seeing the map isn't something the correction covers.

**Soft stuff low and away** (breaking balls and offspeed in zones 9 and 14) moved the other way: whiffs fell from 44.4% to 34.0% and expected wOBA on contact rose from .226 to .331, though 57.5% of those balls in play were still on the ground. It fits the two-strike contact gain, but I didn't split two-strike contact by location, so I can't say how much of that gain came from here.

**Breaking balls he puts in play** (these three are elsewhere, not low and away) show how hard ground balls happen: on swing 25 (a Seth Lugo slider away, at mid-zone height) the first read has his front hip and shoulder opening early and the barrel coming over the top of the ball; the second sees the barrel angled down through it, consistent with a roll-over, and the result is a 97 mph double-play grounder at -13°. Swing 23 (a slider at the knees, middle, from Lucas Erceg) is different: the first read had a roll-over, but on the low first-base replay the path is level and he finishes high with both hands, so the 101.5 mph ground ball at -6° is a ball caught just above center, not a roll-over. Swing 28 (a back-foot slider, down and in off the plate, from the left-hander Brock Burke) is a different failure: he's fooled, bends over the plate and drops the barrel to the pitch on a steep uppercut (21.9° attack angle), catching the top of it for a 38 mph roller at -40°. On low breaking balls over the middle, swing 35 (Jacob Webb, a walk-off home run) and swing 41 (Jacob Misiorowski's curveball in 2025, a 104.9 mph double) stay through the ball without the roll.

## The results ran ahead of the contact

| Batted-ball type | 2025 count | wOBA vs. expected | 2026 count | wOBA vs. expected |
|---|---|---|---|---|
| Line drives | 91 | .653 vs. .654 | 101 | .726 vs. .613 |
| Fly balls | 115 | .537 vs. .527 | 102 | .582 vs. .511 |
| Ground balls | 182 | .309 vs. .260 | 209 | .285 vs. .251 |
| Popups | 39 | .000 vs. .031 | 19 | .047 vs. .048 |
| All batted balls | 427 | .416 vs. .395 | 431 | .448 vs. .388 |

- **The gap is on balls in the air.** His line drives returned .113 more than their exit velocity and angle predict, and his fly balls .071 more. In 2025 those were dead even.
- **Speed doesn't explain it.** His 2026 sprint speed was 27.1 ft/s, below the median (27.5) of the 567 players on Savant's sprint-speed leaderboard, and speed mainly helps on ground balls, where his gap shrank.
- **For a projection:** for most hitters the gap between wOBA and xwOBA carries little from one season to the next, so his 2027 baseline should start from the .348 xwOBA, not the .379 wOBA.

## The league question: does bat tracking predict power?

Before reading one hitter's bat speed, I checked what bat speed is worth for anyone.
- **The sample:** every hitter with 300+ PA and 150+ competitive swings in one season and 300+ PA the next.
- **The test:** I fit on 2024 to 2025 (199 hitters) and scored on 2025 to 2026 (194 hitters), pairs the fit never saw.
- **Choosing the batted-ball model:** by 5-fold cross-validation on the training pairs alone. It picks **ISO + barrel rate**.

| Model for next season's ISO | Cross-validated error, training pairs | Out-of-sample R² | Out-of-sample error |
|---|---|---|---|
| ISO alone | .0397 | 0.33 | .0389 |
| **ISO + barrel rate (chosen)** | **.0390** | **0.35** | **.0382** |
| ISO + 90th-percentile exit velocity | .0396 | 0.37 | .0375 |
| ISO + barrel rate + 90th-percentile exit velocity | .0392 | 0.35 | .0383 |
| Bat speed alone | | 0.29 | .0401 |
| Blast rate alone | | 0.27 | .0406 |

- **ISO + 90th-percentile exit velocity did best on the test pairs,** but it wasn't the training choice. I report both models and both projections below, so the choice of model can't be read as made to fit the answer.
- **Adding bat tracking to the chosen model:** bat speed and swing length help a little.
  - Bat speed cuts the error by .0002 (95% range .0001 to .0004).
  - Swing length cuts it by .0005 (.0001 to .0010).
  - That's about 1% of the error (0.6% for bat speed, 1.4% for swing length). Detectable, too small to change a decision.
  - Attack angle, squared-up rate and blast rate add nothing; their ranges include zero or point the wrong way.
- **Bat speed is among the steadiest numbers in the set.** It correlates 0.94 with itself year to year (swing length 0.95), against 0.61 for ISO and 0.91 for 90th-percentile exit velocity.
- **A drop in bat speed doesn't add a warning of its own.** On the 151 hitters with three straight qualifying seasons, a change in bat speed from 2024 to 2025 predicted -0.002 ISO per mph in 2026, 95% range -0.008 to +0.004. That's after controlling for 2025's ISO and exit velocity, and it isn't distinguishable from zero: no added signal.

So his lower bat speed matters for him through what it already did to his exit velocities and barrels, which the model counts, not as a separate red flag.

**For Arozarena:**

| | 2024 | 2025 | 2026 |
|---|---|---|---|
| ISO | .169 | .188 | .203 |
| Plate appearances, at-bats | 648, 549 | 709, 613 | 670, 572 |
| Extra bases | 93 | 115 | 116 |
| Strikeout rate | 26.1% | 26.9% | 21.6% |
| Extra bases per at-bat without a strikeout | .245 | .272 | .272 |
| Barrel rate (per batted ball) | 8.4% | 11.5% | 8.1% |
| 90th-percentile exit velocity | 105.1 | 106.7 | 104.4 |
| Bat speed, competitive swings | 72.7 | 72.3 | 70.9 |
| Swing length, competitive swings, from his pitches (ft; Savant's leaderboard has 7.44 for 2025) | 7.38 | 7.45 | 7.21 |
| Attack angle, competitive swings | 9.4° | 8.7° | 7.9° |

- **Damage per contact at-bat was flat.** Extra bases per at-bat that didn't end in a strikeout were .272 in both 2025 and 2026 (115 in 422, then 116 in 427). More at-bats reached contact, and ISO, which divides by all at-bats, rose.
- **His home runs were hit softer and higher:** median exit velocity 102.7 mph in 2026 against 106.5 in 2025 and 104.9 in 2024, and median launch angle 30° against 28° and 26.5°.

His 2027 ISO projection from the chosen model, three ways, and from the model that did best on the test pairs:

| Model and fit | 2027 ISO | Chance he matches .203 |
|---|---|---|
| ISO alone, fit on 2024 to 2025 pairs | .193 | 40% |
| ISO + barrel rate, fit on 2024 to 2025 pairs (scored out of sample) | .180 | 27% |
| ISO + barrel rate, both year pairs | .175 | 23% |
| ISO + barrel rate, 2025 to 2026 alone | .169 | 19% |
| ISO + 90th-percentile exit velocity, fit on 2024 to 2025 pairs | .188 | 35% |

All five use the same residual spread (.038, from the both-pairs fit). ISO alone is ordinary regression to the mean: on that alone a .203 hitter projects to .193. The drop from .193 to .169-.188 is what the decline in his contact inputs adds. The exit-velocity model sits higher than the barrel model because his 104.4 mph EV90 held up better than his barrel rate did. The four candidate models' cross-validated errors (.0390 to .0397) are effectively tied, so the choice among them is close; that's why I give the range. The honest range from the contact models is .169 to .188: below his .203 either way, by 15 to 34 points.

## What the video shows, part 1: 41 swings, read twice

The home-run study below only sees his best swings. To see the rest, I picked 41 swings from his 2025 and 2026 Statcast pitches and read each one twice: first on the archived MLB.TV broadcast of that game (40 of them), then on Baseball Savant's clip of the pitch.

**How I picked them:** 8 kinds of group chosen before watching, split by season into 12 groups, 8 of them failure groups (28 of the 41 swings; one, swing 4, turned out to be a two-strike double), and 4 comparison groups in the same pitch types and locations. 40 came from MLB.TV. For swing 39, the home feed was on a booth shot at the pitch and the road feed showed it only in a small inset, so I used Baseball Savant's clip of the pitch from the home broadcast, which is 30 frames a second.

| Group | 2025 | 2026 |
|---|---|---|
| Two-strike chases fouled off or put in play | | 5 |
| Two-strike whiffs | | 4 |
| Whiffs on 95+ mph fastballs up | 3 | 4 |
| Whiffs chasing low and away | 3 | 3 |
| Hard-hit ground balls | | 3 |
| Weak contact | | 3 |
| Hard air contact (comparison) | 3 | 4 |
| Home runs (comparison) | 3 | 3 |

**How I read them:**
1. **Finding the pitch:** I found each one on the broadcast by the scoreboard (inning, outs, count, pitch speed), never by a fixed time offset, and checked it against Statcast's pitch type and speed.
2. **Frames:** I stepped through each swing frame by frame from the center-field camera, at 1/60 s on 39 swings (swing 10's legs at 1/40 s), and at 1/30 s on swing 2 and on swing 39's 30 fps clip, and logged three times: the pitcher's release, his front foot down, and contact (or where the barrel crosses the plate on a miss).
3. **Second angles:** 5 swings had a replay from another camera (low at plate level, low first-base side, or tight center field): swings 5, 23, 33, 34 and 35.
4. **What I wrote down:** load and stride, when the front shoulder opens, the bat path to the pitch, the head, and whether he was late, fooled, or on time.
5. **Checks:** where release-to-crossing time came out shorter than the pitch's speed allows (swings 17, 19 and 21: two far-camera views and one where the left-hander's arm was hidden), I flag the release time as a few frames late and don't use those for timing.
6. **A second read of all 41:** I read every swing twice, in two separate passes; the second pass was done without the first pass's notes or calls. It used every frame of Baseball Savant's clip of each pitch (60 fps; 30 fps for swing 39), from the pitcher's first move to the finish (92 to 140 frames a swing, cropped to the hitter, with close-ups of the front foot and of contact), plus the broadcast replays. Both passes knew each pitch's type, speed, location and result; neither saw the contact point, which I added afterward.
7. **Agreement and how I settled the rest:** the two reads put 32 of the 41 swings in the same category (78%; Cohen's kappa 0.70, where 1 is perfect agreement and 0 is chance). For the 9 that differed I went back to both sets of frames. On fastballs, "late" is not a video call: it's set by Statcast's contact point on the 22 fastball swings that have one, including the ones where both reads agreed, because a center-field camera can't see depth. Two fastballs have no bat-tracking record: swing 13, a 2026 miss, which both reads called on time, so it stays on time by eye, and swing 37, a home run. The rule: a failed fastball swing in the deepest quarter of his fastball swings at the same height is late, otherwise it isn't. "Same height" means his 2025-26 swings at four-seamers, sinkers and cutters above 3.0 ft (305 swings; deepest quarter deeper than 16.3 inches) or at or below it (998; deeper than 19.7 inches), both seasons pooled. I rank by height because he meets every high pitch deeper; without the band (all 1,303 fastball swings in one pool, deeper than 18.9 inches) the rule also calls swings 9 and 14 late, and ranking each season only against itself gives that same unbanded answer. All three late calls (6, 11, 12) are misses, so their contact point is Statcast's projection from the bat's path. The rule overturned both reads twice: on swing 9 (Devin Williams, 2026) and swing 15 (Cade Horton, 2025) both reads called it late, and their contact points sit in the 28th and 56th percentiles of their band, so they count as on time and missed. Swing 30, a 101.5 mph liner at 17° in the 22nd percentile of its band, is a good swing, so the rule doesn't apply to it. Deeper on average is not the same thing as late: the 2.3-inch shift across his season is a hitter letting the ball travel; the deepest quarter on a fastball he misses is a swing that didn't get there. On breaking balls and offspeed pitches (changeups and splitters), the percentile in the table ranks him against his 1,119 swings at those pitches in 2025-26, pooled, and isn't used for any call. A swing either read called fooled on a breaking ball or changeup stays fooled; a hard ball in the air (95+ mph, 8-32°) is a good swing; everything else is on time but mis-hit or on the wrong path. Each swing's two reads, contact-point percentile and final call are in `reports/outputs/arozarena_video_sample.json`; the contact-point references, the height-band, unbanded and per-season versions of the rule, and the agreement counts are in `arozarena_review_checks.json`, made by `scripts/arozarena_review_checks.py`.

**What the failures look like:**

| Read | 2025 failures (6) | 2026 failures (21) |
|---|---|---|
| Late on a fastball, by Statcast's contact point | 0 | 3 |
| Fooled by spin or speed, reaching or lunging | 3 | 7 |
| On time, but mis-hit or on the wrong bat path (on top, under, rolled over) | 3 | 11 |

- **The 2025 failure groups were whiffs only.** I didn't sample 2025 ground balls or weak contact, so 2025's small last row is partly the design. Five of the eleven 2026 mis-hit or wrong-path swings (23 to 27) are balls in play, three are two-strike fouls (1 to 3), and three are high-fastball whiffs (9, 10 and 13).
- **The fooled swings look the same in both years:** a lean over the plate, front knee giving, barrel above, beyond or under a pitch breaking away (swings 17-22).
- **Timing on high heat: the camera can't settle it, the contact point can.** The two reads disagreed most on fastball timing. On the 22 fastball swings with a contact point, the first read's late-or-not call matched the rule on 17 (77%) and the second on 18 (82%); on the 12 of those he missed or mis-hit, 7 and 8. None of the three 2025 whiffs on 95+ mph fastballs up (14 and 16 above 3.0 ft, 15 at 2.81 ft) was late by contact point: 14 sits in the 31st percentile of its band, just outside the deepest quarter, and 15 (overturned, above) and 16 were on time and missed. Across all 305 tracked high-fastball swings, he met them 3 inches deeper in 2026. At 95 mph, 3 inches is about 2 ms of ball flight, about a ninth of one broadcast frame, which is why the camera can't decide these and the contact point does.
- **Foot down to contact: the reads don't agree, so I make no claim.** On his good swings the first read had a median of 133 ms in 2025 and 167 ms in 2026. The second read's times can't be used: on swings 10, 12, 14 and 15 it put foot down 467 to 683 ms before contact (433 on swing 11), against the first read's 151 to 267 ms, because it timed an early foot plant before the pitch was released. I use only the first read's timings, and with this few swings a two-frame gap isn't a finding.

<details>
<summary>All 41 swings, with both reads, the contact point and the clip</summary>

| # | Date | Pitcher | Pitch, mph | Count | Result | Bat speed, length, attack angle | Contact point percentile, deeper = lower (fastballs: all his fastball swings / same height band) | Two reads | Final read | Clip |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-03-30 | Ryan Weathers | CH 86.4 | 2-2 | foul | 72.2 mph, 7.6 ft, 18° | 69th | differed | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=7e2e8b23-d4b3-342e-befe-384dbfea95a6) |
| 2 | 2026-04-22 | Aaron Civale | FC 90.2 | 2-2 | foul | 69.7 mph, 7.3 ft, 7.7° | 39th / 35th | same | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=acbd0f84-b4ea-3e24-9c00-aa641616529d) |
| 3 | 2026-07-25 | Nathan Eovaldi | FS 89.7 | 1-2 | foul | 83.5 mph, 7.7 ft, 14.5° | 38th | differed | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=cc19ed02-9925-3dff-8e9b-b9fc7397591c) |
| 4 | 2026-06-26 | Joey Cantillo | FF 92.4 | 2-2 | double, 101.8 mph at 19° | 67.9 mph, 7.8 ft, 6.4° | 56th / 52nd | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=e8c7c684-936e-36b0-852a-073dbe6f5123) |
| 5 | 2026-06-23 | Mitch Keller | ST 81.8 | 0-2 | foul | 66.9 mph, 7.7 ft, 11.9° | 66th | same | fooled by spin or speed (second angle) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=d2f179c2-1701-34b2-8ff4-59c0d630bebd) |
| 6 | 2026-04-20 | J.T. Ginn | FF 94.1 | 2-2 | strikeout | 73.1 mph, 6.9 ft, -0.9° | 16th / 14th | same | late | [video](https://baseballsavant.mlb.com/sporty-videos?playId=e0ebb54b-8a5c-36ee-ae32-b431c1244a25) |
| 7 | 2026-08-13 | Yerry De los Santos | SL 87.6 | 2-2 | strikeout | 70.7 mph, 8.5 ft, 17.2° | 97th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=b4bfe430-9296-3553-bed0-9c32461f293b) |
| 8 | 2026-06-28 | Gavin Williams | ST 89.4 | 2-2 | strikeout | 59.5 mph, 6.6 ft, -3.6° | 4th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=a877b721-bb05-313d-93a7-dbd8aa557e5c) |
| 9 | 2026-06-01 | Devin Williams | FF 92.9 | 1-2 | strikeout | 67.7 mph, 5.8 ft, 2° | 19th / 28th | same (both late) | on time, mis-hit or wrong path (late overturned by contact point) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=b0086680-bd49-3b71-a5ef-405aed7cdb67) |
| 10 | 2026-08-04 | Troy Melton | FF 97.1 | 1-0 | swinging strike | 78 mph, 7.2 ft, 14° | 80th / 89th | same | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=cf89f19a-04f1-3cb4-89ad-b8f5804d635e) |
| 11 | 2026-07-17 | Caleb Kilian | FF 96.9 | 3-2 | strikeout | 69 mph, 6.5 ft, -2° | 13th / 16th | differed | late | [video](https://baseballsavant.mlb.com/sporty-videos?playId=984869ce-7c77-3665-8ba9-c2bab15f9e06) |
| 12 | 2026-04-06 | Jacob deGrom | FF 95.6 | 0-0 | swinging strike | 63.6 mph, 5.5 ft, -7.7° | 3rd / 3rd | same | late | [video](https://baseballsavant.mlb.com/sporty-videos?playId=771e9d77-ab37-30d9-96e9-132ea135159a) |
| 13 | 2026-04-12 | Christian Roa | SI 96.7 | 0-0 | swinging strike |  |  | same | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=48f24d3d-5986-36f9-8b6f-d69c00aaacc4) |
| 14 | 2025-07-31 | Kumar Rocker | SI 96.2 | 0-0 | swinging strike | 70 mph, 6.6 ft, 6.4° | 23rd / 31st | differed | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=added70e-50d9-30c8-b4df-6fd607807e68) |
| 15 | 2025-06-21 | Cade Horton | FF 96.4 | 2-1 | swinging strike | 75.4 mph, 7 ft, 4.5° | 59th / 56th | same (both late) | on time, mis-hit or wrong path (late overturned by contact point) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=85f86986-60c1-3499-a225-d490664ac458) |
| 16 | 2025-04-04 | Lou Trivino III | FF 96.5 | 1-2 | strikeout | 76.9 mph, 7.4 ft, 12.5° | 63rd / 76th | differed | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=3d2877f0-0ae0-3b93-b3c8-231ed6767603) |
| 17 | 2026-06-12 | Zack Littell | SL 88.2 | 0-0 | swinging strike | 77.7 mph, 8.2 ft, 16.3° | 75th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=cd87806a-446d-312c-bf25-a5aaedf89765) |
| 18 | 2026-08-08 | Casey Legumina | ST 81.2 | 2-2 | strikeout | 68.5 mph, 8.3 ft, 17° | 66th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=50cee719-34cc-31df-8a4c-06c3e63d614d) |
| 19 | 2026-04-07 | Nathan Eovaldi | FS 88.5 | 0-2 | strikeout | 67.1 mph, 6.7 ft, -3.1° | 7th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=1ede8ba3-2a31-3bbd-a7e3-7587d96c7f8d) |
| 20 | 2025-04-20 | Easton Lucas | CH 87.6 | 3-2 | strikeout | 71.5 mph, 8 ft, 12.9° | 59th | differed | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=86f4724d-a86e-3135-8cba-17fe0feb65d5) |
| 21 | 2025-05-21 | Brandon Eisert | CH 84.4 | 1-2 | strikeout | 72.2 mph, 8.8 ft, 15.8° | 72nd | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=25df1dc7-f757-37d3-bdd4-1414e3376bd9) |
| 22 | 2025-07-04 | Braxton Ashcraft | SL 91.5 | 0-1 | swinging strike | 73.8 mph, 8.4 ft, 15.3° | 77th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=33c23e66-1a93-3157-8ba7-487fedbb508d) |
| 23 | 2026-05-24 | Lucas Erceg | SL 85.3 | 1-2 | double, 101.5 mph at -6° | 73.6 mph, 7.6 ft, 10.1° | 73rd | differed | on time, mis-hit or wrong path (second angle) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=030f4600-0c0d-34dc-ac3a-3ddede9d6a61) |
| 24 | 2026-09-13 | Jacob Lopez | FF 91 | 1-2 | double play, 103.2 mph at -8° | 71.7 mph, 7.3 ft, 9.8° | 82nd / 80th | same | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=96f8551e-5783-333f-be63-29e6f310e225) |
| 25 | 2026-05-02 | Seth Lugo | SL 84.2 | 2-1 | double play, 97.1 mph at -13° | 66.7 mph, 6.5 ft, 4° | 19th | same | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=c5156c94-05e7-3616-b71e-864290c639fa) |
| 26 | 2026-07-05 | Mason Fluharty | FC 91.6 | 2-2 | single, 71.3 mph at 11° | 65.7 mph, 6.3 ft, 10.5° | 62nd / 75th | differed | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=b5614870-6d3d-3c5a-b4b3-edbafb8faa00) |
| 27 | 2026-04-04 | Jack Kochanowicz | FF 94.7 | 1-2 | out, 75.6 mph at -54° | 64.6 mph, 6 ft, 10.9° | 36th / 46th | differed | on time, mis-hit or wrong path | [video](https://baseballsavant.mlb.com/sporty-videos?playId=c3a18cff-293b-3b0b-8a9f-aaf1d0bb63ac) |
| 28 | 2026-07-22 | Brock Burke | SL 87.7 | 1-1 | out, 38.1 mph at -40° | 71.7 mph, 8.9 ft, 21.9° | 94th | same | fooled by spin or speed | [video](https://baseballsavant.mlb.com/sporty-videos?playId=8fe7ea86-ce36-374b-94f5-dc9ca7bbe6c5) |
| 29 | 2026-09-05 | Geoff Hartlieb | SI 95 | 2-2 | single, 101.8 mph at 14° | 72.3 mph, 6.5 ft, 9.6° | 61st / 58th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=b26bfd43-d470-3ec1-8f77-33d6be80a564) |
| 30 | 2026-05-03 | Kris Bubic | FF 92.1 | 2-1 | out, 101.5 mph at 17° | 74.9 mph, 7 ft, 1.2° | 24th / 22nd | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=e9b1589d-dd69-38c6-a947-c6344867e9c8) |
| 31 | 2026-08-05 | Brenan Hanifee | SI 94.8 | 1-2 | double, 103.6 mph at 16° | 74.9 mph, 7.4 ft, 15.5° | 86th / 84th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=b1058b87-9d4e-355d-854e-f6238976460d) |
| 32 | 2026-05-23 | Stephen Kolek | ST 78.6 | 0-0 | out, 104 mph at 16° | 71.7 mph, 7.5 ft, 18.8° | 59th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=5d068b8a-94fe-3e42-b043-8b3828dd6c02) |
| 33 | 2026-05-25 | Jack Perkins | FC 92.4 | 3-1 | home run, 104.1 mph at 30° | 80.5 mph, 7.4 ft, 16.1° | 81st / 78th | same | good swing (second angle) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=ad46537c-4f16-34ed-8669-a36fa3bf9426) |
| 34 | 2026-05-01 | Cole Ragans | FF 95.6 | 1-1 | home run, 96.5 mph at 26° | 68.2 mph, 6.6 ft, 11.5° | 45th / 56th | same | good swing (second angle) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=d7cefdd2-213a-3f25-95e2-5d87f02fc60b) |
| 35 | 2026-08-22 | Jacob Webb | SL 85.1 | 0-1 | home run, 104.4 mph at 29° | 72.7 mph, 7.5 ft, 5.2° | 44th | same | good swing (second angle) | [video](https://baseballsavant.mlb.com/sporty-videos?playId=eb08f099-fc55-3142-ad3a-19eb4f6dd244) |
| 36 | 2025-04-17 | Emilio Pagán | FC 86.4 | 0-1 | home run, 108.2 mph at 22° | 77.9 mph, 7.7 ft, 12.9° | 97th / 97th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=5d7cba6d-43bc-362e-9744-69a4fd711ade) |
| 37 | 2025-07-18 | Brandon Walter | FF 92.6 | 0-1 | home run, 110.5 mph at 24° |  |  | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=3fafaed0-6a48-38a1-9bb3-da2cf5b1e1e4) |
| 38 | 2025-07-09 | Jonathan Loáisiga | SI 96.4 | 0-0 | home run, 98.8 mph at 31° | 70.3 mph, 7.9 ft, 5.3° | 40th / 36th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=3db8a033-4433-3858-a55b-2ff07dd6507d) |
| 39 | 2025-05-22 | Lance McCullers Jr. | SI 93.6 | 1-1 | out, 104.7 mph at 17° | 72.6 mph, 7.8 ft, 13.9° | 88th / 86th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=2554eeab-39b2-3e50-a928-68b4aec5c433) |
| 40 | 2025-09-08 | Miles Mikolas | SI 91.6 | 1-1 | double, 110.3 mph at 16° | 73.9 mph, 7.9 ft, 15.9° | 80th / 77th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=74db19f3-a43e-34cf-bb15-e0df9c030568) |
| 41 | 2025-07-22 | Jacob Misiorowski | CU 86.5 | 0-0 | double, 104.9 mph at 16° | 72.9 mph, 7.5 ft, 2.6° | 36th | same | good swing | [video](https://baseballsavant.mlb.com/sporty-videos?playId=2156e445-6c97-3e8b-b38e-ef5840e467d4) |
</details>

My full frame-by-frame notes on each swing are in `reports/outputs/arozarena_video_sample.json`.

## What the video shows, part 2: every home run, measured

**How I measured it:**
1. **The clips:** for each home run, I took MLB's own highlight clip, matched to the play by its Statcast play id.
2. **Finding the pitch view:** I cut each clip into camera shots and kept the center-field shot. That's the shot with grass across the lower half and the pitcher low and centered.
3. **Tracking:** I tracked Arozarena through every frame with a pose model (YOLO pose). Every length is measured in torso lengths, so a near camera and a far one compare.
4. **Contact:** the camera can't see the bat meet the ball, so every timing runs to the moment his shoulders square to the camera, plus a fixed offset.
   - I read contact by eye on seven swings, at the frame where the barrel is out in front of the plate on the ball's line.
   - It came 5 to 7 frames after the shoulders squared (median 6). My frame reads are saved with the outputs.
   - So "foot down to contact" is foot down to shoulders square, plus six frames.
5. **The figures:** drawn from the measured joints. No MLB frame is reproduced; each swing links to MLB.com.

**What I could measure:** 23 of the 73 clips.
- **By season:** 2024 has 11, 2025 has 2, and 2026 has 10.
- **Why 50 dropped out** (from what the saved clip file records; each clip's reason is in `arozarena_review_checks.json`):
  - 4 had no center-field pitch view found (all 2025).
  - 8 had a pitch view, but the batter was under 110 pixels tall, too small to track (5 in 2025, 3 in 2026).
  - 38 had a pitch view and a big enough batter but gave no measurement (9 in 2024, 16 in 2025, 13 in 2026): either the view lasted under a second or no clean shoulder rotation was found. The saved file doesn't separate those two.
- **The parks are lopsided:** 7 of the 11 measured 2024 swings are at Tropicana Field. The 10 from 2026 come from six parks (BOS, COL, HOU, SEA, TB, TEX).

| His home-run swing, center-field view | 2024-25 | 2026 | Difference (permutation p) | Smallest change detectable |
|---|---|---|---|---|
| Foot down to contact, median (range) | 200 ms (150-234), 11 | 200 ms (167-400), 9 | 0 ms (p = 1.0) | 78 ms |
| Leg lift to contact (only clips whose center-field shot starts before his leg lift can time it) | 759 ms (584-934), 10 | 717 ms (467-734), 9 | -42 ms (p = 0.07) | 164 ms |
| Hips square ahead of shoulders | 17 ms (0-67), 13 | 17 ms (0-33), 10 | 0 ms (p = 1.0) | one frame (17 ms) |
| Head drop from stance to contact (torso lengths) | 0.57, 13 | 0.41, 10 | -0.15 (p = 0.007) | 0.17 |
| Shoulder tilt at contact (rear shoulder lower) | 22.5°, 13 | 19.7°, 10 | -2.8° (p = 0.37) | 7.9° |

- **"Smallest change detectable":** 2.8 times the bootstrap spread of the median difference, which is the size a test like this would catch about 80% of the time. It never goes below one frame. The values are saved in `arozarena_swing_summary.json`.
- **The 2024-25 column** pools both seasons. 2025 adds only one or two swings to each measure; the per-measure counts are in the same file.
- **The two timings differ by method.** The pose model times foot down to shoulders square plus six frames; my MLB.TV reads time foot down to the frame the barrel meets the ball. They don't share a zero, so compare each within its own table.

- **Timing:** I found no change. But with 9 to 11 swings and one-frame resolution (16.7 ms), the test only catches a shift in foot-down timing of about 80 ms or more. In 2026 the foot-down times also spread wider, with two late plants (334 and 400 ms) that 2024 didn't have. And the hips squared in the same frame as the shoulders on 3 of the 10 swings.
- **Posture can't be compared across these parks.** Head drop is the one difference under p = .05 (uncorrected), and I can't tell whether it's him or the cameras. Three parks have measured swings in both 2024 and 2026:

  | Park | 2024 | 2026 |
  |---|---|---|
  | Tropicana Field | 0.57 (median of 7) | 0.40 (1 swing) |
  | T-Mobile Park | 0.34 (1) | 0.25, 0.52 |
  | Fenway Park | 0.45 (1) | 0.42, 0.48 |

  - **Inside a park:** the gap shows only at Tropicana, on a single 2026 swing.
  - **Outside Tropicana:** the 2024-25 median is 0.50 against 2026's 0.42 (six swings and nine).
  - **The comparison group:** 2024-25 includes two 2025 swings with unusually large drops (0.87 and 0.65).
  - **Why the camera matters:** a camera mounted higher or lower changes how a vertical drop looks.
  - I leave it unresolved, not explained away.

**Statcast on all 73 home runs** (not only the measured 23), medians:

| | 2024 | 2025 | 2026 |
|---|---|---|---|
| Bat speed on the home-run swing | 75.9 | 75.4 | 74.2 |
| Attack angle on the home-run swing | 11.4° | 10.2° | 13.0° |
| Exit velocity | 104.9 | 106.5 | 102.7 |
| Launch angle | 26.5° | 28.0° | 30.0° |

His home-run swings got slightly slower and steeper in 2026, even as his attack angle across all competitive swings got flatter. The home runs themselves came off the bat 3.8 mph softer than in 2025 (2.2 mph against 2024) at a higher launch angle.

## What a club should do with this

1. **Price the 2024-25 hitter, not the 2026 line.** The 2026 ISO comes from fewer strikeouts with the same damage per contact at-bat, the wOBA ran .031 ahead of the contact, and the inputs that predict power fell. Credit the contact gain; don't credit it as power. My log's call 6 (130 wRC+ or lower in 2027, 0.70) stands.
2. **On the market board:** my model's $33.0M a year is a forecast of what the market will pay. That call is frozen and scored as made. For a club bidding, the walk-away belongs below it. My log's call 4 says he signs for two or more guaranteed years at more than $21.7M a year, at 0.65: I'd stop at $21.7M, and I expect the market to pay more.
3. **If you sign him, the development ask is the high fastball.** His contact gain is worth keeping. The cost shows on pitches up: get the bat speed back and meet fastballs above the belt farther out front, where he met them in 2025, without giving back the contact on breaking balls. His own 2025 swing on that pitch (swing 37) and his 2026 home run off Ragans (swing 34) are the model swings to show him for the path. The "farther out front" part rests on Statcast's high-fastball contact point (23.9 inches in 2025, 20.7 in 2026), not on those two clips; swing 37 has no bat-tracking record.
4. **If you're pitching to him:** elevate fastballs. Above 3 feet his expected wOBA on contact fell from .555 to .354 and half the balls in play were on the ground. The caveat: he doesn't miss them more (32.9% whiffs against 38.0%, within the noise), the .354 rests on 38 balls in play, and it's one season against one; it's a pitch he hurts less, not a free strike. Up and in may be the best spot, but that rests on too few pitches to lean on yet. Soft stuff low and away is no longer a free strikeout: he makes contact on it, but mostly on the ground, so it's a ground-ball pitch now, not a putaway pitch.
5. **Use video as a check, not a source.** A broadcast camera times a swing to within a frame, but it can't see differences of a few milliseconds that bat tracking measures on every swing, and a season's worth of home-run clips only detects big changes. Use it to name the move behind a number (the roll-over, the lunge, the late start) and to rule large changes in or out.

## Limits

- **Sample:** 23 measured home-run swings and 41 reviewed swings. The 41 were chosen by group, mostly failures, so the tallies describe kinds of failure, not how often each happens. The 2025 groups were whiffs and good swings only.
- **The swing reads are by eye, from one camera:** I did both passes myself. The second was done without the first's notes or calls, but a second look by the same person can't erase the memory of the first, so the 78% agreement and kappa of 0.70 measure my consistency with myself, not agreement between two raters. Both passes went frame by frame. The first (MLB.TV) pass ran at 1/60 s except swing 2 (1/30 s), swing 10's legs (1/40 s) and swing 39's 30 fps clip; the second ran at 1/60 s on everything except swing 39 (1/30 s). Both passes knew the pitch and the result. The disagreements were settled by the frames and, on fastball timing, by Statcast's contact point. The reads' foot-down timings don't agree and aren't used for any claim beyond the first read's own numbers. The center-field camera can't show depth or whether the bat passed over or under the ball on several misses, and the front foot is hidden behind the catcher on a few swings (no foot-down time).
- **Pose estimates:** 2-D, from a camera behind the pitcher. Wrists blur during the swing, so nothing in the home-run study uses them. Every event comes from the shoulders, hips, knees, ankles and head.
- **Contact in the home-run study:** timed by a fixed offset from shoulders square, read by eye on seven swings (spread of about one frame).
- **Small location splits:** the high-fastball launch angles rest on 43 and 38 balls in play; the zone map cells on 32 to 228 swings, and the damage numbers in single cells on as few as 5 balls in play. I give tests for the ones I lean on and call the rest leads.
- **One season of new data per comparison:** every 2025-to-2026 change is two seasons of one hitter. The q-values hold the false-discovery rate across the 17 tests; they say nothing about whether a real change lasts. The zone-1 and home-run swing p-values are uncorrected.
- **The projection depends on the model and the fit:** .169 to .188 from the contact models (.193 on ISO alone). I give the range, not one number.

## Sources

- MLB.TV archived game broadcasts, 2025-26 regular season (home or national feed as offered), reviewed Nov. 27, 2026, for the first pass on 40 swings.
- Baseball Savant per-pitch video clips, read Nov. 28, 2026 for the second pass on all 41 (and Nov. 27 for the first pass on swing 39); each swing links to its clip page.
- MLB highlight clips, via the MLB Stats API game content feed (/api/v1/game/{game_pk}/content), matched to plays by Statcast play id; each measured swing's MLB.com page is listed in `reports/outputs/arozarena_swings.json`. Pulled Nov. 23, 2026.
- Statcast pitch-level and bat-tracking data, 2024-26 regular seasons, and the custom, bat-tracking, swing-path, exit-velocity and sprint-speed leaderboards, via [Baseball Savant](https://baseballsavant.mlb.com/); pulled Nov. 23 and Nov. 27, 2026. The custom, bat-tracking, swing-path and exit-velocity figures in the percentile table are saved in `arozarena_savant_leaderboards.json`; the sprint-speed figures were read from Savant's sprint-speed leaderboard on Nov. 27, 2026 and aren't saved.
- Metric definitions: [Baseball Savant bat-tracking leaderboard glossary](https://baseballsavant.mlb.com/leaderboard/bat-tracking) and the [MLB.com glossary](https://www.mlb.com/glossary).
- wRC+: [FanGraphs](https://www.fangraphs.com/), 2026 regular season, as in my prediction log.
- Pose model: Ultralytics YOLO11 pose (medium for tracking, small for finding the pitch view).

Code: `baseball/video/` (`clips.py`, `pose.py`, `measure.py`, `breakdown.py`), `baseball/evaluation/bat_power.py`, `baseball/evaluation/approach_splits.py`, `scripts/arozarena_approach_figures.py` and `scripts/arozarena_review_checks.py`. Outputs: `reports/outputs/arozarena_swings.json`, `arozarena_swing_summary.json`, `arozarena_contact_by_eye.json`, `bat_power_summary.json`, `arozarena_approach.json`, `arozarena_video_sample.json`, `arozarena_review_checks.json`, `arozarena_savant_leaderboards.json`. Tests: `tests/test_video_measure.py`, `tests/test_bat_power.py`, `tests/test_approach_splits.py`.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Catcher framing](2026-catcher-framing.md) &nbsp;|&nbsp; [Draft analytics →](2026-mlb-draft-analytics.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Randy Arozarena, frame by frame: is the 2026 power real?*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-arozarena-swing-breakdown.md</sub>
<!-- /portfolio:footer -->
