"""The IL early warning as a discrete-time hazard: hand-checked numbers on hand-built data, and the report's
finding 9 against its saved output. The hand-built data here is FICTIONAL (made-up pitchers, dates and placements)."""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from baseball.health import il_survival as s

ROOT = Path(__file__).resolve().parent.parent


def _il(rows):
    return pd.DataFrame(rows, columns=["person", "effective", "announced", "category"]).assign(
        effective=lambda d: pd.to_datetime(d["effective"]), announced=lambda d: pd.to_datetime(d["announced"]))


def _outings(rows):
    d = pd.DataFrame(rows, columns=["pitcher", "game_pk", "game_date", "season"])
    d["game_date"] = pd.to_datetime(d["game_date"])
    return d


# ---------------------------------------------------------------- intervals and censoring

def test_intervals_end_at_next_outing_horizon_season_end_or_placement():
    allo = _outings([
        (1, 1, "2030-05-01", 2030), (1, 2, "2030-05-06", 2030),      # next outing 5 days later
        (2, 3, "2030-05-01", 2030),                                   # arm IL effective May 4
        (3, 4, "2030-05-01", 2030),                                   # lower-body IL May 3, arm IL May 5: censored May 3
        (4, 5, "2030-05-01", 2030),                                   # no outing for 30 days: the 14-day cap
        (5, 6, "2030-09-25", 2030), (6, 7, "2030-09-28", 2030),       # season's last game is Sept. 28
    ])
    il = _il([(2, "2030-05-04", "2030-05-05", "arm"), (3, "2030-05-03", "2030-05-03", "lower"),
              (3, "2030-05-05", "2030-05-06", "arm")])
    iv = s.intervals(allo.copy(), allo, il).set_index("pitcher")
    assert iv.loc[1].iloc[0]["days"] == 5 and iv.loc[1].iloc[0]["censor_reason"] == "next_outing"
    assert iv.loc[2, "days"] == 3 and iv.loc[2, "event"] == 1 and iv.loc[2, "censor_reason"] == "arm_il"
    assert iv.loc[3, "days"] == 2 and iv.loc[3, "event"] == 0 and iv.loc[3, "censor_reason"] == "other_il"
    assert iv.loc[4, "days"] == 14 and iv.loc[4, "censor_reason"] == "horizon"
    assert iv.loc[5, "days"] == 3 and iv.loc[5, "censor_reason"] == "season_end"
    assert iv.loc[6, "days"] == 1        # an outing on the last day still gets one day at risk


def test_a_placement_on_the_outing_day_is_not_an_event():
    allo = _outings([(1, 1, "2030-05-01", 2030)])
    iv = s.intervals(allo.copy(), allo, _il([(1, "2030-05-01", "2030-05-01", "arm")]))
    assert iv["event"].iloc[0] == 0


def test_observed_14_needs_the_window_inside_the_season_and_no_other_il_first():
    allo = _outings([(1, 1, "2030-05-01", 2030), (2, 2, "2030-09-20", 2030), (3, 3, "2030-05-01", 2030),
                     (4, 4, "2030-09-20", 2030), (9, 9, "2030-09-30", 2030)])
    d = allo.copy()
    d["y"] = [0, 0, 0, 1, 0]
    d["y_effective"] = pd.to_datetime([None, None, None, "2030-09-25", None])
    il = _il([(3, "2030-05-05", "2030-05-05", "trunk"), (4, "2030-09-25", "2030-09-26", "arm")])
    known = s.observed_14(d, allo, il).tolist()
    # pitcher 1: inside, nothing else; 2: runs past Sept. 30; 3: a trunk placement first; 4: an arm placement,
    # but the window still runs past the season's end, so it's left out like pitcher 2 (no picking rows by outcome)
    assert known == [True, False, False, False, False]


# ---------------------------------------------------------------- the model

def test_cloglog_with_offset_recovers_a_constant_daily_hazard():
    # every row: 10 days at risk, a daily hazard of 0.01, so P(event) = 1 - exp(-0.1) = 0.0952
    rng = np.random.default_rng(0)
    n = 40000
    days = np.full(n, 10.0)
    y = (rng.random(n) < -math.expm1(-0.01 * 10)).astype(float)
    f = s.cloglog_fit(np.ones((n, 1)), y, np.log(days))
    # the exact MLE: exp(b) = -log(1 - ybar) / 10
    assert np.exp(f["coef"][0]) == pytest.approx(-math.log(1 - y.mean()) / 10, rel=1e-8)


def test_cloglog_hazard_ratio_by_hand_and_step_halving_on_a_rare_group():
    # group 0: 2,000 rows, 20 events; group 1: 50 rows, 10 events; one day at risk each
    # cloglog MLE per group: exp(b) = -log(1 - p), so the hazard ratio is log(0.8) / log(0.99)
    x = np.r_[np.zeros(2000), np.ones(50)]
    y = np.r_[np.ones(20), np.zeros(1980), np.ones(10), np.zeros(40)]
    f = s.cloglog_fit(np.column_stack([np.ones(len(x)), x]), y, np.zeros(len(x)), clusters=np.arange(len(x)))
    assert np.exp(f["coef"][1]) == pytest.approx(math.log(0.8) / math.log(0.99), rel=1e-6)
    assert np.isfinite(f["se"]).all()


def test_risk_is_one_minus_exp_of_fourteen_days_of_hazard():
    fit = {"coef": np.array([math.log(0.002), math.log(3.0)])}
    X = np.array([[1.0, 0.0], [1.0, 1.0]])
    assert s.risk(fit, X).tolist() == pytest.approx([-math.expm1(-0.028), -math.expm1(-0.084)])


def test_contributions_list_the_biggest_pushes_and_fold_months():
    fit = {"coef": np.array([0.0, 1.0, 0.5, 0.2, 0.3])}
    cols = ["z_velo_1", "starter", "m5", "m6"]
    d = pd.DataFrame({"z_velo_1": [2.0], "starter": [1], "m5": [1], "m6": [0]})
    ref = pd.Series({"z_velo_1": 0.0, "starter": 0.5, "m5": 0.2, "m6": 0.2})
    c = s.contributions(fit, d, cols, ref)[0]
    # velocity 1.0 * 2.0 = 2.0; starter 0.5 * 0.5 = 0.25; month 0.2 * 0.8 + 0.3 * -0.2 = 0.10
    assert [x["input"] for x in c] == ["z_velo_1", "starter", "month"]
    assert [x["log_hazard"] for x in c] == pytest.approx([2.0, 0.25, 0.10])


# ---------------------------------------------------------------- the alert budget

def test_alert_cut_gives_the_budget_on_training_scores():
    p = np.linspace(1, 0, 101)                     # 101 scores over 10 weeks
    assert s.alert_cut(p, per_week=2, weeks=10) == pytest.approx(p[19])   # the 20th highest
    assert s.alert_cut(p, per_week=0.01, weeks=10) == pytest.approx(1.0)  # at least one alert


def test_season_weeks_counts_first_to_last_scored_date():
    d = _outings([(1, 1, "2030-04-01", 2030), (1, 2, "2030-04-14", 2030), (2, 3, "2031-04-01", 2031), (2, 4, "2031-04-07", 2031)])
    assert s.season_weeks(d) == pytest.approx((14 + 7) / 7)


# ---------------------------------------------------------------- the report against its saved output

def test_report_finding_9_matches_its_saved_output():
    o = json.loads((ROOT / "reports" / "outputs" / "il-survival-2026.json").read_text())
    rep = (ROOT / "reports" / "2026-il-early-warning.md").read_text()
    S, M, C = o["sample"], o["metrics"], o["compare"]
    co = {(c["model"], c["term"]): c for c in o["coefficients"]}
    assert o["train"] == [2024, 2025] and o["test"] == 2026 and o["horizon_days"] == 14 and o["flag_mph"] == 2.0
    # the sample
    assert f"{S['intervals_train']:,} intervals on 2024–25 ({S['pitchers_train']:,} pitchers, {S['pitcher_days_train']:,} pitcher-days, {S['events_train']} arm placements)" in rep
    assert f"Scored outings are the {S['scored_test']:,} whose 14 days fit inside the season" in rep
    assert f"They hold {S['scored_test_events']} outings followed by an arm placement, from {S['scored_test_stints']} stints" in rep
    # the hazard ratios
    f = co[("flag", "velo_flag")]
    assert f"is {f['hazard_ratio']:.2f} ({f['hr_lo']:.2f} to {f['hr_hi']:.2f}) times that after an unflagged one" in rep
    assert f["hr_lo"] > 1
    v = co[("tracking", "z_velo_1")]
    assert f"velocity drop is {v['hazard_ratio']:.2f} ({v['hr_lo']:.2f} to {v['hr_hi']:.2f}) on the hazard" in rep
    # the forecast table
    for k in ("baseline", "flag", "tracking", "logistic_naive", "logistic_tracking"):
        m = M[k]
        assert f"| {m['auc']:.3f} | {m['brier']:.4f} | {m['log_loss']:.4f} | {m['calibration']['slope']:.2f} |" in rep
    fb = C["flag_vs_baseline"]["auc"]
    assert f"AUC +{fb['diff']:.3f} (+{fb['lo']:.3f} to +{fb['hi']:.3f})" in rep and fb["lo"] > 0
    tl = C["tracking_vs_baseline"]["log_loss"]
    assert f"log loss +{tl['diff']:.4f} (+{tl['lo']:.4f} to +{tl['hi']:.4f}), which is worse" in rep and tl["lo"] > 0
    bl = C["baseline_vs_logistic_naive"]["log_loss"]
    assert bl["diff"] > 0 and f"log loss +{bl['diff']:.4f}" in rep
    # the first study's saved numbers are quoted unchanged
    saved = json.loads((ROOT / "reports" / "outputs" / "il-warning-2026.json").read_text())["specs"]["arm_14"]
    assert o["original_logistic_saved"]["auc"] == saved["auc"]
    assert f"the logistic AUCs were {saved['auc']['naive']:.3f} and {saved['auc']['tracking']:.3f}" in rep
    # the alert budget
    for k in ("baseline", "flag", "tracking"):
        for n in (5, 10, 20):
            x = o["decision"][f"{k}_{n}_per_week"]["test"]
            assert f"| {n} | {x['alerts_per_week']:.1f} | {x['true_alerts']} of {x['alerts']} |" in rep
            assert f"| {x['stints_caught']} of {x['stints']} | {x['false_alarms_per_week']:.1f} |" in rep
    # the watch list
    ww, wl = o["watch_week"], o["watch_list_last_week"]
    assert f"{ww['start']} to {ww['end']}: {ww['outings']} scored outings, {ww['events']} followed" in rep
    assert len(wl) == 15 and all(f"| {r['name']} | {r['team']} | {r['date']} |" in rep for r in wl)
    assert f"**{sum(r['arm_il_within_14d'] for r in wl)} of the 15 were followed by an arm placement**" in rep
    st = o["watch_list_season_top"]
    assert f"the {len(st)} highest risks were followed by an arm placement {sum(r['arm_il_within_14d'] for r in st)} times" in rep
    # the published comparison is cited with its DOI
    assert "117 MLB pitchers who had UCL surgery between April 2018 and November 2023" in rep
    assert "doi.org/10.1177/23259671241302432" in rep
