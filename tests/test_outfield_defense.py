"""Outfield defense (baseball/evaluation/outfield_defense.py): the math on made-up data, then the report's headline
numbers against its saved output."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from baseball.evaluation import outfield_defense as O

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "outputs" / "outfield-defense-2026.json"
REPORT = ROOT / "reports" / "2026-outfield-defense.md"


def _f():
    return json.loads(OUT.read_text())


# ---------------------------------------------------------------- the math, on made-up numbers

def test_variance_model_by_hand():
    # squared deviations that sit exactly on T + s2 / n with T = 4 and s2 = 100: 104, 14, 5
    n = np.array([1.0, 10.0, 100.0])
    dev = np.sqrt(4 + 100 / n)
    T, s2 = O.variance_model(dev, n)
    assert T == pytest.approx(4) and s2 == pytest.approx(100)          # so M = s2 / T = 25


def test_variance_model_and_persistence_recover_a_simulated_league():
    rng = np.random.default_rng(3)
    k = 6000
    talent = rng.normal(0, 2.0, k)                                     # T = 4
    talent2 = 0.8 * talent + rng.normal(0, 2.0 * np.sqrt(1 - 0.8 ** 2), k)   # rho = 0.8, same spread
    n1, n2 = rng.integers(5, 150, k), rng.integers(5, 150, k)
    x1 = talent + rng.normal(0, 10 / np.sqrt(n1))                      # s2 = 100, so M = 25
    x2 = talent2 + rng.normal(0, 10 / np.sqrt(n2))
    T, s2 = O.variance_model(np.r_[x1, x2], np.r_[n1, n2])
    assert T == pytest.approx(4, rel=0.12) and s2 / T == pytest.approx(25, rel=0.2)
    assert O.persistence(x1, x2, O.harmonic(n1, n2), T) == pytest.approx(0.8, abs=0.08)


def test_harmonic_mean_and_delta_line_by_hand():
    assert O.harmonic(30, 60) == pytest.approx(40)                     # 2 * 30 * 60 / 90
    # changes of -1 at 27 and -2 at 29, equal weights: the line is -1 - 0.5 * (age - 27)
    a, b = O.delta_line([27, 29], [-1.0, -2.0], [1, 1])
    assert a == pytest.approx(-1) and b == pytest.approx(-0.5)


def test_aging_delta_regresses_year_one_before_taking_the_change():
    # one pair: +10 over 50 opportunities, then +4. With M = 50 year one is worth half: 4 - 0.5 * 10 = -1 (raw: -6)
    pr = pd.DataFrame({"player_id": [1], "age": [28.0], "oaa100_c": [10.0], "oaa100_c_n": [4.0], "opp": [50.0], "opp_n": [50.0],
                       "oaa100": [10.5], "oaa100_n": [4.5]})
    z = O.aging_deltas(pr, "oaa100", 50.0, 30)
    assert z.raw.iloc[0] == pytest.approx(-6) and z.adj.iloc[0] == pytest.approx(-1) and z.w.iloc[0] == pytest.approx(50)
    assert len(O.aging_deltas(pr, "oaa100", 50.0, 60)) == 0            # under the sample floor
    # regressed toward an age-band mean of +2 instead: 4 - (2 + 0.5 * (10 - 2)) = -2
    z = O.aging_deltas(pr.assign(oaa100=[12.0], oaa100_n=[5.0]), "oaa100", 50.0, 30, {"27-28": 2.0})
    assert z.adj.iloc[0] == pytest.approx(-2) and z.absolute.iloc[0] == pytest.approx(-7)


def test_age_bands_and_their_means():
    assert O.band_of([22, 25, 28, 30, 31, 40]).tolist() == ["24 and under", "25-26", "27-28", "29-30", "31-32", "33 and over"]
    d = pd.DataFrame({"age": [23.0, 24.0, 30.0], "oaa100_c": [4.0, 1.0, -3.0], "opp": [100, 50, 80]})
    bm = O.band_means(d, "oaa100")
    assert bm["24 and under"] == pytest.approx(3.0) and bm["29-30"] == pytest.approx(-3.0)   # (400 + 50) / 150


def test_three_year_weights_by_hand():
    d = pd.DataFrame({"player_id": [7, 7, 7], "season": [2024, 2025, 2026], "oaa": [6.0, -2.0, 4.0], "opp": [100.0, 50.0, 80.0]})
    t = O.three_year(d)
    # 2026: (5*4 + 4*-2 + 3*6) / (5*80 + 4*50 + 3*100) = 30 / 900, per 100; sample (900 / 5) = 180 season-equivalents
    assert t.oaa3.iloc[2] == pytest.approx(100 * 30 / 900) and t.opp3.iloc[2] == pytest.approx(180)
    assert t.oaa3.iloc[0] == pytest.approx(6.0) and t.opp3.iloc[0] == pytest.approx(100)   # no earlier season: itself


def test_weighted_error_and_correlation_by_hand():
    assert O.wrmse([1, 3], [0, 0], [1, 3]) == pytest.approx(np.sqrt((1 + 27) / 4))
    assert O.wcorr([1, 2, 3], [2, 4, 6], [1, 5, 2]) == pytest.approx(1)
    assert O.wcorr([1, 2, 3], [3, 2, 1], [1, 1, 1]) == pytest.approx(-1)


def test_player_bootstrap_keeps_whole_players_and_shares_a_draw():
    ids = np.array([5, 5, 9, 9, 9, 2])
    rng = np.random.default_rng(0)
    for _ in range(20):
        got = ids[O._player_boot(ids, rng)]
        u, c = np.unique(got, return_counts=True)
        assert all(cc % {5: 2, 9: 3, 2: 1}[uu] == 0 for uu, cc in zip(u, c))
    # the same picked players index a second table; a player with no rows there is skipped
    assert sorted(np.array([9, 2, 2])[O._take(O._index(np.array([9, 2, 2])), np.array([2, 5, 9, 2]))]) == [2, 2, 2, 2, 9]


def test_fill_age_and_centering():
    d = pd.DataFrame({"player_id": [1, 1, 1], "season": [2024, 2025, 2026], "age": [27.0, np.nan, 29.0]})
    assert O.fill_age(d).age.tolist() == [27, 28, 29]
    t = pd.DataFrame({"season": [2026, 2026], "oaa100": [10.0, -5.0], "opp": [100, 50], "reaction": [1.0, 0.0], "burst": [0.0, 0.0],
                      "route": [0.0, 0.0], "jump": [1.0, 0.0], "jumps": [10, 10], "sprint": [28.0, 27.0], "runs": [50, 50]})
    c = O.center(t)
    assert c.oaa100_c.tolist() == pytest.approx([5.0, -10.0])          # weighted mean (1000 - 250) / 150 = 5
    assert c.sprint_c.tolist() == pytest.approx([0.5, -0.5])


def test_runs_check_by_hand():
    d = pd.DataFrame({"pos": ["CF", "LF", "SS"], "frp": [9.0, -4.0, 5.0], "oaa_all": [10.0, -5.0, 6.0]})
    r = O.runs_check(d)
    assert r["player_seasons"] == 2 and r["runs_per_out"] == pytest.approx((90 + 20) / 125)


# ---------------------------------------------------------------- the saved output

def test_saved_output_is_coherent():
    f = _f()
    s = f["sample"]
    assert s["player_seasons"] > 3000 and s["opportunities"] == sum(s["opp_by_season"].values())
    assert s["opp_by_season"]["2020"] < 0.5 * s["opp_by_season"]["2019"]
    for k, v in f["reliability"].items():
        assert v["M_ci"][0] <= v["M"] <= v["M_ci"][1] and v["rho_ci"][0] <= v["rho"] <= v["rho_ci"][1], k
        assert v["r_regular_ci"][0] <= v["r_regular"] <= v["r_regular_ci"][1], k
        assert abs(v["r_regular"] - v["r_regular_implied"]) < 0.1, k   # the variance model reproduces the plain correlation
    for k, v in f["aging"].items():
        for kind in ("raw", "adj"):
            a = v[kind]
            assert a["at_30"] == pytest.approx(a["at_27"] + 3 * a["per_year_of_age"], abs=1e-3)
            assert sum(b["pairs"] for b in a["bands"]) == v["pairs"]
    fc = f["forecast"]
    assert fc["train_targets"][1] == 2023 and fc["test_targets"] == [2024, 2026]
    sc = {x["model"]: x for x in fc["scores"]}
    assert sc["League average"]["rmse"] == pytest.approx(fc["target_sd"], abs=1e-3)
    for g in fc["gaps"]:
        assert g["rmse_gap"] == pytest.approx(sc[g["model"]]["rmse"] - sc[g["against"]]["rmse"], abs=2e-4)
        assert g["ci"][0] <= g["rmse_gap"] <= g["ci"][1]
    p = f["projection_2027"]
    assert len(p["players"]) == p["n"] and all(x["opp_2026"] >= p["min_opp"] for x in p["players"])
    names = {x["name"] for x in p["players"]}
    assert all(a["savant_name"] in names for a in p["free_agents"])
    assert 0.8 < f["runs_check"]["runs_per_out"] < 1.0


def test_report_numbers_come_from_the_saved_output():
    f = _f()
    rep = REPORT.read_text()
    rl = f["reliability"]
    for k in ("oaa100", "burst", "sprint"):
        assert f"| {rl[k]['label']} | {rl[k]['M']:.0f} " in rep, k
        assert f"{rl[k]['r_regular']:.2f}" in rep, k
    assert f"M = {rl['oaa100']['M']:.0f} opportunities" in rep
    ag = f["aging"]
    assert f"{ag['oaa100']['adj']['at_30']:+.1f}".replace("-", "−") in rep and f"{ag['oaa100']['raw']['at_30']:+.1f}".replace("-", "−") in rep
    assert f"{ag['sprint']['adj']['at_27']:+.2f}".replace("-", "−") in rep
    for k in ("oaa100", "sprint", "reaction", "burst", "route"):
        cells = " | ".join(f"{b['change']:+.{1 if k == 'oaa100' else 2}f}" for b in ag[k]["adj"]["bands"])
        assert cells.replace("-", "−").replace("+0.00", "0.00").replace("−0.00", "0.00").replace("+0.0 ", "0.0 ").replace("−0.0 ", "0.0 ") in rep, k
    assert f"{abs(ag['sprint']['absolute_change']):.2f} ft/s in absolute terms" in rep
    for r in f["forecast"]["by_year_one_sample"]:
        assert f"| {r['pairs']} | {r['League average']:.2f} | {r[chr(76) + 'ast season' + chr(39) + 's OAA, as is']:.2f} | {r['OAA alone, regressed']:.2f} |" in rep
    sc = {x["model"]: x for x in f["forecast"]["scores"]}
    for name, x in sc.items():
        assert f"| {name} | {x['rmse']:.2f} |" in rep, name
    for g in f["forecast"]["gaps"]:
        assert f"{g['rmse_gap']:+.2f}".replace("-", "−") in rep
    assert f"{f['runs_check']['runs_per_out']:.2f} runs" in rep
    assert f"{f['sample']['player_seasons']:,} outfielder-seasons" in rep and f"{f['sample']['opportunities']:,}" in rep
    by = {x["name"]: x for x in f["projection_2027"]["players"]}
    for a in f["projection_2027"]["free_agents"]:
        x = by[a["savant_name"]]
        assert f"| {a['name']} |" in rep and f"{x['proj_2027_per_100']:+.1f}".replace("-", "−") in rep
