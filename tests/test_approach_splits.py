"""Approach splits: the definitions on a tiny hand-built season, and the Arozarena report's numbers against the
saved outputs (reports/outputs/arozarena_approach.json and arozarena_video_sample.json)."""
import json
from pathlib import Path

import pandas as pd
import pytest

from baseball.evaluation import approach_splits as A

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "outputs"
REPORT = (ROOT / "reports" / "2026-arozarena-swing-breakdown.md").read_text()


def _pitch(**kw):
    base = dict(game_type="R", stand="R", description="ball", events=None, zone=5, strikes=0, balls=0,
                pitch_type="FF", plate_x=0.0, plate_z=2.5, sz_top=3.5, sz_bot=1.5, delta_run_exp=0.0,
                bb_type=None, launch_speed=None, launch_angle=None, estimated_woba_using_speedangle=None,
                woba_value=None, bat_speed=None, swing_length=None, attack_angle=None,
                intercept_ball_minus_batter_pos_y_inches=None)
    base.update(kw)
    return base


def test_definitions_on_a_tiny_season():
    d = pd.DataFrame([
        _pitch(zone=14, strikes=2, description="swinging_strike", events="strikeout", bat_speed=70.0),  # 2K chase whiff, K
        _pitch(zone=14, strikes=2, description="foul", bat_speed=68.0),                                  # 2K chase contact
        _pitch(zone=14, strikes=2, description="hit_into_play", events="field_out", bb_type="ground_ball",
               launch_speed=96.0, launch_angle=-5.0, estimated_woba_using_speedangle=0.2, woba_value=0.0),
        _pitch(zone=5, strikes=0, description="hit_into_play", events="home_run", bb_type="fly_ball",
               launch_speed=105.0, launch_angle=28.0, estimated_woba_using_speedangle=1.5, woba_value=2.0),
        _pitch(zone=12, strikes=1, description="ball"),
        _pitch(zone=5, game_type="S", description="swinging_strike"),                                   # spring: dropped
    ])
    s = A.season_splits(d)
    assert s["pitches"] == 5 and s["pa"] == 3
    assert s["strikeout"]["pct"] == pytest.approx(33.3)
    assert s["discipline"]["chase"]["k"] == 3 and s["discipline"]["chase"]["n"] == 4      # 3 of 4 pitches outside
    assert s["two_strikes"]["chase_contact"]["pct"] == pytest.approx(66.7)                 # a foul tip would be a whiff
    assert s["two_strikes"]["strikeout_once_there"]["pct"] == 50.0
    b = s["batted"]
    assert b["hard_hit"]["pct"] == 100.0 and b["hard_hit_on_ground"]["pct"] == 50.0
    assert b["by_type"]["fly_ball"]["woba"] == 2.0
    # zone 14 is low and away for a right-handed hitter (catcher's view), low and in for a lefty
    assert A._away_low_zones("R") == {9, 14} and A._away_low_zones("L") == {7, 13}


def test_attack_regions():
    d = pd.DataFrame([_pitch(plate_x=0.0, plate_z=2.5), _pitch(plate_x=0.8, plate_z=2.5),
                      _pitch(plate_x=1.4, plate_z=2.5), _pitch(plate_x=2.0, plate_z=2.5)])
    assert list(A.attack_region(d)) == ["heart", "shadow", "chase", "waste"]


AP = json.loads((OUT / "arozarena_approach.json").read_text())
T = AP["tests"]


def _q(q):
    return "<.001" if q < 0.001 else f"{q:.3f}"[1:] if q < 0.01 else f"{q:.3f}"[1:] if q < 0.1 else f"{q:.2f}"[1:]


def test_two_strike_table_matches_the_outputs():
    for key, label in [("two_strike_chase", "Two-strike chase rate"), ("two_strike_chase_contact", "Contact on two-strike chases"),
                       ("strikeout_once_at_two_strikes", "Strikeout rate once at two strikes")]:
        t = T[key]
        assert f"| {label} | {t['from']}% | {t['to']}% |" in REPORT, key
        assert t["q"] < 0.05
    assert T["two_strike_zone_contact"]["q"] > 0.05 and "| .46 | within the noise |" in REPORT
    assert "the 17 tests" in REPORT and len(T) == 17


def test_high_fastball_and_swing_numbers_match():
    hi = AP["second"]["high_fastball"]
    assert T["high_fb_bat_speed"]["from"] == 69.1 and T["high_fb_bat_speed"]["to"] == 64.4
    assert f"| {T['high_fb_launch_angle']['from']}° ({AP['first']['high_fastball']['batted']['n']} balls) | " \
           f"{T['high_fb_launch_angle']['to']}° ({hi['batted']['n']} balls) |" in REPORT
    assert T["contact_depth_all_swings"]["diff"] == -2.3 and "2.3 inches" in REPORT
    assert AP["first"]["zones"]["1"]["xwoba_con"] == 0.412 and AP["second"]["zones"]["1"]["whiff"]["pct"] == 49.1


def test_results_against_contact_match():
    for season, col in (("first", "2025"), ("second", "2026")):
        b = AP[season]["batted"]
        assert f"{b['woba_con']:.3f}"[1:] in REPORT and f"{b['xwoba_con']:.3f}"[1:] in REPORT, col
    lds = AP["second"]["batted"]["by_type"]["line_drive"]
    assert round(lds["woba"] - lds["xwoba"], 3) == 0.113 and ".113 more" in REPORT


def test_video_sample_is_complete_and_linked():
    v = json.loads((OUT / "arozarena_video_sample.json").read_text())
    assert len(v) == 41 and [x["swing"] for x in v] == list(range(1, 42))
    assert all(x["clip"].startswith("https://baseballsavant.mlb.com/sporty-videos?playId=") and "nan" not in x["clip"] for x in v)
    assert REPORT.count("sporty-videos?playId=") == 41
    fails = [x for x in v if x["read"] != "good swing"]
    by = lambda yr, r: sum(1 for x in fails if x["season"] == yr and x["read"] == r)  # noqa: E731
    assert (by(2026, "late"), by(2026, "fooled by spin or speed"), by(2026, "on time, mis-hit or wrong path")) == (3, 7, 11)
    assert (by(2025, "late"), by(2025, "fooled by spin or speed"), by(2025, "on time, mis-hit or wrong path")) == (0, 3, 3)
    assert "| Late on a fastball, by Statcast's contact point | 0 | 3 |" in REPORT
    # two independent reads: 32 of 41 in the same category before the disagreements were settled
    same = sum(1 for x in v if x["read_1"].split(",")[0][:5] == x["read_2"].split(",")[0][:5])
    assert same == 32 and "32 of the 41" in REPORT
    assert sum(x["second_angle"] for x in v) == 5


RC = json.loads((OUT / "arozarena_review_checks.json").read_text())
V = {x["swing"]: x for x in json.loads((OUT / "arozarena_video_sample.json").read_text())}


def test_late_rule_reference_and_agreement():
    ref = RC["reference"]
    assert ref["n"] == 1303 and "all 1,303 fastball swings in one pool, deeper than 18.9 inches" in REPORT
    assert ref["saved_pct_reproduced"] == ref["sample_fastballs_with_contact_point"] == 22
    band, th = RC["height_band_n"], RC["late_threshold_in_by_band"]
    assert (band["above_3ft"], th["above_3ft"]) == (305, 16.3) and "(305 swings; deepest quarter deeper than 16.3 inches)" in REPORT
    assert (band["at_or_below_3ft"], th["at_or_below_3ft"]) == (998, 19.7) and "(998; deeper than 19.7 inches)" in REPORT
    # the height band is the rule; without it (pooled or per season) swings 9 and 14 would also be late
    assert RC["late_height_band"] == {"2025": [], "2026": [6, 11, 12]}
    assert RC["late_pooled_no_band"] == RC["late_own_season_no_band"] == {"2025": [14], "2026": [6, 9, 11, 12]}
    assert sorted(x["swing"] for x in V.values() if x["read"] == "late") == [6, 11, 12]
    assert all(V[s]["contact_point_pct_height_band"] < 25 and V[s]["failure"] for s in (6, 11, 12))
    assert "All three late calls (6, 11, 12) are misses" in REPORT
    assert RC["overturned_both_reads_late"] == [9, 15]
    assert (V[9]["contact_point_pct_height_band"], V[15]["contact_point_pct_height_band"]) == (28, 56)
    assert "28th and 56th percentiles of their band" in REPORT
    assert V[30]["read"] == "good swing" and V[30]["contact_point_pct_height_band"] == 22 and "22nd percentile of its band" in REPORT
    a, f = RC["agreement_all_fastballs"], RC["agreement_failed_fastballs"]
    assert (a["read_1"], a["read_2"]) == ({"k": 17, "n": 22}, {"k": 18, "n": 22})
    assert (f["read_1"], f["read_2"]) == ({"k": 7, "n": 12}, {"k": 8, "n": 12})
    assert "matched the rule on 17 (77%) and the second on 18 (82%); on the 12 of those he missed or mis-hit, 7 and 8" in REPORT
    nf = RC["non_fastball_reference"]
    assert nf["n"] == 1119 and nf["reproduced"] == nf["of"] == 17 and "his 1,119 swings at those pitches" in REPORT


def test_projection_range_includes_the_ev90_model():
    pr = RC["projection_iso_ev90"]
    assert pr["iso_2027"] == 0.188 and pr["p_match"] == 0.35
    assert "| ISO + 90th-percentile exit velocity, fit on 2024 to 2025 pairs | .188 | 35% |" in REPORT
    assert "**.169 to .188**" in REPORT and "about a 19-35% chance" in REPORT
    b = json.loads((OUT / "bat_power_summary.json").read_text())
    assert f"| .{round(b['cv_train']['ISO + barrel rate + 90th-pct EV'] * 1e4):04d} |" in REPORT


def test_sample_counts_in_the_text():
    mis = [s for s, x in V.items() if x["season"] == 2026 and x["read"] == "on time, mis-hit or wrong path"]
    bip = [s for s in mis if V[s]["result"] not in ("foul", "swinging_strike", "strikeout")]
    assert len(mis) == 11 and bip == [23, 24, 25, 26, 27] and "Five of the eleven 2026 mis-hit" in REPORT
    high = [9, 10, 11, 12, 13, 24, 26, 27]
    assert [s for s in high if V[s]["plate_z"] < 3.0] == [12, 24] and "two sit just under 3.0 ft, 12 and 24" in REPORT
    # the second read's foot-down times on these swings are not usable, and the report says so
    r2 = [V[s]["read_2_footdown_to_contact_ms"] for s in (10, 12, 14, 15)]
    assert min(r2) == 467 and max(r2) == 683 and "467 to 683 ms" in REPORT
    assert "pitch him up (fastballs above 3 ft)" in REPORT and "up and in, and" not in REPORT
    assert "the 2026 failures were 3/7/11 of 21 (picked by group, so kinds, not frequencies; without the height band" in REPORT
    assert "Without the height band in the late rule the tallies are 4/7/10 and 1/3/2" in REPORT
    assert V[13]["contact_point_pct_of_his_swings"] is None and V[13]["read"] != "late" and V[13]["failure"]
    assert "swing 13, a 2026 miss with no bat-tracking record, is on time by both reads, by eye" in REPORT
    assert "reviewed frame by frame on MLB.TV" not in REPORT and "40 came from MLB.TV" in REPORT
    import re
    assert not re.search(r"\b(\d*[02-9])?[123]th\b", REPORT) and "| 3rd / 3rd |" in REPORT


def test_high_fastball_bat_speed_splits():
    h = RC["high_fastball_bat_speed"]
    assert (h["2025"]["all_swings"]["mean"], h["2026"]["all_swings"]["mean"]) == (69.1, 64.4)
    assert (h["2025"]["season_competitive_mean"], h["2026"]["season_competitive_mean"]) == (72.3, 70.9)  # Savant's
    c = h["2025"]["competitive"], h["2026"]["competitive"]
    assert f"| Bat speed, competitive swings | {c[0]['mean']} mph ({c[0]['n']}) | {c[1]['mean']} mph ({c[1]['n']}) | -2.6 |" in REPORT
    assert (h["2025"]["fewer_strikes"]["mean"], h["2026"]["fewer_strikes"]["mean"]) == (69.5, 64.3)
    assert (h["2025"]["two_strikes"]["mean"], h["2026"]["two_strikes"]["mean"]) == (68.7, 64.4)


def test_home_run_dropouts_and_leaderboard_file():
    c = RC["hr_clip_drops"]["counts"]
    assert c["no center-field pitch view found"] == {"total": 4, "2025": 4}
    assert c["batter under 110 pixels tall, not tracked"] == {"total": 8, "2025": 5, "2026": 3}
    assert c["pitch view found, no measurement (view under a second, or no clean shoulder rotation)"] == \
        {"total": 38, "2024": 9, "2025": 16, "2026": 13}
    assert len(RC["hr_clip_drops"]["clips"]) == 73 and "38 had a pitch view and a big enough batter" in REPORT
    lb = json.loads((OUT / "arozarena_savant_leaderboards.json").read_text())
    assert lb["2026"]["cu_woba"] == [0.379, 97, 465] and lb["2025"]["cu_woba"] == [0.332, 72, 461]
    assert lb["2025"]["swing_length"][0] == 7.444 and "| 7.44 ft | 7.21 ft | -0.23 |" in REPORT
    for y, col in (("2025", "| .332 | 72nd |"), ("2026", "| .379 | 97th |")):
        assert col in REPORT, y


def test_iso_alone_and_woba_checks():
    assert RC["projection_iso_alone"] == {"iso_2027": 0.193, "p_match": 0.4}
    assert "| ISO alone, fit on 2024 to 2025 pairs | .193 | 40% |" in REPORT
    cv = RC["cv_error_train"]
    assert min(cv.values()) == 0.039 and max(cv.values()) == 0.0397 and "(.0390 to .0397) are effectively tied" in REPORT
    w = RC["woba_pitch_level"]
    assert (w["2025"]["savant_leaderboard"], w["2026"]["savant_leaderboard"]) == (0.332, 0.379)
    assert w["2026"]["woba"] != 0.384 and w["2026"]["game_types_in_file"] == ["R"]   # the log's .384 isn't reproducible
    assert "I can't reproduce those from the files I have now" in REPORT and ".389" not in REPORT
    assert "4.7 mph slower across all swings, 2.6 on competitive ones" in REPORT
