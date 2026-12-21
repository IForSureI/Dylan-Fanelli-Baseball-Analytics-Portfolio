"""Which Triple-A Statcast numbers carry to the majors, and how far to discount them (2023-26).

Questions:
1. For the same player in Triple-A and then MLB in one season, how far does each Statcast number move (the
   translation), and how well does the order of players survive (the carry)?
2. Does a Triple-A Statcast line forecast a call-up's MLB results better than his Triple-A stat line?
   Everything is fit on 2023-24 call-ups and scored on 2025-26 call-ups.
3. Who gets called up? Call-ups against the Triple-A players who stayed down, on the same numbers.

Grain: one row is one pitch (Baseball Savant search CSVs, `baseball.ingest.savant_minors`). The tables are one row
per player, role (hitter or pitcher), level and season.
- A call-up pair is a player's Triple-A pitches BEFORE his first MLB game of that season, and all of his MLB pitches
  that season. Nothing from Triple-A after the call-up is used, so the pair is a forecast in time.
- Every pair, for the robustness rows, is all of a player's Triple-A and MLB pitches in one season, either order.
- Samples: a rate's own denominator (swings, batted balls, plate appearances); velocity, induced vertical break
  and extension count games (a pitcher's stuff varies by outing more than by pitch).
- Park: each number is corrected for where it was measured. A park's effect is the rate in a club's home games minus
  the rate in the same club's road games, both teams counted, pooled over 2023-26, scaled by (K - 1) / K for the K
  parks of its league and centered within the league; the gap between the two Triple-A leagues comes from players
  who appeared in both (hitters for a hitter's numbers, pitchers for a pitcher's).
- Regression: a Triple-A number is regressed toward the Triple-A season mean with M fit on Triple-A from split
  halves of each player-season's games (`fit_m_split`). The fit across players (`fit_m`) is kept for comparison only:
  it reads the gap between part-time and full-time players as noise.
- Checks on the shifts: the MLB sample floor (`floor_sensitivity`), call-ups who went back to Triple-A
  (`return_check`), and the part of the EV90 shift that is sample size (`ev90_sample_bias`).
- The zone is Statcast's `zone` 1-9 at both levels. Triple-A called balls and strikes with the automated zone or the
  challenge system in every one of these seasons and MLB added challenges in 2026, so chase, called strikes and
  walks do not measure the same thing at the two levels; they are flagged wherever they appear.

    uv run python -m baseball.evaluation.aaa_translation

Outputs: reports/outputs/aaa-statcast-translation-2026.json and reports/figures/2026-aaa-statcast-translation-*.png.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from baseball.evaluation.outfield_defense import _player_boot, _round, harmonic, variance_model, wcorr, wrmse
from baseball.ingest import savant_minors as SM
from baseball.stats import benjamini_hochberg, shrink

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "outputs" / "aaa-statcast-translation-2026.json"
FIG = ROOT / "reports" / "figures"
SEASONS = [2023, 2024, 2025, 2026]
TRAIN, TEST = (2023, 2024), (2025, 2026)
N_BOOT = 1000
PCL = {"ABQ", "ELP", "LV", "OKC", "RNO", "RR", "SAC", "SL", "SUG", "TAC"}   # Pacific Coast League clubs (Savant codes)

SWING = {"swinging_strike", "swinging_strike_blocked", "foul", "foul_tip", "hit_into_play"}
WHIFF = {"swinging_strike", "swinging_strike_blocked"}
NOT_PA = {"truncated_pa", "game_advisory", "wild_pitch", "passed_ball", "stolen_base_2b", "stolen_base_3b", "stolen_base_home",
          "caught_stealing_2b", "caught_stealing_3b", "caught_stealing_home", "pickoff_1b", "pickoff_2b", "pickoff_3b",
          "pickoff_caught_stealing_2b", "pickoff_caught_stealing_3b", "pickoff_caught_stealing_home", "other_advance",
          "pickoff_error_1b", "pickoff_error_2b", "pickoff_error_3b", "ejection", "balk"}
FASTBALLS = {"FF", "SI"}

# metric -> (numerator column, denominator column, label, unit, scale for display, ABS-sensitive)
RATE = {
    "hardhit": ("n_hard", "n_bbe", "Hard-hit rate", "pts", 100, False),
    "chase": ("n_chase", "n_out", "Chase rate", "pts", 100, True),
    "zcontact": ("n_zcontact", "n_zswing", "Zone contact", "pts", 100, False),
    "whiff": ("n_whiff", "n_swing", "Whiff per swing", "pts", 100, False),
    "csw": ("n_csw", "n_pitch", "Called strikes plus whiffs", "pts", 100, True),
    "k": ("n_k", "n_pa", "Strikeout rate", "pts", 100, False),
    "bb": ("n_bb", "n_pa", "Walk rate", "pts", 100, True),
    "woba": ("s_woba", "n_wden", "wOBA", "pts", 1000, False),
    "xwoba": ("s_xwoba", "n_wden", "xwOBA", "pts", 1000, False),
    "ev": ("s_ev", "n_bbe", "Average exit velocity", "mph", 1, False),
}
# physics: mean of a pitch-level column; the sample is games
PHYS = {
    "velo": ("release_speed", "is_fb", "Fastball velocity", "mph"),
    "ivb": ("ivb", "is_ff", "Four-seam induced vertical break", "in."),
    "ext": ("release_extension", "is_fb", "Fastball extension", "ft"),
}
LABEL = {**{k: v[2] for k, v in RATE.items()}, **{k: v[2] for k, v in PHYS.items()}, "ev90": "EV90 (90th-percentile exit velocity)"}
UNIT = {**{k: v[3] for k, v in RATE.items()}, **{k: v[3] for k, v in PHYS.items()}, "ev90": "mph"}
SCALE = {**{k: v[4] for k, v in RATE.items()}, **{k: 1 for k in PHYS}, "ev90": 1}
ABS_FLAG = {k for k, v in RATE.items() if v[5]}
ROLE_METRICS = {
    "hitter": ["ev90", "hardhit", "chase", "zcontact", "whiff", "k", "bb", "woba", "xwoba"],
    "pitcher": ["velo", "ivb", "ext", "whiff", "csw", "chase", "k", "bb", "woba", "xwoba"],
}
SAMPLE = {"ev90": "n_bbe", **{k: v[1] for k, v in RATE.items()}, "velo": "g_fb", "ivb": "g_ff", "ext": "g_fb"}
ID = {"hitter": "batter", "pitcher": "pitcher"}
MIN_PA = {"AAA": 100, "MLB": 50}     # plate appearances (batters faced for pitchers) for a pair or a forecast
MIN_N = 20                           # a metric's own sample at each level
MIN_G = 3                            # games for a physics metric
STAT = ["woba", "k", "bb"]
SKILLS = {"hitter": ["ev90", "hardhit", "chase", "zcontact", "whiff"], "pitcher": ["velo", "ivb", "ext", "whiff", "csw"]}
TARGETS = {"hitter": ["xwoba", "k", "whiff"], "pitcher": ["xwoba", "k", "whiff"]}


def wls(X, y, w) -> np.ndarray:
    """Weighted least squares; least-norm when two columns carry the same information."""
    sw = np.sqrt(np.asarray(w, float))
    return np.linalg.lstsq(X * sw[:, None], np.asarray(y, float) * sw, rcond=None)[0]


# ---------------------------------------------------------------- pitches -> flags

def prepare(p: pd.DataFrame) -> pd.DataFrame:
    """Flags derived once per pitch. Bunts are left out of the swing counts."""
    d = p.copy()
    desc = d["description"]
    d["n_pitch"] = 1.0
    d["n_swing"] = desc.isin(SWING).astype(float)
    d["n_whiff"] = desc.isin(WHIFF).astype(float)
    inz = d["zone"].between(1, 9)
    outz = d["zone"].between(11, 14)
    d["n_out"] = outz.astype(float)
    d["n_chase"] = (outz & (d["n_swing"] == 1)).astype(float)
    d["n_zswing"] = (inz & (d["n_swing"] == 1)).astype(float)
    d["n_zcontact"] = (inz & (d["n_swing"] == 1) & (d["n_whiff"] == 0)).astype(float)
    d["n_csw"] = ((desc == "called_strike") | (d["n_whiff"] == 1)).astype(float)
    ev = d["events"]
    pa = ev.notna() & ~ev.isin(NOT_PA)
    d["n_pa"] = pa.astype(float)
    d["n_k"] = (pa & ev.isin({"strikeout", "strikeout_double_play"})).astype(float)
    d["n_bb"] = (pa & (ev == "walk")).astype(float)
    wd = d["woba_denom"].fillna(0) == 1
    d["n_wden"] = wd.astype(float)
    d["s_woba"] = np.where(wd, d["woba_value"].fillna(0), 0.0)
    d["s_xwoba"] = np.where(wd, d["estimated_woba_using_speedangle"].fillna(d["woba_value"]).fillna(0), 0.0)
    bbe = (desc == "hit_into_play") & d["launch_speed"].notna()
    d["n_bbe"] = bbe.astype(float)
    d["n_hard"] = (bbe & (d["launch_speed"] >= 95)).astype(float)
    d["s_ev"] = np.where(bbe, d["launch_speed"], 0.0)
    d["ev_bbe"] = d["launch_speed"].where(bbe)
    d["is_fb"] = d["pitch_type"].isin(FASTBALLS) & d["release_speed"].notna()
    d["is_ff"] = (d["pitch_type"] == "FF") & d["pfx_z"].notna()
    d["ivb"] = 12 * d["pfx_z"]
    d["park"] = d["home_team"].astype(str)
    # Salt Lake moved to a new park in 2025
    d["road"] = d["away_team"].astype(str)
    late = (d["level"] == "AAA") & (d["season"] >= 2025)
    d.loc[late & (d["home_team"] == "SL"), "park"] = "SL25"
    d.loc[late & (d["away_team"] == "SL"), "road"] = "SL25"   # the club's road games in the same seasons
    # Tampa Bay played 2025 in a different park
    tb = (d["level"] == "MLB") & (d["season"] == 2025)
    d.loc[tb & (d["home_team"] == "TB"), "park"] = "TB25"
    d.loc[tb & (d["away_team"] == "TB"), "road"] = "TB25"
    return d


def load(seasons=SEASONS) -> pd.DataFrame:
    cols = ["game_date", "game_pk", "home_team", "away_team", "pitcher", "batter", "player_name", "age_pit", "age_bat",
            "pitch_type", "release_speed", "release_extension", "pfx_z", "zone", "description", "events", "launch_speed",
            "estimated_woba_using_speedangle", "woba_value", "woba_denom"]
    parts = [SM.load(lv, y, cols) for lv in SM.LEVELS for y in seasons]
    d = pd.concat(parts, ignore_index=True)
    d = d[d["pitcher"].notna() & d["batter"].notna()]
    return prepare(d)


# ---------------------------------------------------------------- park effects

def _home_road(d: pd.DataFrame, num: str, den: str) -> pd.Series:
    """Rate in each park's home games minus the rate in the same club's road games (both teams counted)."""
    h = d.groupby("park")[[num, den]].sum()
    r = d.groupby("road")[[num, den]].sum().reindex(h.index)
    e = h[num] / h[den].where(h[den] > 0) - r[num] / r[den].where(r[den] > 0)
    return e.fillna(0.0)


def league_offset(g: pd.DataFrame, num: str, den: str, pid: str, e: pd.Series, min_n: float = 30) -> tuple[float, int]:
    """Pacific Coast League minus International League for the same players (pooled over the seasons), after the
    within-league park effects are taken out: the mean of each mover's PCL rate minus his IL rate, weighted by the
    harmonic mean of his two samples. Returns (offset, players)."""
    pcl = g["home_team"].isin(PCL)
    adj = g[num] - g[den] * g["park"].map(e).fillna(0)
    t = pd.DataFrame({"pid": g[pid].to_numpy(), "pcl": pcl.to_numpy(), "num": adj.to_numpy(), "den": g[den].to_numpy()})
    t = t.groupby(["pid", "pcl"])[["num", "den"]].sum().unstack("pcl")
    if t.shape[1] < 4:
        return 0.0, 0
    t = t[(t[("den", True)] >= min_n) & (t[("den", False)] >= min_n)]
    if not len(t):
        return 0.0, 0
    w = harmonic(t[("den", True)], t[("den", False)])
    diff = t[("num", True)] / t[("den", True)] - t[("num", False)] / t[("den", False)]
    return float(np.average(diff, weights=w)), int(len(t))


def _level_effects(g: pd.DataFrame, num: str, den: str, pid: str) -> tuple[pd.Series, dict]:
    """Additive park effects for one level and one metric.
    1. Home minus road for each club, centered within its league. A club's road games are spread over the other
       K - 1 parks of its league, so home minus road overstates a park by K / (K - 1); I multiply by (K - 1) / K.
    2. The two Triple-A leagues do not play each other, so step 1 cannot see a gap between them. That gap comes from
       the players who appeared in both (`league_offset`) and is added to every park of the league.
    The result is centered on the level's sample-weighted mean."""
    e = _home_road(g, num, den)
    w = g.groupby("park")[den].sum().reindex(e.index).fillna(0)
    club = pd.Series(e.index, index=e.index).str.replace("SL25", "SL").str.replace("TB25", "TB")
    is_pcl = club.isin(PCL) & (g["level"].iloc[0] == "AAA")
    for grp in (is_pcl, ~is_pcl):
        if grp.any() and w[grp].sum() > 0:
            k = club[grp].nunique()
            e[grp] = (e[grp] - np.average(e[grp], weights=w[grp])) * (k - 1) / max(k, 1)
    info = {"league_offset": 0.0, "movers": 0}
    if is_pcl.any() and (~is_pcl).any():
        off, n = league_offset(g, num, den, pid, e)
        share_pcl = w[is_pcl].sum() / w.sum()
        e[is_pcl] += off * (1 - share_pcl)
        e[~is_pcl] -= off * share_pcl
        info = {"league_offset": off, "movers": n}
    return e, info


def park_effects(d: pd.DataFrame, role: str = "hitter") -> dict:
    """{level: {metric: Series by park}} of additive park effects, plus {level: {"_league": {metric: offset, movers}}}.
    The gap between the two Triple-A leagues comes from the movers of the role in question: hitters who batted in
    both leagues for a hitter's numbers, pitchers who pitched in both for a pitcher's. The two do not agree (a hitter
    moving leagues changes parks and the pitchers he faces; a pitcher changes parks and the hitters), so each role
    gets its own."""
    pid = ID[role]
    out = {}
    for lv, g in d.groupby("level"):
        eff, lg = {}, {}
        for k, (num, den, *_rest) in RATE.items():
            eff[k], lg[k] = _level_effects(g, num, den, pid)
        for k, (col, flag, *_rest) in PHYS.items():
            gg = g[g[flag] & g[col].notna()].assign(_s=lambda x: x[col], _n=1.0)
            eff[k], lg[k] = _level_effects(gg, "_s", "_n", "pitcher")
        eff["ev90"] = eff["ev"]      # the park's effect on average exit velocity stands in for its effect on the 90th percentile
        eff["_league"] = lg
        out[lv] = eff
    return out


# ---------------------------------------------------------------- player tables

def player_table(d: pd.DataFrame, role: str, eff: dict | None = None) -> pd.DataFrame:
    """One row per player in the frame (one level, one season, one slice of dates): raw metrics, park-corrected
    metrics (suffix _adj) and samples."""
    pid = ID[role]
    sums = [c for c in d.columns if c.startswith("n_") or c.startswith("s_")]
    t = d.groupby(pid)[sums].sum()
    t["games"] = d.groupby(pid)["game_pk"].nunique()
    t["first_date"] = d.groupby(pid)["game_date"].min()
    t["age"] = d.groupby(pid)["age_bat" if role == "hitter" else "age_pit"].median()
    t["pcl_share"] = d["home_team"].isin(PCL).groupby(d[pid]).mean()
    for k, (num, den, *_rest) in RATE.items():
        t[k] = t[num] / t[den].where(t[den] > 0)
    t["ev90"] = d[d["n_bbe"] == 1].groupby(pid)["ev_bbe"].quantile(0.9)
    for k, (col, flag, *_rest) in PHYS.items():
        g = d[d[flag] & d[col].notna()]
        t[k] = g.groupby(pid)[col].mean()
        t[SAMPLE[k]] = g.groupby(pid)["game_pk"].nunique()
    for g in ("g_fb", "g_ff"):
        t[g] = t[g].fillna(0) if g in t else 0.0
    if eff is not None:
        for k in set(ROLE_METRICS[role]) | {"ev"}:
            if k in PHYS:
                col, flag = PHYS[k][0], PHYS[k][1]
                g = d[d[flag] & d[col].notna()]
                share = g.assign(_e=g["park"].map(eff[k]).fillna(0)).groupby(pid)["_e"].mean()
            else:
                den = SAMPLE[k]
                g = d[d[den] == 1]
                share = g.assign(_e=g["park"].map(eff[k]).fillna(0)).groupby(pid)["_e"].mean()
            t[f"{k}_adj"] = t[k] - share.reindex(t.index).fillna(0)
    return t.reset_index().rename(columns={pid: "player_id"})


def tables(d: pd.DataFrame, role: str, eff: dict) -> dict:
    """{"AAA": all Triple-A, "MLB": all MLB, "PRE": Triple-A before the first MLB game of the season}, one row per
    player-season each."""
    pid = ID[role]
    out = {"AAA": [], "MLB": [], "PRE": [], "POST": []}
    for y, g in d.groupby("season"):
        a, m = g[g["level"] == "AAA"], g[g["level"] == "MLB"]
        first = m.groupby(pid)["game_date"].min()
        cut = a[pid].map(first)
        pre = a[a["game_date"] < cut.fillna("9999")]
        post = a[a["game_date"] > cut.fillna("9999")]      # back in Triple-A after the first MLB game of the season
        for key, frame, lv in (("AAA", a, "AAA"), ("MLB", m, "MLB"), ("PRE", pre, "AAA"), ("POST", post, "AAA")):
            t = player_table(frame, role, eff[lv])
            t["season"] = int(y)
            if key == "PRE":
                t["called"] = t["player_id"].isin(first.index)
            out[key].append(t)
    return {k: pd.concat(v, ignore_index=True) for k, v in out.items()}


def league_means(t: pd.DataFrame, role: str) -> pd.DataFrame:
    """Sample-weighted mean of each park-corrected metric by season (every player, no floor)."""
    rows = {}
    for y, g in t.groupby("season"):
        rows[int(y)] = {k: float(np.average(g[f"{k}_adj"].dropna(), weights=g.loc[g[f"{k}_adj"].notna(), SAMPLE[k]]))
                        for k in ROLE_METRICS[role] if (g.loc[g[f"{k}_adj"].notna(), SAMPLE[k]] > 0).any()}
    return pd.DataFrame(rows).T


def halves(d: pd.DataFrame, role: str, eff: dict) -> dict:
    """{level: one row per player-season with each metric and sample in two halves (suffixes _0 and _1)}. A
    player-season's games are dealt alternately to the two halves in date order."""
    pid = ID[role]
    g = d[[pid, "season", "level", "game_date", "game_pk"]].drop_duplicates().sort_values(["game_date", "game_pk"])
    g["half"] = g.groupby([pid, "season", "level"]).cumcount() % 2
    dd = d.merge(g[[pid, "season", "level", "game_pk", "half"]], on=[pid, "season", "level", "game_pk"])
    out = {}
    for lv, gl in dd.groupby("level"):
        rows = []
        for y, gy in gl.groupby("season"):
            h = [player_table(gy[gy["half"] == i], role, eff[lv]).set_index("player_id") for i in (0, 1)]
            j = h[0].join(h[1], lsuffix="_0", rsuffix="_1", how="inner").reset_index()
            j["season"] = int(y)
            rows.append(j)
        out[lv] = pd.concat(rows, ignore_index=True)
    return out


def fit_m_split(hh: pd.DataFrame, role: str, means: pd.DataFrame, min_n: float = 5) -> dict:
    """Regression constant M for each metric at one level, from split halves of the same player-season.
    The two halves share the player's talent and nothing else, so their covariance (around the season mean) is the
    talent variance T, and the squared difference between them is noise alone: E[(a - b)^2] = s2 (1/n_a + 1/n_b).
    M = s2 / T. Unlike a fit of squared deviations on 1 / n across players, this does not read the gap between
    part-time and full-time players as noise."""
    out = {}
    for k in ROLE_METRICS[role]:
        n0, n1 = hh[f"{SAMPLE[k]}_0"].to_numpy(float), hh[f"{SAMPLE[k]}_1"].to_numpy(float)
        mu = hh["season"].map(means[k]).to_numpy(float)
        a, b = hh[f"{k}_adj_0"].to_numpy(float) - mu, hh[f"{k}_adj_1"].to_numpy(float) - mu
        floor = 1 if k in PHYS else min_n
        ok = np.isfinite(a) & np.isfinite(b) & (n0 >= floor) & (n1 >= floor)
        a, b, n0, n1 = a[ok], b[ok], n0[ok], n1[ok]
        w = harmonic(n0, n1)
        T = float(np.average(a * b, weights=w))
        s2 = float(np.sum(w * (a - b) ** 2) / np.sum(w * (1 / n0 + 1 / n1)))
        out[k] = {"M": float(max(s2, 0.0) / T) if T > 0 else float("inf"), "talent_sd": float(np.sqrt(max(T, 0))),
                  "player_seasons": int(ok.sum()), "half_r": wcorr(a, b, w)}
    return out


def fit_m(t: pd.DataFrame, role: str, means: pd.DataFrame, min_n: float = 10) -> dict:
    """Regression constant M for each metric at one level: s2 / T from the squared deviations of player-seasons.
    Not used for the results (see `fit_m_split`): playing time is tied to talent, so the 1 / n term takes in talent
    differences and M comes out too large. Kept so the saved output can show both."""
    out = {}
    for k in ROLE_METRICS[role]:
        n = t[SAMPLE[k]].to_numpy(float)
        ok = t[f"{k}_adj"].notna().to_numpy() & (n >= (MIN_G if k in PHYS else min_n))
        dev = (t[f"{k}_adj"] - t["season"].map(means[k])).to_numpy(float)[ok]
        T, s2 = variance_model(dev, n[ok])
        # a negative noise term (a metric that is all signal at the sample floor) is set to zero; no talent variance means
        # no sample is enough, and M is left infinite
        out[k] = {"M": float(max(s2, 0.0) / T) if T > 0 else float("inf"), "talent_sd": float(np.sqrt(max(T, 0))), "player_seasons": int(ok.sum())}
    return out


def add_regressed(t: pd.DataFrame, role: str, means: pd.DataFrame, consts: dict) -> pd.DataFrame:
    t = t.copy()
    for k in ROLE_METRICS[role]:
        mu = t["season"].map(means[k]).to_numpy(float)
        t[f"{k}_reg"] = shrink(t[f"{k}_adj"].to_numpy(float), t[SAMPLE[k]].fillna(0).to_numpy(float), mu, consts[k]["M"])
        t[f"{k}_mu"] = mu
    return t


def pairs(a: pd.DataFrame, m: pd.DataFrame, lag: int = 0, mlb_floor: float | None = None) -> pd.DataFrame:
    """Triple-A rows joined to the same player's MLB rows `lag` seasons later, with the plate-appearance floors."""
    m2 = m.assign(season=m["season"] - lag)
    pr = a.merge(m2, on=["player_id", "season"], suffixes=("_a", "_m"))
    return pr[(pr["n_pa_a"] >= MIN_PA["AAA"]) & (pr["n_pa_m"] >= (MIN_PA["MLB"] if mlb_floor is None else mlb_floor))].reset_index(drop=True)


# ---------------------------------------------------------------- translation

def _translate_once(pr: pd.DataFrame, k: str, rel_a, rel_m) -> dict:
    na, nm = pr[f"{SAMPLE[k]}_a"].to_numpy(float), pr[f"{SAMPLE[k]}_m"].to_numpy(float)
    w = harmonic(na, nm)
    a_raw, a_reg, y = pr[f"{k}_adj_a"].to_numpy(float), pr[f"{k}_reg_a"].to_numpy(float), pr[f"{k}_adj_m"].to_numpy(float)
    r = wcorr(a_raw, y, w)
    rel = np.average(rel_a, weights=w) * np.average(rel_m, weights=w)
    b = wls(np.column_stack([np.ones(len(y)), a_reg - np.average(a_reg, weights=w)]), y, w)
    return {"delta": float(np.average(y - a_raw, weights=w)), "delta_regressed": float(np.average(y - a_reg, weights=w)),
            "slope": float(b[1]), "r": r, "r_talent": float(r / np.sqrt(rel)) if rel > 0 else float("nan"),
            "aaa_mean": float(np.average(a_raw, weights=w)), "mlb_mean": float(np.average(y, weights=w))}


def translation(pr: pd.DataFrame, role: str, c_aaa: dict, c_mlb: dict, rng, n_boot: int = N_BOOT) -> dict:
    """Per metric on the pairs: the shift (MLB minus Triple-A, same players, weighted by the harmonic mean of the two
    samples), the slope of MLB on regressed Triple-A, the observed correlation and the correlation with both samples'
    noise taken out (observed r over the root of the two reliabilities), each with a 95% player-bootstrap interval."""
    out = {}
    for k in ROLE_METRICS[role]:
        n_floor = MIN_G if k in PHYS else MIN_N
        ok = (pr[f"{SAMPLE[k]}_a"] >= n_floor) & (pr[f"{SAMPLE[k]}_m"] >= n_floor) & pr[f"{k}_adj_a"].notna() & pr[f"{k}_adj_m"].notna()
        q = pr[ok].reset_index(drop=True)
        if len(q) < 10:
            out[k] = {"pairs": int(len(q))}
            continue
        rel_a = (q[f"{SAMPLE[k]}_a"] / (q[f"{SAMPLE[k]}_a"] + c_aaa[k]["M"])).to_numpy(float)
        rel_m = (q[f"{SAMPLE[k]}_m"] / (q[f"{SAMPLE[k]}_m"] + c_mlb[k]["M"])).to_numpy(float)
        est = _translate_once(q, k, rel_a, rel_m)
        ids = q["player_id"].to_numpy()
        draws = []
        for _ in range(n_boot):
            i = _player_boot(ids, rng)
            draws.append(_translate_once(q.iloc[i], k, rel_a[i], rel_m[i]))
        res = {"pairs": int(len(q)), "players": int(q["player_id"].nunique()), "abs_sensitive": k in ABS_FLAG,
               "mean_n_aaa": float(q[f"{SAMPLE[k]}_a"].mean()), "mean_n_mlb": float(q[f"{SAMPLE[k]}_m"].mean())}
        res["by_season"] = {}
        for y, g in q.groupby("season"):
            w = harmonic(g[f"{SAMPLE[k]}_a"], g[f"{SAMPLE[k]}_m"])
            diff = (g[f"{k}_adj_m"] - g[f"{k}_adj_a"]).to_numpy(float)
            m = float(np.average(diff, weights=w))
            res["by_season"][int(y)] = {"delta": m, "se": float(np.sqrt(np.sum(w ** 2 * (diff - m) ** 2)) / w.sum()), "pairs": int(len(g))}
        res["by_league"] = {}
        for name, g in (("pcl", q[q["pcl_share_a"] >= 0.5]), ("il", q[q["pcl_share_a"] < 0.5])):
            if len(g) >= 10:
                w = harmonic(g[f"{SAMPLE[k]}_a"], g[f"{SAMPLE[k]}_m"])
                diff = (g[f"{k}_adj_m"] - g[f"{k}_adj_a"]).to_numpy(float)
                m = float(np.average(diff, weights=w))
                res["by_league"][name] = {"delta": m, "se": float(np.sqrt(np.sum(w ** 2 * (diff - m) ** 2)) / w.sum()), "pairs": int(len(g))}
        for name, v in est.items():
            res[name] = v
            if name not in ("aaa_mean", "mlb_mean"):
                vals = np.array([x[name] for x in draws], float)
                res[f"{name}_ci"] = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if np.isfinite(vals).all() else [None, None]
        out[k] = res
    return out


# ---------------------------------------------------------------- forecast

def design(pr: pd.DataFrame, feats: list[str]) -> np.ndarray:
    """Intercept plus regressed Triple-A numbers, each as a deviation from its Triple-A season mean."""
    return np.column_stack([np.ones(len(pr))] + [(pr[f"{k}_reg_a"] - pr[f"{k}_mu_a"]).to_numpy(float) for k in feats])


FORECASTS = {
    "Triple-A stat line (wOBA, K%, BB%), regressed": lambda role: STAT,
    "Triple-A xwOBA, K%, BB%, regressed": lambda role: ["xwoba", "k", "bb"],
    "Triple-A Statcast skills, regressed": lambda role: SKILLS[role],
    "Stat line plus Statcast skills": lambda role: STAT + SKILLS[role],
}
BASE = "Triple-A stat line (wOBA, K%, BB%), regressed"
SLASH = {"xwoba": "woba", "k": "k", "whiff": "k"}


def _predict(Xtr: dict, ytr, wtr, raw_tr, Xte: dict, raw_te, mlb_mean: float, raw_name: str | None) -> tuple[dict, dict]:
    """Every forecast for one target: fit on the training rows, predict the test rows. Returns (predictions, fits)."""
    preds = {"MLB average": np.full(len(raw_te), mlb_mean), "Average call-up": np.full(len(raw_te), float(np.average(ytr, weights=wtr)))}
    fits = {}
    if raw_name:
        fits["factor"] = float(np.average(ytr, weights=wtr) / np.average(raw_tr, weights=wtr))
        preds[raw_name] = fits["factor"] * raw_te
    for name in FORECASTS:
        fits[name] = wls(Xtr[name], ytr, wtr)
        preds[name] = Xte[name] @ fits[name]
    return preds, fits


def forecast(pr: pd.DataFrame, role: str, mlb_means: pd.DataFrame, rng, n_boot: int = N_BOOT) -> dict:
    """Fit on call-ups in the training seasons, score the test seasons. Weights are the MLB sample of the target.
    The interval for each gap against the stat line redraws both sets of players: the training call-ups (and refits
    every forecast) and the scored call-ups."""
    feats_all = sorted(set(STAT + SKILLS[role] + ["xwoba"]))
    ok = np.ones(len(pr), bool)
    for k in feats_all:
        ok &= pr[f"{k}_reg_a"].notna().to_numpy()
    pr = pr[ok].reset_index(drop=True)
    tr, te = pr[pr["season"].isin(TRAIN)].reset_index(drop=True), pr[pr["season"].isin(TEST)].reset_index(drop=True)
    out = {"train_pairs": int(len(tr)), "test_pairs": int(len(te)), "train_seasons": list(TRAIN), "test_seasons": list(TEST),
           "players_in_both": int(len(set(tr["player_id"]) & set(te["player_id"]))), "targets": {}}
    if len(tr) < 20 or len(te) < 20:
        return out
    Xtr = {name: design(tr, fs(role)) for name, fs in FORECASTS.items()}
    Xte = {name: design(te, fs(role)) for name, fs in FORECASTS.items()}
    tr_ids, te_ids = tr["player_id"].to_numpy(), te["player_id"].to_numpy()
    draws = [(_player_boot(tr_ids, rng), _player_boot(te_ids, rng)) for _ in range(n_boot)]
    te_season = te["season"].to_numpy()
    for tg in TARGETS[role]:
        slash = SLASH[tg]
        raw_name = None if tg == "whiff" else f"Raw Triple-A {LABEL[slash]} times one factor"
        ytr, wtr = tr[f"{tg}_adj_m"].to_numpy(float), tr[f"{SAMPLE[tg]}_m"].to_numpy(float)
        yte, wte = te[f"{tg}_adj_m"].to_numpy(float), te[f"{SAMPLE[tg]}_m"].to_numpy(float)
        raw_tr, raw_te = tr[f"{slash}_adj_a"].to_numpy(float), te[f"{slash}_adj_a"].to_numpy(float)
        mlb_mean = float(mlb_means.loc[list(TRAIN), tg].mean())
        preds, fits = _predict(Xtr, ytr, wtr, raw_tr, Xte, raw_te, mlb_mean, raw_name)
        if raw_name:
            out.setdefault("factors", {})[tg] = fits["factor"]
        coefs = {name: {"intercept": float(fits[name][0]), **{f: float(v) for f, v in zip(FORECASTS[name](role), fits[name][1:])}} for name in FORECASTS}
        gaps = {name: [] for name in preds if name != BASE}
        fixed = {name: [] for name in preds if name != BASE}       # the same gaps with the fitted forecasts held fixed
        for i, j in draws:
            pb, _ = _predict({n: X[i] for n, X in Xtr.items()}, ytr[i], wtr[i], raw_tr[i], {n: X[j] for n, X in Xte.items()}, raw_te[j], mlb_mean, raw_name)
            base_b, base_f = wrmse(pb[BASE], yte[j], wte[j]), wrmse(preds[BASE][j], yte[j], wte[j])
            for name in gaps:
                gaps[name].append(wrmse(pb[name], yte[j], wte[j]) - base_b)
                fixed[name].append(wrmse(preds[name][j], yte[j], wte[j]) - base_f)
        scores = []
        for name, p in preds.items():
            s = {"model": name, "rmse": wrmse(p, yte, wte), "r": wcorr(p, yte, wte) if np.std(p) > 0 else None}
            if name != BASE:
                g, gf = np.array(gaps[name]), np.array(fixed[name])
                s["gap_vs_stat_line"] = s["rmse"] - wrmse(preds[BASE], yte, wte)
                s["gap_ci"] = [float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))]
                # two-sided, from the draws; a p of zero is reported as the smallest the number of draws can show
                s["gap_p"] = float(max(1 / n_boot, min(1.0, 2 * min((g >= 0).mean(), (g <= 0).mean()))))
                s["gap_ci_fixed_fit"] = [float(np.percentile(gf, 2.5)), float(np.percentile(gf, 97.5))]
                s["gap_p_fixed_fit"] = float(max(1 / n_boot, min(1.0, 2 * min((gf >= 0).mean(), (gf <= 0).mean()))))
                s["gap_by_season"] = {int(y): float(wrmse(p[te_season == y], yte[te_season == y], wte[te_season == y])
                                                    - wrmse(preds[BASE][te_season == y], yte[te_season == y], wte[te_season == y])) for y in TEST}
            scores.append(s)
        # sampling noise alone: the error a perfect forecast of talent would still show at these sample sizes
        if tg in ("k", "whiff"):
            pbar = float(np.average(yte, weights=wte))
            noise = float(np.sqrt(np.average(pbar * (1 - pbar) / wte, weights=wte)))
        else:
            noise = None
        out["targets"][tg] = {"scores": scores, "coefficients": coefs, "noise_floor": noise,
                              "mean_target_sample": float(np.mean(wte)), "scale": SCALE[tg], "unit": UNIT[tg]}
    return out


# ---------------------------------------------------------------- checks on the shifts

def _wshift(pr: pd.DataFrame, k: str, a: str = "_a", m: str = "_m") -> dict:
    ok = pr[f"{k}_adj{a}"].notna() & pr[f"{k}_adj{m}"].notna() & (pr[f"{SAMPLE[k]}{a}"] > 0) & (pr[f"{SAMPLE[k]}{m}"] > 0)
    g = pr[ok]
    if len(g) < 5:
        return {"pairs": int(len(g))}
    w = harmonic(g[f"{SAMPLE[k]}{a}"], g[f"{SAMPLE[k]}{m}"])
    diff = (g[f"{k}_adj{m}"] - g[f"{k}_adj{a}"]).to_numpy(float)
    mean = float(np.average(diff, weights=w))
    return {"delta": mean, "se": float(np.sqrt(np.sum(w ** 2 * (diff - mean) ** 2)) / w.sum()), "pairs": int(len(g))}


def floor_sensitivity(called: pd.DataFrame, mlb: pd.DataFrame, role: str, floors=(1, 50, 150)) -> dict:
    """The shift when the MLB sample a pair needs is 1, 50 (the report's floor) or 150 plate appearances. A hitter
    who struggles is sent back sooner, so a higher floor keeps the call-ups who did better."""
    return {int(fl): {k: _wshift(pairs(called, mlb, mlb_floor=fl), k) for k in ROLE_METRICS[role]} for fl in floors}


def return_check(pre: pd.DataFrame, post: pd.DataFrame, role: str, min_post: float = 50) -> dict:
    """Call-ups who went back to Triple-A the same season: their Triple-A number after the return minus before the
    call-up, beside the change the regression step expected for them (regressed minus observed, before the call-up).
    Same level on both sides, so this is how much of the pre-call-up number was a hot stretch. The group is chosen
    too (they were sent back), so it is a caution on the regression step, not a replacement for it."""
    pr = pre[pre["called"] & (pre["n_pa"] >= MIN_PA["AAA"])].merge(post[post["n_pa"] >= min_post], on=["player_id", "season"], suffixes=("_a", "_m"))
    out = {"players": int(len(pr))}
    for k in ROLE_METRICS[role]:
        r = _wshift(pr, k)
        if "delta" in r:
            ok = pr[f"{k}_adj_a"].notna() & pr[f"{k}_adj_m"].notna() & (pr[f"{SAMPLE[k]}_a"] > 0) & (pr[f"{SAMPLE[k]}_m"] > 0)
            g = pr[ok]
            r["expected_by_regression"] = float(np.average(g[f"{k}_reg_a"] - g[f"{k}_adj_a"], weights=harmonic(g[f"{SAMPLE[k]}_a"], g[f"{SAMPLE[k]}_m"])))
        out[k] = r
    return out


def ev90_sample_bias(d: pd.DataFrame, pr: pd.DataFrame, rng, reps: int = 20) -> dict:
    """A 90th percentile from fewer batted balls reads lower, and a call-up has fewer in MLB than in Triple-A. For
    each pair I cut the Triple-A batted balls (before the call-up) to the MLB count at random and take EV90 again;
    the average drop is the part of the EV90 shift that is sample size."""
    a = d[(d["level"] == "AAA") & (d["n_bbe"] == 1)][["batter", "season", "game_date", "ev_bbe"]]
    a = a.merge(pr[["player_id", "season", "first_date_m", "n_bbe_m", "n_bbe_a"]], left_on=["batter", "season"], right_on=["player_id", "season"])
    a = a[a["game_date"] < a["first_date_m"]]
    drops, ws = [], []
    for _, g in a.groupby(["player_id", "season"]):
        ev, n_m = g["ev_bbe"].to_numpy(float), int(g["n_bbe_m"].iloc[0])
        if n_m < MIN_N or len(ev) < MIN_N or n_m >= len(ev):
            continue
        full = np.quantile(ev, 0.9)
        drops.append(np.mean([np.quantile(rng.choice(ev, n_m, replace=False), 0.9) for _ in range(reps)]) - full)
        ws.append(harmonic(len(ev), n_m))
    return {"pairs_cut": int(len(drops)), "mean_drop_mph": float(np.average(drops, weights=ws)) if drops else None}


# ---------------------------------------------------------------- who gets called up

def selection(pre: pd.DataFrame, role: str, consts: dict) -> dict:
    """Triple-A players with the plate-appearance floor before any call-up: those who reached MLB later that season
    against those who did not, on the same park-corrected Triple-A numbers (difference in talent SDs)."""
    q = pre[pre["n_pa"] >= MIN_PA["AAA"]]
    out = {"called": int(q["called"].sum()), "not_called": int((~q["called"]).sum()), "metrics": {}}
    for k in ROLE_METRICS[role] + ["age"]:
        col = "age" if k == "age" else f"{k}_adj"
        w = q["n_pa"] if k == "age" else q[SAMPLE[k]]
        ok = q[col].notna() & (w > 0)
        c, n = q[ok & q["called"]], q[ok & ~q["called"]]
        if not len(c) or not len(n):
            continue
        mc, mn = float(np.average(c[col], weights=w[c.index])), float(np.average(n[col], weights=w[n.index]))
        out["metrics"][k] = {"called": mc, "not_called": mn, "diff": mc - mn,
                             "diff_talent_sd": None if k == "age" or not consts[k]["talent_sd"] else (mc - mn) / consts[k]["talent_sd"]}
    return out


# ---------------------------------------------------------------- league and park

def league_gap(d: pd.DataFrame) -> dict:
    """Triple-A rates in Pacific Coast League parks against International League parks, raw (every pitch)."""
    a = d[d["level"] == "AAA"]
    pcl = a["home_team"].isin(PCL)
    out = {}
    for k, (num, den, *_rest) in RATE.items():
        out[k] = {"pcl": float(a.loc[pcl, num].sum() / max(a.loc[pcl, den].sum(), 1)), "il": float(a.loc[~pcl, num].sum() / max(a.loc[~pcl, den].sum(), 1))}
    for k, (col, flag, *_rest) in PHYS.items():
        g = a[a[flag] & a[col].notna()]
        out[k] = {"pcl": float(g.loc[g["home_team"].isin(PCL), col].mean()), "il": float(g.loc[~g["home_team"].isin(PCL), col].mean())}
    return out


def park_table(eff: dict, k: str, level: str = "AAA", top: int = 4) -> dict:
    e = eff[level][k].sort_values()
    return {"low": {p: float(v) for p, v in e.head(top).items()}, "high": {p: float(v) for p, v in e.tail(top)[::-1].items()},
            "sd": float(e.std())}


# ---------------------------------------------------------------- 2026 board

# the feature set behind each board column: the one that scored best on the 2025-26 call-ups for that target.
# Pitchers get no xwOBA column: no Triple-A line forecast a call-up's xwOBA allowed better than the average did.
BOARD = {"hitter": {"xwoba": ["xwoba", "k", "bb"], "k": STAT, "whiff": STAT + SKILLS["hitter"]},
         "pitcher": {"k": STAT, "whiff": SKILLS["pitcher"]}}


def board(pre: pd.DataFrame, allpairs: pd.DataFrame, role: str, mlb: pd.DataFrame, season: int = 2026, top: int = 10) -> list[dict]:
    """Players with at least 200 Triple-A plate appearances (batters faced) in `season` before any call-up and under
    50 in MLB that season, with the MLB line the forecasts expect (fit on every call-up pair, 2023-26). Hitters are
    ranked by expected xwOBA, high to low; pitchers by expected strikeout rate, high to low."""
    fs_all = sorted({k for fs in BOARD[role].values() for k in fs})
    ok = np.ones(len(allpairs), bool)
    for k in fs_all:
        ok &= allpairs[f"{k}_reg_a"].notna().to_numpy()
    tr = allpairs[ok]
    if len(tr) < 20:
        return []
    seen = mlb[(mlb["season"] == season) & (mlb["n_pa"] >= MIN_PA["MLB"])]["player_id"]
    cand = pre[(pre["season"] == season) & (pre["n_pa"] >= 2 * MIN_PA["AAA"]) & ~pre["player_id"].isin(seen)].copy()
    for k in fs_all:
        cand = cand[cand[f"{k}_reg"].notna()]
    cand = cand.rename(columns={f"{k}_{s}": f"{k}_{s}_a" for k in ROLE_METRICS[role] for s in ("reg", "mu")})
    for tg, fs in BOARD[role].items():
        b = wls(design(tr, fs), tr[f"{tg}_adj_m"].to_numpy(float), tr[f"{SAMPLE[tg]}_m"].to_numpy(float))
        cand[f"exp_{tg}"] = design(cand, fs) @ b
    cand = cand.sort_values("exp_xwoba" if role == "hitter" else "exp_k", ascending=False).head(top)
    keep = ["player_id", "age", "n_pa", "called"] + [f"exp_{tg}" for tg in BOARD[role]] + [f"{k}_adj" for k in ["xwoba", "woba", "k", "bb"] + SKILLS[role]]
    return [{c: (None if isinstance(v, float) and not np.isfinite(v) else v) for c, v in r.items()} for r in cand[keep].to_dict("records")]


def names(ids: list[int]) -> dict:
    """Player names for a list of MLBAM ids from the MLB Stats API people endpoint."""
    import urllib.request
    out = {}
    ids = sorted({int(i) for i in ids})
    for i in range(0, len(ids), 100):
        url = "https://statsapi.mlb.com/api/v1/people?personIds=" + ",".join(str(x) for x in ids[i:i + 100])
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
            for p in json.load(r).get("people", []):
                out[int(p["id"])] = {"name": p["fullName"], "org": None}
    return out


# ---------------------------------------------------------------- where the plate location is measured

DEPTH_DAYS = {2023: "2023-07-05", 2024: "2024-07-02", 2025: "2025-07-01", 2026: "2026-07-01"}


def depth_check(days: dict = DEPTH_DAYS) -> dict:
    """Where Statcast measures plate_x and plate_z at each level and season, on one day of games each: the median
    miss (inches) between the fitted flight and the listed release point when the plate location is taken at the
    front of the plate (17 in. from the back point) or at mid-plate (8.5 in.). The depth with a miss near zero is the
    one in use. Needs the trajectory columns, so each day's full CSV is fetched again."""
    import io

    from baseball.edge import tunneling as T
    out = {}
    for lv in SM.LEVELS:
        for y, day in days.items():
            d = pd.read_csv(io.StringIO(SM._get(SM.day_url(lv, day))), low_memory=False).dropna(subset=T.TRAJ).copy()
            miss = T.anchor_check(d, depths_in=(17.0, 8.5))
            out[f"{lv}_{y}"] = {"day": day, "pitches": int(len(d)), "miss_front_in": miss["17.0"], "miss_mid_plate_in": miss["8.5"],
                                "measured_at": "front of the plate" if miss["17.0"] < miss["8.5"] else "mid-plate"}
    return out


# ---------------------------------------------------------------- run

def analyze(d: pd.DataFrame, n_boot: int = N_BOOT, seed: int = 2026, roles=("hitter", "pitcher")) -> dict:
    """Everything the report quotes, from a prepared pitch frame."""
    rng = np.random.default_rng(seed)
    f = {"seasons": [int(d["season"].min()), int(d["season"].max())],
         "sample": {f"{lv}_{int(y)}": {"pitches": int(len(g)), "games": int(g["game_pk"].nunique())} for (lv, y), g in d.groupby(["level", "season"])},
         "floors": {"pa": MIN_PA, "metric_n": MIN_N, "physics_games": MIN_G},
         "league_gap": league_gap(d)}
    for role in roles:
        eff = park_effects(d, role)
        t = tables(d, role, eff)
        hh = halves(d, role, eff)
        means = {lv: league_means(t[lv], role) for lv in ("AAA", "MLB")}
        consts = {lv: fit_m_split(hh[lv], role, means[lv]) for lv in ("AAA", "MLB")}
        reg = {"AAA": add_regressed(t["AAA"], role, means["AAA"], consts["AAA"]),
               "PRE": add_regressed(t["PRE"], role, means["AAA"], consts["AAA"]),
               "POST": add_regressed(t["POST"], role, means["AAA"], consts["AAA"]),
               "MLB": add_regressed(t["MLB"], role, means["MLB"], consts["MLB"])}
        called = reg["PRE"][reg["PRE"]["called"]]
        pr_up = pairs(called, reg["MLB"])
        pr_all = pairs(reg["AAA"], reg["MLB"])
        pr_next = pairs(reg["AAA"], reg["MLB"], lag=1)
        show = ("woba", "xwoba", "ev", "whiff", "k") if role == "hitter" else ("ivb", "velo", "woba", "xwoba", "whiff", "k")
        r = {"constants": consts,
             "constants_across_players": {lv: fit_m(t[lv], role, means[lv]) for lv in ("AAA", "MLB")},   # the fit I replaced, kept for comparison
             "level_means": {lv: {int(y): row.dropna().to_dict() for y, row in means[lv].iterrows()} for lv in means},
             "league_offset": eff["AAA"]["_league"], "parks": {k: park_table(eff, k) for k in show},
             "pairs": {"call_ups": int(len(pr_up)), "call_up_players": int(pr_up["player_id"].nunique()),
                       "all_same_season": int(len(pr_all)), "next_season": int(len(pr_next)),
                       "called_with_triple_a_floor": int((called["n_pa"] >= MIN_PA["AAA"]).sum()),
                       "call_ups_by_season": {int(y): int(n) for y, n in pr_up.groupby("season").size().items()}},
             "translation": translation(pr_up, role, consts["AAA"], consts["MLB"], rng, n_boot),
             "translation_all_pairs": translation(pr_all, role, consts["AAA"], consts["MLB"], rng, max(50, n_boot // 5)),
             "translation_next_season": translation(pr_next, role, consts["AAA"], consts["MLB"], rng, max(50, n_boot // 5)),
             "floor_sensitivity": floor_sensitivity(called, reg["MLB"], role),
             "return_check": return_check(reg["PRE"], reg["POST"], role),
             "forecast": forecast(pr_up, role, means["MLB"], rng, n_boot),
             "selection": selection(reg["PRE"], role, consts["AAA"]),
             "board": board(reg["PRE"], pr_up, role, reg["MLB"]) if role == "hitter" else []}
        if role == "hitter":
            r["ev90_sample_bias"] = ev90_sample_bias(d, pr_up, rng)
        f[role] = r
    # the forecast gaps against the stat line are one family of comparisons: Benjamini-Hochberg across all of them
    rows = [s for role in roles for t in f[role]["forecast"].get("targets", {}).values() for s in t["scores"] if s["model"] in FORECASTS and s["model"] != BASE]
    for key in ("gap_p", "gap_p_fixed_fit"):
        for s, q in zip(rows, benjamini_hochberg([s[key] for s in rows]) if rows else []):
            s[key.replace("_p", "_q")] = float(q)
    f["forecast_comparisons"] = len(rows)
    return f


def main(pulled: str | None = None) -> dict:
    d = load()
    f = analyze(d)
    man = json.loads(SM.MANIFEST.read_text())
    f["pulled"] = sorted({v["pulled"] for v in man.values()})
    f["built"] = date.today().isoformat()
    f["source"] = "Baseball Savant Statcast Search and Minors Search (Triple-A), pitch-level CSVs, regular seasons 2023-26"
    try:
        f["plate_depth"] = depth_check()
    except Exception:
        f["plate_depth"] = None
    ids = [r["player_id"] for role in ("hitter", "pitcher") for r in f[role]["board"]]
    try:
        nm = names(ids)
    except Exception:
        nm = {}
    for role in ("hitter", "pitcher"):
        for r in f[role]["board"]:
            r["name"] = nm.get(int(r["player_id"]), {}).get("name", f"#{int(r['player_id'])}")
    f = _round(f, 5)
    OUT.write_text(json.dumps(f, indent=1, ensure_ascii=False) + "\n")
    figures(f)
    return f


# ---------------------------------------------------------------- figures

def figures(f: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    INK, MUTED, GRID, GREEN, CLAY, GREY = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#1d5c3f", "#b4532a", "#c9c9c9"
    for ttf in (ROOT / "assets" / "fonts").glob("RobotoCondensed-*.ttf"):
        font_manager.fontManager.addfont(str(ttf))
    plt.rcParams.update({"font.family": "Roboto Condensed", "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    FIG.mkdir(parents=True, exist_ok=True)
    pulled = f["pulled"][-1]

    # 1. how much of the order of players carries: correlation with sampling noise removed
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), dpi=200, facecolor="white")
    for ax, role in zip(axes, ("hitter", "pitcher")):
        tr = f[role]["translation"]
        ks = sorted([k for k in tr if tr[k].get("r_talent") is not None and tr[k]["r_talent_ci"][0] is not None], key=lambda k: tr[k]["r_talent"])
        y = np.arange(len(ks))
        v = np.array([tr[k]["r_talent"] for k in ks])
        lo = np.array([tr[k]["r_talent_ci"][0] for k in ks]); hi = np.array([tr[k]["r_talent_ci"][1] for k in ks])
        top = 1.3
        ax.errorbar(np.minimum(v, top), y, xerr=[np.minimum(v, top) - np.clip(lo, 0, top), np.clip(hi, 0, top) - np.minimum(v, top)], fmt="none", ecolor=MUTED, elinewidth=1.1, capsize=2.5, zorder=3)
        ax.scatter(np.minimum(v, top), y, s=52, color=[GREY if tr[k]["abs_sensitive"] else GREEN for k in ks], edgecolor=INK, linewidth=0.6, zorder=4)
        ax.scatter([tr[k]["r"] for k in ks], y, s=26, facecolor="white", edgecolor=MUTED, linewidth=0.9, zorder=4)
        ax.set_yticks(y)
        ax.set_yticklabels([LABEL[k].replace(" (90th-percentile exit velocity)", "") for k in ks], fontsize=9.5, color=INK)
        ax.axvline(1, color=MUTED, lw=1)
        ax.set_xlim(0, top)
        ax.grid(True, axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_title(f"{'Hitters' if role == 'hitter' else 'Pitchers'} ({f[role]['pairs']['call_ups']} call-ups)", loc="left", fontsize=11, fontweight="bold", color=INK)
    axes[0].set_xlabel("Correlation between a call-up's Triple-A number and his MLB number", loc="left", fontsize=9.5)
    fig.suptitle("What carries from Triple-A to the majors", x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 0.012, "Filled dot: correlation with both samples' noise taken out (95% player-bootstrap interval); open dot: as observed. Grey: the number depends on how balls and strikes were called at each level.\n"
             f"Triple-A before the call-up against MLB after it, same season, 2023-26. Data: Baseball Savant, pulled {pulled}. Chart: Dylan Fanelli", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 0.93))
    fig.savefig(FIG / "2026-aaa-statcast-translation-carry.png", facecolor="white")
    plt.close(fig)

    # 2. out-of-sample error by forecast, hitters and pitchers, MLB xwOBA and strikeout rate
    fig, axes = plt.subplots(2, 2, figsize=(13, 7.2), dpi=200, facecolor="white")
    for row, role in zip(axes, ("hitter", "pitcher")):
        for ax, tg in zip(row, ("xwoba", "k")):
            t = f[role]["forecast"]["targets"][tg]
            sc = t["scores"][::-1]
            vals = [s["rmse"] * t["scale"] for s in sc]
            best = min(vals)
            ax.barh([s["model"] for s in sc], vals, color=[GREEN if v == best else GREY for v in vals], edgecolor=INK, linewidth=0.6, height=0.62)
            for i, v in enumerate(vals):
                ax.text(v + max(vals) * 0.01, i, f"{v:.1f}", va="center", fontsize=9, color=INK)
            ax.set_xlim(0, max(vals) * 1.1)
            ax.tick_params(axis="y", labelsize=8.5)
            ax.grid(True, axis="x", color=GRID, lw=0.8)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            who = "Hitters" if role == "hitter" else "Pitchers"
            ax.set_title(f"{who}: MLB {LABEL[tg]}{' allowed' if role == 'pitcher' and tg == 'xwoba' else ''} ({f[role]['forecast']['test_pairs']} call-ups scored)",
                         loc="left", fontsize=10.5, fontweight="bold", color=INK)
    axes[1][0].set_xlabel("Error in points (weighted RMSE; lower is better)", loc="left", fontsize=9.5)
    fig.suptitle("Forecasting a call-up's MLB line from Triple-A, scored on 2025-26", x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 0.012, f"Every forecast is fit on 2023-24 call-ups and uses only Triple-A pitches thrown before the call-up. Data: Baseball Savant, pulled {pulled}. Chart: Dylan Fanelli", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(FIG / "2026-aaa-statcast-translation-forecast.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    r = main()
    for role in ("hitter", "pitcher"):
        print(role, r[role]["pairs"])
        for k, v in r[role]["translation"].items():
            print(f"  {k:9s} n={v['pairs']:4d} shift={v['delta'] * SCALE[k]:+7.2f} slope={v['slope']} r={v['r']} r_talent={v['r_talent']}")
        for tg, t in r[role]["forecast"]["targets"].items():
            for s in t["scores"]:
                print(f"  {tg:6s} {s['model']:48s} rmse={s['rmse'] * t['scale']:.2f}")
