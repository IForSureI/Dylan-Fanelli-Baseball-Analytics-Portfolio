"""Catcher defense (baseball/evaluation/catcher_defense.py, baseball/ingest/catcher_pitches.py): the math on made-up
data, a hand-built game through the play-by-play parser, then the report's headline numbers against its saved output."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from baseball.evaluation import catcher_defense as C
from baseball.ingest import catcher_pitches as P

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "outputs" / "catcher-defense-2026.json"
REPORT = ROOT / "reports" / "2026-catcher-defense.md"


def _f():
    return json.loads(OUT.read_text())


# ---------------------------------------------------------------- the math, on made-up numbers

def _boards():
    blk = pd.DataFrame({"player_id": [1, 2, 3], "player_name": ["A", "B", "C"], "season": 2025, "pitches": [1000, 3000, 500],
                        "catcher_blocking_runs": [1, -1, 0], "x_pbwp": [10.0, 30.0, 5.0], "n_pbwp": [6, 34, 5]})
    thr = pd.DataFrame({"player_id": [1, 2], "season": 2025, "sb_attempts": [20, 60], "caught_stealing_above_average": [2.0, -2.0],
                        "est_cs_pct": [0.2, 0.2], "pop_time": ["1.90", "2.00"], "exchange_time": ["0.70", "0.75"], "arm_strength": ["85", "80"]})
    frm = pd.DataFrame({"id": [1, 2], "season": 2025, "pitches": [2000, 6000], "rv_tot": [4.0, -3.0]})
    return blk, thr, frm


def test_runs_per_block_by_hand():
    # blocks above average 4 and -4 with whole-run blocking runs 1 and -1: a block is worth a quarter of a run
    assert C.runs_per_block([4, -4, 0], [1, -1, 0]) == pytest.approx(0.25)


def test_build_and_center_by_hand():
    d, rpb = C.build(*_boards())
    assert rpb == pytest.approx(0.25)
    a, b, c = (d[d.player_id == i].iloc[0] for i in (1, 2, 3))
    assert a.baa == 4 and b.baa == -4 and c.baa == 0                     # expected minus actual
    assert a.blk_rate == pytest.approx(4.0) and a.thr_rate == pytest.approx(10.0) and a.frm_rate == pytest.approx(2.0)
    assert a.blk_rate_nv == pytest.approx(1000 ** 2 * 10 / 1000 ** 2)    # Poisson: variance of the count is the expected count
    assert a.thr_rate_nv == pytest.approx(100 ** 2 * 0.2 * 0.8 / 20)     # one draw per attempt at the expected rate
    d = C.center(d, rpb)
    # the season's weighted mean framing rate is (4 - 3) / 8000 * 1000 = 0.125 a thousand, so A is 1.875 above it
    assert d[d.player_id == 1].frm_rate_c.iloc[0] == pytest.approx(1.875)
    assert d[d.player_id == 1].framing_runs.iloc[0] == pytest.approx(1.875 * 2)       # over his 2,000 pitches
    for k, (col, ncol, *_ ) in C.PARTS.items():
        ok = d[col].notna()
        assert np.average(d[ok][f"{col}_c"], weights=d[ok][ncol]) == pytest.approx(0)
        assert d[ok][f"{k}_runs"].sum() == pytest.approx(0)
    assert np.isnan(d[d.player_id == 3].total_runs.iloc[0])              # not on the framing or throwing list: no total
    assert d[d.player_id == 2].throwing_runs.iloc[0] == pytest.approx((-2 / 60 * 100 - 0) * 60 / 100 * 0.65)


def test_known_noise_by_hand():
    # squared deviations 5 and 3 with known noise 1 and 1, equal weights: talent variance (4 + 2) / 2 = 3; s2 = 1 * 10
    T, s2 = C.known_noise(np.sqrt([5.0, 3.0]), [1.0, 1.0], [10.0, 10.0])
    assert T == pytest.approx(3) and s2 == pytest.approx(10)


def test_constants_recover_a_simulated_league():
    rng = np.random.default_rng(3)
    n_players, T, rho = 4000, 4.0, 0.8
    t1 = rng.normal(0, np.sqrt(T), n_players)
    t2 = rho * t1 + rng.normal(0, np.sqrt(T * (1 - rho ** 2)), n_players)
    rows = []
    for season, t in ((2024, t1), (2025, t2)):
        n = rng.integers(300, 4000, n_players)
        x = rng.poisson(0.01 * n)                                        # expected passed balls and wild pitches
        actual = rng.poisson(np.clip(x - t * n / 1000, 0.01, None))
        rows.append(pd.DataFrame({"player_id": np.arange(n_players), "season": season, "blk_n": n, "blk_rate": 1000 * (x - actual) / n,
                                  "blk_rate_nv": 1000 ** 2 * np.maximum(x, 1) / n ** 2}))
    d = pd.concat(rows, ignore_index=True)
    d["blk_rate_c"] = d.blk_rate - d.groupby("season").blk_rate.transform("mean")
    c = C.constants(d, C.pairs(d), "blocking")
    assert c["T"] == pytest.approx(T, rel=0.15) and c["rho_uncapped"] == pytest.approx(rho, abs=0.08)
    assert c["rho"] <= 1.0


def test_shares_sum_to_one_and_match_a_hand_case():
    # two parts that never move together, with variances 4 and 1: shares 0.8 and 0.2
    r = pd.DataFrame({"a": [2.0, -2.0, 2.0, -2.0], "b": [1.0, 1.0, -1.0, -1.0]})
    s = C.shares(r, ["a", "b"])
    assert s["a"] == pytest.approx(0.8) and s["b"] == pytest.approx(0.2)
    r["c"] = -r.b                                                         # a part that cancels another takes the share back out
    s = C.shares(r, ["a", "b", "c"])
    assert sum(s.values()) == pytest.approx(1) and s["a"] == pytest.approx(1)


def test_block_chances_and_blocks_above_average_by_hand():
    p = pd.DataFrame({"game_pk": 1, "catcher": [7, 7, 7, None], "p_throws": ["L", "R", "R", "R"], "stand": ["L", "L", "R", "R"],
                      "px": [1.0, 1.0, 0.0, 0.0], "pz": [0.2, 2.0, 0.1, 0.1], "speed": 90.0, "code": ["B", "S", "*B", "B"],
                      "on1": [True, False, True, True], "on2": False, "on3": [False, False, True, False],
                      "wp": [True, False, False, False], "pb": False})
    z = C.block_chances(p)
    assert len(z) == 2                                                    # bases empty and no catcher named are not chances
    assert z.px_arm.tolist() == [-1.0, 0.0] and z.same_side.tolist() == [1, 1] and z.away.tolist() == [1, 0]
    g = C.blocks_by_catcher(z, np.array([0.3, 0.1]))
    assert g.chances.iloc[0] == 2 and g.away.iloc[0] == 1 and g.baa.iloc[0] == pytest.approx(0.4 - 1)


# ---------------------------------------------------------------- a hand-built game through the parser

def _pitch(i, code, n, px=0.0, pz=2.0):
    return {"index": i, "isPitch": True, "pitchNumber": n, "details": {"code": code, "type": {"code": "FF"}},
            "count": {"balls": 0, "strikes": 0, "outs": 0}, "pitchData": {"startSpeed": 95.0, "coordinates": {"pX": px, "pZ": pz}}}


def _move(rid, start, end, et, idx, out=False):
    return {"movement": {"start": start, "end": end, "isOut": out}, "details": {"eventType": et, "playIndex": idx, "runner": {"id": rid}}}


def _play(ab, inning, half, events, runners):
    return {"about": {"atBatIndex": ab, "inning": inning, "halfInning": half}, "playEvents": events, "runners": runners,
            "matchup": {"pitcher": {"id": 50}, "pitchHand": {"code": "R"}, "batSide": {"code": "L"}}}


def test_parse_game_tracks_the_catcher_the_bases_and_the_pitch_that_got_away():
    box = {"teams": {"home": {"players": {"ID10": {"person": {"id": 10}, "battingOrder": "200", "allPositions": [{"abbreviation": "C"}]},
                                          "ID11": {"person": {"id": 11}, "allPositions": [{"abbreviation": "C"}]}}},
                     "away": {"players": {"ID20": {"person": {"id": 20}, "battingOrder": "500", "allPositions": [{"abbreviation": "C"}]}}}}}
    pbp = {"allPlays": [
        # top 1: a single, bases empty for both pitches
        _play(0, 1, "top", [_pitch(0, "B", 1), _pitch(1, "D", 2)], [_move(101, None, "1B", "single", 1)]),
        # top 1: runner on first; ball in the dirt gets away (action event after it), runner to second; then a strike
        _play(1, 1, "top", [_pitch(0, "*B", 1, pz=-0.2), {"index": 1, "isPitch": False, "details": {"eventType": "wild_pitch"}},
                            _pitch(2, "C", 2), _pitch(3, "X", 3)],
              [_move(101, "1B", "2B", "wild_pitch", 1), _move(102, None, None, "field_out", 3, out=True), _move(101, "2B", "3B", "field_out", 3)]),
        # bottom 1: the other team catches; bases start empty again
        _play(2, 1, "bottom", [_pitch(0, "S", 1)], []),
        # top 2: a new catcher for the home team before the first pitch; a passed ball tagged only on the runner movement
        _play(3, 2, "top", [{"index": 0, "isPitch": False, "details": {"eventType": "defensive_substitution"}, "player": {"id": 11},
                             "position": {"abbreviation": "C"}},
                            {"index": 1, "isPitch": False, "details": {"eventType": "runner_placed"}},
                            _pitch(2, "B", 1), _pitch(3, "C", 2)],
              [_move(103, None, "2B", "runner_placed", 1), _move(103, "2B", "3B", "passed_ball", 2)]),
    ]}
    r = pd.DataFrame(P.parse_game(1, pbp, box))
    assert len(r) == 6                                                    # the two balls in play are not rows
    assert r.catcher.tolist() == [10, 10, 10, 20, 11, 11]
    assert r.on1.tolist() == [False, True, False, False, False, False]
    assert r.on2.tolist() == [False, False, True, False, True, False]     # after the wild pitch; the placed runner in the 2nd
    assert r.on3.tolist() == [False, False, False, False, False, True]    # after the passed ball
    assert r.wp.tolist() == [False, True, False, False, False, False]
    assert r.pb.tolist() == [False, False, False, False, True, False]


def test_a_catcher_moved_off_the_position_is_no_longer_the_catcher():
    box = {"teams": {"home": {"players": {"ID10": {"person": {"id": 10}, "battingOrder": "200", "allPositions": [{"abbreviation": "C"}]}}},
                     "away": {"players": {}}}}
    pbp = {"allPlays": [_play(0, 1, "top", [{"index": 0, "isPitch": False, "details": {"eventType": "defensive_switch"}, "player": {"id": 10},
                                             "position": {"abbreviation": "1B"}}, _pitch(1, "B", 1)], [])]}
    assert P.parse_game(1, pbp, box)[0]["catcher"] is None


def test_a_pinch_runner_does_not_leave_the_man_he_replaced_on_base():
    box = {"teams": {"home": {"players": {"ID10": {"person": {"id": 10}, "battingOrder": "200", "allPositions": [{"abbreviation": "C"}]}}},
                     "away": {"players": {}}}}
    pbp = {"allPlays": [
        _play(0, 1, "top", [_pitch(0, "D", 1)], [_move(101, None, "1B", "single", 0)]),
        # 201 runs for 101 (no movement entry for the swap) and steals second; first base must now be empty
        _play(1, 1, "top", [_pitch(0, "B", 1), _pitch(1, "B", 2)], [_move(201, "1B", "2B", "stolen_base_2b", 0)]),
    ]}
    r = pd.DataFrame(P.parse_game(1, pbp, box))
    assert r.on1.tolist() == [True, False] and r.on2.tolist() == [False, True]


# ---------------------------------------------------------------- the saved output and the report

def test_saved_output_is_coherent():
    f = _f()
    assert f["seasons"] == [2018, 2026] and f["run_value"]["per_caught_stealing"] == 0.65
    assert 0.2 < f["run_value"]["per_block"] < 0.3
    for era in C.ERAS:
        parts = f["observed_spread"][era]["parts"]
        assert sum(p["share"] for p in parts.values()) == pytest.approx(1, abs=1e-3)
        assert sum(f["talent_spread"][era]["share"].values()) == pytest.approx(1, abs=1e-3)
        for k in C.PARTS:
            lo, hi = parts[k]["share_ci"]
            assert lo <= parts[k]["share"] <= hi
    for k in C.PARTS:
        r = f["reliability"][k]
        assert r["M"] > 0 and r["M_ci"][0] <= r["M"] <= r["M_ci"][1] and r["rho"] <= 1
        assert r["signal_share_regular"] == pytest.approx(r["regular_sample"] / (r["regular_sample"] + r["M"]), abs=1e-3)
        assert r["regular_sample"] == f["workload"][k]
    fc = f["forecast"]["by_target"]
    assert sum(fc[y]["catchers"] for y in ("2024", "2025", "2026")) == fc["all"]["catchers"]
    for v in fc.values():
        assert v["full_minus_framing_only"] == pytest.approx(v["rmse"]["full"] - v["rmse"]["framing_only"], abs=1e-3)
    t = pd.DataFrame(f["line_2027"]["table"])
    assert len(t) == f["line_2027"]["catchers"] and t.player_id.is_unique
    assert (t.p_total - (t.p_framing + t.p_blocking + t.p_throwing)).abs().max() < 1e-3
    assert sorted(t.rank_total) == list(range(1, len(t) + 1))
    chk = f["blocking_check"]
    for y in ("2024", "2025", "2026"):
        assert chk[y]["chances"] > 100_000 and 0 < chk[y]["away_rate"] < 0.02 and -1 <= chk[y]["r_baa"] <= 1


def test_report_numbers_come_from_the_saved_output():
    f, text = _f(), REPORT.read_text()
    o, ts, rel, fc, chk = f["observed_spread"], f["talent_spread"], f["reliability"], f["forecast"]["by_target"], f["blocking_check"]
    must = [f"{100 * o[e]['parts'][k]['share']:.0f}%" for e in ("2023-25", "2026") for k in C.PARTS]
    must += [f"{ts[e][k]['sd_runs']:.1f}" for e in ("2023-25", "2026") for k in C.PARTS]
    must += [f"{rel['framing']['M']:,.0f}", f"{rel['blocking']['M']:,.0f}", f"{rel['throwing']['M']:.0f}"]
    must += [f"{fc['all']['rmse']['full']:.2f}", f"{fc['all']['rmse']['framing_only']:.2f}", f"{fc['2026']['rmse']['full']:.2f}",
             f"{fc['2026']['rmse']['framing_only']:.2f}"]
    must += [f"{chk[y]['r_baa']:.2f}" for y in ("2024", "2025", "2026")]
    must += [f"pulled {f['pulled']}", f"{f['counts']['block_chances']:,}", f"{f['counts']['steal_attempts']:,}"]
    missing = [m for m in must if m not in text]
    assert not missing, missing
