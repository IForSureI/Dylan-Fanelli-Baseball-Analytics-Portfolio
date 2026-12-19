"""Catcher defense after the ABS challenge system: framing, blocking and throwing on one runs scale (MLB 2018-26).

Four questions:
1. How much of the spread in catcher defensive runs comes from each part, and did the mix change in 2026, the first
   season with ball-strike challenges?
2. How much of one season of each part is the catcher and how much is the sample (regression constant M, persistence rho)?
3. Does last season's full line (framing + blocking + throwing, each regressed) forecast next season's total better
   than framing alone? Constants come only from seasons before the target.
4. Which catchers does the full line re-rank for 2027?
And one check: blocking rebuilt from the league's play-by-play (every pitch with a runner on, a model of how often a
pitch at that location gets away) against Savant's blocks above average.

Grain: one row per catcher-season.
- Framing: Savant framing runs (rv_tot) over the called pitches it lists; Savant lists qualified catchers only, so
  every analysis that needs a total is on those catchers. My own framing model (reports/outputs/framing_catchers.json,
  2024-26, every catcher) is the cross-check.
- Blocking: blocks above average = expected minus actual passed balls and wild pitches (x_pbwp - n_pbwp, unrounded),
  over Savant's block chances. Savant publishes blocking runs rounded to a whole run; the slope of those on blocks
  above average (about 0.25) is my run value per block.
- Throwing: caught stealing above average over steal attempts; Savant's stealing runs are 0.65 a caught stealing.
- Rates are centered on the season's sample-weighted mean before anything else.

The variance model is the one in the outfield defense study: squared deviation = T + s2 / n, M = s2 / T,
rho = covariance of back-to-back seasons / T; next season's expected rate = rho * n / (n + M) * this season's.

    uv run python -m baseball.ingest.savant_catching
    uv run python -m baseball.ingest.catcher_pitches 2024 2025 2026     (the blocking check; about 5 minutes a season)
    uv run python -m baseball.evaluation.catcher_defense

Outputs: reports/outputs/catcher-defense-2026.json and reports/figures/2026-catcher-defense-*.png.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from baseball.evaluation.outfield_defense import _index, _take, harmonic, pairs, persistence, variance_model

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "market" / "savant" / "catching"
PITCHES = ROOT / "data" / "catching"
OUT = ROOT / "reports" / "outputs" / "catcher-defense-2026.json"
FIG = ROOT / "reports" / "figures"
SEASONS = list(range(2018, 2027))
ABS_SEASON = 2026
N_BOOT = 1000
RUNS_PER_CS = 0.65
# part -> (rate column, sample column, rate scale, label, sample label, smallest sample in the variance model)
PARTS = {
    "framing": ("frm_rate", "frm_n", 1000, "Framing runs per 1,000 called pitches", "called pitches", 500),
    "blocking": ("blk_rate", "blk_n", 1000, "Blocks above average per 1,000 block chances", "block chances", 200),
    "throwing": ("thr_rate", "thr_n", 100, "Caught stealing above average per 100 attempts", "steal attempts", 5),
}
ERAS = {"2018-22": (2018, 2022), "2023-25": (2023, 2025), "2026": (2026, 2026)}


# ---------------------------------------------------------------- data

def _load(name: str, seasons=SEASONS) -> pd.DataFrame:
    return pd.concat([pd.read_csv(SRC / f"{name}_{y}.csv").assign(season=y) for y in seasons], ignore_index=True)


def runs_per_block(baa, rounded_runs) -> float:
    """Slope through the origin of Savant's whole-run blocking runs on unrounded blocks above average."""
    baa, r = np.asarray(baa, float), np.asarray(rounded_runs, float)
    return float((baa * r).sum() / (baa ** 2).sum())


def build(blk: pd.DataFrame, thr: pd.DataFrame, frm: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """One row per catcher-season from the three leaderboards, with rates, runs and the run value per block."""
    b = blk.rename(columns={"player_name": "name", "pitches": "blk_n"})
    b["baa"] = b.x_pbwp - b.n_pbwp
    rpb = runs_per_block(b.baa, b.catcher_blocking_runs)
    b = b[["player_id", "season", "name", "blk_n", "baa", "n_pbwp", "x_pbwp"]]
    t = thr.rename(columns={"sb_attempts": "thr_n", "caught_stealing_above_average": "csaa"})
    t = t[["player_id", "season", "thr_n", "csaa", "est_cs_pct", "pop_time", "exchange_time", "arm_strength"]]
    f = frm.rename(columns={"id": "player_id", "pitches": "frm_n", "rv_tot": "frm_runs_raw"})[["player_id", "season", "frm_n", "frm_runs_raw"]]
    d = b.merge(t, on=["player_id", "season"], how="outer").merge(f, on=["player_id", "season"], how="outer")
    for c in ("pop_time", "exchange_time", "arm_strength"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["blk_rate"] = 1000 * d.baa / d.blk_n
    d["thr_rate"] = 100 * d.csaa / d.thr_n
    d["frm_rate"] = 1000 * d.frm_runs_raw / d.frm_n
    # sampling variance of each rate from the leaderboards' own expected counts: passed balls and wild pitches are rare
    # events (Poisson: variance = the expected number), a steal attempt is one draw at the expected caught-stealing rate
    d["blk_rate_nv"] = 1000 ** 2 * d.x_pbwp / d.blk_n ** 2
    d["thr_rate_nv"] = 100 ** 2 * d.est_cs_pct * (1 - d.est_cs_pct) / d.thr_n
    return d.sort_values(["player_id", "season"]).reset_index(drop=True), rpb


def center(d: pd.DataFrame, rpb: float) -> pd.DataFrame:
    """Add <rate>_c (rate minus the season's sample-weighted mean) and runs above the season's average for each part."""
    d = d.copy()
    value = {"framing": 1.0, "blocking": rpb, "throwing": RUNS_PER_CS}
    for k, (col, ncol, scale, *_ ) in PARTS.items():
        ok = d[col].notna() & (d[ncol] > 0)
        mu = d[ok].groupby("season").apply(lambda g: np.average(g[col], weights=g[ncol]), include_groups=False)
        d[f"{col}_c"] = d[col] - d.season.map(mu)
        d[f"{k}_runs"] = d[f"{col}_c"] * d[ncol] / scale * value[k]
    d["total_runs"] = d.framing_runs + d.blocking_runs + d.throwing_runs      # NaN unless the catcher is on all three lists
    return d


def framing_noise() -> dict:
    """Per-pitch noise in framing runs per 1,000 called pitches, before challenges (2024-25) and with them (2026),
    from my framing model's catcher file: it has every catcher, down to a few hundred takes, which is what separates
    noise from talent. Savant's list has only qualified catchers, so it cannot give this number by itself."""
    f = pd.DataFrame(json.loads((ROOT / "reports" / "outputs" / "framing_catchers.json").read_text()))
    f = f[f.takes >= 300].assign(rate=lambda x: 1000 * x.raw_runs / x.takes)
    f["dev"] = f.rate - f.groupby("season").rate.transform(lambda r: np.average(r, weights=f.loc[r.index, "takes"]))
    out = {}
    for era, g in (("pre", f[f.season < ABS_SEASON]), ("abs", f[f.season == ABS_SEASON])):
        T, s2 = variance_model(g.dev, g.takes)
        out[era] = {"s2": s2, "T": T, "catcher_seasons": int(len(g))}
    return out


def table() -> tuple[pd.DataFrame, float]:
    d, rpb = build(_load("blocking"), _load("throwing"), _load("framing"))
    fn = framing_noise()
    d["frm_rate_nv"] = np.where(d.season < ABS_SEASON, fn["pre"]["s2"], fn["abs"]["s2"]) / d.frm_n
    d = center(d, rpb)
    d.attrs["framing_noise"] = fn
    return d, rpb


# ---------------------------------------------------------------- what repeats

def known_noise(dev, nv, n) -> tuple[float, float]:
    """Talent variance T and per-observation noise s2 when each row's sampling variance nv is known:
    T = weighted mean of (dev^2 - nv), s2 = weighted mean of nv * n (weights n)."""
    dev, nv, n = np.asarray(dev, float), np.asarray(nv, float), np.asarray(n, float)
    return float(np.average(dev ** 2 - nv, weights=n)), float(np.average(nv * n, weights=n))


def constants(d: pd.DataFrame, pr: pd.DataFrame, k: str, free: bool = False) -> dict:
    """T, s2, M and rho for one part. free=True fits the noise from the data (the outfield study's model) instead of
    taking it from the expected counts; it is the sensitivity check."""
    col, ncol, _, _, _, nmin = PARTS[k]
    c = f"{col}_c"
    z = d[d[c].notna() & (d[ncol] >= nmin)]
    T, s2 = variance_model(z[c], z[ncol]) if free else known_noise(z[c], z[f"{col}_nv"], z[ncol])
    q = pr[pr[c].notna() & pr[f"{c}_n"].notna() & (pr[ncol] >= nmin) & (pr[f"{ncol}_n"] >= nmin)]
    ok = T > 0 and len(q) > 2
    rho = persistence(q[c], q[f"{c}_n"], harmonic(q[ncol], q[f"{ncol}_n"]), T) if ok else float("nan")
    # a persistence above 1 is the sample talking (it cannot be more than 1); the uncapped value is kept beside it
    return {"T": T, "s2": s2, "M": s2 / T if T > 0 else float("inf"), "rho": min(rho, 1.0) if rho == rho else rho, "rho_uncapped": rho,
            "seasons": int(len(z)), "pairs": int(len(q))}


def _ci(v) -> list[float]:
    return [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]


def reliability(d: pd.DataFrame, rng, workload: dict, last: int = ABS_SEASON - 1) -> dict:
    """M, rho and talent spread for each part on seasons through `last` (before challenges), with catcher-bootstrap
    intervals, and the plain year-to-year r of each part's runs among catchers on all three lists both years."""
    z = d[d.season <= last]
    pr = pairs(z)
    ix_d, ix_p = _index(z.player_id.to_numpy()), _index(pr.player_id.to_numpy())
    out = {}
    for k, (col, ncol, scale, label, nlabel, nmin) in PARTS.items():
        c = constants(z, pr, k)
        bM, brho = [], []
        for _ in range(N_BOOT):
            picked = rng.choice(ix_d[0], len(ix_d[0]))
            cb = constants(z.iloc[_take(ix_d, picked)], pr.iloc[_take(ix_p, picked)], k)
            bM.append(cb["M"]); brho.append(cb["rho_uncapped"])
        g = z[z[f"{col}_c"].notna() & (z[ncol] >= nmin)]
        Tf, s2f = variance_model(g[f"{col}_c"], g[ncol])
        rho_f = constants(z, pr, k, free=True)["rho_uncapped"]
        q = pr[pr.total_runs.notna() & pr.total_runs_n.notna()]
        full = workload[k]
        out[k] = {"label": label, "sample": nlabel, "M": c["M"], "M_ci": _ci(bM), "rho": c["rho"], "rho_uncapped": c["rho_uncapped"], "rho_ci": _ci(brho),
                  "talent_sd_rate": float(np.sqrt(max(c["T"], 0))),
                  "noise_free_fit_over_assumed": float(s2f / c["s2"]), "M_free_fit": float(s2f / Tf) if Tf > 0 else None, "rho_free_fit": rho_f,
                  "signal_share_regular_free_fit": float(full / (full + s2f / Tf)) if Tf > 0 else None, "catcher_seasons": c["seasons"], "pairs": c["pairs"],
                  "regular_sample": full, "signal_share_regular": float(full / (full + c["M"])),
                  "r_runs_regulars": float(np.corrcoef(q[f"{k}_runs"], q[f"{k}_runs_n"])[0, 1]), "regular_pairs": int(len(q))}
    q = pr[pr.total_runs.notna() & pr.total_runs_n.notna()]
    out["total"] = {"r_runs_regulars": float(np.corrcoef(q.total_runs, q.total_runs_n)[0, 1]), "regular_pairs": int(len(q))}
    return out


def talent_spread(d: pd.DataFrame, rng, workload: dict) -> dict:
    """Talent SD of each part in runs over a regular's season, by era: sqrt(T) of the rate times a fixed workload,
    so eras are compared at the same playing time. T comes from the variance model within the era."""
    value = d.attrs["value"]
    out = {}
    for era, (lo, hi) in ERAS.items():
        z = d[(d.season >= lo) & (d.season <= hi)]
        ix = _index(z.player_id.to_numpy())
        out[era] = {}
        for k, (col, ncol, scale, _, _, nmin) in PARTS.items():
            def sd(frame):
                g = frame[frame[f"{col}_c"].notna() & (frame[ncol] >= nmin)]
                T, _ = known_noise(g[f"{col}_c"], g[f"{col}_nv"], g[ncol])
                return float(np.sqrt(max(T, 0)) * workload[k] / scale * value[k])
            boot = [sd(z.iloc[_take(ix, rng.choice(ix[0], len(ix[0])))]) for _ in range(N_BOOT)]
            out[era][k] = {"sd_runs": sd(z), "ci": _ci(boot)}
        v = {k: out[era][k]["sd_runs"] ** 2 for k in PARTS}
        out[era]["share"] = {k: float(v[k] / sum(v.values())) for k in PARTS}
    return out


def shares(runs: pd.DataFrame, parts: list[str]) -> dict:
    """Each part's share of the spread in the total: cov(part, total) / var(total). Shares sum to 1; a part that
    moves against the others can have a small or negative share."""
    x = runs[parts].to_numpy(float)
    x = x - x.mean(axis=0)
    tot = x.sum(axis=1)
    return {p: float((x[:, i] * tot).mean() / (tot ** 2).mean()) for i, p in enumerate(parts)}


def observed_spread(d: pd.DataFrame, rng) -> dict:
    """SD of each part's season runs and its share of the spread in total runs, by era, among catchers on all three
    lists (Savant's qualified framing list). Catcher bootstrap for the shares and for 2026 minus 2023-25."""
    cols = [f"{k}_runs" for k in PARTS]
    z = d[d.total_runs.notna() & (d.season != 2020)]
    out, boots, frames = {}, {}, {}
    for era, (lo, hi) in ERAS.items():
        g = z[(z.season >= lo) & (z.season <= hi)]
        g = g.assign(**{c: g[c] - g.groupby("season")[c].transform("mean") for c in cols})
        frames[era] = g
        ix = _index(g.player_id.to_numpy())
        b = [shares(g.iloc[_take(ix, rng.choice(ix[0], len(ix[0])))], cols) for _ in range(N_BOOT)]
        boots[era] = b
        s = shares(g, cols)
        out[era] = {"catcher_seasons": int(len(g)), "sd_total": float(g[cols].sum(axis=1).std()),
                    "parts": {k: {"sd_runs": float(g[f"{k}_runs"].std()), "share": s[f"{k}_runs"],
                                  "share_ci": _ci([x[f"{k}_runs"] for x in b])} for k in PARTS}}
    # the change between eras: the same catchers are in both, so one draw of catchers is applied to both eras
    new, old = frames["2026"], frames["2023-25"]
    ix_n, ix_o = _index(new.player_id.to_numpy()), _index(old.player_id.to_numpy())
    ids = np.union1d(ix_n[0], ix_o[0])
    diffs = []
    for _ in range(N_BOOT):
        picked = rng.choice(ids, len(ids))
        a, b = shares(new.iloc[_take(ix_n, picked)], cols), shares(old.iloc[_take(ix_o, picked)], cols)
        diffs.append({k: a[f"{k}_runs"] - b[f"{k}_runs"] for k in PARTS})
    out["change_2026_vs_2023_25"] = {k: {"diff": out["2026"]["parts"][k]["share"] - out["2023-25"]["parts"][k]["share"],
                                         "ci": _ci([x[k] for x in diffs])} for k in PARTS}
    return out


def own_framing_check(d: pd.DataFrame) -> dict:
    """The same shares with my framing model's runs (unadjusted and adjusted) in place of Savant's, 2024-25 and 2026,
    on every catcher with 1,500+ takes (not only Savant's qualified list)."""
    f = pd.DataFrame(json.loads((ROOT / "reports" / "outputs" / "framing_catchers.json").read_text()))
    f = f.rename(columns={"catcher": "player_id"})
    z = d.merge(f[["player_id", "season", "takes", "raw_runs", "adj_runs"]], on=["player_id", "season"])
    z = z[(z.takes >= 1500) & z.blocking_runs.notna() & z.throwing_runs.notna()]
    out = {}
    for era, (lo, hi) in {"2024-25": (2024, 2025), "2026": (2026, 2026)}.items():
        g = z[(z.season >= lo) & (z.season <= hi)]
        out[era] = {"catcher_seasons": int(len(g))}
        for which in ("raw_runs", "adj_runs"):
            x = g.assign(framing=g[which], blocking=g.blocking_runs, throwing=g.throwing_runs)
            x = x.assign(**{c: x[c] - x.groupby("season")[c].transform("mean") for c in ("framing", "blocking", "throwing")})
            out[era][which] = {"share": shares(x, ["framing", "blocking", "throwing"]), "sd_framing": float(x.framing.std())}
    return out


# ---------------------------------------------------------------- forecast

def forecast(d: pd.DataFrame, rng, targets=(2024, 2025, 2026), free: bool = False) -> dict:
    """Next season's total runs, given next season's playing time. For target season Y the constants are fit on
    seasons before Y only. Scored on catchers on all three lists in both seasons, in runs (RMSE)."""
    value = d.attrs["value"]
    rows = []
    for y in targets:
        past = d[d.season < y]
        pr = pairs(past)
        c = {k: constants(past, pr, k, free) for k in PARTS}
        q = pairs(d[d.season.isin([y - 1, y])])
        q = q[(q.season == y - 1) & q.total_runs.notna() & q.total_runs_n.notna()]
        for _, r in q.iterrows():
            row = {"player_id": int(r.player_id), "name": r["name"], "target": y, "actual": float(r.total_runs_n),
                   "actual_framing": float(r.framing_runs_n)}
            for k, (col, ncol, scale, *_ ) in PARTS.items():
                w = c[k]["rho"] * r[ncol] / (r[ncol] + c[k]["M"])
                per = r[f"{ncol}_n"] / scale * value[k]
                row[f"reg_{k}"] = float(w * r[f"{col}_c"] * per)
                row[f"raw_{k}"] = float(r[f"{col}_c"] * per)
            rows.append(row)
    f = pd.DataFrame(rows)
    f["full"] = f.reg_framing + f.reg_blocking + f.reg_throwing
    f["framing_only"] = f.reg_framing
    f["raw_last_season"] = f.raw_framing + f.raw_blocking + f.raw_throwing
    f["league_average"] = 0.0
    models = ["full", "framing_only", "raw_last_season", "league_average"]
    rmse = lambda g, m: float(np.sqrt(((g[m] - g.actual) ** 2).mean()))
    out = {"models": models, "by_target": {}}
    for name, g in [(str(y), f[f.target == y]) for y in targets] + [("all", f)]:
        ix = _index(g.player_id.to_numpy())
        diffs = []
        for _ in range(N_BOOT):
            b = g.iloc[_take(ix, rng.choice(ix[0], len(ix[0])))]
            diffs.append(rmse(b, "full") - rmse(b, "framing_only"))
        out["by_target"][name] = {"catchers": int(len(g)), "rmse": {m: rmse(g, m) for m in models},
                                  "full_minus_framing_only": rmse(g, "full") - rmse(g, "framing_only"), "diff_ci": _ci(diffs),
                                  "r_full": float(np.corrcoef(g.full, g.actual)[0, 1]),
                                  "r_framing_only": float(np.corrcoef(g.framing_only, g.actual)[0, 1]),
                                  "sd_actual": float(g.actual.std()), "sd_actual_framing": float(g.actual_framing.std()),
                                  "framing_slope": float(np.polyfit(g.reg_framing, g.actual_framing, 1)[0])}
    return out


# ---------------------------------------------------------------- 2027

def line_2027(d: pd.DataFrame, workload: dict, min_chances: int = 1000) -> dict:
    """Each 2026 catcher's regressed line at a regular's workload. Blocking and throwing use constants from every
    season; framing uses the 2026 spread (one challenge season) with the pre-2026 persistence, the one number in the
    line that a second challenge season has to confirm."""
    value = d.attrs["value"]
    pr = pairs(d)
    c = {k: constants(d, pr, k) for k in ("blocking", "throwing")}
    pre, cur = d[d.season < ABS_SEASON], d[d.season == ABS_SEASON]
    c_pre, c_now = constants(pre, pairs(pre), "framing"), constants(cur, pairs(cur), "framing")
    c["framing"] = {"M": c_now["M"], "rho": c_pre["rho"], "T": c_now["T"]}
    z = cur[cur.total_runs.notna() & (cur.blk_n >= min_chances)].copy()
    for k, (col, ncol, scale, *_ ) in PARTS.items():
        z[f"p_{k}"] = c[k]["rho"] * z[ncol] / (z[ncol] + c[k]["M"]) * z[f"{col}_c"] * workload[k] / scale * value[k]
    z["p_total"] = z.p_framing + z.p_blocking + z.p_throwing
    z["rank_framing"] = z.p_framing.rank(ascending=False).astype(int)
    z["rank_total"] = z.p_total.rank(ascending=False).astype(int)
    z["moved"] = z.rank_framing - z.rank_total
    cols = ["player_id", "name", "frm_n", "blk_n", "thr_n", "framing_runs", "blocking_runs", "throwing_runs", "total_runs",
            "p_framing", "p_blocking", "p_throwing", "p_total", "rank_framing", "rank_total", "moved", "pop_time", "arm_strength"]
    rec = z.sort_values("p_total", ascending=False)[cols].to_dict("records")
    return {"catchers": int(len(z)), "min_chances": min_chances, "workload": workload,
            "constants": {k: {"M": float(c[k]["M"]), "rho": float(c[k]["rho"])} for k in PARTS},
            "framing_M_2026_only": float(c_now["M"]), "framing_M_pre": float(c_pre["M"]),
            "rank_r_framing_vs_total": float(np.corrcoef(z.rank_framing, z.rank_total)[0, 1]), "table": rec}


# ---------------------------------------------------------------- blocking rebuilt from play-by-play

def block_chances(p: pd.DataFrame) -> pd.DataFrame:
    """Pitches with a runner on base and a catcher named: the chances for a pitch to get away and cost a base."""
    z = p[(p.on1 | p.on2 | p.on3) & p.catcher.notna()].copy()
    z["away"] = (z.wp | z.pb).astype(int)
    z["px_arm"] = np.where(z.p_throws == "L", -z.px, z.px)       # plate side mirrored so every pitcher is right-handed
    z["same_side"] = (z.p_throws == z.stand).astype(int)
    z["swing"] = z.code.isin(["S", "W", "M"]).astype(int)
    z["on3"] = z.on3.astype(int)
    return z


FEATURES = ["px_arm", "pz", "speed", "same_side", "swing", "on3"]


def expected_away(z: pd.DataFrame, folds: int = 5, seed: int = 7) -> np.ndarray:
    """Out-of-fold chance that each pitch gets away (boosted trees on location, speed, swing and sides; folds by game,
    so a pitch is never scored by a model that saw its own game)."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.model_selection import GroupKFold

    X, y = z[FEATURES].to_numpy(float), z.away.to_numpy()
    out = np.zeros(len(z))
    for tr, te in GroupKFold(folds).split(X, y, z.game_pk.to_numpy()):
        m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.08, max_leaf_nodes=31, min_samples_leaf=200,
                                           l2_regularization=1.0, random_state=seed).fit(X[tr], y[tr])
        out[te] = m.predict_proba(X[te])[:, 1]
    return out


def blocks_by_catcher(z: pd.DataFrame, p_away: np.ndarray) -> pd.DataFrame:
    """Per catcher: chances, pitches that got away, the expected number and blocks above average (expected - actual)."""
    g = z.assign(x=p_away).groupby("catcher").agg(chances=("away", "size"), away=("away", "sum"), expected=("x", "sum"))
    g["baa"] = g.expected - g.away
    return g.reset_index().rename(columns={"catcher": "player_id"})


def blocking_check(d: pd.DataFrame, seasons=(2024, 2025, 2026), min_chances: int = 1000) -> dict | None:
    """My blocks above average from play-by-play against Savant's, catcher by catcher. None when the pitch files
    have not been pulled."""
    out, mine = {}, []
    for y in seasons:
        f = PITCHES / f"pitches_{y}.parquet"
        if not f.exists():
            return None
        p = pd.read_parquet(f)
        z = block_chances(p)
        pa = expected_away(z)
        g = blocks_by_catcher(z, pa).assign(season=y)
        mine.append(g)
        s = d[(d.season == y) & d.baa.notna()][["player_id", "name", "blk_n", "baa", "n_pbwp"]]
        m = g.merge(s, on="player_id", suffixes=("", "_savant"))
        q = m[(m.chances >= min_chances) & (m.blk_n >= min_chances)]
        order = np.argsort(pa)
        top = order[-len(order) // 20:]
        out[str(y)] = {"pitches": int(len(p)), "chances": int(len(z)), "away": int(z.away.sum()),
                       "away_rate": float(z.away.mean()), "savant_pbwp": int(s.n_pbwp.sum()), "savant_chances": int(s.blk_n.sum()),
                       "in_dirt_share_of_away": float(z.away[z.pz < 0.5].sum() / z.away.sum()),
                       "top5pct_expected": float(pa[top].mean()), "top5pct_actual": float(z.away.to_numpy()[top].mean()),
                       "top5pct_share_of_away": float(z.away.to_numpy()[top].sum() / z.away.sum()),
                       "catchers": int(len(q)), "r_baa": float(np.corrcoef(q.baa, q.baa_savant)[0, 1]),
                       "slope": float(np.polyfit(q.baa_savant, q.baa, 1)[0]),
                       "r_chances": float(np.corrcoef(q.chances, q.blk_n)[0, 1]), "chances_ratio": float(q.chances.sum() / q.blk_n.sum()),
                       "r_away": float(np.corrcoef(q.away, q.n_pbwp)[0, 1]), "sd_mine": float(q.baa.std()), "sd_savant": float(q.baa_savant.std())}
    a = pd.concat(mine)
    pr = pairs(a)
    q = pr[(pr.chances >= min_chances) & (pr.chances_n >= min_chances)]
    out["year_to_year_r_mine"] = {"pairs": int(len(q)), "r": float(np.corrcoef(1000 * q.baa / q.chances, 1000 * q.baa_n / q.chances_n)[0, 1])}
    out["features"] = FEATURES
    out["min_chances"] = min_chances
    return out


# ---------------------------------------------------------------- figures

def figures(f: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from matplotlib import font_manager
    for ttf in (ROOT / "assets" / "fonts").glob("RobotoCondensed-*.ttf"):
        font_manager.fontManager.addfont(str(ttf))
    plt.rcParams.update({"font.family": "Roboto Condensed", "figure.facecolor": "white", "axes.facecolor": "white",
                         "savefig.facecolor": "white", "axes.spines.top": False, "axes.spines.right": False})
    FIG.mkdir(parents=True, exist_ok=True)
    ink, colors = "#1a1a1a", {"framing": "#1f4e79", "blocking": "#c8102e", "throwing": "#5b6770"}
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.15, 1]}, facecolor="white")
    eras = list(ERAS)
    for i, k in enumerate(PARTS):
        sd = [f["talent_spread"][e][k]["sd_runs"] for e in eras]
        lo = [f["talent_spread"][e][k]["sd_runs"] - f["talent_spread"][e][k]["ci"][0] for e in eras]
        hi = [f["talent_spread"][e][k]["ci"][1] - f["talent_spread"][e][k]["sd_runs"] for e in eras]
        x = np.arange(len(eras)) + (i - 1) * 0.26
        ax[0].bar(x, sd, 0.24, color=colors[k], edgecolor=ink, linewidth=0.6, label=k.capitalize())
        ax[0].errorbar(x, sd, yerr=[lo, hi], fmt="none", ecolor=ink, elinewidth=0.9, capsize=2.5)
    ax[0].set_xticks(np.arange(len(eras)), eras)
    ax[0].set_ylabel("Talent spread, runs over a regular's season (SD)")
    ax[0].set_title("How far catchers really differ, by part", loc="left", fontsize=11, color=ink)
    ax[0].legend(frameon=False, fontsize=9)
    bottom = np.zeros(len(eras))
    for k in PARTS:
        s = np.array([f["observed_spread"][e]["parts"][k]["share"] for e in eras]) * 100
        ax[1].bar(eras, s, 0.6, bottom=bottom, color=colors[k], edgecolor=ink, linewidth=0.6)
        for j, v in enumerate(s):
            ax[1].text(j, bottom[j] + v / 2, f"{v:.0f}%", ha="center", va="center", color="white", fontsize=10)
        bottom += s
    ax[1].set_ylabel("Share of the spread in season totals (%)")
    ax[1].set_title("Where the spread in total runs comes from", loc="left", fontsize=11, color=ink)
    fig.text(0.01, 0.01, f"Data: Baseball Savant catcher framing, blocking and throwing leaderboards, 2018-26, pulled {f['pulled']}. "
             "Left: 95% intervals from resampling catchers. Chart: Dylan Fanelli", fontsize=7.5, color="#444")
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(FIG / "2026-catcher-defense-spread.png", dpi=170, facecolor="white")
    plt.close(fig)

    t = pd.DataFrame(f["line_2027"]["table"])
    fig, ax = plt.subplots(figsize=(7.6, 6.4), facecolor="white")
    ax.axline((0, 0), slope=1, color="#999", linewidth=0.8, linestyle="--")
    ax.scatter(t.p_framing, t.p_total, s=34, color=colors["framing"], edgecolor=ink, linewidth=0.6, zorder=3)
    lab = pd.concat([t.nlargest(4, "moved"), t.nsmallest(4, "moved"), t.nlargest(2, "p_total"), t.nsmallest(1, "p_total")]).drop_duplicates("player_id")
    for j, (_, r) in enumerate(lab.sort_values("p_total").iterrows()):      # neighbours alternate above and below the dot
        ax.annotate(r["name"].split(",")[0], (r.p_framing, r.p_total), xytext=(6, 5 if j % 2 else -11), textcoords="offset points", fontsize=8.5, color=ink)
    ax.set_xlabel("2027 line from framing alone (runs, regular's workload)")
    ax.set_ylabel("2027 line from framing + blocking + throwing (runs)")
    ax.set_title("Which catchers the full line moves", loc="left", fontsize=11, color=ink)
    fig.text(0.01, 0.01, f"Data: Baseball Savant catcher leaderboards, 2018-26, pulled {f['pulled']}. Dashed line: no change. Chart: Dylan Fanelli",
             fontsize=7.5, color="#444")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG / "2026-catcher-defense-2027.png", dpi=170, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- run

def _round(o, k=4):
    if isinstance(o, dict):
        return {a: _round(b, k) for a, b in o.items()}
    if isinstance(o, list):
        return [_round(b, k) for b in o]
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else round(float(o), k)
    if isinstance(o, np.integer):
        return int(o)
    return o


def main() -> dict:
    rng = np.random.default_rng(2026)
    d, rpb = table()
    d.attrs["value"] = {"framing": 1.0, "blocking": rpb, "throwing": RUNS_PER_CS}
    fn = d.attrs["framing_noise"]
    man = json.loads((SRC / "manifest.json").read_text())
    reg = d[d.total_runs.notna() & (d.season != 2020)]
    workload = {k: float(reg[PARTS[k][1]].median()) for k in PARTS}
    f = {"built": date.today().isoformat(), "pulled": max(v["pulled"] for v in man.values()),
         "source": "Baseball Savant catcher framing, blocking and throwing leaderboards, 2018-2026",
         "seasons": [SEASONS[0], SEASONS[-1]], "run_value": {"per_block": rpb, "per_caught_stealing": RUNS_PER_CS},
         "counts": {"catcher_seasons_blocking": int(d.baa.notna().sum()), "catcher_seasons_throwing": int(d.csaa.notna().sum()),
                    "catcher_seasons_framing": int(d.frm_runs_raw.notna().sum()), "catcher_seasons_all_three": int(d.total_runs.notna().sum()),
                    "block_chances": int(d.blk_n.sum()), "steal_attempts": int(d.thr_n.sum()), "called_pitches": int(d.frm_n.sum())},
         "workload": workload, "framing_noise": fn,
         "reliability": reliability(d, rng, workload), "talent_spread": talent_spread(d, rng, workload),
         "observed_spread": observed_spread(d, rng), "own_framing_check": own_framing_check(d),
         "forecast": forecast(d, rng), "forecast_free_fit": forecast(d, rng, free=True), "line_2027": line_2027(d, workload)}
    chk = blocking_check(d)
    if chk is not None:
        pm = json.loads((SRC / "pitch_manifest.json").read_text())
        chk["pulled"] = max(v["pulled"] for v in pm.values())
        chk["games"] = {y: v["games"] for y, v in pm.items()}
        f["blocking_check"] = chk
    elif OUT.exists():
        f["blocking_check"] = json.loads(OUT.read_text()).get("blocking_check")     # keep the saved check when the pitch files are absent
    f = _round(f)
    OUT.write_text(json.dumps(f, indent=1, ensure_ascii=False))
    figures(f)
    return f


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("counts", "run_value", "workload", "reliability", "talent_spread", "observed_spread",
                                        "own_framing_check", "forecast")}, indent=1)[:9000])
    print(json.dumps(r.get("blocking_check"), indent=1))
