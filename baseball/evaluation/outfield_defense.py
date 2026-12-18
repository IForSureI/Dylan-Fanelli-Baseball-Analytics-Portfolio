"""What outfield defense repeats, and how it ages (MLB 2016-26, Baseball Savant leaderboards).

Three questions:
1. How much of one season's Outs Above Average, and of its parts (reaction, burst, route, sprint speed), is the
   player and how much is the sample? Each gets a regression constant M and a year-to-year persistence rho.
2. How does each change with age? Same players in back-to-back seasons (the delta method), with year one
   regressed first so the players who were lucky enough to keep a job don't make aging look steeper than it is.
3. Does a forecast of next season's OAA from the parts plus age beat last season's OAA, or a three-year OAA?
   Constants and weights are fit on seasons through 2023 and scored on 2024-26.

Grain: one row per outfielder-season (Savant catch probability leaderboard, every outfielder with an opportunity).
- Opportunities are Savant's starred plays: catch probability 95% or lower (1 to 5 stars). OAA per 100 opportunities
  is my rate; Savant's OAA also counts routine plays, which the leaderboard does not list.
- Reaction, burst and route are feet against the league average on plays of 2 stars or harder (outfield jump
  leaderboard, which lists a fielder from 5 such plays). Sprint speed is ft/s on competitive runs.
- Age is Savant's season age from the sprint speed leaderboard.
- 2020 is kept as a season with a third of the opportunities; every estimate weights by sample, so it counts less.

The variance model (method of moments): an observed rate is talent plus noise, noise variance = s2 / n.
Across player-seasons the squared deviation from the season mean has expectation T + s2 / n, so a weighted regression
of squared deviations on 1 / n gives talent variance T (intercept) and s2 (slope); M = s2 / T is the sample at which
a season is half signal. The covariance of back-to-back seasons is rho * T, which does not depend on n, so
rho = covariance / T. Next season's expected rate is then mean + rho * n / (n + M) * (observed - mean).

    uv run python -m baseball.evaluation.outfield_defense

Outputs: reports/outputs/outfield-defense-2026.json and reports/figures/2026-outfield-defense-*.png.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from baseball.stats import shrink

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "market" / "savant" / "fielding"
OUT = ROOT / "reports" / "outputs" / "outfield-defense-2026.json"
FIG = ROOT / "reports" / "figures"
SEASONS = list(range(2016, 2027))
TRAIN_LAST = 2023          # forecasts: pairs whose target season is 2023 or earlier are fit, later ones are scored
N_BOOT = 1000
MIN_N_VAR = 5              # smallest sample that enters the variance model
TARGET_MIN_OPP = 30        # a target season needs this many opportunities to be scored
STAR_MID = {5: 0.125, 4: 0.38, 3: 0.63, 2: 0.83, 1: 0.93}   # middle of each catch-probability band
# metric -> (value column, sample column, label, unit)
METRICS = {
    "oaa100": ("oaa100", "opp", "OAA per 100 opportunities", "outs"),
    "reaction": ("reaction", "jumps", "Reaction (0-1.5 s)", "ft"),
    "burst": ("burst", "jumps", "Burst (1.5-3 s)", "ft"),
    "route": ("route", "jumps", "Route", "ft"),
    "jump": ("jump", "jumps", "Jump (reaction + burst + route)", "ft"),
    "sprint": ("sprint", "runs", "Sprint speed", "ft/s"),
}
PARTS = ["reaction", "burst", "route", "sprint"]


# ---------------------------------------------------------------- data

def _load(name: str) -> pd.DataFrame:
    parts = []
    for y in SEASONS:
        d = pd.read_csv(SRC / f"{name}_{y}.csv")
        d["season"] = y
        parts.append(d)
    return pd.concat(parts, ignore_index=True)


def table() -> pd.DataFrame:
    """One row per outfielder-season with the rate, the parts, their samples, age and primary position."""
    cp = _load("catch_prob")
    num = [c for c in cp.columns if c.startswith("n_") or c == "oaa"]
    cp[num] = cp[num].apply(pd.to_numeric, errors="coerce")
    cp["opp"] = cp[[f"n_opp_{k}stars" for k in range(1, 6)]].sum(axis=1)
    cp["outs"] = cp[[f"n_fieldout_{k}stars" for k in range(1, 6)]].sum(axis=1)
    cp = cp[cp.opp > 0].rename(columns={"last_name, first_name": "name"})
    cp["oaa100"] = 100 * cp.oaa / cp.opp
    keep = ["player_id", "name", "season", "oaa", "opp", "outs", "oaa100"] + [c for c in cp.columns if "stars" in c and "percent" not in c]
    d = cp[keep]

    j = _load("jump").rename(columns={"resp_fielder_id": "player_id", "n": "jumps", "rel_league_reaction_distance": "reaction",
                                      "rel_league_burst_distance": "burst", "rel_league_routing_distance": "route",
                                      "rel_league_bootup_distance": "jump"})
    d = d.merge(j[["player_id", "season", "jumps", "reaction", "burst", "route", "jump"]], on=["player_id", "season"], how="left")
    d["jumps"] = d.jumps.fillna(0)

    s = _load("sprint").rename(columns={"sprint_speed": "sprint", "competitive_runs": "runs"})
    s[["sprint", "runs"]] = s[["sprint", "runs"]].apply(pd.to_numeric, errors="coerce")
    d = d.merge(s[["player_id", "season", "sprint", "runs", "age"]], on=["player_id", "season"], how="left")
    d["runs"] = d.runs.fillna(0)

    o = _load("oaa").rename(columns={"primary_pos_formatted": "pos", "fielding_runs_prevented": "frp",
                                     "outs_above_average": "oaa_all"})
    d = d.merge(o[["player_id", "season", "pos", "frp", "oaa_all"]], on=["player_id", "season"], how="left")
    return fill_age(d).sort_values(["player_id", "season"]).reset_index(drop=True)


def fill_age(d: pd.DataFrame) -> pd.DataFrame:
    """A season with no sprint-speed row takes its age from the same player's other seasons (age - season is fixed)."""
    d = d.copy()
    born = (d.season - d.age).groupby(d.player_id).transform("median")
    d["age"] = d.age.fillna(d.season - born)
    return d


def center(d: pd.DataFrame) -> pd.DataFrame:
    """Add <metric>_c: the value minus that season's sample-weighted mean (so league drift is not read as a player)."""
    d = d.copy()
    for k, (col, ncol, _, _) in METRICS.items():
        ok = d[col].notna() & (d[ncol] > 0)
        mu = d[ok].groupby("season").apply(lambda g: np.average(g[col], weights=g[ncol]), include_groups=False)
        d[f"{k}_c"] = d[col] - d.season.map(mu)
    return d


def pairs(d: pd.DataFrame) -> pd.DataFrame:
    """The same player in back-to-back seasons: columns for year one, and _n for the next."""
    a = d.copy()
    a["season2"] = a.season + 1
    return a.merge(d, left_on=["player_id", "season2"], right_on=["player_id", "season"], suffixes=("", "_n"))


# ---------------------------------------------------------------- variance model

def variance_model(dev, n, w=None) -> tuple[float, float]:
    """Talent variance T and per-observation noise s2 from squared deviations: E[dev^2] = T + s2 / n (WLS, weights n)."""
    dev, n = np.asarray(dev, float), np.asarray(n, float)
    w = n if w is None else np.asarray(w, float)
    X = np.column_stack([np.ones_like(n), 1 / n])
    A = X.T @ (X * w[:, None])
    T, s2 = np.linalg.solve(A, X.T @ (w * dev ** 2))
    return float(T), float(s2)


def persistence(x1, x2, w, T: float) -> float:
    """rho: the weighted covariance of back-to-back seasons over the talent variance."""
    return float(np.average(np.asarray(x1) * np.asarray(x2), weights=w) / T)


def harmonic(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return 2 * a * b / (a + b)


def _index(ids: np.ndarray):
    """Rows grouped by player: (sorted unique ids, row order, start and count of each player's rows)."""
    order = np.argsort(ids, kind="stable")
    u, start, cnt = np.unique(ids[order], return_index=True, return_counts=True)
    return u, order, start, cnt


def _take(index, picked: np.ndarray) -> np.ndarray:
    """Row indices for the picked player ids (a player picked twice comes back twice; one with no rows is skipped)."""
    u, order, start, cnt = index
    pos = np.searchsorted(u, picked)
    pos = pos[(pos < len(u)) & (u[np.minimum(pos, len(u) - 1)] == picked)]
    return np.concatenate([order[start[p]:start[p] + cnt[p]] for p in pos]) if len(pos) else np.array([], int)


def _player_boot(ids: np.ndarray, rng) -> np.ndarray:
    """Row indices for one bootstrap draw of whole players."""
    index = _index(ids)
    return _take(index, rng.choice(index[0], len(index[0])))


def fit_constants(d: pd.DataFrame, pr: pd.DataFrame, k: str) -> dict:
    col, ncol = f"{k}_c", METRICS[k][1]
    z = d[d[col].notna() & (d[ncol] >= MIN_N_VAR)]
    T, s2 = variance_model(z[col], z[ncol])
    q = pr[pr[col].notna() & pr[f"{col}_n"].notna() & (pr[ncol] >= MIN_N_VAR) & (pr[f"{ncol}_n"] >= MIN_N_VAR)]
    rho = persistence(q[col], q[f"{col}_n"], harmonic(q[ncol], q[f"{ncol}_n"]), T) if T > 0 else float("nan")
    return {"T": T, "s2": s2, "M": s2 / T if T > 0 else float("inf"), "rho": rho, "seasons": int(len(z)), "pairs": int(len(q))}


def reliability(d: pd.DataFrame, pr: pd.DataFrame, rng, regular: dict) -> dict:
    """M, rho and the observed year-to-year r among regulars, each with a player bootstrap interval."""
    out = {}
    for k in METRICS:
        col, ncol = f"{k}_c", METRICS[k][1]
        c = fit_constants(d, pr, k)
        q = pr[pr[col].notna() & pr[f"{col}_n"].notna() & (pr[ncol] >= regular[k]) & (pr[f"{ncol}_n"] >= regular[k])]
        r = float(np.corrcoef(q[col], q[f"{col}_n"])[0, 1])
        nbar = float(harmonic(q[ncol], q[f"{ncol}_n"]).mean())
        implied = c["rho"] * np.sqrt((q[ncol] / (q[ncol] + c["M"])) * (q[f"{ncol}_n"] / (q[f"{ncol}_n"] + c["M"]))).mean()
        bM, brho, br = [], [], []
        ix_d, ix_p, ids_q = _index(d.player_id.to_numpy()), _index(pr.player_id.to_numpy()), q.player_id.to_numpy()
        for _ in range(N_BOOT):
            picked = rng.choice(ix_d[0], len(ix_d[0]))      # one draw of players, applied to the season and pair tables alike
            cb = fit_constants(d.iloc[_take(ix_d, picked)], pr.iloc[_take(ix_p, picked)], k)
            bM.append(cb["M"]); brho.append(cb["rho"])
            qi = q.iloc[_player_boot(ids_q, rng)]
            br.append(np.corrcoef(qi[col], qi[f"{col}_n"])[0, 1])
        ci = lambda v: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]
        sd = float(np.sqrt(c["T"]))
        out[k] = {"label": METRICS[k][2], "unit": METRICS[k][3], "M": c["M"], "M_ci": ci(bM), "rho": c["rho"], "rho_ci": ci(brho),
                  "talent_sd": sd, "player_seasons": c["seasons"], "pairs_all": c["pairs"],
                  "regular_min": regular[k], "regular_pairs": int(len(q)), "regular_players": int(q.player_id.nunique()),
                  "regular_mean_n": nbar, "r_regular": r, "r_regular_ci": ci(br), "r_regular_implied": float(implied)}
    return out


# ---------------------------------------------------------------- aging

def band_of(age) -> np.ndarray:
    """The age band label for each age (NaN ages get the middle band)."""
    age = np.nan_to_num(np.asarray(age, float), nan=27.0)
    out = np.empty(len(age), dtype=object)
    for lo, hi, lab in AGE_BANDS:
        out[(age >= lo) & (age <= hi)] = lab
    return out


def band_means(d: pd.DataFrame, k: str) -> dict:
    """The sample-weighted mean of a measure among every outfielder-season in each age band: what year one is regressed to."""
    col, ncol = f"{k}_c", METRICS[k][1]
    z = d[d[col].notna() & d.age.notna() & (d[ncol] >= MIN_N_VAR)]
    lab = band_of(z.age)
    return {b: float(np.average(z[col][lab == b], weights=z[ncol][lab == b])) for _, _, b in AGE_BANDS if (lab == b).any()}


def aging_deltas(pr: pd.DataFrame, k: str, M: float, min_n: float, prior: dict | None = None) -> pd.DataFrame:
    """One row per pair: age in year one, the plain change, the change against regressed year one, and the change
    in the measure itself (not against the season's mean). Year one is regressed toward its age band's mean
    (prior; the league mean, 0, when none is given)."""
    col, ncol, val = f"{k}_c", METRICS[k][1], METRICS[k][0]
    q = pr[pr[col].notna() & pr[f"{col}_n"].notna() & pr.age.notna() & (pr[ncol] >= min_n) & (pr[f"{ncol}_n"] >= min_n)]
    w1 = (q[ncol] / (q[ncol] + M)).to_numpy(float)
    mu = np.array([(prior or {}).get(b, 0.0) for b in band_of(q.age)]) if len(q) else np.array([])
    x1, x2 = q[col].to_numpy(float), q[f"{col}_n"].to_numpy(float)
    return pd.DataFrame({"player_id": q.player_id.to_numpy(), "age": q.age.to_numpy(float),
                         "raw": x2 - x1, "adj": x2 - (mu + w1 * (x1 - mu)),
                         "absolute": (q[f"{val}_n"] - q[val]).to_numpy(float),
                         "w": harmonic(q[ncol], q[f"{ncol}_n"])})


def delta_line(age, delta, w) -> tuple[float, float]:
    """Weighted line through the yearly changes: change = a + b * (age - 27). Returns (a, b)."""
    x = np.asarray(age, float) - 27
    X = np.column_stack([np.ones_like(x), x])
    w = np.asarray(w, float)
    a, b = np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * np.asarray(delta, float)))
    return float(a), float(b)


AGE_BANDS = [(0, 24, "24 and under"), (25, 26, "25-26"), (27, 28, "27-28"), (29, 30, "29-30"), (31, 32, "31-32"), (33, 99, "33 and over")]


def aging(d: pd.DataFrame, pr: pd.DataFrame, consts: dict, rng, min_n: dict) -> dict:
    out = {}
    for k in METRICS:
        prior = band_means(d, k)
        z = aging_deltas(pr, k, consts[k]["M"], min_n[k], prior)
        ids = z.player_id.to_numpy()
        res = {"pairs": int(len(z)), "players": int(z.player_id.nunique()), "min_n": min_n[k], "band_means": prior,
               "absolute_change": float(np.average(z.absolute, weights=z.w)),
               "league_relative_change": float(np.average(z.raw, weights=z.w))}
        for kind in ("raw", "adj"):
            a, b = delta_line(z.age, z[kind], z.w)
            bands = []
            for lo, hi, lab in AGE_BANDS:
                g = z[(z.age >= lo) & (z.age <= hi)]
                bands.append({"ages": lab, "pairs": int(len(g)), "change": float(np.average(g[kind], weights=g.w)) if len(g) else None})
            by_age = {}
            for a0 in range(21, 38):
                g = z[z.age == a0]
                if len(g) >= 15:
                    by_age[a0] = float(np.average(g[kind], weights=g.w))
            ba, bb, b30, bband = [], [], [], {lab: [] for _, _, lab in AGE_BANDS}
            for _ in range(N_BOOT):
                zi = z.iloc[_player_boot(ids, rng)]
                ai, bi = delta_line(zi.age, zi[kind], zi.w)
                ba.append(ai); bb.append(bi); b30.append(ai + 3 * bi)
                for lo, hi, lab in AGE_BANDS:
                    g = zi[(zi.age >= lo) & (zi.age <= hi)]
                    if len(g):
                        bband[lab].append(np.average(g[kind], weights=g.w))
            ci = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
            for bnd in bands:
                bnd["ci"] = ci(bband[bnd["ages"]]) if bband[bnd["ages"]] else None
            res[kind] = {"at_27": a, "at_27_ci": ci(ba), "per_year_of_age": b, "per_year_of_age_ci": ci(bb),
                         "at_30": a + 3 * b, "at_30_ci": ci(b30), "bands": bands, "by_age": by_age}
        out[k] = res
    return out


# ---------------------------------------------------------------- forecast

def three_year(d: pd.DataFrame) -> pd.DataFrame:
    """OAA and opportunities over a season and the two before it, weighted 5/4/3 (most recent first)."""
    key = d.set_index(["player_id", "season"])[["oaa", "opp"]]
    num, den = np.zeros(len(d)), np.zeros(len(d))
    for lag, wt in ((0, 5), (1, 4), (2, 3)):
        idx = pd.MultiIndex.from_arrays([d.player_id, d.season - lag])
        prev = key.reindex(idx).fillna(0).to_numpy()
        num += wt * prev[:, 0]
        den += wt * prev[:, 1]
    return pd.DataFrame({"oaa3": 100 * num / np.where(den > 0, den, np.nan), "opp3": den / 5}, index=d.index)


def design(pr: pd.DataFrame, consts: dict, which: list[str]) -> np.ndarray:
    """Predictor columns for year one, each regressed toward the league mean (0 after centering) with its own M."""
    cols = [np.ones(len(pr))]
    for k in which:
        if k == "age":
            cols.append(pr.age.fillna(27).to_numpy(float) - 27)
        elif k == "oaa3":
            cols.append(shrink(pr.oaa3_c.to_numpy(float), pr.opp3.to_numpy(float), 0.0, consts["oaa3"]["M"]))
        else:
            cols.append(shrink(pr[f"{k}_c"].to_numpy(float), pr[METRICS[k][1]].to_numpy(float), 0.0, consts[k]["M"]))
    return np.column_stack(cols)


def wls(X, y, w) -> np.ndarray:
    w = np.asarray(w, float)
    return np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * np.asarray(y, float)))


def wrmse(pred, y, w) -> float:
    return float(np.sqrt(np.average((np.asarray(pred) - np.asarray(y)) ** 2, weights=w)))


def wcorr(a, b, w) -> float:
    a, b, w = np.asarray(a, float), np.asarray(b, float), np.asarray(w, float)
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    cov = np.average((a - ma) * (b - mb), weights=w)
    return float(cov / np.sqrt(np.average((a - ma) ** 2, weights=w) * np.average((b - mb) ** 2, weights=w)))


MODELS = {
    "OAA alone, regressed": ["oaa100"],
    "Three-year OAA (5/4/3), regressed": ["oaa3"],
    "Parts and age, no OAA": PARTS + ["age"],
    "OAA plus parts and age": ["oaa100"] + PARTS + ["age"],
    "Three-year OAA plus parts and age": ["oaa3"] + PARTS + ["age"],
}


def forecast(d: pd.DataFrame, rng) -> dict:
    d = d.copy()
    t3 = three_year(d)
    d["oaa3"], d["opp3"] = t3.oaa3, t3.opp3
    mu3 = d[d.opp3 > 0].groupby("season").apply(lambda g: np.average(g.oaa3, weights=g.opp3), include_groups=False)
    d["oaa3_c"] = d.oaa3 - d.season.map(mu3)
    pr = pairs(d)
    pr = pr[pr.opp_n >= TARGET_MIN_OPP].reset_index(drop=True)
    train, test = pr[pr.season_n <= TRAIN_LAST], pr[pr.season_n > TRAIN_LAST]
    dtr = d[d.season <= TRAIN_LAST]
    ptr = pairs(dtr)
    consts = {k: fit_constants(dtr, ptr, k) for k in METRICS}
    z = dtr[dtr.oaa3_c.notna() & (dtr.opp3 >= MIN_N_VAR)]
    T3, s3 = variance_model(z.oaa3_c, z.opp3)
    consts["oaa3"] = {"M": s3 / T3, "T": T3, "s2": s3}

    y_tr, w_tr, y_te, w_te = train.oaa100_c_n, train.opp_n, test.oaa100_c_n, test.opp_n
    preds, rows, coefs = {}, [], {}
    preds["League average"] = np.zeros(len(test))
    preds["Last season's OAA, as is"] = test.oaa100_c.to_numpy(float)
    for name, which in MODELS.items():
        beta = wls(design(train, consts, which), y_tr, w_tr)
        preds[name] = design(test, consts, which) @ beta
        coefs[name] = dict(zip(["intercept"] + which, [float(b) for b in beta]))
    for name, p in preds.items():
        rows.append({"model": name, "rmse": wrmse(p, y_te, w_te), "r": wcorr(p, y_te, w_te) if np.std(p) > 0 else None})

    # the same scores by how much of a year one there was: "as is" is fine on a full season and wild on a short one
    floors = []
    for lo in (1, 10, 30, 75):
        keep = (test.opp >= lo).to_numpy()
        floors.append({"year_one_min_opp": lo, "pairs": int(keep.sum()),
                       **{name: wrmse(preds[name][keep], y_te[keep], w_te[keep]) for name in
                          ("League average", "Last season's OAA, as is", "OAA alone, regressed", "Three-year OAA plus parts and age")}})

    # paired player bootstrap of the RMSE gaps on the test seasons
    ids = test.player_id.to_numpy()
    yv, wv = y_te.to_numpy(float), w_te.to_numpy(float)
    gaps = {("OAA plus parts and age", "OAA alone, regressed"): [], ("Three-year OAA plus parts and age", "Three-year OAA (5/4/3), regressed"): [],
            ("Three-year OAA (5/4/3), regressed", "OAA alone, regressed"): [], ("Parts and age, no OAA", "OAA alone, regressed"): [],
            ("OAA plus parts and age", "Three-year OAA (5/4/3), regressed"): []}
    for _ in range(N_BOOT):
        i = _player_boot(ids, rng)
        for (a, b), v in gaps.items():
            v.append(wrmse(preds[a][i], yv[i], wv[i]) - wrmse(preds[b][i], yv[i], wv[i]))
    gap_rows = [{"model": a, "against": b, "rmse_gap": wrmse(preds[a], yv, wv) - wrmse(preds[b], yv, wv),
                 "ci": [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]} for (a, b), v in gaps.items()]
    return {"train_pairs": int(len(train)), "test_pairs": int(len(test)), "test_players": int(test.player_id.nunique()),
            "train_targets": [int(train.season_n.min()), int(train.season_n.max())],
            "test_targets": [int(test.season_n.min()), int(test.season_n.max())],
            "target_min_opp": TARGET_MIN_OPP, "target_sd": float(np.sqrt(np.average(yv ** 2, weights=wv))),
            "train_constants": {k: {"M": v["M"], "rho": v.get("rho")} for k, v in consts.items()},
            "scores": rows, "by_year_one_sample": floors, "gaps": gap_rows, "coefficients": coefs}


def project_2027(d: pd.DataFrame, min_opp: int = 30) -> dict:
    """The full model refit on every pair through 2026, applied to 2026 outfielders. Centered: 0 is league average."""
    d = d.copy()
    t3 = three_year(d)
    d["oaa3"], d["opp3"] = t3.oaa3, t3.opp3
    mu3 = d[d.opp3 > 0].groupby("season").apply(lambda g: np.average(g.oaa3, weights=g.opp3), include_groups=False)
    d["oaa3_c"] = d.oaa3 - d.season.map(mu3)
    pr = pairs(d)
    pr = pr[pr.opp_n >= TARGET_MIN_OPP]
    consts = {k: fit_constants(d, pairs(d), k) for k in METRICS}
    z = d[d.oaa3_c.notna() & (d.opp3 >= MIN_N_VAR)]
    T3, s3 = variance_model(z.oaa3_c, z.opp3)
    consts["oaa3"] = {"M": s3 / T3}
    which = MODELS["Three-year OAA plus parts and age"]
    beta = wls(design(pr, consts, which), pr.oaa100_c_n, pr.opp_n)
    cur = d[(d.season == 2026) & (d.opp >= min_opp)].copy()
    cur["proj"] = design(cur, consts, which) @ beta
    cur = cur.sort_values("proj", ascending=False)
    row = lambda r: {"name": r["name"], "player_id": int(r.player_id), "age_2026": None if pd.isna(r.age) else int(r.age), "pos": r.pos if isinstance(r.pos, str) else None,
                     "opp_2026": int(r.opp), "oaa_2026": int(r.oaa), "oaa100_2026": round(float(r.oaa100), 1),
                     "sprint_2026": None if pd.isna(r.sprint) else float(r.sprint), "proj_2027_per_100": round(float(r.proj), 2)}
    fa = json.loads((ROOT / "market" / "mlbtr_2026-27.json").read_text())
    want = {" ".join(reversed(n.split(", "))): n for n in cur.name}
    agents = [{"rank": p["rank"], "name": p["name"], "pos": p["pos"], "savant_name": want[p["name"]]} for p in fa["players"] if p["name"] in want]
    return {"min_opp": min_opp, "n": int(len(cur)), "free_agents": agents, "free_agent_source": fa["source"], "coefficients": dict(zip(["intercept"] + which, [float(b) for b in beta])),
            "players": [row(r) for _, r in cur.iterrows()]}


# ---------------------------------------------------------------- checks

def runs_check(d: pd.DataFrame) -> dict:
    """Savant's fielding runs prevented against its OAA for primary outfielders: runs per out (line through zero)."""
    z = d[d.pos.isin(["LF", "CF", "RF"]) & d.frp.notna()]
    slope = float((z.frp * z.oaa_all).sum() / (z.oaa_all ** 2).sum())
    by = {p: float((g.frp * g.oaa_all).sum() / (g.oaa_all ** 2).sum()) for p, g in z.groupby("pos")}
    resid = z.frp - slope * z.oaa_all
    return {"player_seasons": int(len(z)), "runs_per_out": slope, "by_pos": by, "r": float(np.corrcoef(z.frp, z.oaa_all)[0, 1]),
            "max_abs_gap_runs": float(resid.abs().max()), "share_within_1_run": float((resid.abs() <= 1).mean())}


def star_noise(d: pd.DataFrame) -> dict:
    """What a binomial play model says the noise should be, from the star bands: per-opportunity variance p(1-p)."""
    opp = np.array([d[f"n_opp_{k}stars"].sum() for k in range(1, 6)], float)
    p = np.array([STAR_MID[k] for k in range(1, 6)])
    v = float((opp * p * (1 - p)).sum() / opp.sum())
    return {"per_opp_variance": v, "s2_per_100_scale": v * 100 ** 2, "share_by_star": {str(k): float(opp[k - 1] / opp.sum()) for k in range(1, 6)}}


def same_season_fit(d: pd.DataFrame) -> dict:
    """How much of a season's OAA rate the parts explain in the same season (weighted R2), regulars only."""
    z = d[(d.opp >= 75) & d.reaction.notna() & d.sprint.notna()]
    out = {"player_seasons": int(len(z))}
    for name, cols in (("jump parts", ["reaction_c", "burst_c", "route_c"]), ("jump parts and sprint speed", ["reaction_c", "burst_c", "route_c", "sprint_c"]),
                       ("sprint speed alone", ["sprint_c"])):
        X = np.column_stack([np.ones(len(z))] + [z[c].to_numpy(float) for c in cols])
        b = wls(X, z.oaa100_c, z.opp)
        out[name] = {"r2": wcorr(X @ b, z.oaa100_c, z.opp) ** 2, "coef": dict(zip(["intercept"] + cols, [float(v) for v in b]))}
    cm = z[["reaction_c", "burst_c", "route_c", "sprint_c"]].corr()
    out["corr"] = {f"{a}~{b}": float(cm.loc[a, b]) for a, b in (("reaction_c", "burst_c"), ("reaction_c", "route_c"), ("burst_c", "route_c"), ("burst_c", "sprint_c"), ("reaction_c", "sprint_c"))}
    return out


def position_load(d: pd.DataFrame) -> dict:
    """Opportunities a regular sees by primary position (the 60 busiest outfielder-seasons at each spot, 2021-26)."""
    z = d[(d.season >= 2021) & d.pos.isin(["LF", "CF", "RF"])]
    out = {}
    for p, g in z.groupby("pos"):
        top = g.nlargest(60, "opp")
        out[p] = {"median_opp": float(top.opp.median()), "mean_age": float(top.age.mean())}
    return out


# ---------------------------------------------------------------- figures

def figures(f: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, MUTED, GRID, GREEN, CLAY = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#1d5c3f", "#b4532a"
    from matplotlib import font_manager
    for ttf in (ROOT / "assets" / "fonts").glob("RobotoCondensed-*.ttf"):
        font_manager.fontManager.addfont(str(ttf))
    plt.rcParams.update({"font.family": "Roboto Condensed", "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    FIG.mkdir(parents=True, exist_ok=True)

    # 1. yearly change by age band, year one regressed first
    show = ["oaa100", "sprint", "reaction", "burst", "route"]
    fig, axes = plt.subplots(1, 5, figsize=(14, 4.2), dpi=200, facecolor="white")
    for ax, k in zip(axes, show):
        b = f["aging"][k]["adj"]["bands"]
        x = np.arange(len(b))
        y = np.array([v["change"] for v in b])
        lo = np.array([v["ci"][0] for v in b]); hi = np.array([v["ci"][1] for v in b])
        ax.axhline(0, color=MUTED, lw=1)
        ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt="none", ecolor=MUTED, elinewidth=1.1, capsize=2.5, zorder=3)
        ax.scatter(x, y, s=42, color=[GREEN if v >= 0 else CLAY for v in y], edgecolor=INK, linewidth=0.6, zorder=4)
        ax.set_xticks(x)
        ax.set_xticklabels([v["ages"].replace(" and under", "-").replace(" and over", "+") for v in b], fontsize=8.5)
        ax.set_title(f"{METRICS[k][2]}\n({METRICS[k][3]} per year)", loc="left", fontsize=10.5, fontweight="bold", color=INK)
        ax.grid(True, axis="y", color=GRID, lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_xlabel("Age in the first of the two seasons", loc="left", fontsize=9, color=MUTED)
    fig.suptitle("What an outfielder loses in a year, by age", x=0.035, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.035, 0.01, "Same outfielder in back-to-back seasons, 2016-26; the first season is regressed toward its age band before the change is taken; changes are against the league; "
             "bars are 95% player-bootstrap intervals. Data: Baseball Savant, pulled 2026-12-18. Chart: Dylan Fanelli", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.92))
    fig.savefig(FIG / "2026-outfield-defense-aging.png", facecolor="white")
    plt.close(fig)

    # 2. out-of-sample error by forecast
    sc = f["forecast"]["scores"]
    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=200, facecolor="white")
    names = [s["model"] for s in sc][::-1]
    vals = [s["rmse"] for s in sc][::-1]
    best = min(vals)
    ax.barh(names, vals, color=[GREEN if v == best else "#c9c9c9" for v in vals], edgecolor=INK, linewidth=0.6, height=0.62)
    for i, v in enumerate(vals):
        ax.text(v + 0.03, i, f"{v:.2f}", va="center", fontsize=9.5, color=INK)
    ax.set_xlim(0, max(vals) * 1.12)
    ax.set_xlabel("Error on next season's OAA per 100 opportunities (weighted RMSE; lower is better)", loc="left", fontsize=9.5)
    ax.grid(True, axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.suptitle("Forecasting next season's outfield defense, scored on 2024-26", x=0.02, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 0.01, f"Constants and weights fit on targets through 2023; {f['forecast']['test_pairs']} outfielder-seasons scored. "
             "Data: Baseball Savant, pulled 2026-12-18. Chart: Dylan Fanelli", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 0.92))
    fig.savefig(FIG / "2026-outfield-defense-forecast.png", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- run

def _round(o, k=4):
    if isinstance(o, dict):
        return {kk: _round(v, k) for kk, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_round(v, k) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else round(float(o), k)
    if isinstance(o, np.integer):
        return int(o)
    return o


REGULAR = {"oaa100": 75, "reaction": 40, "burst": 40, "route": 40, "jump": 40, "sprint": 75}
AGING_MIN = {"oaa100": 30, "reaction": 15, "burst": 15, "route": 15, "jump": 15, "sprint": 30}


def main() -> dict:
    rng = np.random.default_rng(2026)
    d = center(table())
    pr = pairs(d)
    man = json.loads((SRC / "manifest.json").read_text())
    f = {"built": date.today().isoformat(), "pulled": sorted({v["pulled"] for v in man.values()}),
         "seasons": [SEASONS[0], SEASONS[-1]],
         "sample": {"player_seasons": int(len(d)), "players": int(d.player_id.nunique()), "opportunities": int(d.opp.sum()),
                    "oaa_sum": int(d.oaa.sum()), "with_jump": int(d.reaction.notna().sum()), "with_sprint": int(d.sprint.notna().sum()),
                    "with_age": int(d.age.notna().sum()), "pairs": int(len(pr)),
                    "opp_by_season": {int(k): int(v) for k, v in d.groupby("season").opp.sum().items()}}}
    f["reliability"] = reliability(d, pr, rng, REGULAR)
    f["star_noise"] = star_noise(d)
    f["aging"] = aging(d, pr, f["reliability"], rng, AGING_MIN)
    f["forecast"] = forecast(d, rng)
    f["projection_2027"] = project_2027(d)
    f["runs_check"] = runs_check(d)
    f["same_season"] = same_season_fit(d)
    f["position_load"] = position_load(d)
    f = _round(f)
    OUT.write_text(json.dumps(f, indent=1, ensure_ascii=False))
    figures(f)
    return f


if __name__ == "__main__":
    r = main()
    for k, v in r["reliability"].items():
        print(f"{k:9s} M={v['M']:.1f} rho={v['rho']:.2f} r_regular={v['r_regular']:.2f} (implied {v['r_regular_implied']:.2f})")
    for s in r["forecast"]["scores"]:
        print(f"{s['model']:40s} rmse={s['rmse']:.3f} r={s['r']}")
