<!-- portfolio:header -->
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Swing breakdown](2026-arozarena-swing-breakdown.md) &nbsp;|&nbsp; [Draft analytics →](2026-mlb-draft-analytics.md)</sub>
<!-- /portfolio:header -->

# Swing kinematics from broadcast video: filtered the lab way, and what one camera can't carry

<!-- portfolio:glance -->
<p><img src="https://img.shields.io/badge/status-new-1d5c3f" alt="status: new"> <img src="https://img.shields.io/badge/data-public-1f1f1f" alt="data: public"> <img src="https://img.shields.io/badge/for-Hitting%20and%20biomechanics-6b6b6b" alt="for: Hitting and biomechanics"> <img src="https://img.shields.io/badge/method-signal%20filtering-b4532a" alt="method: signal filtering"> <img src="https://img.shields.io/badge/method-pose%20estimation-b4532a" alt="method: pose estimation"> <img src="https://img.shields.io/badge/method-repeatability-b4532a" alt="method: repeatability"></p>

**At a glance**

- **The question:** If broadcast pose is filtered the way a motion lab filters marker data, which swing measures can be trusted, and for how small a change?
- **The answer:** On 59 home-run swings tracked twice each, residual analysis sets cutoffs of 3.6 to 4.7 Hz, and filtering cuts the pose model's wobble (peak shoulder-line rate: typical error 2.4 to 0.7 torso lengths a second) at the cost of 40% of the peak. Every single-swing measure still has a smallest real change larger than a hitter's swing-to-swing spread; hip-to-shoulder timing needs 47.6 ms, close to three frames. The lead-knee angle at foot plant is the most usable (typical error 3.1 degrees). This is 2D from one camera at 60 frames a second, not lab capture.
- **For a club:** A stated floor for what broadcast video can say about a swing: averages over ten or more swings and posture at foot plant, yes; one swing's sequence, no.
<!-- /portfolio:glance -->

I took the 59 swings my swing studies had already measured (home runs by Randy Arozarena, Jazz Chisholm Jr. and Brandon Lowe, 2024-26), tracked each one again twice, and put the joint series through the steps a motion lab uses on marker data: gap fill, a zero-lag Butterworth low-pass with the cutoff chosen by residual analysis, events by rule, and curves on a common swing cycle. Then I measured how well each number repeats. Data: MLB's own highlight clips (MLB Stats API content feed, 1280x720 at 59.94 frames a second, found and tracked Dec. 16, 2026); the swing list is `reports/outputs/<hitter>_swings.json` from the earlier studies. Written 2026-12-16; Dylan Fanelli.

**What this is, and what it is not.** This is 2D pose from one center-field broadcast camera at about 60 frames a second. It is not lab capture, and it is not an in-stadium markerless system, which uses several synchronized high-speed cameras and rebuilds the body in three dimensions. Two limits follow, and they hold for every number below:
- **The camera is blind to depth.** It sees the batter side-on from behind the pitcher. A turn of the shoulders shows up only as the two shoulders moving apart or together across the image, so my "rotation" measures are projections in torso lengths, not angles about the spine, and the knee angle is the angle in the image plane, not the joint's own flexion.
- **One frame is 16.7 ms.** The fast part of a swing, from the shoulders starting to open to contact, lasts a handful of frames. No event here is known closer than a frame.

None of these numbers is on the same scale as a lab or stadium-system value, and none should be set beside one.

**The question:** if broadcast pose is filtered with a lab's care, which swing measures become trustworthy, and for how small a change?

**The answer: filtering makes the numbers steadier, and it still leaves every single-swing measure below the size of a hitter's own swing-to-swing spread.**
- **The pipeline runs clean.** All 59 swings measure on the first pass and 58 of the 59 on both passes; 54 have a foot plant, so they go on the swing cycle. Gap-filled only, the contact frame matches my first study's on 58 of 59 swings.
- **Residual analysis asks for low cutoffs: 3.6 to 4.7 Hz** across the nine joints I use (median over swings, by joint and axis). That is what 60 frames a second supports, and it is too low for the turn itself: the filtered peak shoulder-line rate is 40% lower than the unfiltered one (median swing). At this frame rate I can have a steady rotation rate or the full peak, not both.
- **Filtering cuts the pose model's own wobble.** Tracking the same swing twice, the typical error of the peak shoulder-line rate falls from 2.4 to 0.7 torso lengths a second, and of hip-to-shoulder timing from 26.5 to 17.2 ms. The knee angle at contact is the exception: filtering doesn't help it (5.9 against 6.3 degrees).
- **Hip-to-shoulder timing is out of reach on one swing.** Its smallest real change is 47.6 ms, close to three frames, against a swing-to-swing SD of 11.4 ms. The camera can't tell one swing's sequence from another's.
- **The lead-knee angle at foot plant is the most usable measure.** Typical error 3.1 degrees, smallest real change 8.7 on one swing, and the hitters differ by more than that: Chisholm lands at a median 141.4 degrees in the image, Arozarena at 123.4 and Lowe at 121.6.

So the use for a club is narrow and clear: broadcast pose, filtered, can compare a hitter's averages over ten or more swings and can describe posture at foot plant. It can't grade one swing's sequence, and it is no stand-in for a tracking system's kinematics.

![One swing raw and filtered, the residual curve that set its cutoff, and each hitter's shoulder line over the swing cycle](figures/2026-swing-kinematics.png)

Left: the lead-knee angle on one swing ([Lowe, June 11, 2026](https://www.mlb.com/video/brandon-lowe-homers-16-on-a-fly-ball-to-right-field-nick-gonzales-scores)), gap-filled only and filtered. Middle: the residual curve for that swing's lead knee. Right: the shoulder line from foot plant to contact; Arozarena bats right and the other two left, so their curves mirror each other.

## Method

Code: `baseball/video/kinematics.py` (signal handling and measures) and `baseball/video/retrack.py` (finding and tracking the clips). Joints come from the same tracker as the earlier swing studies (`baseball/video/pose.py`: YOLO pose, 17 joints, a confidence for each).

1. **Gap fill.** A joint under 0.3 confidence in a frame is missing. A gap of up to 5 frames (83 ms) with good frames on both sides is filled with a shape-preserving cubic (PCHIP), which can't overshoot the frames around it. A longer gap stays open and nothing is measured across it. The median swing had 42 joint-axis frames filled, out of several thousand.
2. **Low-pass.** A fourth-order zero-lag Butterworth: a second-order filter run forward and then backward, so nothing is shifted in time, with the cutoff raised by 1/0.802 so the two passes together cut at the stated frequency.
3. **Cutoff by residual analysis** (Winter's method). For each joint and axis I filter at every cutoff from 1 to 20 Hz, take the RMS gap between raw and filtered, fit a line to the gaps at 12 Hz and above (where only noise is left), and choose the cutoff where the gap equals that line's value at 0 Hz. It runs on the stride and swing only (1.3 s before contact to 0.2 s after), so standing still before the pitch doesn't pull the cutoff down. I take the median over swings and use that one cutoff for the joint everywhere.
4. **Events, by rule** (the rules of my first swing study, `baseball/video/measure.py`). Foot plant: the lead ankle back within 4% of a torso length of its stance level, after rising 6% above it. Contact: the frame where the shoulders pass each other across the image, plus 6 frames, an offset I read by eye on a sample of clips.
5. **Measures,** in torso lengths (shoulder midpoint to hip midpoint) so a near camera and a far one compare: the shoulder line's and hip line's separation across the image and their rates; the time from the hips' fastest turn to the shoulders' (a parabola through the peak and its neighbors, so it isn't locked to whole frames); the lead-knee angle in the image at foot plant and at contact.
6. **Swing cycle.** Each curve is resampled to 101 points from foot plant (0%) to contact (100%).
7. **Repeatability.** Each swing is tracked a second time on the mirror image of every frame: the same pixels, a different pass through the pose model. The typical error of a measure is the SD of the two passes' difference divided by the square root of 2. The smallest real change, 1.96 x the square root of 2 x the typical error, is how far one swing's number must move before the move is more than the pose model's wobble.

## The cutoffs

Median cutoff in Hz over 50 swings (interquartile range in brackets). A swing needs 60 unbroken frames in the window to be counted.

| Joint | Across the image (x) | Up and down (y) |
|---|---|---|
| Left shoulder | 4.6 (3.7 to 5.9) | 3.7 (2.9 to 4.5) |
| Right shoulder | 4.7 (3.5 to 5.6) | 3.8 (3.2 to 4.8) |
| Left hip | 3.6 (2.4 to 5.0) | 3.8 (3.3 to 4.7) |
| Right hip | 3.9 (3.2 to 4.9) | 3.9 (3.0 to 5.0) |
| Left knee | 4.3 (3.6 to 5.2) | 3.8 (3.0 to 4.9) |
| Right knee | 4.4 (3.9 to 5.3) | 4.3 (2.6 to 5.1) |
| Left ankle | 3.9 (3.3 to 5.1) | 4.0 (2.9 to 5.1) |
| Right ankle | 3.9 (2.8 to 5.0) | 3.8 (2.6 to 5.4) |
| Nose | 3.9 (2.8 to 4.7) | 4.5 (3.1 to 5.3) |

## What the cutoff does

The same two measures under four treatments. A higher cutoff keeps more of the peak and more of the noise.

| Treatment | Peak shoulder-line rate, median (torso lengths/s) | Its typical error | Hip-to-shoulder timing, median (ms) | Its typical error (ms) |
|---|---|---|---|---|
| No filter (gap fill only) | 10.5 | 2.4 | 1.0 | 26.5 |
| Residual-analysis cutoffs | 5.9 | 0.7 | 2.7 | 17.2 |
| 6 Hz on every joint | 6.7 | 0.8 | 2.8 | 21.0 |
| 10 Hz on every joint | 8.1 | 1.5 | 1.2 | 18.5 |

## Repeatability

Typical error from two passes over the same swing, and the SD between a hitter's swings (pooled over the three hitters, filtered, first pass).

| Measure | Unit | Typical error, raw | Typical error, filtered | Smallest real change, one swing | SD between swings | Swings |
|---|---|---|---|---|---|---|
| Hip-to-shoulder peak timing | ms | 26.5 | 17.2 | 47.6 | 11.4 | 58 |
| Peak shoulder-line rate | torso lengths/s | 2.4 | 0.7 | 1.8 | 1.2 | 58 |
| Peak hip-line rate | torso lengths/s | 1.6 | 0.4 | 1.2 | 0.7 | 58 |
| Lead-knee angle at foot plant | deg | 4.0 | 3.1 | 8.7 | 7.6 | 51 |
| Lead-knee angle at contact | deg | 5.9 | 6.3 | 17.5 | 7.5 | 58 |
| Lead-knee change, plant to contact | deg | 8.0 | 7.3 | 20.4 | 9.2 | 51 |

How to read it: for every measure the smallest real change on one swing is larger than the spread between a hitter's swings, so one swing can't be told from the next. An average over n swings has a typical error smaller by the square root of n: over 10 swings the knee angle at foot plant is good to about 1.0 degrees.

The events wobble too. Contact lands on the same frame in both passes on 29 of 58 swings and within one frame on 51; the largest gap is 17 frames. That wobble is inside every typical error above.

## The three hitters

Median of each hitter's swings (filtered, first pass), with the SD between his swings.

| Measure | Arozarena | Chisholm | Lowe |
|---|---|---|---|
| Hip-to-shoulder peak timing (ms) | 5.5 (SD 15.9, n = 23) | 2.7 (SD 8.1, n = 12) | 0.4 (SD 6.8, n = 24) |
| Peak shoulder-line rate (torso lengths/s) | 6.1 (SD 1.2, n = 23) | 6.1 (SD 1.3, n = 12) | 5.9 (SD 1.1, n = 24) |
| Peak hip-line rate (torso lengths/s) | 3.4 (SD 0.7, n = 23) | 3.8 (SD 0.7, n = 12) | 3.6 (SD 0.6, n = 24) |
| Lead-knee angle at foot plant (deg) | 123.4 (SD 9.7, n = 20) | 141.4 (SD 6.3, n = 10) | 121.6 (SD 5.9, n = 24) |
| Lead-knee angle at contact (deg) | 174.3 (SD 10.3, n = 23) | 175.9 (SD 3.6, n = 12) | 168.8 (SD 5.5, n = 24) |
| Lead-knee change, plant to contact (deg) | 50.7 (SD 12.6, n = 20) | 34.9 (SD 5.3, n = 10) | 49.0 (SD 6.7, n = 24) |

These are home-run swings only, so they describe each hitter's best contact, not his swing in general.

## Limits

- One camera, two dimensions, about 60 frames a second, as stated at the top. A projection changes with the camera's angle to the batter, which differs by ballpark.
- Pose models can swap a side-on batter's left and right joints. The separation measures are signed, so a swap inside the swing would show as a jump; the shot-break rule and the gap fill catch some of these, not all.
- The second pass is the same video, so it measures the pose model's wobble and nothing else. It says nothing about error both passes share: a joint placed wrong the same way twice, or motion blur at contact.
- Residual analysis assumes the noise is white. Pose jitter isn't quite, and a signal this short gives a noisy estimate for any one swing, which is why I use the median across swings.
- The contact offset (6 frames after the shoulders pass) is one number for every hitter.
- No frame of MLB's video is reproduced; the figure is drawn from the measured joints.

## Sources and reproduction

- Clips: MLB Stats API schedule and game content feeds, and the clip pages on MLB.com linked from `reports/outputs/swing_kinematics_swings.json` (found and tracked Dec. 16, 2026).
- Filtering and cutoff choice: David A. Winter, *Biomechanics and Motor Control of Human Movement*, 4th ed. (Wiley, 2009), chapter 3.
- Numbers: `reports/outputs/swing_kinematics_summary.json`, `swing_kinematics_swings.json` and `swing_kinematics_curves.json`. `tests/test_swing_kinematics.py` checks the filter math on made-up signals and this report's tables against the saved output.

```bash
uv sync --group video
uv run bb swing-kinematics --track   # finds and tracks the 59 clips twice (about a minute a clip), then the study
uv run bb swing-kinematics           # the study and figure from the tracked joints
```

<!-- portfolio:footer -->
---
<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; [← Swing breakdown](2026-arozarena-swing-breakdown.md) &nbsp;|&nbsp; [Draft analytics →](2026-mlb-draft-analytics.md)</sub>

<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). *Swing kinematics from broadcast video: filtered the lab way, and what one camera can't carry*. Dylan Fanelli Baseball Analytics Portfolio. https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio/blob/main/reports/2026-swing-kinematics.md</sub>
<!-- /portfolio:footer -->
