import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from baseball.edge import tunneling as T

SAVED = Path(__file__).resolve().parents[1] / "reports" / "outputs" / "pitch-tunneling-2026.json"


def _pitch(**kw):
    """A made-up pitch: no acceleration, 100 ft/s straight at the plate, released at y = 55 ft."""
    base = dict(vx0=0.0, vy0=-100.0, vz0=0.0, ax=0.0, ay=0.0, az=0.0, plate_x=0.0, plate_z=2.5,
                release_pos_x=0.0, release_pos_y=55.0, release_pos_z=2.5)
    base.update(kw)
    return base


def test_plate_time_straight_and_decelerating():
    # No drag: (50 - 17/12) ft at 100 ft/s
    assert math.isclose(float(T.plate_time(-100.0, 0.0)), (50 - 17 / 12) / 100, rel_tol=1e-12)
    # With drag: t must solve 50 - 130 t + 14 t^2 = 17/12
    t = float(T.plate_time(-130.0, 28.0))
    assert math.isclose(50 - 130 * t + 14 * t * t, 17 / 12, abs_tol=1e-9)
    assert 0.38 < t < 0.40                                      # (130 - sqrt(16900 - 2720.67)) / 28 = 0.3891


def test_position_is_anchored_at_the_plate_and_linear_without_acceleration():
    # 2 ft/s to the right and 4 ft/s down, crossing the plate at x = 0.5, z = 2.0
    d = pd.DataFrame([_pitch(vx0=2.0, vz0=-4.0, plate_x=0.5, plate_z=2.0)])
    x, y, z = T.position(d, 0.0)
    assert math.isclose(x[0], 0.5) and math.isclose(z[0], 2.0) and math.isclose(y[0], 17 / 12)
    # 0.167 s earlier: 0.167 * 2 ft further left, 0.167 * 4 ft higher, 16.7 ft further out
    x, y, z = T.position(d, 0.167)
    assert math.isclose(x[0], 0.5 - 0.334) and math.isclose(z[0], 2.0 + 0.668)
    assert math.isclose(y[0], 17 / 12 + 16.7)


def test_position_with_acceleration():
    # az = -32 ft/s^2, level at y = 50 (vz0 = 0). Plate time tp = 0.48583 s.
    # 0.1 s before the plate, u = tp - 0.1: z = plate_z + 0.5 * (-32) * (u^2 - tp^2)
    d = pd.DataFrame([_pitch(az=-32.0)])
    tp = (50 - 17 / 12) / 100
    _, _, z = T.position(d, 0.1)
    assert math.isclose(z[0], 2.5 - 16 * ((tp - 0.1) ** 2 - tp**2), rel_tol=1e-12)
    assert z[0] > 2.5                                           # it was higher before it fell to the plate


def test_add_flight_release_check_and_both_anchors_agree():
    # A consistent pitch: the listed release point lies on the fitted path, so the miss is zero and the commit
    # point is the same whether I fly back from the plate or forward from release.
    d = pd.DataFrame([_pitch(vx0=2.0, vz0=-4.0, plate_x=0.5, plate_z=2.0)])
    tp, t_rel = (50 - 17 / 12) / 100, -0.05                     # release at y = 55 is 0.05 s before y = 50
    d["release_pos_x"] = 0.5 + 2.0 * (t_rel - tp)
    d["release_pos_z"] = 2.0 - 4.0 * (t_rel - tp)
    f = T.add_flight(d)
    assert math.isclose(f["flight"][0], tp + 0.05)
    assert f["release_miss_in"][0] < 1e-9
    assert math.isclose(f["cx_167"][0], f["cx_rel"][0]) and math.isclose(f["cz_167"][0], f["cz_rel"][0])
    # Listed release point 1 inch higher than the path: the miss is 1 inch, and the fit is below it
    d2 = d.copy()
    d2["release_pos_z"] += 1 / 12
    f2 = T.add_flight(d2)
    assert math.isclose(f2["release_miss_in"][0], 1.0, rel_tol=1e-9)
    assert math.isclose(f2["release_miss_z_in"][0], -1.0, rel_tol=1e-9)


def _season():
    """Two plate appearances in one game and one in another, all one pitcher against right-handed batters."""
    rows = []
    def add(game, ab, n, ptype, px, pz, desc="ball", pitcher=1, batter=10):
        rows.append(dict(_pitch(plate_x=px, plate_z=pz), game_pk=game, at_bat_number=ab, pitch_number=n, pitcher=pitcher,
                         batter=batter, pitch_type=ptype, description=desc, stand="R", p_throws="R", season=2025,
                         family=T.GROUP[ptype], release_speed=95.0 if ptype == "FF" else 85.0, sz_top=3.5, sz_bot=1.5))
    add(1, 1, 1, "FF", 0.0, 2.5, "called_strike")
    add(1, 1, 2, "SL", 0.5, 2.5, "swinging_strike")          # pair: FF > SL
    add(1, 1, 3, "SL", 0.5, 1.5, "foul")                     # pair: SL > SL
    add(1, 2, 1, "FF", -1.0, 3.5, "ball", batter=11)
    add(1, 2, 3, "SL", 0.0, 2.5, "ball", batter=11)          # pitch 2 is missing (an automatic ball): not a pair
    add(2, 1, 1, "FF", 1.0, 2.5, "ball", batter=12)
    add(2, 1, 2, "CH", 0.0, 2.5, "hit_into_play", batter=12)  # pair: FF > CH
    return T.add_flight(pd.DataFrame(rows))


def test_pairs_adjacency_separations_and_lead():
    p = T.pairs(_season())
    assert list(p["prev_type"] + ">" + p["pitch_type"]) == ["FF>SL", "SL>SL", "FF>CH"]
    # Every made-up pitch flies straight with no sideways or vertical velocity, so it is at its plate location all the
    # way: tunnel separation = plate separation. FF (0, 2.5) then SL (0.5, 2.5): 0.5 ft = 6 in.
    assert math.isclose(p["tunnel"][0], 6.0) and math.isclose(p["plate_sep"][0], 6.0)
    assert math.isclose(p["tunnel"][1], 12.0)                  # SL (0.5, 2.5) then SL (0.5, 1.5): 1 ft
    assert math.isclose(p["rel_sep"][0], 0.0)
    assert math.isclose(p["dvelo"][0], -10.0)                  # 85 after 95
    assert p["prev_called"][0] == 1 and p["prev_whiff"][1] == 1 and p["prev_swing"][1] == 1
    # Lead partner of the first pair's target is the third pitch of that plate appearance; the last pitch has none
    assert math.isclose(p["lead_tunnel"][0], 12.0) and np.isnan(p["lead_tunnel"][1]) and np.isnan(p["lead_tunnel"][2])
    # Location in zone units: height (2.5 - 2.5) / 2 = 0; previous pitch of the FF > CH pair was 1 ft off the middle
    assert math.isclose(p["pz"][0], 0.0) and math.isclose(p["ppx"][2], 1.0)


def test_placebo_partner_same_pitcher_type_side_other_plate_appearance():
    d = _season()
    p = T.pairs(d)
    # FF > SL in game 1, PA 1: the real previous pitch is the FF at (0, 2.5). The pitcher's other fastballs to
    # right-handed batters are at (-1, 3.5) and (1, 2.5), both in other plate appearances. From the SL at (0.5, 2.5):
    #   to (-1, 3.5): hypot(1.5, 1.0) ft = 21.63 in;  to (1, 2.5): 0.5 ft = 6 in
    assert any(math.isclose(p["placebo_tunnel"][0], v, rel_tol=1e-6) for v in (12 * math.hypot(1.5, 1.0), 6.0))
    # SL > SL: the other sliders are the pair's own first pitch and target (same plate appearance) and the one in
    # PA 2, at (0, 2.5). From the target at (0.5, 1.5): hypot(0.5, 1.0) ft = 13.42 in
    assert math.isclose(p["placebo_tunnel"][1], 12 * math.hypot(0.5, 1.0), rel_tol=1e-6)


def test_placebo_is_missing_when_the_only_candidates_are_in_the_same_plate_appearance():
    d = _season()
    d = d[~((d["game_pk"] == 1) & (d["at_bat_number"] == 2))].reset_index(drop=True)   # drop the PA with the other slider
    p = T.pairs(d)
    assert np.isnan(p["placebo_tunnel"][1])                    # SL > SL: no slider outside this plate appearance


def test_frame_samples_and_outcomes():
    p = T.pairs(_season())
    p["zone"] = [5, 14, 5]
    p["balls"], p["strikes"], p["x_whiff"], p["delta_run_exp"] = 0, 1, 0.25, [-0.1, 0.0, 0.2]
    p["pfx_x"], p["pfx_z"], p["release_spin_rate"] = 0.0, 1.0, 2400.0
    w = T.frame(p, "whiff")                                    # different-type pairs, swings: FF>SL (miss), FF>CH (in play)
    assert list(w["y"]) == [100.0, 0.0]
    assert math.isclose(w["stuff"].iloc[0], math.log(0.25 / 0.75))
    assert len(T.frame(p, "whiff", "same")) == 1               # the SL>SL foul
    c = T.frame(p, "chase", "all")                             # one pitch outside the zone (zone 14), swung at
    assert list(c["y"]) == [100.0]
    t = T.frame(p, "take")                                     # in-zone, different types: neither was a called strike
    assert list(t["y"]) == [0.0, 0.0]
    r = T.frame(p, "rv", "all")
    assert list(r["y"]) == [10.0, -0.0, -20.0]                 # pitcher's side, per 100 pitches


def test_fit_recovers_a_planted_effect_and_the_contrast():
    # y = 30 - 2 * tunnel + 0.5 * placebo + pitcher effect + noise. Expect -2, +0.5 and a contrast of -2.5.
    rng = np.random.default_rng(0)
    n = 6000
    d = pd.DataFrame({"pitcher": rng.integers(0, 60, n), "batter": rng.integers(0, 80, n)})
    d["tunnel"], d["placebo_tunnel"], d["ctrl"] = rng.normal(10, 5, n), rng.normal(10, 5, n), rng.normal(0, 1, n)
    d["y"] = 30 - 2.0 * d["tunnel"] + 0.5 * d["placebo_tunnel"] + 3 * d["ctrl"] + d["pitcher"] * 0.7 + rng.normal(0, 4, n)
    d["pairkey"], d["bkey"], d["count"], d["fzone"] = d["pitcher"].astype(str), d["batter"].astype(str), "0-0", "f|5"
    res = T.fit(d, ["tunnel", "placebo_tunnel"], controls=["ctrl"], contrast=("tunnel", "placebo_tunnel")).set_index("term")
    assert abs(res.loc["tunnel", "coef"] + 2.0) < 0.05 and abs(res.loc["placebo_tunnel", "coef"] - 0.5) < 0.05
    assert abs(res.loc["tunnel minus placebo_tunnel", "coef"] + 2.5) < 0.07
    assert res.loc["tunnel", "var_left"] > 0.9                 # the controls and fixed effects are unrelated to it
    # Per-SD reporting: with scale 5 in. per unit the coefficient and its error are five times larger
    r5 = T.fit(d, ["tunnel"], controls=["ctrl"], scale={"tunnel": 5.0}).iloc[0]
    r1 = T.fit(d, ["tunnel"], controls=["ctrl"]).iloc[0]
    assert math.isclose(r5["coef"], 5 * r1["coef"], rel_tol=1e-9) and math.isclose(r5["se"], 5 * r1["se"], rel_tol=1e-9)


def test_between_and_repeatability_on_made_up_pitchers():
    # 40 pitchers, one pair each. Whiffs above expected fall 1 point per inch of average tunnel separation.
    rng = np.random.default_rng(1)
    t = pd.DataFrame({"pitcher": np.arange(40), "player_name": "x", "season": 2026, "prev_type": "FF", "pitch_type": "SL",
                      "pairs": 300, "swings": 200.0})
    t["tunnel_in"] = rng.normal(11, 1, 40)
    t["plate_in"], t["release_in"] = rng.normal(20, 2, 40), rng.normal(2, 0.3, 40)
    t["x_whiffs"] = 60.0
    t["whiffs"] = 60.0 - 2.0 * (t["tunnel_in"] - 11)           # 2 whiffs per 200 swings = 1 point per inch
    t["t_odd"], t["t_even"] = t["tunnel_in"] + 0.1, t["tunnel_in"] - 0.1
    t["n_odd"] = t["n_even"] = 150
    b = T.between(t).set_index(["model", "term"])
    assert math.isclose(b.loc[("tunnel only", "tunnel"), "coef_per_in"], -1.0, abs_tol=1e-6)
    r = T.repeatability(t)
    assert r["split_half_r"] > 0.999 and r["rows"] == 40


@pytest.mark.skipif(not SAVED.exists(), reason="saved output not present")
def test_saved_output_is_consistent():
    s = json.loads(SAVED.read_text())
    dev, test = pd.DataFrame(s["dev"]), pd.DataFrame(s["test_2026"])
    assert set(dev["test"]) == set(test["test"]) == set(T.TESTS)
    for t in (dev, test, pd.DataFrame(s["pooled"])):
        # intervals are coef +- 1.96 se, and every contrast equals the difference of its two rows
        assert np.allclose(t["lo"], t["coef"] - 1.96 * t["se"], atol=2e-4)
        for name, g in t.groupby("test"):
            c = g[g["term"].str.contains(" minus ")]
            if len(c):
                a, b = c["term"].iloc[0].split(" minus ")
                diff = g.loc[g["term"] == a, "coef"].iloc[0] - g.loc[g["term"] == b, "coef"].iloc[0]
                assert math.isclose(c["coef"].iloc[0], diff, abs_tol=2e-4)
    # the scale is one development SD of tunnel separation, the same for every tunnel term and both blocks
    sd = s["scales_in_per_sd"]["tunnel"]
    assert 4 < sd < 8
    assert np.allclose(test.loc[test["term"].str.startswith(("tunnel", "placebo_tunnel", "lead_tunnel")) & test["per_in"].notna(), "per_in"], sd, atol=1e-4)
    # the forecast rows: the comparison row equals the difference of the two models' losses
    f = pd.DataFrame(s["forecast_2026"]).set_index("model")
    assert math.isclose(f.loc["real path minus placebo path", "loss_change"],
                        f.loc["real path", "log_loss"] - f.loc["placebo path", "log_loss"], abs_tol=2e-5)
    assert f.loc["base", "log_loss"] < f.loc["league whiff rate", "log_loss"]
    # 2026 was never in a development fit: the development block has fewer swings than the pooled block
    n = lambda t: int(t.loc[t["test"] == "H1 whiff, tunnel", "n"].iloc[0])  # noqa: E731
    assert n(dev) + n(test) == pytest.approx(n(pd.DataFrame(s["pooled"])), rel=0.01)
    assert len(s["bh_2026"]) == 6 and all(r["q"] >= r["p"] - 1e-12 for r in s["bh_2026"])


def test_anchor_depth_moves_the_path_and_the_check_finds_it():
    # A pitch falling 4 ft/s whose plate_z = 2.0 is measured at mid-plate (8.5 in. deep), not at the front (17 in.).
    # The front edge is 8.5 in. = 8.5/12 ft earlier, 0.0070833 s at 100 ft/s, so the ball is 4 * 0.0070833 ft higher there.
    d = pd.DataFrame([_pitch(vz0=-4.0, plate_z=2.0)])
    d["y_anchor"] = 8.5 / 12
    _, y, z = T.position(d, 0.0)
    assert math.isclose(y[0], 17 / 12) and math.isclose(z[0], 2.0 + 4.0 * (8.5 / 12) / 100, rel_tol=1e-12)
    # Put the listed release point on that path: the check's miss is zero at 8.5 in. and not at 17 in.
    t_front, t_rel = (50 - 17 / 12) / 100, -0.05
    d["release_pos_z"] = z[0] - 4.0 * (t_rel - t_front)
    miss = T.anchor_check(d.drop(columns="y_anchor"))
    assert miss["8.5"] < 1e-9
    assert math.isclose(miss["17.0"], 12 * 4.0 * (8.5 / 12) / 100, rel_tol=1e-9)      # 0.34 in.
    assert T.ANCHOR_Y == {2026: 8.5 / 12}
