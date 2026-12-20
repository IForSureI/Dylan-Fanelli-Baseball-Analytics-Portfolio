"""Pitch tunneling: does a pitch do better when its path matches the previous pitch's path until the hitter commits?

The plan is reports/2026-pitch-tunneling-plan.md, committed before any outcome was fit.

  uv run bb tunneling build 2024 2025     # pairs for the development seasons -> data/edge/tunneling/pairs_<season>.parquet
  uv run bb tunneling fit-dev             # development fit, 2024-25
  uv run bb tunneling build 2026          # pairs for the test season (after the development run is committed)
  uv run bb tunneling fit-2026            # the test, run once
  uv run bb tunneling describe            # pair table, pitcher table, repeatability, between-pitcher fit
  uv run bb tunneling save --pulled DATE  # everything the report quotes -> reports/outputs/pitch-tunneling-2026.json
  uv run bb tunneling figure

Definitions:
- Flight: Statcast's nine-parameter fit (position, velocity and acceleration at y = 50 ft, constant acceleration),
  anchored at the measured plate crossing (plate_x, plate_z at the front of the plate, y = 17/12 ft).
- Commit point: where the ball is 0.167 s before it reaches the front of the plate (0.150 and 0.175 s as sensitivity).
- Pair: two pitches in a row in one plate appearance from one pitcher. The second pitch is the target.
- Tunnel separation: distance in inches, in the plane facing the hitter (x and z), between the two pitches at their
  own commit points. Plate separation and release separation are the same distance at the plate and at release.
- Placebo partner: for each target, a pitch from the same pitcher, season, pitch type and batter side as the real
  previous pitch, drawn from a different plate appearance. The hitter never saw it before this pitch.
- Lead partner: the next pitch of the same plate appearance. The hitter had not seen it yet.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from baseball.edge.familiarity import GROUP
from baseball.edge.shape_exposure import SWINGS, WHIFFS
from baseball.stats import absorb

SEASONS = (2024, 2025, 2026)
DEV = (2024, 2025)
TEST = 2026
OUT = Path(__file__).resolve().parents[2] / "data" / "edge" / "tunneling"
SAVED = Path(__file__).resolve().parents[2] / "reports" / "outputs" / "pitch-tunneling-2026.json"

Y50 = 50.0               # Statcast reports velocity and acceleration at y = 50 ft
Y_PLATE = 17.0 / 12.0    # front of home plate, where plate_x and plate_z are measured
# Where Statcast measures plate_x and plate_z. Through 2025 the fitted path meets them at the front of the plate; in
# 2026 it meets them at mid-plate, 8.5 in. from the back point (found on the data: see `anchor_check`).
ANCHOR_Y = {2026: 8.5 / 12.0}
COMMIT = 0.167           # seconds before the front of the plate
COMMIT_SENS = (0.150, 0.175)

RAW_COLUMNS = [
    "game_pk", "game_date", "game_year", "game_type", "at_bat_number", "pitch_number", "pitcher", "batter", "player_name",
    "p_throws", "stand", "pitch_type", "description", "type", "zone", "balls", "strikes", "delta_run_exp",
    "release_speed", "release_spin_rate", "release_extension", "release_pos_x", "release_pos_y", "release_pos_z", "arm_angle",
    "pfx_x", "pfx_z", "plate_x", "plate_z", "sz_top", "sz_bot", "vx0", "vy0", "vz0", "ax", "ay", "az",
]
TRAJ = ["vx0", "vy0", "vz0", "ax", "ay", "az", "plate_x", "plate_z", "release_pos_x", "release_pos_y", "release_pos_z"]
NOT_A_PITCH = {"pitchout", "intent_ball", "swinging_pitchout", "foul_pitchout", "automatic_ball", "automatic_strike"}
BUNTS = {"foul_bunt", "missed_bunt", "bunt_foul_tip"}

FE = ["pairkey", "bkey", "count", "fzone"]
CONTROLS = ["px", "pz", "px2", "pz2", "pxz", "velo", "ivb", "hb_arm", "spin", "stuff", "dvelo", "prev_swing", "prev_whiff",
            "prev_called", "pitch_number"]
PREV_LOC = ["ppx", "ppz", "ppx2", "ppz2", "ppxz"]


# ---------------------------------------------------------------- flight

def plate_time(vy0, ay, y_from: float = Y50, y_to: float = Y_PLATE):
    """Seconds from y_from to y_to on y(t) = y_from + vy0 t + ay t^2 / 2 (vy0 is negative: toward the plate)."""
    vy0, ay = np.asarray(vy0, float), np.asarray(ay, float)
    disc = vy0**2 - 2.0 * ay * (y_from - y_to)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = (-vy0 - np.sqrt(disc)) / ay
        straight = -(y_from - y_to) / vy0
    return np.where(np.abs(ay) < 1e-9, straight, t)


def position(d: pd.DataFrame, before_plate) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(x, y, z) in feet `before_plate` seconds before each pitch reaches the front of the plate.

    The fit is anchored at the measured plate crossing: plate_x and plate_z at depth `y_anchor` (a column, in feet;
    the front of the plate when the column is absent, in which case position(d, 0) returns plate_x and plate_z)."""
    tf = plate_time(d["vy0"], d["ay"])                            # time from y = 50 to the front of the plate
    tp = plate_time(d["vy0"], d["ay"], Y50, d["y_anchor"].to_numpy(float)) if "y_anchor" in d else tf
    s = np.asarray(before_plate, float)
    u = tf - s                                                    # time since y = 50
    x = d["plate_x"].to_numpy(float) + d["vx0"].to_numpy(float) * (u - tp) + 0.5 * d["ax"].to_numpy(float) * (u**2 - tp**2)
    z = d["plate_z"].to_numpy(float) + d["vz0"].to_numpy(float) * (u - tp) + 0.5 * d["az"].to_numpy(float) * (u**2 - tp**2)
    y = Y50 + d["vy0"].to_numpy(float) * u + 0.5 * d["ay"].to_numpy(float) * u**2
    return x, y, z


def add_flight(d: pd.DataFrame) -> pd.DataFrame:
    """Plate time, flight time from release, the commit-point position for each commit time, and how far the
    fit lands from the measured release point (a check on the reconstruction)."""
    d = d.copy()
    tp = plate_time(d["vy0"], d["ay"])
    t_rel = plate_time(d["vy0"], d["ay"], Y50, d["release_pos_y"].to_numpy(float))    # negative: release is behind y = 50
    d["t_plate"] = tp
    d["flight"] = tp - t_rel
    d["fx"], _, d["fz"] = position(d, 0.0)                          # where it crosses the front of the plate
    for c in (COMMIT, *COMMIT_SENS):
        x, y, z = position(d, c)
        tag = f"{int(round(c * 1000))}"
        d[f"cx_{tag}"], d[f"cz_{tag}"] = x, z
        if c == COMMIT:
            d["cy"] = y
    rx, _, rz = position(d, d["flight"].to_numpy(float))
    d["release_miss_in"] = 12.0 * np.hypot(rx - d["release_pos_x"], rz - d["release_pos_z"])
    d["release_miss_z_in"] = 12.0 * (rz - d["release_pos_z"])
    # The same commit point reached from the other end: start at the listed release point and fly forward.
    tau = (d["flight"] - COMMIT).to_numpy(float)
    for a, v, acc, r in (("x", "vx0", "ax", "release_pos_x"), ("z", "vz0", "az", "release_pos_z")):
        v_rel = d[v].to_numpy(float) + d[acc].to_numpy(float) * t_rel
        d[f"c{a}_rel"] = d[r].to_numpy(float) + v_rel * tau + 0.5 * d[acc].to_numpy(float) * tau**2
    return d


def anchor_check(d: pd.DataFrame, depths_in=(17.0, 8.5, 0.0)) -> dict:
    """Median miss (inches) between the fitted path and the listed release point when plate_x and plate_z are taken
    to be measured at each depth (inches from the back point of the plate). The right depth is the one near zero."""
    out = {}
    for depth in depths_in:
        f = add_flight(d.assign(y_anchor=depth / 12.0))
        out[str(depth)] = float(f["release_miss_in"].median())
    return out


# ---------------------------------------------------------------- data

def load(season: int) -> pd.DataFrame:
    """Regular-season pitches with a complete trajectory fit, in game order."""
    from baseball.ingest.league import load_season

    d = load_season(season, RAW_COLUMNS)
    d = d[d["game_type"].eq("R")].drop_duplicates(["game_pk", "at_bat_number", "pitch_number"])
    d = d[~d["description"].isin(NOT_A_PITCH) & d["pitch_type"].notna() & ~d["pitch_type"].isin(["PO", "IN", "EP", "FA"])]
    d = d[d[TRAJ].notna().all(axis=1)].copy()
    d["season"] = int(season)
    d["y_anchor"] = ANCHOR_Y.get(int(season), Y_PLATE)
    d["family"] = d["pitch_type"].map(GROUP)
    d = d[d["family"].notna()]
    return d.sort_values(["game_pk", "at_bat_number", "pitch_number"]).reset_index(drop=True)


def stuff_scores(d: pd.DataFrame, n_splits: int = 5, seed: int = 11) -> pd.Series:
    """Expected whiff probability for every pitch from the repo's stuff model (physics only), cross-fitted so no
    pitcher is scored by a model that saw his own pitches. Fit on swings, scored on every pitch."""
    from baseball.edge.stuff import FEATURES, _model, features

    f = features(d)
    pitchers = np.sort(f["pitcher"].unique())
    fold = pd.Series(np.random.default_rng(seed).permutation(len(pitchers)) % n_splits, index=pitchers)
    fid = f["pitcher"].map(fold).to_numpy()
    swing = f["description"].isin(SWINGS).to_numpy()
    y = f["description"].isin(WHIFFS).to_numpy().astype(int)
    X = f[FEATURES].to_numpy()
    out = np.full(len(f), np.nan)
    for k in range(n_splits):
        train = (fid != k) & swing
        m = _model(seed)
        m.fit(X[train], y[train])
        out[fid == k] = m.predict_proba(X[fid == k])[:, 1]
    return pd.Series(out, index=f.index).reindex(d.index)


def placebo_index(d: pd.DataFrame, target: np.ndarray, prev: np.ndarray, seed: int = 7, tries: int = 6) -> np.ndarray:
    """For each target row, the row of a pitch from the same pitcher, season, pitch type and batter side as the real
    previous pitch, from a different plate appearance (-1 when there is none)."""
    rng = np.random.default_rng(seed)
    key = d.groupby(["pitcher", "season", "pitch_type", "stand"], sort=False).ngroup().to_numpy()
    pa = (d["game_pk"].to_numpy(np.int64) * 1000 + d["at_bat_number"].to_numpy(np.int64))
    order = rng.permutation(len(d))
    order = order[np.argsort(key[order], kind="stable")]             # shuffled inside each group
    size = np.bincount(key)
    start = np.concatenate([[0], np.cumsum(size)[:-1]])
    k = key[prev]
    r = np.floor(rng.random(len(target)) * size[k]).astype(np.int64)
    cand = order[start[k] + r]
    bad = pa[cand] == pa[target]
    for _ in range(tries):
        if not bad.any():
            break
        r[bad] = (r[bad] + 1) % size[k[bad]]
        cand[bad] = order[start[k[bad]] + r[bad]]
        bad = pa[cand] == pa[target]
    cand[bad] = -1
    return cand


def _sep(d: pd.DataFrame, a: np.ndarray, b: np.ndarray, xc: str, zc: str) -> np.ndarray:
    """Distance in inches between rows a and b in columns (xc, zc); NaN where b is -1."""
    x, z = d[xc].to_numpy(float), d[zc].to_numpy(float)
    out = 12.0 * np.hypot(x[a] - x[b], z[a] - z[b])
    out[b < 0] = np.nan
    return out


def pairs(d: pd.DataFrame, seed: int = 7) -> pd.DataFrame:
    """One row per target pitch that has a previous pitch in the same plate appearance from the same pitcher,
    with the real, placebo and lead separations. `d` is one season from `load`, with flight columns."""
    n = len(d)
    i = np.arange(1, n)
    g, ab, pn, pit = (d[c].to_numpy() for c in ("game_pk", "at_bat_number", "pitch_number", "pitcher"))
    ok = (g[i] == g[i - 1]) & (ab[i] == ab[i - 1]) & (pit[i] == pit[i - 1]) & (pn[i] == pn[i - 1] + 1)
    target, prev = i[ok], i[ok] - 1
    nxt = np.full(n, -1)
    nxt[prev] = target                                               # the row after each row, when it is a valid pair
    lead = nxt[target]
    plc = placebo_index(d, target, prev, seed)

    tag = f"{int(round(COMMIT * 1000))}"
    p = d.iloc[target].copy()
    p["prev_type"] = d["pitch_type"].to_numpy()[prev]
    p["prev_family"] = d["family"].to_numpy()[prev]
    pdesc = d["description"].to_numpy()[prev]
    p["prev_swing"] = np.isin(pdesc, list(SWINGS | BUNTS)).astype(float)
    p["prev_whiff"] = np.isin(pdesc, list(WHIFFS)).astype(float)
    p["prev_called"] = (pdesc == "called_strike").astype(float)
    for name, other in (("", prev), ("placebo_", plc), ("lead_", lead)):
        p[f"{name}tunnel"] = _sep(d, target, other, f"cx_{tag}", f"cz_{tag}")
        p[f"{name}plate_sep"] = _sep(d, target, other, "fx", "fz")
        p[f"{name}rel_sep"] = _sep(d, target, other, "release_pos_x", "release_pos_z")
        v = d["release_speed"].to_numpy(float)
        dv = v[target] - v[other]
        dv[other < 0] = np.nan
        p[f"{name}dvelo"] = dv
    for c in COMMIT_SENS:
        t = f"{int(round(c * 1000))}"
        p[f"tunnel_{t}"] = _sep(d, target, prev, f"cx_{t}", f"cz_{t}")
    p["tunnel_rel"] = _sep(d, target, prev, "cx_rel", "cz_rel")
    side = np.where(d["stand"].eq("L"), -1.0, 1.0)
    h = (d["sz_top"] - d["sz_bot"]).where(lambda s: s > 0.5).to_numpy(float)
    px = d["fx"].to_numpy(float) * side
    pz = (d["fz"].to_numpy(float) - (d["sz_top"].to_numpy(float) + d["sz_bot"].to_numpy(float)) / 2) / h
    p["px"], p["pz"], p["ppx"], p["ppz"] = px[target], pz[target], px[prev], pz[prev]
    p["lead_type"] = np.where(lead >= 0, d["pitch_type"].to_numpy()[np.maximum(lead, 0)], None)
    return p.reset_index(drop=True)


def build(season: int, log=print) -> pd.DataFrame:
    d = add_flight(load(season))
    d["x_whiff"] = stuff_scores(d)
    p = pairs(d)
    OUT.mkdir(parents=True, exist_ok=True)
    p.to_parquet(OUT / f"pairs_{season}.parquet", index=False)
    meta = {"season": int(season), "pitches": int(len(d)), "pairs": int(len(p)),
            "plate_depth_in": float(12 * d["y_anchor"].iloc[0]), "release_miss_by_plate_depth_in": anchor_check(d),
            "release_miss_median_in": float(d["release_miss_in"].median()),
            "release_miss_p95_in": float(d["release_miss_in"].quantile(0.95)),
            "release_miss_z_median_in": float(d["release_miss_z_in"].median()),
            "tunnel_vs_release_anchored_r": float(p[["tunnel", "tunnel_rel"]].corr().iloc[0, 1]),
            "tunnel_vs_release_anchored_median_abs_in": float((p["tunnel"] - p["tunnel_rel"]).abs().median()),
            "flight_median_s": float(d["flight"].median()),
            "commit_distance_ft_median": float((d["cy"] - Y_PLATE).median()),
            "commit_distance_ft_p05_p95": [float((d["cy"] - Y_PLATE).quantile(q)) for q in (0.05, 0.95)]}
    (OUT / f"build_{season}.json").write_text(json.dumps(meta, indent=1))
    log(json.dumps(meta))
    return p


def load_pairs(seasons) -> pd.DataFrame:
    return pd.concat([pd.read_parquet(OUT / f"pairs_{s}.parquet") for s in seasons], ignore_index=True)


# ---------------------------------------------------------------- the model

def frame(p: pd.DataFrame, outcome: str, sample: str = "different") -> pd.DataFrame:
    """Rows and y for one outcome. sample: 'different' (the two pitches are different pitch types, the planned
    sample), 'same', or 'all'.

    whiff: swings, y = 100 if a miss.  chase: pitches outside the zone, y = 100 if he swung.
    take: pitches inside the zone, y = 100 if he took it for a called strike.  rv: every pitch, runs per 100 for the pitcher."""
    d = p[~p["description"].isin(BUNTS)]
    if sample == "different":
        d = d[d["pitch_type"] != d["prev_type"]]
    elif sample == "same":
        d = d[d["pitch_type"] == d["prev_type"]]
    swing = d["description"].isin(SWINGS)
    if outcome == "whiff":
        d = d[swing].copy()
        d["y"] = 100.0 * d["description"].isin(WHIFFS)
    elif outcome == "chase":
        keep = d["zone"] > 9
        d = d[keep].copy()
        d["y"] = 100.0 * swing[keep]
    elif outcome == "take":
        d = d[d["zone"] <= 9].copy()
        d["y"] = 100.0 * d["description"].eq("called_strike")
    elif outcome == "rv":
        d = d[d["delta_run_exp"].notna()].copy()
        d["y"] = -100.0 * d["delta_run_exp"]
    else:
        raise ValueError(outcome)
    arm = np.where(d["p_throws"].eq("R"), -1.0, 1.0)
    d["px2"], d["pz2"], d["pxz"] = d["px"]**2, d["pz"]**2, d["px"] * d["pz"]
    d["ppx2"], d["ppz2"], d["ppxz"] = d["ppx"]**2, d["ppz"]**2, d["ppx"] * d["ppz"]
    d["velo"], d["ivb"], d["hb_arm"] = d["release_speed"], d["pfx_z"] * 12, d["pfx_x"] * 12 * arm
    d["spin"] = d["release_spin_rate"] / 1000
    xw = d["x_whiff"].clip(1e-4, 1 - 1e-4)
    d["stuff"] = np.log(xw / (1 - xw))
    ss = d["season"].astype(int).astype(str)
    d["pairkey"] = d["pitcher"].astype(int).astype(str) + "|" + d["prev_type"] + ">" + d["pitch_type"] + "|" + ss
    d["bkey"] = d["batter"].astype(int).astype(str) + "|" + ss + "|" + d["family"]
    d["count"] = d["balls"].astype(int).astype(str) + "-" + d["strikes"].astype(int).astype(str)
    d["fzone"] = d["family"] + "|" + d["zone"].astype(int).astype(str)
    return d


def _clustered(y: np.ndarray, X: np.ndarray, clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Least squares with the clustered covariance matrix (same small-sample factor as baseball.stats.clustered_wls)."""
    bread = np.linalg.pinv(X.T @ X)
    beta = bread @ (X.T @ y)
    e = y - X @ beta
    groups, inv = np.unique(clusters, return_inverse=True)
    S = np.zeros((len(groups), X.shape[1]))
    np.add.at(S, inv, X * e[:, None])
    n, k, G = len(y), X.shape[1], len(groups)
    adj = (G / max(G - 1, 1)) * ((n - 1) / max(n - k, 1))
    return beta, adj * bread @ (S.T @ S) @ bread


def fit(d: pd.DataFrame, terms: list[str], controls: list[str] | None = None, fe: list[str] | None = None,
        contrast: tuple[str, str] | None = None, scale: dict | None = None) -> pd.DataFrame:
    """y on the separation terms and controls, fixed effects absorbed, standard errors clustered by pitcher.

    scale: {term: inches per unit}; a coefficient is reported per that many inches (default 1).
    contrast: (a, b) adds a row for coef(a) - coef(b) with its own standard error.
    Also reports, per term, the share of its variance left after the fixed effects and controls."""
    from scipy.stats import norm

    controls = CONTROLS if controls is None else controls
    fe = FE if fe is None else fe
    d = d.dropna(subset=["y", *terms, *controls])
    for k in ("pairkey", "bkey"):
        if k in fe:
            d = d[d.groupby(k)[k].transform("size") > 1]
    r = absorb(d, ["y", *terms, *controls], fe)
    cols = [c for c in [*terms, *controls] if r[c].abs().max() > 1e-9]
    X = r[cols].to_numpy()
    beta, cov = _clustered(r["y"].to_numpy(), X, d["pitcher"].to_numpy())
    rows = []
    for t in terms:
        j = cols.index(t)
        s = (scale or {}).get(t, 1.0)
        others = [c for c in cols if c != t]
        resid = r[t].to_numpy() - r[others].to_numpy() @ np.linalg.lstsq(r[others].to_numpy(), r[t].to_numpy(), rcond=None)[0]
        rows.append(dict(term=t, coef=beta[j] * s, se=np.sqrt(cov[j, j]) * s, per_in=s,
                         var_left=float(resid.var() / d[t].var())))
    if contrast:
        a, b = cols.index(contrast[0]), cols.index(contrast[1])
        sa, sb = (scale or {}).get(contrast[0], 1.0), (scale or {}).get(contrast[1], 1.0)
        v = sa * sa * cov[a, a] + sb * sb * cov[b, b] - 2 * sa * sb * cov[a, b]
        rows.append(dict(term=f"{contrast[0]} minus {contrast[1]}", coef=beta[a] * sa - beta[b] * sb, se=np.sqrt(v),
                         per_in=np.nan, var_left=np.nan))
    out = pd.DataFrame(rows)
    out["lo"], out["hi"] = out["coef"] - 1.96 * out["se"], out["coef"] + 1.96 * out["se"]
    out["p"] = 2 * norm.sf(np.abs(out["coef"] / out["se"]))
    out["n"], out["pitchers"], out["y_mean"] = len(d), d["pitcher"].nunique(), d["y"].mean()
    return out


def scales(dev: pd.DataFrame) -> dict:
    """One development-season SD of each separation, in inches, on swings at different-type pairs. Frozen for 2026."""
    d = frame(dev, "whiff")
    sd = {c: float(d[c].std()) for c in ("tunnel", "plate_sep", "rel_sep")}
    out = dict(sd)
    for c in ("tunnel_150", "tunnel_175", "tunnel_rel", "placebo_tunnel", "lead_tunnel"):
        out[c] = sd["tunnel"]
    out["placebo_plate_sep"] = out["lead_plate_sep"] = sd["plate_sep"]
    return out


# name: (outcome, sample, terms, extra controls, contrast)
TESTS = {
    "H1 whiff, tunnel": ("whiff", "different", ["tunnel"], [], None),
    "H1b whiff, tunnel and plate": ("whiff", "different", ["tunnel", "plate_sep"], [], None),
    "H1c whiff, previous location held": ("whiff", "different", ["tunnel"], PREV_LOC, None),
    "H2 whiff, commit 0.150 s": ("whiff", "different", ["tunnel_150"], [], None),
    "H2 whiff, commit 0.175 s": ("whiff", "different", ["tunnel_175"], [], None),
    "H3 whiff, real vs placebo partner": ("whiff", "different", ["tunnel", "placebo_tunnel"], [], ("tunnel", "placebo_tunnel")),
    "H4 whiff, real vs lead partner": ("whiff", "different", ["tunnel", "lead_tunnel"], [], ("tunnel", "lead_tunnel")),
    "H5 chase, tunnel": ("chase", "different", ["tunnel"], [], None),
    "H5 chase, real vs placebo partner": ("chase", "different", ["tunnel", "placebo_tunnel"], [], ("tunnel", "placebo_tunnel")),
    "H6 take in zone, tunnel": ("take", "different", ["tunnel"], [], None),
    "H6 take in zone, real vs placebo partner": ("take", "different", ["tunnel", "placebo_tunnel"], [], ("tunnel", "placebo_tunnel")),
    "H7 run value, tunnel": ("rv", "different", ["tunnel"], [], None),
    "H7 run value, real vs placebo partner": ("rv", "different", ["tunnel", "placebo_tunnel"], [], ("tunnel", "placebo_tunnel")),
    "S1 whiff, same pitch type twice": ("whiff", "same", ["tunnel"], [], None),
    "S2 whiff, every pair": ("whiff", "all", ["tunnel", "placebo_tunnel"], [], ("tunnel", "placebo_tunnel")),
    # Added after the 2026 run (not in the plan; reported as checks, not tests)
    "X1 whiff, path flown from the release point": ("whiff", "different", ["tunnel_rel"], [], None),
    "X2 whiff, real vs placebo, previous location held": ("whiff", "different", ["tunnel", "placebo_tunnel"], PREV_LOC, ("tunnel", "placebo_tunnel")),
    "X3 take in zone, real vs placebo, previous location held": ("take", "different", ["tunnel", "placebo_tunnel"], PREV_LOC, ("tunnel", "placebo_tunnel")),
    "X4 whiff, same pitch type twice, real vs placebo": ("whiff", "same", ["tunnel", "placebo_tunnel"], [], ("tunnel", "placebo_tunnel")),
}


def run(which: str, log=print) -> pd.DataFrame:
    """which = 'dev' (2024-25), '2026' (the test) or 'pooled' (2024-26, description only). The inches-per-SD scale
    always comes from the development seasons."""
    dev = load_pairs(DEV)
    sc = scales(dev)
    p = dev if which == "dev" else load_pairs([TEST]) if which == "2026" else load_pairs(SEASONS)
    rows = []
    for name, (outcome, sample, terms, extra, contrast) in TESTS.items():
        d = frame(p, outcome, sample)
        if "lead_tunnel" in terms:                       # a pitch that ended the plate appearance has no next pitch
            d = d[d["strikes"] < 2]
        res = fit(d, terms, CONTROLS + extra, contrast=contrast, scale=sc)
        res.insert(0, "test", name)
        res.insert(1, "outcome", outcome)
        rows.append(res)
        log(res.round(4).to_string(index=False))
    out = pd.concat(rows, ignore_index=True)
    out.to_csv(OUT / f"results_{which}.csv", index=False)
    (OUT / "scales.json").write_text(json.dumps(sc, indent=1))
    return out


# ---------------------------------------------------------------- forecast test

BASE_X = ["stuff", "px", "pz", "balls", "strikes", "same_hand", "velo", "ivb", "hb_arm", "fam_code", "prev_fam_code", "dvelo",
          "prev_swing", "prev_whiff", "prev_called", "pitch_number"]
FEATURE_SETS = {
    "base": [],
    "placebo path": ["placebo_tunnel", "placebo_plate_sep", "placebo_rel_sep"],
    "real path": ["tunnel", "plate_sep", "rel_sep"],
    "previous location": ["ppx", "ppz"],
    "previous location and real path": ["ppx", "ppz", "tunnel", "plate_sep", "rel_sep"],
}


MODEL_SEEDS = (11, 1, 2, 3, 4)


def forecast(train: pd.DataFrame, test: pd.DataFrame, n_boot: int = 1000, seed: int = 3, model_seeds=MODEL_SEEDS) -> pd.DataFrame:
    """Whiff on swings at different-type pairs: a gradient-boosted model on the pitch's own stuff, location, count and
    pair, then the same model with path features added. Fit on `train`, scored on `test` by log loss; each added set is
    compared with the base by resampling test pitchers."""
    from sklearn.ensemble import HistGradientBoostingClassifier

    fam = {f: i for i, f in enumerate(sorted(set(GROUP.values())))}

    def prep(p):
        d = frame(p, "whiff")
        d["same_hand"] = d["p_throws"].eq(d["stand"]).astype(float)
        d["fam_code"], d["prev_fam_code"] = d["family"].map(fam), d["prev_family"].map(fam)
        d["hit"] = (d["y"] > 0).astype(int)
        return d.dropna(subset=["stuff", "px", "pz", "tunnel", "placebo_tunnel"])

    tr, te = prep(train), prep(test)
    y = te["hit"].to_numpy()
    loss = {}
    for name, extra in FEATURE_SETS.items():
        q = np.zeros(len(te))
        for ms in model_seeds:                              # one fit's seed moves the loss as much as the features do,
            m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.06, max_leaf_nodes=31, min_samples_leaf=200,
                                               l2_regularization=1.0, random_state=ms)   # so each set is the mean of five fits
            m.fit(tr[BASE_X + extra].to_numpy(), tr["hit"].to_numpy())
            q += m.predict_proba(te[BASE_X + extra].to_numpy())[:, 1] / len(model_seeds)
        q = np.clip(q, 1e-6, 1 - 1e-6)
        loss[name] = -(y * np.log(q) + (1 - y) * np.log(1 - q))
    rate = y.mean()
    const = -(y * np.log(rate) + (1 - y) * np.log(1 - rate))
    groups, inv = np.unique(te["pitcher"].to_numpy(), return_inverse=True)
    counts = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(groups), size=(n_boot, len(groups)))
    rows = [dict(model="league whiff rate", log_loss=float(const.mean()), loss_change=np.nan, lo=np.nan, hi=np.nan)]
    base_sum = np.bincount(inv, weights=loss["base"])
    for name in FEATURE_SETS:
        s = np.bincount(inv, weights=loss[name])
        diff = (s - base_sum)
        boot = diff[draws].sum(1) / counts[draws].sum(1)
        rows.append(dict(model=name, log_loss=float(loss[name].mean()), loss_change=float(diff.sum() / counts.sum()),
                         lo=float(np.quantile(boot, 0.025)), hi=float(np.quantile(boot, 0.975))))
    # the comparison that matters: real path against placebo path (and, added after the 2026 run, what the path
    # adds once the previous pitch's location is already in the model)
    for name, a, b in (("real path minus placebo path", "real path", "placebo path"),
                       ("previous location and real path minus previous location", "previous location and real path", "previous location")):
        diff = np.bincount(inv, weights=loss[a]) - np.bincount(inv, weights=loss[b])
        boot = diff[draws].sum(1) / counts[draws].sum(1)
        rows.append(dict(model=name, log_loss=np.nan, loss_change=float(diff.sum() / counts.sum()),
                         lo=float(np.quantile(boot, 0.025)), hi=float(np.quantile(boot, 0.975))))
    out = pd.DataFrame(rows)
    out["n_train"], out["n_test"], out["test_pitchers"] = len(tr), len(te), len(groups)
    return out


def run_forecast(which: str, log=print) -> pd.DataFrame:
    """'dev': fit 2024, score 2025.  '2026': fit 2024-25, score 2026."""
    if which == "dev":
        out = forecast(load_pairs([2024]), load_pairs([2025]))
    else:
        out = forecast(load_pairs(DEV), load_pairs([TEST]))
    out.to_csv(OUT / f"forecast_{which}.csv", index=False)
    log(out.round(5).to_string(index=False))
    return out


# ---------------------------------------------------------------- description

def pair_table(p: pd.DataFrame, top: int = 12) -> pd.DataFrame:
    """League averages for the most common different-type pairs (previous pitch > this pitch)."""
    d = p[p["pitch_type"] != p["prev_type"]].copy()
    d["swing"] = d["description"].isin(SWINGS)
    d["whiff"] = d["description"].isin(WHIFFS)
    d["pair"] = d["prev_type"] + " > " + d["pitch_type"]
    t = d.groupby("pair").agg(pairs=("tunnel", "size"), tunnel_in=("tunnel", "mean"), plate_in=("plate_sep", "mean"),
                              release_in=("rel_sep", "mean"), swings=("swing", "sum"), whiffs=("whiff", "sum"))
    t["ratio"] = t["plate_in"] / t["tunnel_in"]
    t["whiff_pct"] = 100 * t["whiffs"] / t["swings"]
    return t.sort_values("pairs", ascending=False).head(top).reset_index()


def pitcher_pairs(p: pd.DataFrame, min_pairs: int = 100) -> pd.DataFrame:
    """One row per pitcher x season x pair of different pitch types: average separations and whiffs against expected."""
    d = p[(p["pitch_type"] != p["prev_type"]) & ~p["description"].isin(BUNTS)].copy()
    d["swing"] = d["description"].isin(SWINGS).astype(float)
    d["whiff"] = d["description"].isin(WHIFFS).astype(float)
    d["xw"] = d["x_whiff"].where(d["swing"] > 0)
    d["odd"] = (d["game_pk"] % 2).astype(bool)
    d["t_odd"], d["t_even"] = d["tunnel"].where(d["odd"]), d["tunnel"].where(~d["odd"])
    g = d.groupby(["pitcher", "player_name", "season", "prev_type", "pitch_type"])
    t = g.agg(pairs=("tunnel", "size"), tunnel_in=("tunnel", "mean"), plate_in=("plate_sep", "mean"), release_in=("rel_sep", "mean"),
              swings=("swing", "sum"), whiffs=("whiff", "sum"), x_whiffs=("xw", "sum"), t_odd=("t_odd", "mean"),
              t_even=("t_even", "mean"), n_odd=("t_odd", "count"), n_even=("t_even", "count")).reset_index()
    return t[t["pairs"] >= min_pairs].reset_index(drop=True)


def repeatability(t: pd.DataFrame) -> dict:
    """Split-half (odd and even games) correlation of a pitcher's average tunnel separation for a pair, raw and with the
    league average for that pair taken out, stepped up to the full sample."""
    from baseball.stats import spearman_brown

    d = t[(t["n_odd"] >= 30) & (t["n_even"] >= 30)].copy()
    pair = d["prev_type"] + ">" + d["pitch_type"]
    r_raw = float(np.corrcoef(d["t_odd"], d["t_even"])[0, 1])
    a, b = d["t_odd"] - d.groupby(pair)["t_odd"].transform("mean"), d["t_even"] - d.groupby(pair)["t_even"].transform("mean")
    r_in = float(np.corrcoef(a, b)[0, 1])
    return {"rows": int(len(d)), "pitchers": int(d["pitcher"].nunique()), "median_pairs": float(d["pairs"].median()),
            "sd_talent_within_pair_in": float((d["tunnel_in"] - d.groupby(pair)["tunnel_in"].transform("mean")).std()
                                              * np.sqrt(max(spearman_brown(r_in, 2), 0))),
            "split_half_r": r_raw, "full_sample_r": float(spearman_brown(r_raw, 2)),
            "split_half_r_within_pair": r_in, "full_sample_r_within_pair": float(spearman_brown(r_in, 2)),
            "sd_within_pair_in": float((d["tunnel_in"] - d.groupby(pair)["tunnel_in"].transform("mean")).std())}


def between(t: pd.DataFrame, min_swings: int = 50) -> pd.DataFrame:
    """Across pitchers: whiff points above the stuff model's expectation for the second pitch of a pair, on the pair's
    average tunnel and plate separation, with the league pair taken out. Weighted by swings, clustered by pitcher."""
    from scipy.stats import norm

    from baseball.stats import clustered_wls

    d = t[t["swings"] >= min_swings].copy()
    d["y"] = 100.0 * (d["whiffs"] - d["x_whiffs"]) / d["swings"]
    d["pair"] = d["prev_type"] + ">" + d["pitch_type"] + "|" + d["season"].astype(str)
    w = d["swings"].to_numpy(float)
    cols = ["y", "tunnel_in", "plate_in", "release_in"]
    for c in cols:                                                  # weighted demeaning within league pair x season
        m = (d[c] * w).groupby(d["pair"]).transform("sum") / pd.Series(w, index=d.index).groupby(d["pair"]).transform("sum")
        d[c + "_w"] = d[c] - m
    rows = []
    for name, xs in (("tunnel only", ["tunnel_in_w"]), ("tunnel, plate and release", ["tunnel_in_w", "plate_in_w", "release_in_w"])):
        beta, se = clustered_wls(d["y_w"], d[xs].to_numpy(), w, d["pitcher"].to_numpy())
        for x, b, s in zip(xs, beta, se):
            rows.append(dict(model=name, term=x.replace("_in_w", ""), coef_per_in=b, se=s, lo=b - 1.96 * s, hi=b + 1.96 * s,
                             p=2 * norm.sf(abs(b / s)), rows=len(d), pitchers=d["pitcher"].nunique(), swings=int(w.sum())))
    return pd.DataFrame(rows)


def describe(log=print) -> dict:
    """The parts the plan lists as described, not tested, on all three seasons."""
    p = load_pairs(SEASONS)
    t = pitcher_pairs(p)
    out = {"pair_table": pair_table(p).round(3).to_dict("records"),
           "repeatability": repeatability(t),
           "between": between(t).round(4).to_dict("records")}
    last = t[(t["season"] == TEST) & (t["pairs"] >= 150)].copy()
    last["pair"] = last["prev_type"] + " > " + last["pitch_type"]
    last["whiff_pct"] = 100 * last["whiffs"] / last["swings"]
    last["x_whiff_pct"] = 100 * last["x_whiffs"] / last["swings"]
    cols = ["player_name", "pair", "pairs", "tunnel_in", "plate_in", "release_in", "swings", "whiff_pct", "x_whiff_pct"]
    out["tightest_2026"] = last.sort_values("tunnel_in").head(10)[cols].round(2).to_dict("records")
    out["widest_2026"] = last.sort_values("tunnel_in").tail(5)[cols].round(2).to_dict("records")
    out["pitcher_pairs_2026"] = int(len(last))
    d = frame(load_pairs(DEV), "whiff")
    out["stuff_sd_whiff_points"] = float(100 * d["x_whiff"].std())
    (OUT / "describe.json").write_text(json.dumps(out, indent=1))
    log(json.dumps({k: out[k] for k in ("repeatability", "between")}, indent=1))
    return out


def save(pulled: str) -> dict:
    """Everything the report quotes, in one file under reports/outputs/."""
    def table(name):
        f = OUT / name
        return json.loads(pd.read_csv(f).round(5).to_json(orient="records")) if f.exists() else None

    out = {"study": "pitch tunneling", "source": "Baseball Savant Statcast search, regular seasons 2024-26", "pulled": pulled,
           "commit_s": COMMIT, "commit_sensitivity_s": list(COMMIT_SENS),
           "build": {str(s): json.loads((OUT / f"build_{s}.json").read_text()) for s in SEASONS if (OUT / f"build_{s}.json").exists()},
           "scales_in_per_sd": json.loads((OUT / "scales.json").read_text()),
           "dev": table("results_dev.csv"), "test_2026": table("results_2026.csv"), "pooled": table("results_pooled.csv"),
           "forecast_dev": table("forecast_dev.csv"), "forecast_2026": table("forecast_2026.csv")}
    if (OUT / "describe.json").exists():
        out["describe"] = json.loads((OUT / "describe.json").read_text())
    if out["test_2026"]:                                # Benjamini-Hochberg across the six H5-H7 rows the plan names
        from baseball.stats import benjamini_hochberg

        t = pd.DataFrame(out["test_2026"])
        six = t[t["test"].str.startswith(("H5", "H6", "H7")) & (t["term"].eq("tunnel") & ~t["test"].str.contains("placebo")
                                                              | t["term"].str.contains("minus"))]
        out["bh_2026"] = [dict(test=a, term=b, p=float(c), q=float(q)) for a, b, c, q in
                          zip(six["test"], six["term"], six["p"], benjamini_hochberg(six["p"].tolist()))]
    SAVED.write_text(json.dumps(out, indent=1) + "\n")
    return out


# ---------------------------------------------------------------- figure

def figure(out_path: Path | None = None) -> Path:
    """Left: whiff points per SD of tunnel separation, real partner against placebo partner. Right: what each added
    feature set does to the 2026 whiff forecast."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from baseball.viz import _style

    saved = json.loads(SAVED.read_text())
    BLUE, ORANGE, GREY = "#2f5d8a", "#c8692e", "#8a8a8a"
    out_path = Path(out_path or SAVED.parents[1] / "figures" / "2026-pitch-tunneling.png")
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.15, 1]})

    def row(block, term):
        t = pd.DataFrame(saved[block])
        return t[(t["test"] == "H3 whiff, real vs placebo partner") & (t["term"] == term)].iloc[0]

    a = axes[0]
    labels, rows, colors = [], [], []
    for block, name in (("dev", "2024-25"), ("test_2026", "2026 (the test)"), ("pooled", "2024-26 pooled")):
        for term, what, c in (("tunnel", "Previous pitch he saw", BLUE), ("placebo_tunnel", "Placebo pitch he never saw", ORANGE),
                              ("tunnel minus placebo_tunnel", "Difference", GREY)):
            labels.append(f"{what}, {name}")
            rows.append(row(block, term))
            colors.append(c)
    y = np.arange(len(rows))[::-1]
    for yi, r, c in zip(y, rows, colors):
        a.errorbar(r["coef"], yi, xerr=1.96 * r["se"], fmt="o", color=c, capsize=3, lw=2)
    a.set_yticks(y)
    a.set_yticklabels(labels)
    a.axvline(0, color="#999", lw=0.8)
    _style(a)
    a.set_title("A wider gap to the previous pitch's path costs whiffs,\nbut the gap over the placebo is not clear in 2026", loc="left", fontsize=12, fontweight="bold")
    a.set_xlabel("Whiff points per SD (5.5 in.) of separation at the commit point")

    b = axes[1]
    f = pd.DataFrame(saved["forecast_2026"])
    order = [("placebo path", "Placebo path", ORANGE), ("real path", "Real path", BLUE), ("previous location", "Previous pitch's location", GREY),
             ("previous location and real path", "Previous location + real path", BLUE)]
    yb = np.arange(len(order))[::-1]
    for yi, (m, lab, c) in zip(yb, order):
        r = f[f["model"] == m].iloc[0]
        b.errorbar(1000 * r["loss_change"], yi, xerr=[[1000 * (r["loss_change"] - r["lo"])], [1000 * (r["hi"] - r["loss_change"])]],
                   fmt="o", color=c, capsize=3, lw=2)
    b.set_yticks(yb)
    b.set_yticklabels([o[1] for o in order])
    b.axvline(0, color="#999", lw=0.8)
    _style(b)
    b.set_title("Adding the real path does not improve\nthe 2026 whiff forecast", loc="left", fontsize=12, fontweight="bold")
    b.set_xlabel("Log loss vs the base model, x 1,000 (left is better)")

    n = int(pd.DataFrame(saved["test_2026"]).query("test == 'H1 whiff, tunnel'")["n"].iloc[0])
    fig.text(0.01, 0.005,
             f"MLB regular seasons 2024-26, Statcast via Baseball Savant (pulled {saved['pulled']}). Swings at the second of two different pitch types in a row "
             f"({n:,} in 2026). Left: both separations in one model with the pitch's\nown stuff, location, count and velocity gap; fixed effects for pitcher x pair x season, "
             "batter x season x family, count and family x zone; 95% intervals clustered by pitcher. Right: gradient-boosted whiff model fit on 2024-25,\n"
             "scored on 2026; intervals from resampling pitchers. Chart: Dylan Fanelli",
             fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=160)
    plt.close(fig)
    return out_path
