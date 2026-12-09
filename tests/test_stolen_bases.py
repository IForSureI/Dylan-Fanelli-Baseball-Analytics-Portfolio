"""Stolen bases in the pitch-timer era (baseball/evaluation/stolen_bases.py): the math on made-up data, then the
report's headline numbers against its saved output."""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from baseball.evaluation import stolen_bases as S
from baseball.stats import binomial_glm

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "outputs" / "stolen-bases-2026.json"
REPORT = ROOT / "reports" / "2026-stolen-bases-pitch-timer.md"


def test_binomial_glm_recovers_known_coefficients():
    rng = np.random.default_rng(1)
    x = rng.normal(size=4000)
    n = rng.integers(1, 30, 4000)
    p = 1 / (1 + np.exp(-(0.5 + 0.8 * x)))
    k = rng.binomial(n, p)
    beta, se, z = binomial_glm(np.column_stack([np.ones_like(x), x]), k, n, np.arange(4000) // 4)
    assert beta[0] == pytest.approx(0.5, abs=0.05) and beta[1] == pytest.approx(0.8, abs=0.05)
    assert (se > 0).all() and z[1] > 10


def test_binomial_glm_matches_the_closed_form_with_one_group_variable():
    # two groups and a dummy: the fit must reproduce each group's raw log-odds exactly
    k, n = np.array([30, 60]), np.array([100, 100])
    beta, _, _ = binomial_glm(np.array([[1.0, 0.0], [1.0, 1.0]]), k, n, [0, 1])
    assert beta[0] == pytest.approx(math.log(30 / 70)) and beta[0] + beta[1] == pytest.approx(math.log(60 / 40))


def test_run_expectancy_and_break_even_by_hand():
    # three plate appearances: bases empty 0 out (inning scores 1 later), runner on first 0 out, runner on second 0 out
    pa = pd.DataFrame({
        "on_1b": [np.nan, 1, np.nan, np.nan], "on_2b": [np.nan, np.nan, 1, np.nan], "on_3b": [np.nan] * 4,
        "outs_when_up": [0, 0, 0, 1], "bat_score": [0, 0, 0, 0], "end_score": [0.5, 1.0, 1.2, 0.3]})
    re = S.run_expectancy(pa)
    assert re.loc[("___", 0)] == 0.5 and re.loc[("1__", 0)] == 1.0 and re.loc[("_2_", 0)] == 1.2
    # steal of second with nobody out: (RE(1__,0) - RE(___,1)) / (RE(_2_,0) - RE(___,1)) = 0.7 / 0.9
    full = pd.Series({("1__", 0): 1.0, ("_2_", 0): 1.2, ("___", 1): 0.3, ("__3", 0): 1.4,
                      ("1__", 1): .6, ("_2_", 1): .7, ("___", 2): .1, ("__3", 1): .9,
                      ("1__", 2): .25, ("_2_", 2): .33, ("__3", 2): .36})
    be = S.break_even(full)
    assert be["2b_0"] == pytest.approx(0.7 / 0.9)
    assert be["2b_2"] == pytest.approx(0.25 / 0.33)            # with two out, caught = the inning's over (RE 0)
    assert be["3b_0"] == pytest.approx(0.9 / 1.1)


def _runners():
    """Made-up runners: the after era succeeds more at every speed; the mix of speeds is the same."""
    rows = []
    for era, bump in (("before", 0.0), ("after", 0.6)):
        for i, spd in enumerate(np.linspace(25, 30, 40)):
            p = 1 / (1 + np.exp(-(1.0 + 0.3 * (spd - 28) + bump)))
            att = 20
            rows.append({"player_id": f"{era}{i}", "era": era, "sprint_speed": spd, "n_init": 2000, "att": att,
                         "n_sb": round(att * p), "n_cs": att - round(att * p)})
    d = pd.DataFrame(rows)
    return d


def test_decomposition_puts_a_same_speed_gain_on_the_rules():
    d = _runners()
    out = S.decompose(d, 28.0, "success")
    assert out["rules"] > 0.05 and abs(out["who_ran"]) < 0.01
    assert out["before"] + out["who_ran"] + out["rules"] == pytest.approx(out["after"])


def test_break_even_speed_inverts_the_success_curve():
    params = np.array([1.0, 0.2, 0.3, -0.05])
    sp = S.break_even_speed(params, 28.0, 0.74)
    assert S.success_at(params, 28.0, sp["before"], False) == pytest.approx(0.74, abs=1e-3)
    assert S.success_at(params, 28.0, sp["after"], True) == pytest.approx(0.74, abs=1e-3)
    assert sp["after"] < sp["before"]


# ---------------------------------------------------------------- the saved study

def _f():
    if not OUT.exists():
        pytest.skip("stolen-base study not built")
    return json.loads(OUT.read_text())


def test_saved_output_is_consistent():
    f = _f()
    for key in ("success_decomp", "attempt_decomp"):
        x = f[key]
        assert x["before"] + x["who_ran"] + x["rules"] == pytest.approx(x["after"], abs=2e-4)
        for k in ("who_ran", "rules"):
            lo, hi = x["ci"][k]
            assert lo <= x[k] <= hi, (key, k)
    for v in f["break_even"].values():
        assert 0.5 < v < 1
    for k, v in f["year_to_year"].items():
        assert v["ci"][0] <= v["r"] <= v["ci"][1], k
    lg = {r["season"]: r for r in f["league"]}
    assert set(lg) == set(range(2016, 2027))
    assert all(0.6 < r["success"] < 0.9 for r in lg.values())
    assert 0.6 < f["runner_coverage"]["before"] < 0.85 and 0.6 < f["runner_coverage"]["after"] < 0.85


def test_report_numbers_come_from_the_saved_output():
    f = _f()
    rep = REPORT.read_text()
    e = f["league_era"]
    assert f"{e['before']['attempts_per_team_game']:.2f} steal attempts per game in 2016–22 to {e['after']['attempts_per_team_game']:.2f}" in rep
    assert f"{100 * e['before']['success']:.1f}% to {100 * e['after']['success']:.1f}%" in rep
    s = f["success_decomp"]
    assert f"+{100 * s['who_ran']:.1f} points" in rep and f"+{100 * s['rules']:.1f}" in rep
    assert f"+{100 * s['ci']['rules'][0]:.1f} to +{100 * s['ci']['rules'][1]:.1f}" in rep
    b = f["break_even_speed"]
    assert f"from {b['before']:.1f} ft/s" in rep and f"to {b['after']:.1f} (" in rep
    yy = f["year_to_year"]
    assert f"r = {yy['attempt_rate']['r']:.2f}" in rep and f"r = {yy['success_rate']['r']:.2f}" in rep
    be = f["break_even"]
    assert f"| Second (runner on first only) | {100 * be['2b_0']:.1f}% | {100 * be['2b_1']:.1f}% | {100 * be['2b_2']:.1f}% |" in rep
    assert f"{f['re_plate_appearances']:,} plate appearances" in rep
    sh = f["share_faster_than_break_even_2026"]
    assert f"{100 * sh['after']:.1f}%" in rep and f"{100 * sh['before']:.1f}%" in rep
    top = f["leaders_2026"][0]
    assert f"| {top['sb']} | {top['cs']} |" in rep
