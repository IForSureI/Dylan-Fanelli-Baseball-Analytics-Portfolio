"""How bat speed ages, and whether a hitter who loses bat speed loses power the next year (MLB 2024-26).

The Reliability Atlas already says how fast bat speed stabilises (half signal after about 3 competitive swings) and
`bat_power.py` already says what it adds to a next-season ISO forecast. This module is the part neither covers: what
happens to the same hitter's bat speed and swing length from one season to the next, by age.

Grain: one row per hitter-season (reports/outputs/bat-speed-aging-panel.json, built by
`baseball/ingest/savant_bat_tracking.py` from Baseball Savant's bat-tracking leaderboard and the MLB Stats API).
A pair is the same hitter in consecutive regular seasons with 150+ competitive swings in each (2024-25 and 2025-26).

Design:
- Delta method: the change in a hitter's average bat speed between consecutive seasons, averaged by age in the first
  season, weighted by the harmonic mean of his two swing counts. Intervals resample hitters.
- Age and calendar year can't be separated with two pairs of seasons: the paired group as a whole gained bat speed in
  both. So the age fit carries a term for each pair of seasons, and what it identifies is the difference between ages
  (the slope), not the age at which the change crosses zero.
- Survivor bias: a hitter who lost bat speed and lost his job is missing from the pairs. Three checks: weight each
  pair by one over his modelled chance of coming back (logistic on age, bat speed, plate appearances and ISO), which
  corrects only for differences seen in the first season; lower the bar for the second season to 50 swings; and, as a
  pessimistic scenario, give every hitter who did not come back the 25th-percentile change of the hitters his age who did.
- Power: the change in ISO against the change in bat speed in the same pair of seasons (how much power moves with bat
  speed), then the 2024-25 change in bat speed against the 2025-26 change in ISO (whether a drop warns of a further
  power drop), each with age and the starting ISO held fixed, and the 2024-25 change against ISO two years on (whether
  the ISO that moved with the bat stays moved). One cohort for the last two.
- The 2026 list: the largest 2025-26 drops, each against the noise of two season averages (the Atlas's swing-to-swing
  variance) and against the change expected at his age, with Benjamini-Hochberg q-values across all pairs.

    uv run python -m baseball.evaluation.bat_speed_aging
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from baseball.stats import benjamini_hochberg, binomial_glm, clustered_wls

ROOT = Path(__file__).resolve().parents[2]
PANEL = ROOT / "reports" / "outputs" / "bat-speed-aging-panel.json"
OUT = ROOT / "reports" / "outputs" / "bat-speed-aging-2026.json"
FIG = ROOT / "reports" / "figures"
MANIFEST = ROOT / "market" / "savant" / "bat_tracking" / "manifest.json"
MARKET = ROOT / "market" / "mlbtr_2026-27.json"
MIN_SWINGS, LOOSE_SWINGS, MIN_PA = 150, 50, 200
AGE_BINS = [(20, 23), (24, 25), (26, 27), (28, 29), (30, 31), (32, 33), (34, 41)]
CENTER = 28
BOOT, SEED = 2000, 14


def load_panel(path: Path = PANEL) -> pd.DataFrame:
    d = pd.read_json(path)
    d["iso"] = (d.tb - d.hits) / d.ab.where(d.ab > 0)
    return d


def swing_noise_var() -> float:
    """Swing-to-swing variance of bat speed on competitive swings (mph^2), from the Reliability Atlas."""
    from baseball.evaluation.reliability import load_params
    return float(load_params().loc["hitter/bat_speed", "sigma2"])


def pairs(d: pd.DataFrame, min_swings: int = MIN_SWINGS, min_next: int = MIN_SWINGS) -> pd.DataFrame:
    """Same hitter in consecutive seasons: min_swings in the first, min_next in the second. One row per pair."""
    out = []
    for y in sorted(d.season.unique())[:-1]:
        a = d[(d.season == y) & (d.swings >= min_swings)]
        b = d[(d.season == y + 1) & (d.swings >= min_next)]
        m = a.merge(b[["batter", "swings", "bat_speed", "swing_length", "pa", "iso"]], on="batter", suffixes=("", "_next"))
        out.append(m)
    p = pd.concat(out, ignore_index=True)
    p["d_bat_speed"] = p.bat_speed_next - p.bat_speed
    p["d_swing_length"] = p.swing_length_next - p.swing_length
    p["d_iso"] = p.iso_next - p.iso
    p["w"] = 2 / (1 / p.swings + 1 / p.swings_next)            # harmonic mean of the two swing counts
    return p


def age_bin(age) -> str:
    for lo, hi in AGE_BINS:
        if lo <= age <= hi:
            return f"{lo}-{hi}"
    return "other"


def wmean(x, w) -> float:
    x, w = np.asarray(x, float), np.asarray(w, float)
    return float((x * w).sum() / w.sum())


def _boot_ids(p: pd.DataFrame, rng, n: int = BOOT):
    """Resample hitters (not pairs): a hitter in both pairs of seasons goes in or out as a whole."""
    groups = [g.index.to_numpy() for _, g in p.groupby("batter")]
    for _ in range(n):
        yield np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])


def delta_by_age(p: pd.DataFrame, col: str = "d_bat_speed", w: str = "w", boot: int = BOOT, seed: int = SEED) -> list[dict]:
    p = p.assign(bin=p.age.map(age_bin)).reset_index(drop=True)
    rng = np.random.default_rng(seed)
    draws = {b: [] for b in p.bin.unique()}
    for idx in _boot_ids(p, rng, boot):
        s = p.loc[idx]
        for b, g in s.groupby("bin"):
            draws[b].append(wmean(g[col], g[w]))
    rows = []
    for lo, hi in AGE_BINS:
        b = f"{lo}-{hi}"
        g = p[p.bin == b]
        if g.empty:
            continue
        rows.append(dict(age=b, n=int(len(g)), mean=wmean(g[col], g[w]),
                         lo=float(np.percentile(draws[b], 2.5)), hi=float(np.percentile(draws[b], 97.5))))
    return rows


def age_fit(p: pd.DataFrame, col: str = "d_bat_speed", w: str = "w", quadratic: bool = False) -> dict:
    """Weighted least squares of the season-to-season change on age (centered at 28) with a term for each pair of
    seasons, errors clustered by hitter. `slope` is the change in the yearly change per year of age."""
    years = sorted(p.season.unique())
    cols = [np.ones(len(p)), p.age - CENTER] + ([(p.age - CENTER) ** 2] if quadratic else []) + [(p.season == y) * 1.0 for y in years[1:]]
    X = np.column_stack(cols)
    beta, se = clustered_wls(p[col], X, p[w], p.batter)
    out = dict(n=int(len(p)), hitters=int(p.batter.nunique()), at_28_first_pair=float(beta[0]), slope=float(beta[1]),
               slope_se=float(se[1]), slope_lo=float(beta[1] - 1.96 * se[1]), slope_hi=float(beta[1] + 1.96 * se[1]))
    k = 2
    if quadratic:
        out.update(curve=float(beta[2]), curve_se=float(se[2]))
        k = 3
    out["pair_effects"] = {f"{y}-{str(y + 1)[2:]}": float(b) for y, b in zip(years[1:], beta[k:])}
    return out


def expected_change(fit: dict, age, season: int, first_season: int) -> np.ndarray:
    """The fitted change for a hitter of this age in this pair of seasons (linear fit)."""
    pe = 0.0 if season == first_season else fit["pair_effects"][f"{season}-{str(season + 1)[2:]}"]
    return fit["at_28_first_pair"] + fit["slope"] * (np.asarray(age, float) - CENTER) + pe


def return_model(d: pd.DataFrame, min_swings: int = MIN_SWINGS) -> tuple[pd.DataFrame, dict]:
    """Chance a hitter with min_swings in season t also reaches it in t+1: logistic on age, age squared, bat speed,
    plate appearances and ISO in season t. Returns the season-t rows with `returned` and `p_return`, and the fit."""
    rows = []
    for y in sorted(d.season.unique())[:-1]:
        a = d[(d.season == y) & (d.swings >= min_swings)].copy()
        nxt = d[(d.season == y + 1) & (d.swings >= min_swings)].batter
        a["returned"] = a.batter.isin(set(nxt)).astype(float)
        rows.append(a)
    a = pd.concat(rows, ignore_index=True)
    z = lambda s: (s - s.mean()) / s.std()
    X = np.column_stack([np.ones(len(a)), a.age - CENTER, (a.age - CENTER) ** 2, z(a.bat_speed), z(a.pa), z(a.iso.fillna(a.iso.mean()))])
    beta, se, zz = binomial_glm(X, a.returned, np.ones(len(a)), a.batter)
    a["p_return"] = 1 / (1 + np.exp(-(X @ beta)))
    names = ["const", "age", "age_sq", "bat_speed_z", "pa_z", "iso_z"]
    fit = dict(n=int(len(a)), returned=int(a.returned.sum()), rate=float(a.returned.mean()),
               coef={k: float(b) for k, b in zip(names, beta)}, z={k: float(v) for k, v in zip(names, zz)},
               rate_by_age=[dict(age=f"{lo}-{hi}", n=int(((a.age >= lo) & (a.age <= hi)).sum()),
                                 rate=float(a.returned[(a.age >= lo) & (a.age <= hi)].mean())) for lo, hi in AGE_BINS])
    return a, fit


def survivor_checks(d: pd.DataFrame, p: pd.DataFrame) -> dict:
    a, fit = return_model(d)
    pr = a.set_index(["batter", "season"]).p_return
    q = p.assign(p_return=[pr.loc[(b, s)] for b, s in zip(p.batter, p.season)])
    q["w_ipw"] = q.w / q.p_return.clip(lower=0.2)             # weights capped at 5 so one unlikely returner can't run the fit
    out = dict(return_model=fit, max_weight_ratio=float((1 / q.p_return.clip(lower=0.2)).max()),
               ipw=dict(by_age=delta_by_age(q, w="w_ipw"), fit=age_fit(q, w="w_ipw")))
    loose = pairs(d, MIN_SWINGS, LOOSE_SWINGS)
    out["loose"] = dict(min_next=LOOSE_SWINGS, n=int(len(loose)), by_age=delta_by_age(loose), fit=age_fit(loose))
    # the only direct look at hitters who lost playing time: pairs with LOOSE_SWINGS to MIN_SWINGS - 1 swings in the second season
    part = loose[loose.swings_next < MIN_SWINGS]
    split = lambda g: dict(n=int(len(g)), mean=float(g.d_bat_speed.mean()) if len(g) else None)
    out["part_time_next"] = dict(all=split(part), under_28=split(part[part.age < 28]), from_28=split(part[part.age >= 28]),
                                 full_from_28=split(p[p.age >= 28]), full_under_28=split(p[p.age < 28]))
    nxt_any = {(b, y) for b, y in zip(d.batter, d.season)}
    out["no_swings_next"] = int(sum((b, y + 1) not in nxt_any for b, y in zip(a.batter[a.returned == 0], a.season[a.returned == 0])))
    # pessimistic scenario: every hitter who did not come back gets the 25th-percentile change of the returners in his
    # age band (that percentile is unweighted; a missing hitter is weighted by his season-t swings, a pair by the
    # harmonic mean, which is close enough at this size)
    p2 = p.assign(bin=p.age.map(age_bin))
    q25 = p2.groupby("bin").d_bat_speed.quantile(0.25)
    gone = a[a.returned == 0].assign(bin=lambda x: x.age.map(age_bin))
    gone = gone.assign(d_bat_speed=gone.bin.map(q25), w=gone.swings.astype(float))
    both = pd.concat([p2[["batter", "season", "age", "bin", "d_bat_speed", "w"]], gone[["batter", "season", "age", "bin", "d_bat_speed", "w"]]], ignore_index=True)
    out["bound_q25"] = dict(n_missing=int(len(gone)), fit=age_fit(both),
                            by_age=[dict(age=b, n=int(len(g)), mean=wmean(g.d_bat_speed, g.w)) for b, g in
                                    ((f"{lo}-{hi}", both[both.bin == f"{lo}-{hi}"]) for lo, hi in AGE_BINS) if len(g)])
    return out


def _ols_cluster(y, cols: dict, clusters) -> dict:
    X = np.column_stack([np.ones(len(y))] + list(cols.values()))
    beta, se = clustered_wls(y, X, np.ones(len(y)), clusters)
    names = ["const"] + list(cols)
    return {k: dict(b=float(b), se=float(s), lo=float(b - 1.96 * s), hi=float(b + 1.96 * s)) for k, b, s in zip(names, beta, se)}


def power(d: pd.DataFrame, p: pd.DataFrame) -> dict:
    """ISO change against bat-speed change. `same_year`: both changes in the same pair of seasons. `next_year`: the
    2024-25 bat-speed change against the 2025-26 ISO change. Age and the starting ISO are held fixed in both (a high ISO
    falls back toward the mean whatever the bat does). Hitters need MIN_PA plate appearances in each season used."""
    s = p[(p.pa >= MIN_PA) & (p.pa_next >= MIN_PA)].dropna(subset=["d_iso"])
    same = _ols_cluster(s.d_iso, {"d_bat_speed": s.d_bat_speed, "age": s.age - CENTER, "iso": s.iso - s.iso.mean(),
                                  "second_pair": (s.season == s.season.max()) * 1.0}, s.batter)
    same_len = _ols_cluster(s.d_iso, {"d_bat_speed": s.d_bat_speed, "d_swing_length": s.d_swing_length, "age": s.age - CENTER,
                                      "iso": s.iso - s.iso.mean(), "second_pair": (s.season == s.season.max()) * 1.0}, s.batter)
    out = dict(same_year=dict(n=int(len(s)), hitters=int(s.batter.nunique()), r=float(np.corrcoef(s.d_bat_speed, s.d_iso)[0, 1]),
                              coef=same, with_swing_length=same_len))
    years = sorted(d.season.unique())
    if len(years) >= 3:
        y0, y1 = years[0], years[1]
        a = p[p.season == y0].set_index("batter")
        b = p[(p.season == y1) & (p.pa >= MIN_PA) & (p.pa_next >= MIN_PA)].set_index("batter")
        ids = a.index.intersection(b.index)
        t = pd.DataFrame({"d_iso_next": b.loc[ids, "d_iso"], "d_bs_prev": a.loc[ids, "d_bat_speed"], "d_bs_same": b.loc[ids, "d_bat_speed"],
                          "age": b.loc[ids, "age"] - CENTER, "iso": b.loc[ids, "iso"] - b.loc[ids, "iso"].mean()}).dropna()
        ids = t.index
        out["next_year"] = dict(n=int(len(t)), coef=_ols_cluster(t.d_iso_next, {"d_bat_speed_prev": t.d_bs_prev, "age": t.age, "iso": t.iso}, ids))
        # how much of a change in bat speed is still there a year later: (speed in year 3 - year 1) on (year 2 - year 1)
        two = a.loc[ids, "d_bat_speed"] + b.loc[ids, "d_bat_speed"]
        keep = _ols_cluster(two, {"d_bat_speed_prev": t.d_bs_prev, "age": t.age}, ids)
        out["persistence"] = dict(n=int(len(t)), kept_per_mph=keep["d_bat_speed_prev"],
                                  r_consecutive_changes=float(np.corrcoef(t.d_bs_prev, t.d_bs_same)[0, 1]))
        # does the ISO that moved with the bat stay moved? (ISO in year 3 - year 1) on the year 1-2 bat-speed change,
        # hitters with MIN_PA in all three seasons, age and the year-1 ISO held fixed; the same-year slope on the same hitters
        c = d[(d.season == years[2]) & (d.pa >= MIN_PA)].set_index("batter")
        a3 = a[(a.pa >= MIN_PA) & (a.pa_next >= MIN_PA)]
        i3 = a3.index.intersection(c.index)
        u = pd.DataFrame({"d_iso_two": c.loc[i3, "iso"] - a3.loc[i3, "iso"], "d_iso_one": a3.loc[i3, "d_iso"], "d_bs": a3.loc[i3, "d_bat_speed"],
                          "age": a3.loc[i3, "age"] - CENTER, "iso": a3.loc[i3, "iso"] - a3.loc[i3, "iso"].mean()}).dropna()
        out["two_year"] = dict(n=int(len(u)),
                               iso_two_years_on=_ols_cluster(u.d_iso_two, {"d_bat_speed": u.d_bs, "age": u.age, "iso": u.iso}, u.index)["d_bat_speed"],
                               iso_same_year=_ols_cluster(u.d_iso_one, {"d_bat_speed": u.d_bs, "age": u.age, "iso": u.iso}, u.index)["d_bat_speed"])
        drop = t[t.d_bs_prev <= -1.0]
        rest = t[t.d_bs_prev > -1.0]
        out["drop_1mph"] = dict(n=int(len(drop)), d_iso_next=float(drop.d_iso_next.mean()), n_rest=int(len(rest)),
                                d_iso_next_rest=float(rest.d_iso_next.mean()),
                                bat_speed_next=float(drop.d_bs_same.mean()), bat_speed_next_rest=float(rest.d_bs_same.mean()))
    return out


def change_z(d_bat_speed, n1, n2, sigma2: float):
    """z-score of a change between two season averages when only swing-to-swing noise separates them."""
    se = np.sqrt(sigma2 / np.asarray(n1, float) + sigma2 / np.asarray(n2, float))
    return np.asarray(d_bat_speed, float) / se, se


def _p_two_sided(z) -> np.ndarray:
    return np.array([math.erfc(abs(v) / math.sqrt(2)) for v in np.asarray(z, float)])


def free_agents() -> dict:
    """Names on MLB Trade Rumors' 2026-27 top-50 free-agent list already saved for the market board -> signing line."""
    if not MARKET.exists():
        return {}
    return {x["name"]: x.get("signed") or "unsigned" for x in json.loads(MARKET.read_text())["players"]}


def fallers(p: pd.DataFrame, fit: dict, sigma2: float, iso_per_mph: float, top: int = 15) -> dict:
    last = int(p.season.max())
    first = int(p.season.min())
    q = p[p.season == last].copy()
    q["z"], q["se"] = change_z(q.d_bat_speed, q.swings, q.swings_next, sigma2)
    q["expected"] = expected_change(fit, q.age, last, first)
    q["beyond_age"] = q.d_bat_speed - q.expected
    q["iso_from_bat_speed"] = iso_per_mph * q.d_bat_speed       # the ISO change the same-year slope ties to this change
    q["z_beyond_age"] = q.beyond_age / q.se
    q["q_value"] = benjamini_hochberg(_p_two_sided(q.z_beyond_age))
    fa = free_agents()
    plain = lambda n: " ".join(reversed([s.strip() for s in n.split(",", 1)])) if "," in n else n
    q["plain"] = q.name.map(plain)
    q["free_agent"] = q.plain.map(lambda n: fa.get(n))
    cols = ["batter", "plain", "age", "swings", "swings_next", "bat_speed", "bat_speed_next", "d_bat_speed", "expected", "beyond_age",
            "se", "z_beyond_age", "q_value", "d_swing_length", "pa", "pa_next", "iso", "iso_next", "d_iso", "iso_from_bat_speed", "free_agent"]
    rec = lambda t: [{k: (None if (isinstance(v, float) and math.isnan(v)) else (round(float(v), 6) if isinstance(v, (float, np.floating)) else (int(v) if isinstance(v, (int, np.integer)) else v)))
                      for k, v in r.items()} for r in t[cols].rename(columns={"plain": "name"}).to_dict("records")]
    down = q.sort_values("d_bat_speed")
    return dict(season_pair=f"{last}-{str(last + 1)[2:]}", n=int(len(q)), noise_sd_median=float(q.se.median()),
                n_drop_1mph=int((q.d_bat_speed <= -1).sum()), n_gain_1mph=int((q.d_bat_speed >= 1).sum()),
                n_clear_drop=int(((q.q_value < 0.10) & (q.beyond_age < 0)).sum()),
                n_clear_gain=int(((q.q_value < 0.10) & (q.beyond_age > 0)).sum()),
                largest_drops=rec(down.head(top)), largest_gains=rec(down.tail(5).iloc[::-1]),
                free_agents=rec(q[q.free_agent.notna()].sort_values("d_bat_speed")))


def figures(f: dict, p: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    INK, MUTED, GRID, GREEN, CLAY = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#1d5c3f", "#b4532a"
    for ttf in (ROOT / "assets" / "fonts").glob("RobotoCondensed-*.ttf"):
        font_manager.fontManager.addfont(str(ttf))
    plt.rcParams.update({"font.family": "Roboto Condensed", "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})
    FIG.mkdir(parents=True, exist_ok=True)
    src = f"Data: Baseball Savant bat-tracking leaderboard and MLB Stats API, regular seasons 2024-26, pulled {f['pulled']}. Chart: Dylan Fanelli"

    def clean(ax):
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=200, facecolor="white")
    for ax, key, lab, unit in ((a1, "bat_speed", "Bat speed", "mph"), (a2, "swing_length", "Swing length", "ft")):
        rows = f["by_age"][key]
        x = np.arange(len(rows))
        m = np.array([r["mean"] for r in rows])
        lo, hi = np.array([r["lo"] for r in rows]), np.array([r["hi"] for r in rows])
        ax.axhline(0, color=MUTED, lw=1)
        ax.errorbar(x, m, yerr=[m - lo, hi - m], fmt="none", ecolor=MUTED, elinewidth=1.3, capsize=3, zorder=3)
        ax.scatter(x, m, s=52, color=[GREEN if v >= 0 else CLAY for v in m], edgecolor=INK, linewidth=0.8, zorder=4)
        if key == "bat_speed":
            ipw = [r["mean"] for r in f["survivor"]["ipw"]["by_age"]]
            ax.scatter(x + 0.16, ipw, s=30, facecolor="white", edgecolor=INK, linewidth=1, zorder=4, label="weighted for who came back")
            ax.legend(loc="upper right", frameon=False, fontsize=9)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{r['age']}\n(n={r['n']})" for r in rows], fontsize=8.5)
        ax.set_xlabel("Age in the first season")
        ax.set_ylabel(f"Change to the next season ({unit})")
        ax.set_title(lab, loc="left", fontsize=12, fontweight="bold", color=INK)
        clean(ax)
    fig.suptitle("Young hitters gain bat speed; the gain shrinks with age", x=0.06, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.06, 0.012, "Same hitter, consecutive seasons, 150+ competitive swings in each; bars are 95% intervals from resampling hitters.\n" + src,
             fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    fig.savefig(FIG / "2026-bat-speed-aging-curve.png", facecolor="white")
    plt.close(fig)

    s = p[(p.pa >= MIN_PA) & (p.pa_next >= MIN_PA)].dropna(subset=["d_iso"])
    fig, ax = plt.subplots(figsize=(7.4, 5.2), dpi=200, facecolor="white")
    ax.scatter(s.d_bat_speed, s.d_iso, s=16, color=GREEN, alpha=0.55, edgecolor="none", zorder=3)
    b = f["power"]["same_year"]["coef"]["d_bat_speed"]["b"]
    xs = np.array([s.d_bat_speed.min(), s.d_bat_speed.max()])
    ax.plot(xs, s.d_iso.mean() + b * (xs - s.d_bat_speed.mean()), color=CLAY, lw=1.8, zorder=4)
    ax.axhline(0, color=MUTED, lw=1)
    ax.axvline(0, color=MUTED, lw=1)
    ax.set_xlabel("Change in bat speed (mph)")
    ax.set_ylabel("Change in ISO, same seasons")
    clean(ax)
    ax.set_title(f"A mph of bat speed moves ISO about {1000 * b:.0f} points the same year", loc="left", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.02, 0.012, f"{len(s)} pairs of seasons, {MIN_PA}+ PA in each; the line holds age and the starting ISO fixed.\n" + src, fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(FIG / "2026-bat-speed-aging-power.png", facecolor="white")
    plt.close(fig)


def _round(o, k: int = 6):
    if isinstance(o, dict):
        return {a: _round(b, k) for a, b in o.items()}
    if isinstance(o, list):
        return [_round(v, k) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if math.isnan(o) else round(float(o), k)
    return o


def main() -> dict:
    d = load_panel()
    p = pairs(d)
    man = json.loads(MANIFEST.read_text())
    f = dict(pulled=man["bat_tracking_2026.csv"]["pulled"], seasons=[int(s) for s in sorted(d.season.unique())],
             min_swings=MIN_SWINGS, min_pa=MIN_PA, panel_rows=int(len(d)),
             qualified_by_season={str(int(y)): int(((d.season == y) & (d.swings >= MIN_SWINGS)).sum()) for y in sorted(d.season.unique())},
             n_pairs=int(len(p)), n_hitters=int(p.batter.nunique()),
             pairs_by_season={f"{int(y)}-{str(int(y) + 1)[2:]}": int((p.season == y).sum()) for y in sorted(p.season.unique())},
             mean_change_by_pair={f"{int(y)}-{str(int(y) + 1)[2:]}": dict(bat_speed=wmean(g.d_bat_speed, g.w), swing_length=wmean(g.d_swing_length, g.w),
                                                                         iso=float(g.d_iso.mean())) for y, g in p.groupby("season")},
             sd_change=float(p.d_bat_speed.std()), swing_noise_var=swing_noise_var())
    f["by_age"] = dict(bat_speed=delta_by_age(p), swing_length=delta_by_age(p, "d_swing_length"))
    f["fit"] = dict(bat_speed=age_fit(p), bat_speed_quadratic=age_fit(p, quadratic=True), swing_length=age_fit(p, "d_swing_length"))
    # sensitivity: the slope without the youngest hitters, and without the swing weights (which lean toward regulars)
    f["fit"]["bat_speed_from_24"] = age_fit(p[p.age >= 24])
    f["fit"]["bat_speed_from_26"] = age_fit(p[p.age >= 26])
    pu = p.assign(one=1.0)
    f["fit"]["bat_speed_unweighted"] = age_fit(pu, w="one")
    f["by_age"]["bat_speed_unweighted"] = delta_by_age(pu, w="one")
    old = p[p.age >= 32].reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    draws = [wmean(old.loc[i, "d_bat_speed"], old.loc[i, "w"]) for i in _boot_ids(old, rng)]
    f["age_32_plus"] = dict(n=int(len(old)), mean=wmean(old.d_bat_speed, old.w), lo=float(np.percentile(draws, 2.5)), hi=float(np.percentile(draws, 97.5)))
    f["survivor"] = survivor_checks(d, p)
    f["power"] = power(d, p)
    f["fallers"] = fallers(p, f["fit"]["bat_speed"], f["swing_noise_var"], f["power"]["same_year"]["coef"]["d_bat_speed"]["b"])
    f = _round(f)
    OUT.write_text(json.dumps(f, indent=1) + "\n")
    figures(f, p)
    return f


if __name__ == "__main__":
    r = main()
    print(json.dumps({k: r[k] for k in ("n_pairs", "n_hitters", "mean_change_by_pair")}, indent=1))
    print(json.dumps(r["fit"]["bat_speed"], indent=1))
