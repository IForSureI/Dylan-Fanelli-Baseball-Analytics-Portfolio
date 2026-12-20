<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; Part of: [Pitch tunneling](2026-pitch-tunneling.md)</sub>
<!-- /portfolio:header -->

# Does tunneling add anything beyond stuff? Analysis plan, fixed before the data is fit

*Written 2026-12-19, before any outcome in this design was related to a separation. Dylan Fanelli. The study report cites this file's commit and lists every departure from it.*

**What I had seen when I wrote this:** the pairs for 2024, with their counts, the spread of each separation, how the separations correlate with one another, and league whiff rates by pitch pair. No outcome had been set against a separation, and 2026 had not been built.

## The question
- **The decision it serves:** pitch design and sequencing in player development (which two pitches to throw back to back, and whether to build a pitch so it shares a path with the fastball), and the advance plan a coach takes into a series.
- **The claim under test:** a pitch gets more whiffs and chases when its path matches the previous pitch's path until the hitter has to commit, beyond what its own shape, velocity and location already explain.
- **Why it needs a test:** two pitches from one pitcher to nearby spots share a path whether or not the hitter cares. A tunnel number can look like it works because it is standing in for the second pitch's own location and release. The placebo below is built to tell the two apart.

## Data
- Statcast pitch-level data, regular seasons 2024–2026, from Baseball Savant's Statcast search (pulled 2026-12-19): every pitch with its nine-parameter trajectory fit (velocity and acceleration at y = 50 ft), release point, plate crossing, pitch type, count, batter and pitcher.
- **Development:** 2024–2025. Any choice not written here is made on these seasons only.
- **Test:** 2026. Its pairs are built and fit once, with the frozen specification, after the development run is committed.

## Definitions (frozen)
- **Flight:** constant acceleration from Statcast's fit, anchored at the measured plate crossing (front of the plate, 17 in. from the back point).
- **Commit point:** where the ball is 0.167 s before it reaches the front of the plate. On 2024 that is a median of 20.5 ft from the plate (17.9 to 22.1 for the middle 90% of pitches).
- **Pair:** two pitches in a row in one plate appearance from the same pitcher, both with a complete trajectory. The second pitch is the target. Pitchouts, intentional balls and automatic balls and strikes are left out, and they break a pair.
- **Tunnel separation:** the distance in inches, in the plane facing the hitter (side and height), between the two pitches at their own commit points.
- **Plate separation and release separation:** the same distance at the plate and at release.
- **Placebo partner:** for each target, a pitch from the same pitcher, season, pitch type and batter side as the real previous pitch, drawn at random (seed 7) from a different plate appearance. It gives a tunnel separation the hitter never saw.
- **Lead partner:** the next pitch of the same plate appearance, which the hitter had not seen yet.
- **Whiff:** swinging strike, blocked swinging strike or foul tip, per swing (bunt attempts excluded), in points (×100).
- **Chase:** a swing at a pitch outside the Statcast zone (zones 11–14), per pitch outside the zone.
- **Take in the zone:** a called strike, per pitch inside the zone (zones 1–9).
- **Run value:** Statcast's run value of the pitch, from the pitcher's side, in runs per 100 pitches.
- **Stuff:** the expected whiff probability from this repository's stuff model (release, movement, velocity, spin, arm angle and batter side; no location), cross-fitted so no pitcher is scored by a model that saw his pitches.

## Model (frozen)
- **Planned sample:** pairs whose two pitches are different pitch types. Tunneling is a claim about two different pitches looking alike; a repeated pitch is reported separately.
- **Linear probability model:** the outcome on tunnel separation, in points per one development-season SD of tunnel separation (so a negative coefficient means a tighter tunnel does more).
- **Controls on the target pitch:** its stuff (log odds), velocity, induced vertical break, arm-side break and spin on this throw; its location (side and height in zone units, their squares and product); the velocity gap to the previous pitch; whether the previous pitch was swung at, missed or taken for a strike; pitch number in the plate appearance.
- **Fixed effects:**
  - pitcher × previous pitch type × this pitch type × season (so the comparison is inside one pitcher's own pair)
  - batter × season × pitch family
  - count
  - pitch family × Statcast zone
- **Standard errors:** clustered by pitcher.

## Tests
- **H1 (primary):** whiff on tunnel separation. Expected sign: negative.
  - **H1b:** tunnel and plate separation together. If tunneling works as described, tunnel separation is negative and plate separation is positive (same path early, different spot late).
  - **H1c:** H1 with the previous pitch's location (side, height, squares, product) held as well.
  - **Smallest effect that matters:** 0.3 whiff points per SD, about a tenth of what one SD of the stuff model's expected whiff is worth. I set this before fitting and will report the bound against it.
- **H2 (sensitivity):** H1 with the commit point at 0.150 s and at 0.175 s. Reported with intervals, in the same inches-per-SD scale; not pass or fail.
- **H3 (placebo partner):** real and placebo tunnel separation in one model. The test is the difference, real minus placebo.
  - If the hitter's memory of the previous pitch's path is what matters, the real coefficient is negative and clearly below the placebo's.
  - If the two are alike, the tunnel number is describing the target pitch's own path, and H1 is reported as not about tunneling.
- **H4 (lead partner):** real and lead tunnel separation in one model, on swings before two strikes (a swing and miss with two strikes ends the plate appearance, so it has no next pitch).
  - The lead coefficient should be near zero.
  - **Known weakness, stated now:** the sample is swings that did not end the plate appearance (misses and fouls only), and a pitcher may choose his next pitch because of what just happened. A lead coefficient away from zero would show that pitch choice responds to outcomes, and I would then read H1 only through H3.
- **H5 (chase), H6 (take in the zone), H7 (run value, all pitches):** the H1 model and the H3 model on each outcome.
- **Forecast test:** a gradient-boosted whiff model on the target pitch's own stuff, location, count, pitch families and the velocity gap, fit on earlier seasons and scored by log loss on the held-out season. Then the same model with (a) the placebo path (placebo tunnel, plate and release separation), (b) the real path, (c) the previous pitch's location, and (d) the previous location plus the real path. The comparison that counts is real path against placebo path, with a 95% interval from resampling pitchers.
- **Described, not tested:** the same fit on pairs that repeat a pitch type, and on all pairs; league averages by pair; how well a pitcher's average tunnel separation for a pair repeats between odd and even games; and across pitchers, whether pairs with tighter average tunnels get more whiffs than the stuff model expects.
- **Multiple tests:** Benjamini–Hochberg across the six H5–H7 tests on 2026.

## Decision rule (frozen)
- **"Tunneling adds something"** needs all three on 2026: H1 negative with p < 0.05; the H3 difference negative with p < 0.05; and the real path beating the placebo path in the forecast test (interval below zero).
- **"The tunnel number tracks whiffs but not through the previous pitch"** if H1 holds and H3 or the forecast comparison does not.
- **"Not detected"** if the H1 interval includes zero, with the bound set against 0.3 points. If the bound rules out 0.3, the report says "no effect that matters."
- p between 0.05 and 0.10 is called borderline, everywhere in the report.

## What gets reported whatever the result
- Every test above with its interval, development seasons next to 2026.
- The share of the variation in tunnel separation that is left once the controls are in, so the reader can see how much the test had to work with.
- Any departure from this plan, with the reason and the date.

## Amendments after the development run, before 2026 was built (2026-12-19)
I made these after seeing the 2024–25 results (saved in [`outputs/pitch-tunneling-2026.json`](outputs/pitch-tunneling-2026.json), section `dev`) and before the 2026 pairs existed. Each one makes the rule harder to pass or adds description; none changes a definition or the model.
- **The forecast leg also has to beat the base model.** On development (fit 2024, scored on 2025) every added feature set made the forecast slightly worse than the base, and the real path was only less bad than the placebo path. Beating the placebo is not enough: "tunneling adds something" now also needs the real path's log loss below the base model's, interval below zero.
- **H4 is read as the plan's known weakness said.** The lead partner's coefficient on development was −2.44 points per SD (−2.72 to −2.15), far from zero: where the next pitch goes depends on what just happened. H1 is read only through H3 and the forecast test, on 2026 as well.
- **A pooled 2024–26 estimate is reported next to 2026,** as description. One season has about half the development sample, so 2026 alone has roughly even odds of detecting an effect the size of the development H1 estimate. The decision rule still uses 2026 alone.

## Correction after the first 2026 run (2026-12-19)
The definitions above anchor every flight at the front of the plate. After the first 2026 run an independent review showed that Statcast's 2026 plate crossing is measured at mid-plate, 8.5 in. deeper, so I anchor 2026 there and measure everything at the front edge in all three seasons. The forecast test now averages five fits. Both changes, and what they moved, are in section 6 of the [report](2026-pitch-tunneling.md). The decision rule's outcome was the same before and after.

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; Part of: [Pitch tunneling](2026-pitch-tunneling.md)</sub>
<!-- /portfolio:footer -->
