"""Checks behind three statements in the Arozarena report that the other outputs don't hold.

1. The contact-point percentile used for "late": what it is ranked against, and whether ranking each season against
   itself (instead of 2025 and 2026 pooled) changes the late counts.
2. How often each video read's late-or-not call on a fastball agrees with the contact-point call, with the
   denominators stated.
3. The 2027 ISO projection from ISO + 90th-percentile exit velocity, the model that did best on the test pairs.
4. A height-banded version of the late rule: each failed fastball ranked against his fastball swings in the same
   height band (above 3.0 ft, or at or below it), to see whether location changes any call.
5. The reference set for the non-fastball contact-point percentiles: all his breaking-ball and offspeed swings.
6. High-fastball bat speed on competitive swings and split by count, next to the all-swings mean.
7. Why each home-run clip that wasn't measured dropped out, from what arozarena_swings.json saved.
8. The 2027 ISO projection from ISO alone (ordinary regression, no contact inputs).
9. His wOBA from the pitch-level files (wOBA value over wOBA denominator), next to Savant's leaderboard figure.

Usage: python scripts/arozarena_review_checks.py <statcast_2025.csv> <statcast_2026.csv>
(his Statcast pitch files from Baseball Savant). Writes reports/outputs/arozarena_review_checks.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "outputs"
SWINGS = {"swinging_strike", "swinging_strike_blocked", "foul", "foul_tip", "hit_into_play"}
FASTBALLS = {"FF", "SI", "FC"}
INTERCEPT = "intercept_ball_minus_batter_pos_y_inches"
LATE_BELOW = 25   # the deepest quarter


HIGH_FT = 3.0
MIN_BATTER_PX = 110   # baseball/video/pose.py: a batter shorter than this in the pitch view is not tracked


def all_swings(paths: list[str]) -> pd.DataFrame:
    d = pd.concat([pd.read_csv(p, low_memory=False) for p in paths], ignore_index=True)
    d = d[(d["game_type"] == "R") & d["description"].isin(SWINGS)].copy()
    d["season"] = pd.to_datetime(d["game_date"]).dt.year
    return d


def fastball_swings(paths: list[str]) -> pd.DataFrame:
    d = all_swings(paths)
    d = d[d["pitch_type"].isin(FASTBALLS)]
    return d[d[INTERCEPT].notna()]


def competitive(d: pd.DataFrame) -> pd.Series:
    """Savant's competitive swings for one season: his fastest 90%, plus any 60+ mph swing hit 90+ mph."""
    t = d["bat_speed"].quantile(0.10)
    return (d["bat_speed"] >= t) | ((d["bat_speed"] >= 60) & (d["launch_speed"] >= 90))


def hr_drop_reason(x: dict) -> str | None:
    if x["measured"]:
        return None
    if not x["batter_px"]:
        return "no center-field pitch view found"
    if x["batter_px"] < MIN_BATTER_PX:
        return "batter under 110 pixels tall, not tracked"
    return "pitch view found, no measurement (view under a second, or no clean shoulder rotation)"


def pct(ref: pd.Series, x: float) -> int:
    """Share of the reference swings met deeper (a smaller intercept) than this one, in percent."""
    return int(round((ref < x).mean() * 100))


def _is_late(read: str) -> bool:
    return read.strip().lower().startswith("late")


def main(csv_2025: str, csv_2026: str) -> dict:
    fb = fastball_swings([csv_2025, csv_2026])
    sw = all_swings([csv_2025, csv_2026])
    hi_band = fb["plate_z"] > HIGH_FT
    sample = json.loads((OUT / "arozarena_video_sample.json").read_text())
    rows = []
    for x in sample:
        if x["pitch"] not in FASTBALLS:
            continue
        m = fb[(fb["game_pk"] == x["game_pk"]) & (fb["release_speed"].round(1) == round(x["mph"], 1))]
        if m.empty:
            continue
        ic = float(m[INTERCEPT].iloc[0])
        own = fb[fb["season"] == x["season"]][INTERCEPT]
        band = fb[hi_band == (x["plate_z"] > HIGH_FT)][INTERCEPT]
        rows.append({"swing": x["swing"], "season": x["season"], "failure": x["read"] != "good swing",
                     "plate_z": x["plate_z"], "intercept_in": round(ic, 1), "pct_pooled": pct(fb[INTERCEPT], ic),
                     "pct_own_season": pct(own, ic), "pct_height_band": pct(band, ic),
                     "saved_pct": x["contact_point_pct_of_his_swings"], "read_1_late": _is_late(x["read_1"]),
                     "read_2_late": _is_late(x["read_2"]), "final_late": x["read"] == "late"})
    r = pd.DataFrame(rows)

    def late_counts(col):
        f = r[r.failure & (r[col] < LATE_BELOW)]
        return {str(y): sorted(int(s) for s in f[f.season == y].swing) for y in (2025, 2026)}

    def agree(sub, read):
        # the rule as applied: a failed fastball swing in the deepest quarter of its height band; a good swing
        # (swing 30) is never late
        stat_late = sub.failure & (sub.pct_height_band < LATE_BELOW)
        return {"k": int((sub[read] == stat_late).sum()), "n": int(len(sub))}

    fails = r[r.failure]
    overturned = r[(r.read_1_late & r.read_2_late) & ~r.final_late]
    b = json.loads((OUT / "bat_power_summary.json").read_text())
    c = b["ball"]["ISO + 90th-pct EV"]["coef"]
    p = b["projections"]["668227"]
    seasons = json.loads((OUT / "bat_power_seasons.json").read_text())
    ev90 = next(s["ev90"] for s in seasons if s["batter"] == 668227 and s["season"] == 2026)
    proj = c[0] + c[1] * p["iso_2026"] + c[2] * ev90
    ci = b["ball"]["ISO"]["coef"]
    proj_iso = ci[0] + ci[1] * p["iso_2026"]
    woba = {}
    for y in (2025, 2026):
        d = pd.concat([pd.read_csv(f, low_memory=False) for f in (csv_2025, csv_2026)], ignore_index=True)
        d = d[(d["game_type"] == "R") & (pd.to_datetime(d["game_date"]).dt.year == y)]
        woba[str(y)] = {"woba": round(float(d["woba_value"].sum() / d["woba_denom"].sum()), 3),
                        "pa_denominator": int(d["woba_denom"].sum()),
                        "game_types_in_file": sorted(d["game_type"].unique().tolist())}
    lb = json.loads((OUT / "arozarena_savant_leaderboards.json").read_text())
    for y in woba:
        woba[y]["savant_leaderboard"] = lb[y]["cu_woba"][0]

    # non-fastball percentiles: ranked against all his breaking-ball and offspeed swings, 2025-26 pooled
    nf = sw[~sw["pitch_type"].isin(FASTBALLS) & sw[INTERCEPT].notna()]
    nf_rows = []
    for x in sample:
        if x["pitch"] in FASTBALLS or x["contact_point_pct_of_his_swings"] is None:
            continue
        m = nf[(nf["game_pk"] == x["game_pk"]) & (nf["pitch_type"] == x["pitch"])
               & (nf["release_speed"].round(1) == round(x["mph"], 1))]
        if len(m):
            nf_rows.append({"swing": x["swing"], "pct": pct(nf[INTERCEPT], float(m[INTERCEPT].iloc[0])),
                            "saved_pct": x["contact_point_pct_of_his_swings"]})
    # high-fastball bat speed
    hfb = {}
    for y in (2025, 2026):
        d = sw[(sw["season"] == y) & sw["bat_speed"].notna()]
        comp = competitive(d)
        h = d[d["pitch_type"].isin(FASTBALLS) & (d["plate_z"] > HIGH_FT)]
        hfb[str(y)] = {"all_swings": {"n": int(len(h)), "mean": round(float(h.bat_speed.mean()), 1)},
                       "competitive": {"n": int(comp[h.index].sum()), "mean": round(float(h[comp[h.index]].bat_speed.mean()), 1)},
                       "two_strikes": {"n": int((h.strikes == 2).sum()), "mean": round(float(h[h.strikes == 2].bat_speed.mean()), 1)},
                       "fewer_strikes": {"n": int((h.strikes < 2).sum()), "mean": round(float(h[h.strikes < 2].bat_speed.mean()), 1)},
                       "season_competitive_mean": round(float(d[comp].bat_speed.mean()), 1)}
    hrs = json.loads((OUT / "arozarena_swings.json").read_text())
    drops = [{"play_id": x["play_id"], "season": x["season"], "drop_reason": hr_drop_reason(x)} for x in hrs]
    drop_counts = {}
    for d_ in drops:
        if d_["drop_reason"]:
            k = drop_counts.setdefault(d_["drop_reason"], {"total": 0})
            k["total"] += 1
            k[str(d_["season"])] = k.get(str(d_["season"]), 0) + 1

    res = {
        "reference": {"what": "for fastballs: his 2025 and 2026 regular-season swings at four-seamers, sinkers and cutters with a "
                              "Statcast contact point, pooled", "n": int(len(fb)),
                      "n_by_season": {str(y): int((fb.season == y).sum()) for y in (2025, 2026)},
                      "late_threshold_in": round(float(fb[INTERCEPT].quantile(LATE_BELOW / 100)), 1),
                      "saved_pct_reproduced": int((r.pct_pooled - r.saved_pct).abs().le(1).sum()),
                      "sample_fastballs_with_contact_point": int(len(r))},
        "late_rule": "a failed fastball swing in the deepest quarter of his fastball swings in the same height band "
                     "(above 3.0 ft, or at or below it), 2025 and 2026 pooled",
        "late_height_band": late_counts("pct_height_band"),
        "late_pooled_no_band": late_counts("pct_pooled"),
        "late_own_season_no_band": late_counts("pct_own_season"),
        "late_threshold_in_by_band": {"above_3ft": round(float(fb[hi_band][INTERCEPT].quantile(LATE_BELOW / 100)), 1),
                                      "at_or_below_3ft": round(float(fb[~hi_band][INTERCEPT].quantile(LATE_BELOW / 100)), 1)},
        "height_band_n": {"above_3ft": int(hi_band.sum()), "at_or_below_3ft": int((~hi_band).sum())},
        "agreement_all_fastballs": {"read_1": agree(r, "read_1_late"), "read_2": agree(r, "read_2_late")},
        "agreement_failed_fastballs": {"read_1": agree(fails, "read_1_late"), "read_2": agree(fails, "read_2_late")},
        "overturned_both_reads_late": sorted(int(s) for s in overturned.swing),
        "projection_iso_ev90": {"ev90_2026": ev90, "iso_2026": round(p["iso_2026"], 3), "iso_2027": round(proj, 3),
                                "p_match": round(float(1 - norm.cdf(p["iso_2026"], proj, p["resid_sd"])), 2)},
        "projection_iso_alone": {"iso_2027": round(proj_iso, 3),
                                 "p_match": round(float(1 - norm.cdf(p["iso_2026"], proj_iso, p["resid_sd"])), 2)},
        "cv_error_train": {k: round(v, 4) for k, v in b["cv_train"].items()},
        "woba_pitch_level": woba,
        "non_fastball_reference": {"what": "his 2025 and 2026 regular-season swings at breaking balls and offspeed "
                                             "pitches with a Statcast contact point, pooled", "n": int(len(nf)),
                                   "reproduced": sum(r_["pct"] == r_["saved_pct"] for r_ in nf_rows), "of": len(nf_rows)},
        "high_fastball_bat_speed": hfb,
        "hr_clip_drops": {"counts": drop_counts, "clips": drops},
        "swings": rows,
    }
    (OUT / "arozarena_review_checks.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    out = main(*sys.argv[1:3])
    print(json.dumps({k: v for k, v in out.items() if k != "swings"}, indent=1))
