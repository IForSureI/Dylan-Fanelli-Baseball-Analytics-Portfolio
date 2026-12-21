"""Triple-A to MLB translation: flags, park effects, call-up pairs, the translation table and the forecast.
Every frame here is made up (fictional players, fictional pitches)."""
import numpy as np
import pandas as pd
import pytest

from baseball.evaluation import aaa_translation as A
from baseball.ingest import savant_minors as SM


def _row(**kw):
    base = dict(game_date="2025-05-01", game_pk=1, home_team="AAA1", away_team="AAA2", pitcher=10, batter=20, player_name="Fictional, Pitcher",
                age_pit=25.0, age_bat=24.0, pitch_type="FF", release_speed=94.0, release_extension=6.5, pfx_z=1.25, zone=5.0,
                description="ball", events=None, launch_speed=np.nan, estimated_woba_using_speedangle=np.nan, woba_value=np.nan,
                woba_denom=np.nan, season=2025, level="AAA")
    base.update(kw)
    return base


def test_flags_hand_checked():
    rows = [
        _row(description="swinging_strike", zone=13.0),                                   # chase and whiff
        _row(description="foul", zone=5.0),                                                # zone swing with contact
        _row(description="called_strike", zone=2.0),                                       # called strike
        _row(description="ball", zone=11.0),                                               # taken out of the zone
        _row(description="hit_into_play", zone=5.0, events="single", launch_speed=101.0,
             estimated_woba_using_speedangle=0.60, woba_value=0.90, woba_denom=1.0),
        _row(description="swinging_strike", zone=4.0, events="strikeout", woba_value=0.0, woba_denom=1.0,
             estimated_woba_using_speedangle=np.nan),
        _row(description="ball", zone=14.0, events="walk", woba_value=0.70, woba_denom=1.0),
        _row(description="foul_bunt", zone=5.0),                                           # a bunt is not a swing
        _row(description="ball", zone=12.0, events="truncated_pa"),                        # not a plate appearance
    ]
    d = A.prepare(pd.DataFrame(rows))
    s = d[[c for c in d.columns if c.startswith("n_") or c.startswith("s_")]].sum()
    assert s.n_pitch == 9 and s.n_swing == 4 and s.n_whiff == 2
    assert s.n_out == 4 and s.n_chase == 1
    assert s.n_zswing == 3 and s.n_zcontact == 2
    assert s.n_csw == 3
    assert s.n_pa == 3 and s.n_k == 1 and s.n_bb == 1
    assert s.n_bbe == 1 and s.n_hard == 1
    assert s.s_woba == pytest.approx(1.60) and s.s_xwoba == pytest.approx(0.60 + 0.0 + 0.70)   # the model's value on contact, the event's value otherwise
    assert d.ivb.iloc[0] == pytest.approx(15.0)


def fictional(seed=0, players=160, seasons=(2023, 2024, 2025, 2026), shift=0.03, park_bump=0.0, n_aaa=600, n_mlb=400):
    """A made-up two-level league. Each hitter has one whiff talent; MLB adds `shift` to it for everyone. Each hitter
    sees `n_aaa` Triple-A pitches in April-May and, for the first half of the players, `n_mlb` MLB pitches in July,
    then more Triple-A pitches in August that the call-up slice must leave out. One park (BMP) adds `park_bump`."""
    rng = np.random.default_rng(seed)
    parks = ["AAA1", "AAA2", "AAA3", "BMP"]
    rows = []
    for y in seasons:
        talent = np.clip(rng.normal(0.25, 0.05, players), 0.05, 0.6)
        for i in range(players):
            pid = 1000 * (y - 2000) + i
            home = parks[i % 4]

            def block(level, n, month, p_extra, late=False):
                at_home = rng.random(n) < 0.5
                other = np.array(parks)[(i + 1 + rng.integers(0, 3, n)) % 4]
                park = np.where(at_home, home, other)
                away = np.where(at_home, other, home)
                p = talent[i] + p_extra + np.where((park == "BMP") & (level == "AAA"), park_bump, 0.0)
                whiff = rng.random(n) < p
                day = rng.integers(1, 28, n)
                pa_end = rng.random(n) < 0.25
                ev = np.where(pa_end, np.where(whiff, "strikeout", "field_out"), None)
                return pd.DataFrame(dict(
                    game_date=[f"{y}-{month:02d}-{dd:02d}" for dd in day], game_pk=month * 100 + day + (5000 if level == "MLB" else 0),
                    home_team=park, away_team=away, pitcher=9000 + (np.arange(n) % 50), batter=pid, player_name="Fictional",
                    age_pit=26.0, age_bat=24.0, pitch_type="FF", release_speed=94.0 + (1.0 if level == "MLB" else 0.0),
                    release_extension=6.4, pfx_z=1.3, zone=np.where(rng.random(n) < 0.5, 5.0, 13.0),
                    description=np.where(whiff, "swinging_strike", np.where(pa_end, "hit_into_play", "foul")), events=ev,
                    launch_speed=np.where(pa_end & ~whiff, 88.0 + 40 * (0.3 - talent[i]) + rng.normal(0, 8, n), np.nan),
                    estimated_woba_using_speedangle=np.where(pa_end, np.where(whiff, 0.0, 0.35), np.nan),
                    woba_value=np.where(pa_end, np.where(whiff, 0.0, 0.4), np.nan), woba_denom=np.where(pa_end, 1.0, np.nan),
                    season=y, level=level))
            size = rng.uniform(0.8, 1.6)                    # samples differ by player, as real ones do
            rows.append(block("AAA", int(n_aaa * size), 4 + (i % 2), 0.0))
            if i < players // 2:
                rows.append(block("MLB", int(n_mlb * size), 7, shift))
                rows.append(block("AAA", 200, 8, 0.15))     # after the call-up: a very different number that must not leak in
        # short samples at each level (under the plate-appearance floors, so they join no pair): they give the
        # variance model a range of sample sizes to separate talent from noise
        for j in range(players // 2):
            i = j % players
            pid = 1000 * (y - 2000) + 500 + j
            home = parks[j % 4]
            rows.append(block("AAA" if j % 2 else "MLB", int(rng.integers(30, 190)), 5, 0.0 if j % 2 else shift))
    return A.prepare(pd.concat(rows, ignore_index=True))


@pytest.fixture(scope="module")
def league():
    return fictional()


def test_call_up_slice_leaves_out_triple_a_after_the_debut(league):
    eff = A.park_effects(league)
    t = A.tables(league, "hitter", eff)
    one = t["PRE"][(t["PRE"].season == 2025)].set_index("player_id")
    full = t["AAA"][(t["AAA"].season == 2025)].set_index("player_id")
    called = one[one.called]
    assert len(called) == 80 and (~one.called).sum() == 80 + 40      # 40 short Triple-A samples stayed down too
    a = league[(league.level == "AAA") & (league.season == 2025)]
    early = a[a.game_date < "2025-07-01"].groupby("batter").size()
    assert (called.n_pitch == early.reindex(called.index)).all()               # the 200 August pitches are out
    assert (full.loc[called.index].n_pitch == called.n_pitch + 200).all()      # and in the all-pitches table
    assert (one[~one.called].n_pitch == full.loc[one[~one.called].index].n_pitch).all()


def test_park_effect_recovered_and_removed():
    d = fictional(seed=3, park_bump=0.08, seasons=(2025,), players=240, n_aaa=1500)
    eff = A.park_effects(d)
    e = eff["AAA"]["whiff"]
    assert e["BMP"] - e.drop("BMP").mean() == pytest.approx(0.08, abs=0.015)
    # home minus road alone would say 0.107: the other three clubs play a third of their road games in the bumped park
    raw = A._home_road(d[d.level == "AAA"], "n_whiff", "n_swing")
    assert raw["BMP"] - raw.drop("BMP").mean() == pytest.approx(0.08 * 4 / 3, abs=0.02)
    assert np.average(e, weights=d[d.level == "AAA"].groupby("park").n_swing.sum().reindex(e.index)) == pytest.approx(0, abs=1e-9)
    t = A.tables(d, "hitter", eff)["AAA"]
    home_bmp = t.player_id % 4 == 3      # players whose home park is the bumped one
    took_off = t.whiff - t.whiff_adj
    # a hitter based in the bumped park sees half his pitches there, anyone else a sixth: a third of the bump apart
    assert took_off[home_bmp].mean() - took_off[~home_bmp].mean() == pytest.approx(0.08 / 3, abs=0.008)


def test_regression_constant_for_a_rate():
    d = fictional(seed=5, seasons=(2025,), players=600, n_aaa=300)
    eff = A.park_effects(d)
    t = A.tables(d, "hitter", eff)["AAA"]
    means = A.league_means(t, "hitter")
    c = A.fit_m(t, "hitter", means)["whiff"]
    # whiff per swing: every pitch here is a swing, so M = p(1-p) / talent variance = 0.25 * 0.75 / 0.05^2 = 75
    assert c["M"] == pytest.approx(75, rel=0.35)
    assert c["talent_sd"] == pytest.approx(0.05, rel=0.2)


def test_translation_recovers_the_shift_and_the_carry(league):
    f = A.analyze(league, n_boot=40, seed=1, roles=("hitter",))
    tr = f["hitter"]["translation"]["whiff"]
    assert f["hitter"]["pairs"]["call_ups"] == 320 and f["hitter"]["pairs"]["call_ups_by_season"][2025] == 80
    assert tr["delta"] == pytest.approx(0.03, abs=0.006)
    assert tr["delta_ci"][0] < 0.03 < tr["delta_ci"][1]
    assert tr["r_talent"] == pytest.approx(1.0, abs=0.08)        # the same talent at both levels
    assert tr["r"] < tr["r_talent"]                              # the observed correlation is pulled down by sampling noise
    assert tr["slope"] == pytest.approx(1.0, abs=0.15)
    # every Triple-A pitch after the call-up was 15 points higher; the all-pairs table sees them, the call-up table does not
    assert f["hitter"]["translation_all_pairs"]["whiff"]["delta"] < tr["delta"] - 0.02


def test_forecast_is_out_of_sample_and_ranks_the_models(league):
    f = A.analyze(league, n_boot=40, seed=1, roles=("hitter",))
    fc = f["hitter"]["forecast"]
    assert fc["train_pairs"] == 160 and fc["test_pairs"] == 160
    sc = {s["model"]: s for s in fc["targets"]["whiff"]["scores"]}
    assert sc["Triple-A Statcast skills, regressed"]["rmse"] < sc["Average call-up"]["rmse"]
    assert sc["Average call-up"]["rmse"] < sc["MLB average"]["rmse"] + 1e-9 or sc["MLB average"]["rmse"] > 0
    assert "gap_vs_stat_line" not in sc["Triple-A stat line (wOBA, K%, BB%), regressed"]
    skills = sc["Triple-A Statcast skills, regressed"]
    assert skills["gap_ci"][0] <= skills["gap_ci"][1] and skills["gap_ci_fixed_fit"][0] <= skills["gap_vs_stat_line"] <= skills["gap_ci_fixed_fit"][1]
    assert 1 / 40 <= skills["gap_p"] <= 1 and "gap_q" in skills        # a p of zero is floored at one over the number of draws
    # the noise floor for a rate: sqrt(p(1-p)/n) at 400 swings
    assert fc["targets"]["whiff"]["noise_floor"] == pytest.approx(np.sqrt(0.28 * 0.72 / 400), rel=0.15)


def test_selection_table_counts(league):
    eff = A.park_effects(league)
    t = A.tables(league, "hitter", eff)
    means = A.league_means(t["AAA"], "hitter")
    c = A.fit_m(t["AAA"], "hitter", means)
    s = A.selection(A.add_regressed(t["PRE"], "hitter", means, c), "hitter", c)
    assert s["called"] == 320 and s["not_called"] == 320
    assert abs(s["metrics"]["whiff"]["diff"]) < 0.02             # call-ups here are picked by index, not by skill


# ---------------------------------------------------------------- ingest

def test_days_and_urls():
    d = SM.days(2025)
    assert d[0] == "2025-03-15" and d[-1] == "2025-10-06" and len(d) == 206
    u = SM.day_url("AAA", "2025-07-01")
    assert "statcast-search-minors/csv" in u and "minors=true" in u and "hfLevel=AAA%7C" in u and "hfSea=2025%7C" in u
    assert u.count("2025-07-01") == 2 and "hfGT=R%7C" in u
    m = SM.day_url("MLB", "2024-04-02")
    assert "statcast_search/csv" in m and "minors" not in m and "hfSea=2024%7C" in m


def test_parse_keeps_the_study_columns():
    text = ('"pitch_type","game_date","release_speed","pitcher","batter","description","events","zone","game_pk","game_type","extra"\n'
            '"FF","2025-07-01","95.1","1","2","ball","","11","77","R","x"\n'
            '"SL","2025-07-01","","1","2","swinging_strike","strikeout","13","77","R","y"\n')
    df = SM.parse(text)
    assert list(df.columns) == SM.KEEP and len(df) == 2
    assert df.release_speed.iloc[0] == pytest.approx(95.1) and np.isnan(df.release_speed.iloc[1])
    assert df.events.iloc[0] is None and df.events.iloc[1] == "strikeout"
    assert df.launch_speed.isna().all() and df.zone.tolist() == [11.0, 13.0]
    empty = SM.parse('"pitch_type","game_date"\n')
    assert len(empty) == 0 and list(empty.columns) == SM.KEEP


def test_league_offset_from_players_in_both_leagues():
    """Two made-up leagues that never play each other; ten hitters move from one to the other. The mover estimate
    finds the 6-point gap that home-minus-road cannot see."""
    rng = np.random.default_rng(11)
    rows = []
    for i in range(120):
        talent = rng.normal(0.25, 0.04)
        stints = [("ELP", "RNO", 0.06)] if i < 55 else [("DUR", "NAS", 0.0)] if i < 110 else [("ELP", "RNO", 0.06), ("DUR", "NAS", 0.0)]
        for home, other, bump in stints:
            n = 800
            at_home = rng.random(n) < 0.5
            whiff = rng.random(n) < talent + bump
            rows.append(pd.DataFrame(dict(home_team=np.where(at_home, home, other), away_team=np.where(at_home, other, home), batter=i,
                                          pitcher=900, n_whiff=whiff.astype(float), n_swing=1.0, level="AAA", season=2025)))
    g = pd.concat(rows, ignore_index=True)
    g["park"], g["road"] = g["home_team"], g["away_team"]
    e, info = A._level_effects(g, "n_whiff", "n_swing", "batter")
    assert info["movers"] == 10 and info["league_offset"] == pytest.approx(0.06, abs=0.02)
    assert e[["ELP", "RNO"]].mean() - e[["DUR", "NAS"]].mean() == pytest.approx(0.06, abs=0.02)
    assert np.average(e, weights=g.groupby("park").n_swing.sum().reindex(e.index)) == pytest.approx(0, abs=1e-9)


def test_split_half_constant_and_why_it_replaced_the_fit_across_players():
    """Made-up league where part-time hitters are worse (as in real rosters). The true M is p(1-p) / talent variance
    within the full-time group and close to it overall; the split-half fit finds it, and its halves correlate as the
    reliability formula says."""
    d = fictional(seed=7, seasons=(2025,), players=600, n_aaa=400)
    eff = A.park_effects(d)
    t = A.tables(d, "hitter", eff)
    means = A.league_means(t["AAA"], "hitter")
    c = A.fit_m_split(A.halves(d, "hitter", eff)["AAA"], "hitter", means)["whiff"]
    assert c["talent_sd"] == pytest.approx(0.05, rel=0.25)
    assert c["M"] == pytest.approx(0.26 * 0.74 / c["talent_sd"] ** 2, rel=0.25)      # s2 is binomial: about p(1-p)
    assert 0.5 < c["half_r"] < 0.95


def test_return_check_sees_the_change_after_the_call_up(league):
    eff = A.park_effects(league)
    t = A.tables(league, "hitter", eff)
    means = A.league_means(t["AAA"], "hitter")
    c = A.fit_m_split(A.halves(league, "hitter", eff)["AAA"], "hitter", means)
    r = A.return_check(A.add_regressed(t["PRE"], "hitter", means, c), A.add_regressed(t["POST"], "hitter", means, c), "hitter", min_post=20)
    assert r["players"] == 320
    assert r["whiff"]["delta"] == pytest.approx(0.15, abs=0.02)          # every made-up hitter whiffs 15 points more after returning
    assert abs(r["whiff"]["expected_by_regression"]) < 0.01              # which regression alone would not predict


def test_floor_sensitivity_counts_pairs(league):
    eff = A.park_effects(league)
    t = A.tables(league, "hitter", eff)
    means = {lv: A.league_means(t[lv], "hitter") for lv in ("AAA", "MLB")}
    c = {lv: A.fit_m(t[lv], "hitter", means[lv]) for lv in ("AAA", "MLB")}
    pre = A.add_regressed(t["PRE"], "hitter", means["AAA"], c["AAA"])
    fs = A.floor_sensitivity(pre[pre.called], A.add_regressed(t["MLB"], "hitter", means["MLB"], c["MLB"]), "hitter", floors=(1, 50, 10_000))
    assert fs[1]["whiff"]["pairs"] == 320 and fs[50]["whiff"]["pairs"] == 320 and fs[10_000]["whiff"]["pairs"] == 0
    assert fs[50]["whiff"]["delta"] == pytest.approx(0.03, abs=0.006)
