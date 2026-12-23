"""Portfolio presentation layer: README banner and photos, the at-a-glance panel, and the
standard header and footer on every report page (see docs/report-standard.md).

    uv run python docs/build_pages.py            # rebuild assets and re-stamp every report
    uv run python docs/build_pages.py --check    # fail if a report is missing its header
    uv run python docs/build_pages.py --no-images --only <slug> <slug>   # re-stamp only these reports

The header and footer sit between marker comments, so re-running replaces them and never touches
the report's own text. Numbers in PAGES and GLANCE are copied from each report's own answer; when a
report's answer changes, change it here too (tests/test_portfolio_pages.py checks the structure).
Photos are my own (docs/photo-credits.md).
"""
from __future__ import annotations

import argparse
import re
import sys
import textwrap
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
ASSETS = ROOT / "assets"
PHOTOS = ASSETS / "photos"
REPO = "https://github.com/IForSureI/Dylan-Fanelli-Baseball-Analytics-Portfolio"

PAPER, INK, MUTED, GREEN, CLAY = "#f6f3ec", "#1f1f1f", "#6b6b6b", "#1d5c3f", "#b4532a"

# ---------------------------------------------------------------------------------------------
# Photos: my own, from my playing and scouting years (docs/photo-credits.md).
# Sources live in assets/img/src/ (re-saved without location or camera data). Values: caption, and
# where to center the crop (x, y as fractions of the photo).
# ---------------------------------------------------------------------------------------------
PHOTO = {
    "field_day": ("Harry & David Field, Medford, Oregon, home of the Medford Rogues", (0.5, 0.47)),
    "field_dusk": ("Late nights at the ballpark, Harry & David Field", (0.5, 0.46)),
    "scouting": ("With the radar gun in the stands, Medford Rogues", (0.5, 0.42)),
    "allegheny": ("Allegheny College", (0.55, 0.42)),
    "oxy": ("Occidental College", (0.55, 0.45)),
    "rogues": ("Medford Rogues", (0.5, 0.40)),
    "umass": ("UMass Amherst", (0.42, 0.5)),
}
CAREER = ["allegheny", "oxy", "rogues", "umass"]
TRIM = {"field_dusk": (0, 0, 0.91, 1)}  # (left, top, right, bottom): cut the press-box window frame

# Report pages in reading order (the README's research table). Answers are the README's, which
# are the reports' own conclusions.
PAGES = [
    dict(slug="2026-bullpen-acquisition-memo", short="Bullpen memo", dept="GM and pro personnel",
         status="reviewed", tags=["decision memo", "contract pricing", "20-80 scouting"],
         question="Which reliever should the Rangers sign this winter, and at what price?",
         answer="Adrián Morejón: open at 4 years, $60M and walk away above $64M, the ceiling now that he has a qualifying offer (Nov. 2). He declined it on Nov. 17 and is a free agent. That lands him about one time in three, so Bryan Abreu, who costs no pick, is the likely signing.",
         club="One real offseason decision made the way a front office makes it: the target, the opening offer, the walk-away and the plan if he goes elsewhere. The [one-page version](2026-bullpen-one-page.md) is what a GM reads."),
    dict(slug="2026-league-pitch-familiarity", short="Pitch familiarity", dept="Advance scouting and in-game strategy",
         status="reviewed", tags=["mixed models", "Statcast", "original question"],
         question="Does a pitch lose effectiveness on a hitter the more of it he has seen?",
         answer="In association, yes, and it is specific to the pitch type: an earlier changeup or splitter in his earlier plate appearances today, in place of a pitch of another type, goes with 1.87 fewer whiff points on the next one. It is observational, and its placebo on later pitches is larger than the effect.",
         club="Tells a pitching coach which pitches spend down over a game and a series, and which ones keep their bite on the second and third look."),
    dict(slug="2026-shape-exposure", short="Shape exposure", dept="R&D",
         status="reviewed", tags=["pre-registered", "placebo test", "honest null"],
         question="Do hitters adapt to pitch shapes they have seen from other pitchers?",
         answer="The planned test can't say: the raw association replicated, then failed its own placebo. An exploratory follow-up finds a small recent effect, at most about 2 runs a club-season.",
         club="Shows how the department should handle a tempting result: write the test down first, run the placebo, and report what survives."),
    dict(slug="2026-pitch-tunneling", short="Pitch tunneling", dept="Player development and R&D",
         status="new", tags=["pre-registered", "placebo test", "out-of-sample"],
         question="Does a pitch do better when it shares a path with the previous pitch until the hitter commits, beyond its own stuff and location?",
         answer="Not by the rule I set before fitting. With the plan committed first and 2026 held out, one SD (5.5 in.) more separation from the previous pitch at the commit point goes with 0.33 fewer whiff points on the next, different pitch (95% interval -0.55 to -0.11), but the gap over a placebo pitch the hitter never saw is not detected (-0.23, -0.53 to +0.07, p = 0.14) and the path makes a whiff forecast slightly worse. Pooled over 2024-26 the gap is borderline (-0.17, -0.35 to +0.00), near a fiftieth of one SD of stuff if it is real. On chases and run value the placebo matches the real pitch almost exactly, so a tunnel score without a placebo describes where the pitch was thrown. Statcast moved its plate crossing 8.5 in. deeper in 2026, which the release-point check caught.",
         club="Don't redesign a pitch to tunnel, move the second one when doubling up, and ask any tunnel metric for its placebo before paying for it."),
    dict(slug="2026-exposure-aware-hook", short="Exposure-aware hook", dept="Manager and in-game strategy",
         status="reviewed", tags=["out-of-sample", "calibration", "decision rule"],
         question="Should what a hitter has seen change when the starter comes out?",
         answer="No. The per-pitch cost replicates out of sample but does not reach plate-appearance run value, and managers show no response to it either.",
         club="Saves a staff from adding a hook rule that would not win runs, with the calibration to show why."),
    dict(slug="2026-reliability-atlas", short="Reliability Atlas", dept="Every department that reads a number",
         status="reviewed", tags=["split-half reliability", "shrinkage", "replication"],
         question="Which numbers can you trust, and after how many pitches, swings or batted balls?",
         answer="Regressing beats raw numbers out of sample for 135 of the 147 metric groups that could be scored (of 157). Bat speed is half signal after about 3 swings; wOBA's fitted curve does not reach r = 0.5 until about 500 PA (an extrapolation).",
         club="One table every scout, coach and analyst can use to decide how much to believe a number and how far to regress it."),
    dict(slug="2026-pitch-design-levers", short="Pitch-design levers", dept="Player development",
         status="reviewed", tags=["development", "placebo test", "IDP"],
         question="Which pitch-design changes stick and pay?",
         answer="Four-seam ride is the best-supported lever (+1.62 whiff points per 2 in). Velocity's payoff fails a placebo, so selection or recovery isn't ruled out.",
         club="Points a pitching lab at the shape changes most likely to pay, and comes with an individual development plan format that tracks them."),
    dict(slug="2026-development-plan", short="Development plan", dept="Player development",
         status="reviewed", tags=["IDP", "power check", "worked example"],
         question="Is a development plan working, and how would a department know?",
         answer="On my hypothetical 2026 plan for Logan Gilbert, graded on his season through Sept. 27: four-seam velocity (late) and slider depth are on track. Slider whiffs are inconclusive, as the power check said before the season, and the usage guard is breached.",
         club="A plan with a number, a date, a sample floor and a guard for every priority, and a review that says keep, adjust or stop."),
    dict(slug="2026-il-early-warning", short="IL early warning", dept="Medical and performance staff",
         status="reviewed", tags=["out-of-sample", "alert rule", "every pitch on video, label-blind reads"],
         question="Does a drop in a pitcher's velocity or stuff, against his own regressed baseline, warn of an injured-list stint?",
         answer="Mostly late. A fastball 2+ mph below his baseline was followed by an arm IL stint within 14 days 10.4% of the time in 2026 (base rate 3.6%). The drop shows up in the last outing before the stint; two or three outings back it averages about a tenth in 2026, inside one outing's noise. On every pitch of 34 flagged outings, read twice without the outcome label, the clips showed only 1 of the 17 flags that ended in an arm stint as hurt; game-day video and posts showed 4 leaving hurt and 6 more raised out loud by the next day (3 of them about his velocity), and 7 that looked normal. As a forecast, tracking data adds no detectable gain to role, workload and IL history (AUC +0.006, −0.021 to +0.032); the in-game fade and secondary-pitch velocity add nothing either, and a repeat-flag rule fell from 40% to 14% on 2026.",
         club="A same-day trainer check that costs about five false alarms per club-season, that mostly confirms what the staff can already see or hear (on flags that look normal, the stint rate can't yet be told apart from the base rate), and a reason not to buy an injury forecast built on public pitch data. A public-data passion project; a club's own data would do better."),
    dict(slug="2026-stolen-bases-pitch-timer", short="Stolen bases", dept="Advance scouting and coaching",
         status="new", tags=["binomial GLM", "decomposition", "run expectancy"],
         question="How much did the 2023 rules bring back the stolen base, and for which runners?",
         answer="Attempts per team-game rose from 0.68 (2016-22) to 0.91 (2023-26) and success from 73.5% to 78.5%. Among Savant's qualified runners (74.8% to 80.4%), almost all of the success gain is within each speed band: +5.1 points from the rules against +0.6 from who ran. Attempts at the break-even rate for stealing second now come at about 25.3 ft/s, down from 27.8. The league has given part of it back since 2023 (80.2% to 77.0%). Attempt rate repeats year to year (r = 0.77); one season's success rate is mostly noise (r = 0.15).",
         club="A green-light chart by sprint speed for coaches, and a way to price a runner on speed and willingness to run rather than one season's success rate."),
    dict(slug="2026-outfield-defense", short="Outfield defense", dept="Pro scouting and player valuation",
         status="new", tags=["regression to the mean", "aging curves", "out-of-sample"],
         question="Which parts of outfield defense repeat, how do they age, and what is an outfielder's glove worth next season?",
         answer="One season of Outs Above Average is about 72% signal for a regular (M = 39 opportunities). Sprint speed, reaction and route repeat better than OAA itself (r = 0.91, 0.82 and 0.82 against 0.68). Age takes speed (0.15 ft/s a year) and burst, while reaction and routes change little; at 30 the cost is about one out per 100 opportunities a year (0.8 to 1.1). Scored on 2024-26, three-year OAA plus the parts and age beats three-year OAA alone (error 6.27 against 6.59 per 100); regressing matters most on short seasons.",
         club="How far to regress one defensive season, what a year of age costs an outfielder, and a 2027 glove projection for every regular, free agents included."),
    dict(slug="2026-aaa-statcast-translation", short="Triple-A translation", dept="Pro scouting and player valuation",
         status="new", tags=["regression to the mean", "park effects", "out-of-sample"],
         question="Which Triple-A Statcast numbers carry to the majors, and how far should they be discounted?",
         answer="A hitter's swing skills and top-end contact carry at about 0.9 with noise out (whiff 0.94, EV90 0.91); his xwOBA at 0.66 and wOBA at 0.36. The same hitter whiffs 2.4 points more and strikes out 5.2 points more in MLB, and hitters sent back return to their old rates, so that is the level; the 1.0 mph EV90 drop is mostly a hot stretch ending. Scored on 2025-26 call-ups, Triple-A xwOBA forecasts a hitter's MLB xwOBA better than Triple-A wOBA (error 31.9 against 33.7 points; borderline after correcting for 18 comparisons). For pitchers no Statcast line beats the stat line.",
         club="How to read an upper-minors Statcast line for a call-up, a trade target or a minor-league free agent: which numbers to trust, how far to regress them, and what to take off."),
    dict(slug="2026-roster-cba-engine", short="Roster and CBA engine", dept="Front office and payroll",
         status="reviewed", tags=["CBA", "luxury tax", "extension pricing"],
         question="Should the Pirates extend Paul Skenes before the CBA expires on Dec. 1?",
         answer="Open at about $200M in present value. Walk away above about $215M on FanGraphs' tiered price of a win, or about $200M on one flat price. Priced under both possible rule sets; the injury and cap odds are scenarios. The tax engine reproduces 2025 luxury-tax bills within $1 for eight of nine clubs.",
         club="A payroll and service-time engine checked against real tax bills, and an extension price that holds up under the next agreement."),
    dict(slug="2026-trade-network-rivals", short="Trade network", dept="Pro scouting and trades",
         status="reviewed", tags=["Neo4j", "network analysis", "rate ratios"],
         question="Who trades with whom?",
         answer="Division rivals trade at 0.56 times the rate of other pairs (0.49-0.65), and 52 of 60 rival pairs fall below expectation. The deadline is the one window where they come closer to normal.",
         club="Tells a trade desk which partners are realistic and when rivals are most willing to deal."),
    dict(slug="2026-front-office-ties", short="Front-office ties", dept="Pro scouting and trades",
         status="reviewed", tags=["Poisson models", "permutation test", "Neo4j"],
         question="Do front-office ties predict trade partners?",
         answer="Probably, modestly: about 14-18% more trades in seasons when decision-makers share front-office history (1.18, 1.04-1.34; p = 0.009 on the main dating rule, 0.044 to 0.059 on the August rule). For scale, division rivalry is -45%.",
         club="Adds one more input to a trade-partner list: whose decision-makers have worked together."),
    dict(slug="2026-gm-tree", short="GM tree", dept="Front office",
         status="reviewed", tags=["Neo4j", "PageRank", "career paths"],
         question="Whose front offices did today's heads of baseball operations come through?",
         answer="More came through Cleveland than any other club: 15 worked there before their first head job. Since 2009 the median head took 14 years from his first front-office job.",
         club="A map of how front offices hire and promote, built as a graph a department can query."),
    dict(slug="2026-morejon-pro-scouting-report", short="Pro scouting report", dept="Pro scouting",
         status="reviewed", tags=["20-80 scouting", "Statcast", "role and risk"],
         question="What would a pro scout write on the top free-agent reliever?",
         answer="Adrián Morejón: OFP 60, a B1 reliever for 2027. Sinker, changeup and four-seamer grade 70; the slider is 50 now and 55 future.",
         club="The report a pro scouting director reads before a bid, with the look still needed written out."),
    dict(slug="2026-advance-packet-tb", short="Advance packet", dept="Advance scouting and coaches",
         status="reviewed", tags=["advance scouting", "coach-facing", "English and Spanish"],
         question="How should a club pitch the Rays' lineup in the ALCS?",
         answer="Pitch in the zone and get outs on weak contact: the nine regulars missed on 19.9% of swings (league 25.1%) and did little damage on contact (.331 xwOBA).",
         club="Hitter-by-hitter cards plus a one-page [coach version](2026-advance-packet-tb-coach.md), also [in Spanish](2026-advance-packet-tb-coach-es.md)."),
    dict(slug="2027-arbitration-brief-smith", short="Arbitration: Smith", dept="Front office and arbitration",
         status="reviewed", tags=["arbitration", "comp pool", "win odds"],
         question="What should a club file in Cade Smith's first arbitration case?",
         answer="$4.65M, settle at $5.0-5.1M, and go to a hearing above $5.1M. The club wins at a $5.275M midpoint about 60% of the time (49% to 71% across the assumptions tested).",
         club="The club-side case from the comp pool to the walk point, under the CBA's criteria and what a panel can't hear."),
    dict(slug="2027-arbitration-brief-varland", short="Arbitration: Varland", dept="Front office and arbitration",
         status="reviewed", tags=["arbitration", "Super Two", "win odds"],
         question="Does the same method hold for a Super Two on another club?",
         answer="Yes. File $3.65M, settle between $3.7M and $3.8M (open at $3.7M), and go to a hearing above $3.8M; the club wins at a $3.85M midpoint about 61% of the time (40% to 77% across the assumptions tested; 40% if the panel reads only the 2020-26 market).",
         club="Shows the arbitration method travels: same rule, different club, a Super Two with four arbitration years."),
    dict(slug="2026-hitter-evaluation-torres", short="Hitter evaluation", dept="Pro personnel",
         status="reviewed", tags=["swing decisions", "bat tracking", "contract pricing"],
         question="Do good swing decisions last, and what is Gleyber Torres worth?",
         answer="Yes: decision value repeats year to year (r = 0.80). 1.50 WAR projected for 2027; sign at two years, $28-32M, walk away above $17M a year.",
         club="A free-agent hitter priced from the skill that repeats, with the bat-speed decline weighed against it."),
    dict(slug="2026-bat-speed-aging", short="Bat-speed aging", dept="Pro personnel and hitting",
         status="new", tags=["delta method", "survivor bias", "clustered errors"],
         question="How does bat speed age, and how much of a power drop does a lost mph explain?",
         answer="Hitters aged 20-23 add 0.65 mph a year; hitters 32 and older change by -0.12 (-0.26 to +0.01). The yearly change falls 0.06 mph for each year of age (724 pairs of seasons, 2024-26), steeper before 26 than after (0.035 from 26 up). A mph gained or lost goes with 13 points of ISO the same year, about 14% of the variance in ISO changes. 0.83 of a bat-speed change is still there a year later, but the ISO that came with it is weaker two years on (+4.7 points per mph, -1.1 to +10.5), and a drop does not predict a second power drop. Three seasons of data: no peak age named.",
         club="A check to run before pricing a hitter off a down year: bat speed supports about 13 points of ISO per mph lost, and the rest of the drop should be priced as an ordinary down year that regresses. With it, the 2026 hitters whose bat speed fell most."),
    dict(slug="2026-catcher-framing", short="Catcher framing", dept="Pro personnel and R&D",
         status="reviewed", tags=["Statcast", "benchmark vs Savant", "rule change"],
         question="How much is catcher framing worth, and did the ABS challenge system change it?",
         answer="My public model matches Baseball Savant's framing runs (r 0.92-0.98). In 2026, the first ABS challenge season, calls got clearly more predictable from location. Framing's spread per pitch fell 23% on my model and 10% on Savant's, after an 8-10% drop the year before, so the ABS share can't be pinned down yet. Patrick Bailey went from +27.6 to +3.3.",
         club="Discount a catcher's pre-2026 framing by 10-23% when pricing him, and measure challenge decisions without counting challenge wins twice."),
    dict(slug="2026-catcher-defense", short="Catcher defense", dept="Pro scouting and player valuation",
         status="new", tags=["regression to the mean", "benchmark vs Savant", "out-of-sample"],
         question="With framing worth less under ABS challenges, how much of a catcher's defensive value is blocking and throwing?",
         answer="Framing is still most of it: 70% of the spread in qualified catchers' season totals in 2026, down from 78% in 2023-25, with throwing up from 13% to 23% and blocking flat at 8%. With sampling noise out, framing's real spread fell from 5.4 to 3.8 runs a season; blocking and throwing are about 1 run each. Those two persist (0.86 and 1.00 a year later) but one season is about half signal or less. Framing plus regressed blocking and throwing forecasts next season's total better than framing alone (error 5.56 against 5.95 runs, 2024-26). My blocking model from play-by-play matches Savant's (r 0.92-0.94).",
         club="Price framing first at its 2026 size, add blocking and throwing regressed hard, and use them as the tiebreaker among catchers with average framing."),
    dict(slug="2026-arozarena-swing-breakdown", short="Swing breakdown", dept="Pro personnel and hitting",
         status="reviewed", tags=["video, frame by frame", "pose estimation", "bat tracking", "MLB.TV"],
         question="Is Randy Arozarena's 2026 power real, and did his swing change?",
         answer="Not as power. The strikeout drop (26.9% to 21.6%) went with contact on two-strike chases (57% to 74%) and a shorter, slower swing, while hard-hit rate (q = .045) and bat speed fell, barrels and top-end exit velocity fell with them, and his .379 wOBA ran ahead of a .348 xwOBA. The league models put his 2027 ISO at .169-.188. I read 41 of his swings, mostly failures, twice frame by frame from broadcast video; sorted into late / fooled by spin or speed / on time but mis-hit, the 2026 failures were 3/7/11 of 21 (picked by group, so kinds, not frequencies; without the height band in the late rule it's 4/7/10, because swings 9 and 14 sit just outside the cut). On high fastballs his bat got 4.7 mph slower across all swings, 2.6 on competitive ones.",
         club="Price the 2024-25 hitter, pitch him up (fastballs above 3 ft), and make the high fastball the development ask. The video names the move behind each number, and I state what the camera can't show."),
    dict(slug="2026-swing-kinematics", short="Swing kinematics", dept="Hitting and biomechanics",
         status="new", tags=["signal filtering", "pose estimation", "repeatability"],
         question="If broadcast pose is filtered the way a motion lab filters marker data, which swing measures can be trusted, and for how small a change?",
         answer="On 59 home-run swings tracked twice each, residual analysis sets cutoffs of 3.6 to 4.7 Hz, and filtering cuts the pose model's wobble (peak shoulder-line rate: typical error 2.4 to 0.7 torso lengths a second) at the cost of 40% of the peak. Every single-swing measure still has a smallest real change larger than a hitter's swing-to-swing spread; hip-to-shoulder timing needs 47.6 ms, close to three frames. The lead-knee angle at foot plant is the most usable (typical error 3.1 degrees). This is 2D from one camera at 60 frames a second, not lab capture.",
         club="A stated floor for what broadcast video can say about a swing: averages over ten or more swings and posture at foot plant, yes; one swing's sequence, no."),
    dict(slug="2026-mlb-draft-analytics", short="Draft analytics", dept="Amateur scouting",
         status="summary", tags=["pick values", "out-of-sample", "bonus pools"],
         question="What is a draft pick worth, and does a college stat line still beat the pick?",
         answer="Pick 1 is worth about $69M on average over six seasons and about $93M over the service-time window, counting bad seasons against the pick; from pick 11 on, about half the players return nothing or less. A college-stat model shows no gain over the pick on 2020-2023 classes.",
         club="Pick values and bonus-pool math for the draft room, and an honest read on what public college lines still add."),
    dict(slug="2027-market-board", short="Market board", dept="GM and pro personnel",
         status="open: scored as players sign", tags=["forecasting", "benchmark", "Brier score"],
         question="Can I call this winter's free-agent contracts better than MLB Trade Rumors, before they sign?",
         answer="38 dated calls (Nov. 23, 2026), scored against MLBTR's as players sign. Last winter's edge came from one player: without Kyle Tucker, my model and MLBTR were tied. This winter tests whether last winter's pattern repeats.",
         club="A forecast a front office can check: every call dated and frozen, every miss counted against the public benchmark."),
    dict(slug="2025-skubal-arsenal", short="Skubal arsenal", dept="Pitching and pro scouting",
         status="reviewed", tags=["arsenal analysis", "league context"],
         question="Was Tarik Skubal's 2025 change real?",
         answer="Yes, and the change was his: he ranked at the 80th-98th percentile on the changes while the league did not move. His changeup's 46.6% whiff rate (997 swings, 2024-25) is an observed rate, not a regressed one.",
         club="Separates a pitcher's real change from a league-wide or measurement shift before anyone pays for it."),
    dict(slug="2026-edge-board", short="Edge Board", dept="R&D and pro scouting",
         status="Oct. 17 run", tags=["league scan", "release tells", "projections"],
         question="What changed across the league this month?",
         answer="Release tells, 292 candidate in-season pitch changes in 2026, results beyond stuff, and next-season whiff projections that cut error 6.4% on a held-out season against a regressed baseline.",
         club="A list of leads for pro scouts and coaches. The toolkit rebuilds it monthly; this page shows the Oct. 17 run."),
    dict(slug="amateur/2027-draft-chris-levonas", short="Levonas report", dept="Amateur scouting",
         status="reviewed", tags=["20-80 scouting", "draft base rates"],
         question='What would an amateur scout write on one of the top college arms in the 2027 draft, from public data and public reporting alone?',
         answer='Chris Levonas, Wake Forest RHP: OFP 55, a No. 3-4 starter if his fastball command gets to average, with a high-leverage reliever as the fallback. Starter call: Needs Development. Risk: high. Round range: 1st round, picks 10-20, at full slot.',
         club='Put him on the preference list and send the first look to opening weekend in February 2027 with one job: fastball strikes and what he throws to left-handed hitters.'),
]
SUPPORT = {  # supporting pages: navigation back to their parent only
    "2026-bullpen-one-page": "2026-bullpen-acquisition-memo",
    "2026-advance-packet-tb-coach": "2026-advance-packet-tb",
    "2026-advance-packet-tb-coach-es": "2026-advance-packet-tb",
    "2026-shape-exposure-plan": "2026-shape-exposure",
    "2026-shape-exposure-followup-plan": "2026-shape-exposure",
    "2026-shape-exposure-dev-results": "2026-shape-exposure",
    "2026-shape-exposure-2026-results": "2026-shape-exposure",
    "2026-pitch-tunneling-plan": "2026-pitch-tunneling",
}

# The at-a-glance panel: one headline number per study, with the study's own figure behind it.
GLANCE = [
    ("Bullpen memo", "$64M", "the most to bid on Morejón at 4 years, now that he has a qualifying offer", "2026-bullpen-acquisition-memo.png"),
    ("Reliability Atlas", "135 of 147", "metric groups where regressing beats raw numbers out of sample", "2026-reliability-atlas.png"),
    ("Pitch familiarity", "-1.87", "whiff points on the next changeup or splitter when an earlier one today replaced another pitch", "2026-league-pitch-familiarity.png"),
    ("Pitch-design levers", "+1.62", "whiff points per 2 in of four-seam ride, the best-supported lever", "2026-pitch-design-levers.png"),
    ("Skenes extension", "$200M", "opening offer in present value; walk away above $215M on tiered prices, about $200M on a flat one", "2026-skenes-extension-band.png"),
    ("Trade network", "0.56x", "how often division rivals trade, relative to other pairs", "2026-trade-network-rivals.png"),
    ("GM tree", "15", "future heads of baseball operations worked in Cleveland before their first head job", "2026-gm-tree.png"),
    ("Arbitration", "60%", "club's chance at a hearing at a $5.275M midpoint (Cade Smith; player's $5.9M filing inferred)", "2027-arbitration-brief-smith.png"),
]

H0, H1 = "<!-- portfolio:header -->", "<!-- /portfolio:header -->"
G0, G1 = "<!-- portfolio:glance -->", "<!-- /portfolio:glance -->"
F0, F1 = "<!-- portfolio:footer -->", "<!-- /portfolio:footer -->"


def _badge(label, msg, color):
    enc = lambda t: t.replace("-", "--").replace("_", "__").replace(" ", "%20").replace("/", "%2F").replace("+", "%2B")
    return f'<img src="https://img.shields.io/badge/{enc(label)}-{enc(msg)}-{color}" alt="{label}: {msg}">'


def _strip_blocks(text: str) -> str:
    for a, b in ((H0, H1), (G0, G1), (F0, F1)):
        text = re.sub(re.escape(a) + r".*?" + re.escape(b) + r"\n*", "", text, flags=re.S)
    return text.rstrip() + "\n"


def _money(s: str) -> str:
    """GitHub reads '$4.65M ... $5.0M' on one line as inline math; escape currency dollar signs."""
    return re.sub(r"(?<!\\)\$(?=\d)", r"\\$", s)


def stamp_reports(only: set[str] | None = None) -> None:
    """Stamp every report, or only the slugs given (a new page and the two beside it)."""
    order = [p["slug"] for p in PAGES]
    for i, p in enumerate(PAGES):
        if only and p["slug"] not in only:
            continue
        path = REPORTS / f"{p['slug']}.md"
        text = _strip_blocks(path.read_text())
        # a report can sit in a subfolder of reports/ (reports/amateur/): links are relative to its own folder
        here = os.path.dirname(p["slug"]) or "."
        rel = lambda slug: os.path.relpath(f"{slug}.md", here)
        nav = [f"[← Portfolio]({os.path.relpath('../README.md', here)})"]
        if i > 0:
            nav.append(f"[← {PAGES[i - 1]['short']}]({rel(order[i - 1])})")
        if i + 1 < len(PAGES):
            nav.append(f"[{PAGES[i + 1]['short']} →]({rel(order[i + 1])})")
        navline = "<sub>" + " &nbsp;|&nbsp; ".join(nav) + "</sub>"
        title = next(ln[2:].strip() for ln in text.split("\n") if ln.startswith("# "))
        header = f"{H0}\n{navline}\n{H1}\n\n"
        badges = " ".join([_badge("status", p["status"], "1d5c3f"), _badge("data", "public", "1f1f1f"),
                           _badge("for", p["dept"], "6b6b6b")] + [_badge("method", t, "b4532a") for t in p["tags"]])
        # a bold heading and a plain list, never a quote block: GitHub draws quotes with a bar down the side
        glance = (f"{G0}\n<p>{badges}</p>\n\n**At a glance**\n\n- **The question:** {p['question']}\n"
                  f"- **The answer:** {_money(p['answer'])}\n- **For a club:** {_money(p['club'])}\n{G1}\n\n")
        footer = (f"\n{F0}\n---\n{navline}\n\n<sub>© 2026 Dylan Fanelli. All rights reserved. To cite: Fanelli, D. (2026). "
                  f"*{title}*. Dylan Fanelli Baseball Analytics Portfolio. {REPO}/blob/main/reports/{p['slug']}.md</sub>\n{F1}\n")
        lines = text.split("\n")
        h = next(k for k, ln in enumerate(lines) if ln.startswith("# "))
        body = "\n".join(lines[:h + 1]) + "\n\n" + glance + "\n".join(lines[h + 1:]).lstrip("\n")
        path.write_text(header + body.rstrip() + "\n" + footer)
    for slug, parent in SUPPORT.items():
        path = REPORTS / f"{slug}.md"
        if not path.exists() or (only and slug not in only):
            continue
        text = _strip_blocks(path.read_text())
        pshort = next(p["short"] for p in PAGES if p["slug"] == parent)
        navline = f"<sub>[← Portfolio](../README.md) &nbsp;|&nbsp; Part of: [{pshort}]({parent}.md)</sub>"
        path.write_text(f"{H0}\n{navline}\n{H1}\n\n" + text + f"\n{F0}\n---\n{navline}\n{F1}\n")


def build_images() -> None:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    def font(names, size):
        for n in names:
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                continue
        return ImageFont.load_default()

    from matplotlib import font_manager as fm
    def find(family, weight="normal"):
        try:
            return fm.findfont(fm.FontProperties(family=family, weight=weight), fallback_to_default=True)
        except Exception:
            return fm.findfont("DejaVu Sans")
    black = find("Inter Display", "black")
    reg = find("Inter")
    semi = find("Inter", "semibold")

    IMG = ASSETS / "img"
    SRC = IMG / "src"

    def open_src(key):
        im = Image.open(SRC / f"{key}.jpg").convert("RGB")
        if key in TRIM:
            l, t, r, b = TRIM[key]
            im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
        return im

    def crop(im, w, h, cx, cy):
        """Scale to cover w x h, then crop around (cx, cy)."""
        im = im.convert("RGB")
        s = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x = int(max(0, min(im.width - w, cx * im.width - w / 2)))
        y = int(max(0, min(im.height - h, cy * im.height - h / 2)))
        return im.crop((x, y, x + w, y + h))

    # wide strips for the README
    for key in ("field_dusk", "scouting"):
        cap, (cx, cy) = PHOTO[key]
        crop(open_src(key), 1600, 420, cx, cy).save(IMG / f"strip-{key}.jpg", quality=84, optimize=True)
    # career tiles
    for key in CAREER:
        cap, (cx, cy) = PHOTO[key]
        crop(open_src(key), 600, 760, cx, cy).save(IMG / f"tile-{key}.jpg", quality=84, optimize=True)

    # banner: Harry & David Field, the photo alone (no overlay text)
    W, H = 2000, 620
    cap, (cx, cy) = PHOTO["field_day"]
    im = crop(open_src("field_day"), W, H, cx, cy)
    im.save(ASSETS / "banner.jpg", quality=86, optimize=True)

    # at-a-glance: 2 x 4 cards, headline number over the study's own figure
    CW, CH, PAD, TOP = 470, 420, 26, 150
    sheet = Image.new("RGB", (4 * CW + 5 * PAD, TOP + 2 * CH + 3 * PAD + 40), PAPER)
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 40), "Selected studies at a glance", font=font([black], 46), fill=INK)
    d.text((PAD + 2, 102), "The headline number from each study, over the study's own figure.", font=font([reg], 24), fill=MUTED)
    for k, (name, big, label, fig) in enumerate(GLANCE):
        x = PAD + (k % 4) * (CW + PAD)
        y = TOP + (k // 4) * (CH + PAD)
        d.rounded_rectangle([x, y, x + CW, y + CH], 14, fill="white", outline="#e3ded2", width=2)
        d.text((x + 22, y + 18), name.upper(), font=font([semi], 19), fill=MUTED)
        d.text((x + 20, y + 46), big, font=font([black], 58), fill=GREEN)
        ly = y + 122
        for line in textwrap.wrap(label, 40):
            d.text((x + 22, ly), line, font=font([reg], 20), fill=INK)
            ly += 26
        th = Image.open(REPORTS / "figures" / fig).convert("RGB")
        th.thumbnail((CW - 40, CH - (ly - y) - 30), Image.LANCZOS)
        sheet.paste(th, (x + (CW - th.width) // 2, ly + 12))
    d.text((PAD, sheet.height - 36), "Data: Statcast via Baseball Savant, MLB Stats API, Baseball-Reference, Retrosheet, Chadwick register. Figures: Dylan Fanelli",
           font=font([reg], 18), fill=MUTED)
    sheet.save(ASSETS / "at-a-glance.png", optimize=True)


def check() -> list[str]:
    bad = []
    for p in PAGES:
        t = (REPORTS / f"{p['slug']}.md").read_text()
        for m in (H0, G0, F0, "**At a glance**"):
            if m not in t:
                bad.append(f"{p['slug']}: missing {m}")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-images", action="store_true")
    ap.add_argument("--only", nargs="+", default=None, help="stamp only these report slugs")
    a = ap.parse_args()
    if a.check:
        bad = check()
        print("\n".join(bad) or "all report pages meet the standard")
        sys.exit(1 if bad else 0)
    if not a.no_images:
        build_images()
    stamp_reports(set(a.only) if a.only else None)
    print("pages stamped")


if __name__ == "__main__":
    main()
