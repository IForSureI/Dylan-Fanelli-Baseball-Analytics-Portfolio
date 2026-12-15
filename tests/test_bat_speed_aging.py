"""Bat-speed aging (baseball/evaluation/bat_speed_aging.py): the math on made-up hitters, then the report's headline
numbers against its saved output."""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from baseball.evaluation import bat_speed_aging as A
from baseball.ingest.savant_bat_tracking import season_age

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "outputs" / "bat-speed-aging-2026.json"
REPORT = ROOT / "reports" / "2026-bat-speed-aging.md"


def _row(batter, season, age, swings, bs, sl=7.0, pa=400, ab=360, hits=90, tb=150):
    return dict(batter=batter, name=f"Made, Up{batter}", season=season, age=age, swings=swings, bat_speed=bs,
                swing_length=sl, pa=pa, ab=ab, hits=hits, tb=tb, hr=10)


def _panel(rows):
    d = pd.DataFrame(rows)
    d["iso"] = (d.tb - d.hits) / d.ab
    return d


def test_season_age_turns_over_on_july_1():
    assert season_age("1996-06-30", 2026) == 30          # birthday on June 30: already 30
    assert season_age("1996-07-01", 2026) == 29          # born a day later: still 29 for the season
    assert season_age("2000-01-15", 2024) == 24


def test_pairs_need_the_swing_floor_in_both_seasons_and_weight_by_the_harmonic_mean():
    d = _panel([_row(1, 2024, 25, 200, 72.0), _row(1, 2025, 26, 600, 73.0),      # a pair: +1.0 mph
                _row(2, 2024, 30, 400, 70.0), _row(2, 2025, 31, 149, 69.0),      # 149 swings: one short of the floor
                _row(3, 2024, 28, 149, 71.0), _row(3, 2025, 29, 500, 71.0)])     # short in the first season
    p = A.pairs(d)
    assert list(p.batter) == [1]
    assert p.d_bat_speed.iloc[0] == pytest.approx(1.0)
    assert p.w.iloc[0] == pytest.approx(2 / (1 / 200 + 1 / 600))                 # = 300
    assert p.w.iloc[0] == pytest.approx(300.0)
    assert len(A.pairs(d, 150, 50)) == 2                                         # the looser second-season bar lets hitter 2 in


def test_weighted_mean_and_age_bins_by_hand():
    assert A.wmean([1.0, -1.0], [300, 100]) == pytest.approx(0.5)                # (300 - 100) / 400
    assert A.age_bin(23) == "20-23" and A.age_bin(24) == "24-25" and A.age_bin(41) == "34-41"


def test_age_fit_recovers_a_known_slope_and_pair_effect():
    # change = 0.2 - 0.05 * (age - 28), plus 0.3 in the second pair of seasons, no noise
    rows = []
    for i, age in enumerate(range(21, 39)):
        for y, extra in ((2024, 0.0), (2025, 0.3)):
            b = 100 + 10 * i + (y - 2024)
            rows += [_row(b, y, age, 300, 70.0), _row(b, y + 1, age + 1, 300, 70.0 + 0.2 - 0.05 * (age - 28) + extra)]
    p = A.pairs(_panel(rows))
    f = A.age_fit(p)
    assert f["slope"] == pytest.approx(-0.05, abs=1e-9)
    assert f["at_28_first_pair"] == pytest.approx(0.2, abs=1e-9)
    assert f["pair_effects"]["2025-26"] == pytest.approx(0.3, abs=1e-9)
    assert A.expected_change(f, 30, 2025, 2024) == pytest.approx(0.2 - 0.1 + 0.3)
    by = {r["age"]: r for r in A.delta_by_age(p, boot=50)}
    assert by["20-23"]["mean"] > by["28-29"]["mean"] > by["34-41"]["mean"]


def test_change_z_is_the_change_over_the_noise_of_two_averages():
    # variance 20 mph^2 per swing, 500 swings each season: se = sqrt(20/500 + 20/500) = sqrt(0.08) = 0.2828
    z, se = A.change_z([-1.0], [500], [500], 20.0)
    assert se[0] == pytest.approx(math.sqrt(0.08)) and z[0] == pytest.approx(-1 / math.sqrt(0.08))
    assert A._p_two_sided([1.96])[0] == pytest.approx(0.05, abs=1e-3)


def test_return_model_gives_lower_odds_to_the_hitters_who_played_less():
    rng = np.random.default_rng(4)
    rows = []
    for b in range(400):
        pa = int(rng.integers(150, 650))
        rows.append(_row(b, 2024, int(rng.integers(22, 36)), 400, 71.0 + rng.normal(), pa=pa, ab=pa - 40, hits=int(pa * 0.22), tb=int(pa * 0.36)))
        if rng.random() < 0.3 + 0.001 * pa:                                     # more playing time, more likely to be back
            rows.append(_row(b, 2025, 30, 400, 71.0))
    a, fit = A.return_model(_panel(rows))
    assert fit["n"] == 400 and 0 < fit["rate"] < 1
    assert fit["coef"]["pa_z"] > 0
    assert a.p_return.between(0, 1).all()
    assert a.p_return.mean() == pytest.approx(fit["rate"], abs=1e-6)             # a logistic fit with a constant reproduces the rate


def test_power_recovers_iso_per_mph():
    rng = np.random.default_rng(2)
    rows = []
    for b in range(300):
        d = rng.normal(0, 1)
        ab = 400
        rows += [_row(b, 2024, 27, 400, 71.0, ab=ab, hits=100, tb=160),
                 _row(b, 2025, 28, 400, 71.0 + d, ab=ab, hits=100, tb=160 + int(round(ab * 0.012 * d)))]
    d_ = _panel(rows)
    out = A.power(d_, A.pairs(d_))
    assert out["same_year"]["coef"]["d_bat_speed"]["b"] == pytest.approx(0.012, abs=0.001)
    assert "next_year" not in out and "two_year" not in out                      # two seasons can't answer the later-year questions


# ---------------------------------------------------------------- the saved study

def _f():
    if not OUT.exists():
        pytest.skip("bat-speed aging study not built")
    return json.loads(OUT.read_text())


def test_saved_output_is_consistent():
    f = _f()
    assert f["seasons"] == [2024, 2025, 2026]
    assert sum(f["pairs_by_season"].values()) == f["n_pairs"]
    for key in ("bat_speed", "swing_length"):
        rows = f["by_age"][key]
        assert sum(r["n"] for r in rows) == f["n_pairs"]
        assert all(r["lo"] <= r["mean"] <= r["hi"] for r in rows)
    b = f["fit"]["bat_speed"]
    assert b["slope_lo"] < b["slope"] < b["slope_hi"] < 0
    assert f["fit"]["bat_speed_from_26"]["n"] < f["fit"]["bat_speed_from_24"]["n"] < b["n"]
    assert f["age_32_plus"]["n"] == sum(r["n"] for r in f["by_age"]["bat_speed"] if r["age"] in ("32-33", "34-41"))
    t = f["power"]["two_year"]
    assert t["n"] <= f["power"]["next_year"]["n"] and t["iso_two_years_on"]["lo"] < t["iso_two_years_on"]["b"] < t["iso_two_years_on"]["hi"]
    pt = f["survivor"]["part_time_next"]
    assert pt["under_28"]["n"] + pt["from_28"]["n"] == pt["all"]["n"] == f["survivor"]["loose"]["n"] - f["n_pairs"]
    rm = f["survivor"]["return_model"]
    assert rm["returned"] == f["n_pairs"] and rm["n"] == sum(f["qualified_by_season"][y] for y in ("2024", "2025"))
    assert f["survivor"]["bound_q25"]["n_missing"] == rm["n"] - rm["returned"]
    assert f["survivor"]["max_weight_ratio"] <= 5.0
    fl = f["fallers"]
    drops = [r["d_bat_speed"] for r in fl["largest_drops"]]
    assert drops == sorted(drops) and drops[0] < -1
    for r in fl["largest_drops"]:
        assert r["bat_speed_next"] - r["bat_speed"] == pytest.approx(r["d_bat_speed"], abs=2e-3)
        assert r["d_bat_speed"] - r["expected"] == pytest.approx(r["beyond_age"], abs=2e-3)
        assert r["swings"] >= f["min_swings"] and r["swings_next"] >= f["min_swings"]


def test_saved_panel_matches_the_saved_output():
    f = _f()
    d = A.load_panel()
    assert len(d) == f["panel_rows"]
    p = A.pairs(d)
    assert len(p) == f["n_pairs"] and p.batter.nunique() == f["n_hitters"]
    assert A.age_fit(p)["slope"] == pytest.approx(f["fit"]["bat_speed"]["slope"], abs=1e-5)
    assert A.power(d, p)["two_year"]["iso_two_years_on"]["b"] == pytest.approx(f["power"]["two_year"]["iso_two_years_on"]["b"], abs=1e-5)
    top = f["fallers"]["largest_drops"][0]
    row = p[(p.batter == top["batter"]) & (p.season == 2025)].iloc[0]
    assert row.d_bat_speed == pytest.approx(top["d_bat_speed"], abs=1e-3)


def _hu(x, places):
    """Round half up from the saved 6-decimal value, the way the report's tables are written."""
    from decimal import ROUND_HALF_UP, Decimal
    return Decimal(repr(round(x, 6))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def test_report_numbers_come_from_the_saved_output():
    f = _f()
    rep = REPORT.read_text()
    b = f["fit"]["bat_speed"]
    assert f"{f['n_pairs']} pairs of seasons from {f['n_hitters']} hitters" in rep
    assert f"{-b['slope']:.2f} mph a year for each year of age (95% interval {-b['slope_hi']:.2f} to {-b['slope_lo']:.2f})" in rep
    f24, f26, fu = f["fit"]["bat_speed_from_24"], f["fit"]["bat_speed_from_26"], f["fit"]["bat_speed_unweighted"]
    assert f"From age 24 up it is {-f24['slope']:.3f} ({-f24['slope_hi']:.3f} to {-f24['slope_lo']:.3f})" in rep
    assert f"from 26 up it is {-f26['slope']:.3f} ({-f26['slope_hi']:.3f} to {-f26['slope_lo']:.3f})" in rep
    assert f"Unweighted, the slope is {-fu['slope']:.3f}" in rep
    o = f["age_32_plus"]
    assert f"aged 32 and older changed by {o['mean']:+.2f} ({o['lo']:+.2f} to {o['hi']:+.2f}; {o['n']} pairs)" in rep
    for r in f["by_age"]["bat_speed"]:
        assert f"| {r['age']} | {r['n']} | {r['mean']:+.2f} | {r['lo']:+.2f} to {r['hi']:+.2f} |" in rep
    s = f["survivor"]
    assert (f"the slope is {-s['ipw']['fit']['slope']:.3f} mph per year of age when each pair is weighted by one over his chance of coming back, "
            f"{-s['loose']['fit']['slope']:.3f} when the second season needs only {s['loose']['min_next']} swings ({s['loose']['n']} pairs), "
            f"and {-s['bound_q25']['fit']['slope']:.3f} in a pessimistic scenario") in rep
    assert f"{100 * s['return_model']['rate']:.1f}% of qualified hitters qualified again" in rep
    assert f"{s['no_swings_next']} of the {s['bound_q25']['n_missing']} missing hitter-seasons" in rep
    c = f["power"]["same_year"]["coef"]["d_bat_speed"]
    assert f"{1000 * c['b']:.0f} points of ISO (95% interval {1000 * c['lo']:.0f} to {1000 * c['hi']:.0f})" in rep
    n = f["power"]["next_year"]["coef"]["d_bat_speed_prev"]
    assert f"{1000 * n['b']:+.1f} points per mph ({1000 * n['lo']:+.1f} to {1000 * n['hi']:+.1f})" in rep
    k = f["power"]["persistence"]["kept_per_mph"]
    assert f"{k['b']:.2f} mph ({k['lo']:.2f} to {k['hi']:.2f})" in rep
    t = f["power"]["two_year"]
    assert f"on the {t['n']} hitters" in rep
    assert f"only {_hu(1000 * t['iso_two_years_on']['b'], 1):+.1f} two years on ({_hu(1000 * t['iso_two_years_on']['lo'], 1):+.1f} to {_hu(1000 * t['iso_two_years_on']['hi'], 1):+.1f})" in rep
    for r in f["fallers"]["largest_drops"]:
        assert (f"| {r['name']} | {r['age']} | {r['bat_speed']:.1f} | {r['bat_speed_next']:.1f} | {_hu(r['d_bat_speed'], 2):+.2f} | "
                f"{_hu(r['beyond_age'], 2):+.2f} | {r['pa']} | {r['pa_next']} |") in rep
        assert r["iso_from_bat_speed"] == pytest.approx(c["b"] * r["d_bat_speed"], abs=1e-5)
    for r in f["fallers"]["free_agents"]:
        assert f"| {r['name']} | {r['age']} | {_hu(r['d_bat_speed'], 2):+.2f} |" in rep
