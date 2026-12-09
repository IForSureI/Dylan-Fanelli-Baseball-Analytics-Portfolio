"""Stolen bases in the pitch-timer era: how much did the 2023 rules change, and where did the gain come from?

The 2023 rules (pitch timer, a limit of two disengagements per plate appearance, bases from 15 to 18 inches) were
meant to bring the running game back. This study measures what changed and splits the change into who ran and how
well a runner of the same speed did.

Grain:
- League: one row per team-season (MLB Stats API team hitting, 2016-2026; 2020 had 60 games and is shown, not pooled).
- Runners: one row per runner-season (Baseball Savant basestealing run value leaderboard, every runner with an
  opportunity, joined to Savant sprint speed by player id). An opportunity is Savant's n_init: on base with the
  next base open. Savant's leaderboard counts steals of second and third in tracked situations, about three
  quarters of all steals in both eras (the share is reported).
- Break-even: run expectancy by base-out state, rebuilt from every regular-season plate appearance in my Statcast
  pulls for 2024-26 (runs scored from the start of the plate appearance to the end of the half-inning; bottom of
  the 9th and later left out because walk-offs cut innings short).

Eras: before = 2016-19 and 2021-22; after = 2023-26. 2020 is left out of the era comparison.

Models (binomial GLM from baseball.stats.binomial_glm, standard errors clustered by runner because the same runners recur):
- Success: steals / (steals + caught) ~ sprint speed (centered) x era.
- Attempts: (steals + caught) / opportunities ~ sprint speed + speed^2, each x era.
Decomposition of the change in the league's success and attempt rates among these runners: the before-era model
applied to the after-era runners gives the rate that the after-era mix of runners would have had under the old rules;
"who ran" = that counterfactual minus the before rate, "the rules" = the after rate minus the counterfactual.

    uv run python -m baseball.evaluation.stolen_bases

Outputs: reports/outputs/stolen-bases-2026.json and reports/figures/2026-stolen-bases-*.png.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "market" / "savant" / "running"
RAW = ROOT / "data" / "raw"
OUT = ROOT / "reports" / "outputs" / "stolen-bases-2026.json"
FIG = ROOT / "reports" / "figures"
SEASONS = list(range(2016, 2027))
BEFORE = [2016, 2017, 2018, 2019, 2021, 2022]
AFTER = [2023, 2024, 2025, 2026]
RE_SEASONS = [2024, 2025, 2026]
MIN_OPP = 20           # opportunities for a runner-season to enter the attempt model
N_BOOT = 1000


# ---------------------------------------------------------------- data

def league_table() -> pd.DataFrame:
    """One row per season: attempts per team-game, success rate (MLB Stats API team hitting)."""
    rows = []
    for y in SEASONS:
        t = pd.read_csv(RUN / f"teams_{y}.csv")
        sb, cs, g = int(t.sb.sum()), int(t.cs.sum()), int(t.games.sum())
        rows.append({"season": y, "team_games": g, "sb": sb, "cs": cs, "attempts_per_team_game": (sb + cs) / g,
                     "sb_per_team_game": sb / g, "success": sb / (sb + cs)})
    return pd.DataFrame(rows)


def runner_table() -> pd.DataFrame:
    """One row per runner-season with sprint speed."""
    out = []
    for y in SEASONS:
        r = pd.read_csv(RUN / f"runners_{y}.csv")
        s = pd.read_csv(RUN / f"sprint_{y}.csv")[["player_id", "sprint_speed", "age"]]
        r = r.merge(s, on="player_id", how="left")
        r["season"] = y
        out.append(r[["season", "player_id", "player_name", "team_name", "n_init", "n_sb", "n_cs", "n_pk",
                      "runs_stolen_on_running_act", "r_primary_lead", "r_secondary_lead", "r_primary_lead_sbx", "r_secondary_lead_sbx", "sprint_speed", "age"]])
    d = pd.concat(out, ignore_index=True).rename(columns={"runs_stolen_on_running_act": "runs"})
    d["att"] = d.n_sb + d.n_cs
    d["era"] = np.where(d.season.isin(AFTER), "after", np.where(d.season.isin(BEFORE), "before", "2020"))
    return d


def poptime_table() -> pd.DataFrame:
    rows = []
    for y in SEASONS:
        p = pd.read_csv(RUN / f"poptime_{y}.csv")
        p = p[p.pop_2b_sba_count > 0]
        rows.append({"season": y, "catchers": int(len(p)), "throws": int(p.pop_2b_sba_count.sum()),
                     "pop_2b": float(np.average(p.pop_2b_sba, weights=p.pop_2b_sba_count))})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- run expectancy and break-even

def run_expectancy(pa: pd.DataFrame) -> pd.Series:
    """Mean runs to the end of the half-inning by (bases, outs). pa: one row per plate appearance at its first pitch,
    with game_pk, inning, inning_topbot, on_1b/on_2b/on_3b (ids or NaN), outs_when_up, bat_score and the half-inning's
    final batting score in end_score. Bases are a 3-character string such as '1_3'."""
    b = (np.where(pa.on_1b.notna(), "1", "_").astype(object) + np.where(pa.on_2b.notna(), "2", "_")
         + np.where(pa.on_3b.notna(), "3", "_"))
    runs = pa.end_score - pa.bat_score
    return runs.groupby([b, pa.outs_when_up.to_numpy()]).mean().rename_axis(["bases", "outs"])


def break_even(re: pd.Series) -> dict:
    """Success rate at which a steal attempt adds zero expected runs, by base and outs."""
    def v(bases, outs):
        return 0.0 if outs >= 3 else float(re.loc[(bases, outs)])
    out = {}
    for o in (0, 1, 2):
        out[f"2b_{o}"] = (v("1__", o) - v("___", o + 1)) / (v("_2_", o) - v("___", o + 1))
        out[f"3b_{o}"] = (v("_2_", o) - v("___", o + 1)) / (v("__3", o) - v("___", o + 1))
    return out


def load_pas(season: int) -> pd.DataFrame:
    cols = ["game_type", "game_pk", "inning", "inning_topbot", "at_bat_number", "pitch_number", "on_1b", "on_2b",
            "on_3b", "outs_when_up", "bat_score", "post_bat_score"]
    d = pd.concat([pd.read_parquet(f, columns=cols) for f in sorted(RAW.glob(f"league_{season}_*.parquet"))])
    d = d[d.game_type == "R"]
    half = ["game_pk", "inning", "inning_topbot"]
    d["end_score"] = d.groupby(half).post_bat_score.transform("max")
    pa = d.sort_values("pitch_number").drop_duplicates(["game_pk", "at_bat_number"])
    # out: the bottom of the 9th (walk-offs cut innings short) and every extra inning (the automatic runner on second)
    pa = pa[(pa.inning <= 8) | ((pa.inning == 9) & (pa.inning_topbot == "Top"))]
    return pa


# ---------------------------------------------------------------- models

class _Fit:
    """A binomial GLM fit (baseball.stats.binomial_glm) with the pieces this study reads."""
    def __init__(self, X, k, n, groups):
        from math import erf, sqrt
        from baseball.stats import binomial_glm
        self.params, self.bse, z = binomial_glm(X, k, n, groups)
        self.pvalues = np.array([2 * (1 - 0.5 * (1 + erf(abs(v) / sqrt(2)))) for v in z])

    def predict(self, X):
        return 1 / (1 + np.exp(-(np.asarray(X, float) @ self.params)))


def _const(Z):
    Z = np.asarray(Z, float)
    return np.column_stack([np.ones(len(Z)), Z])


def success_model(d: pd.DataFrame, center: float):
    x = d[d.att > 0].copy()
    x["spd"] = x.sprint_speed - center
    x["post"] = (x.era == "after").astype(float)
    x["spd_post"] = x.spd * x.post
    return _Fit(_const(x[["spd", "post", "spd_post"]]), x.n_sb, x.att, x.player_id), x


def _attempt_X(x, center):
    spd = x.sprint_speed - center
    return pd.DataFrame({"spd": spd, "spd2": spd ** 2}, index=x.index)


def era_fit(d: pd.DataFrame, era: str, center: float, kind: str) -> _Fit:
    """Binomial GLM fit on one era: success (on attempts) or attempts (on opportunities)."""
    x = d[d.era == era]
    if kind == "success":
        x = x[x.att > 0]
        return _Fit(_const(_attempt_X(x, center)[["spd"]]), x.n_sb, x.att, x.player_id)
    x = x[x.n_init >= MIN_OPP]
    return _Fit(_const(_attempt_X(x, center)), x.att, x.n_init, x.player_id)


def predict(m: _Fit, x: pd.DataFrame, center: float, kind: str) -> np.ndarray:
    Z = _attempt_X(x, center)
    Z = Z[["spd"]] if kind == "success" else Z
    return m.predict(_const(Z))


def decompose(d: pd.DataFrame, center: float, kind: str) -> dict:
    """Before rate, after rate, and the after-era runners' rate under the before-era model."""
    if kind == "success":
        b, a = d[(d.era == "before") & (d.att > 0)], d[(d.era == "after") & (d.att > 0)]
        w_b, w_a, num_b, num_a = b.att, a.att, b.n_sb, a.n_sb
    else:
        b, a = d[(d.era == "before") & (d.n_init >= MIN_OPP)], d[(d.era == "after") & (d.n_init >= MIN_OPP)]
        w_b, w_a, num_b, num_a = b.n_init, a.n_init, b.att, a.att
    m = era_fit(d, "before", center, kind)
    before, after = num_b.sum() / w_b.sum(), num_a.sum() / w_a.sum()
    cf = float(np.sum(predict(m, a, center, kind) * w_a) / w_a.sum())
    return {"before": float(before), "after": float(after), "counterfactual": cf,
            "who_ran": float(cf - before), "rules": float(after - cf)}


def boot_break_even_speed(d: pd.DataFrame, center: float, be: float, rng) -> dict:
    """95% intervals for the break-even speed in each era, resampling runners."""
    ids = d.player_id.unique()
    groups = {k: v.index.to_numpy() for k, v in d.groupby("player_id")}
    res = []
    for _ in range(N_BOOT):
        pick = rng.choice(ids, len(ids))
        x = d.loc[np.concatenate([groups[i] for i in pick])].copy()
        x["player_id"] = np.repeat(np.arange(len(pick)), [len(groups[i]) for i in pick])
        m, _ = success_model(x, center)
        res.append(break_even_speed(m.params, center, be))
    return {e: [round(float(np.percentile([r[e] for r in res], 2.5)), 2), round(float(np.percentile([r[e] for r in res], 97.5)), 2)]
            for e in ("before", "after")}


def boot_decompose(d: pd.DataFrame, center: float, kind: str, rng) -> dict:
    """95% intervals for the decomposition, resampling runners (all of a runner's seasons together)."""
    ids = d.player_id.unique()
    groups = {k: v.index.to_numpy() for k, v in d.groupby("player_id")}
    res = []
    for _ in range(N_BOOT):
        pick = rng.choice(ids, len(ids))
        x = d.loc[np.concatenate([groups[i] for i in pick])].copy()
        x["player_id"] = np.repeat(np.arange(len(pick)), [len(groups[i]) for i in pick])
        try:
            res.append(decompose(x, center, kind))
        except Exception:  # a resample that cannot be fit is skipped and counted
            continue
    out = {k: [float(np.percentile([r[k] for r in res], 2.5)), float(np.percentile([r[k] for r in res], 97.5))]
           for k in ("who_ran", "rules", "after", "before")}
    out["n_ok"] = len(res)
    return out


def year_to_year(d: pd.DataFrame, rng) -> dict:
    """Runner repeatability: the same runner in consecutive seasons (2020 skipped as a season but bridged)."""
    seq = [y for y in SEASONS if y != 2020]
    nxt = dict(zip(seq[:-1], seq[1:]))
    a = d[d.season.isin(nxt)].copy()
    a["season2"] = a.season.map(nxt)
    m = a.merge(d, left_on=["player_id", "season2"], right_on=["player_id", "season"], suffixes=("", "_n"))
    out = {}
    specs = {"attempt_rate": (lambda x, s: x[f"att{s}"] / x[f"n_init{s}"], lambda x: (x.n_init >= 100) & (x.n_init_n >= 100)),
             "success_rate": (lambda x, s: x[f"n_sb{s}"] / x[f"att{s}"], lambda x: (x.att >= 10) & (x.att_n >= 10)),
             "runs_per_100_opp": (lambda x, s: 100 * x[f"runs{s}"] / x[f"n_init{s}"], lambda x: (x.n_init >= 100) & (x.n_init_n >= 100)),
             "sprint_speed": (lambda x, s: x[f"sprint_speed{s}"], lambda x: x.sprint_speed.notna() & x.sprint_speed_n.notna())}
    for k, (f, keep) in specs.items():
        z = m[keep(m)]
        u, v = f(z, "").to_numpy(float), f(z, "_n").to_numpy(float)
        r = float(np.corrcoef(u, v)[0, 1])
        idx = np.arange(len(u))
        bs = [np.corrcoef(u[i], v[i])[0, 1] for i in (rng.choice(idx, len(idx)) for _ in range(N_BOOT))]
        out[k] = {"r": round(r, 3), "ci": [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)],
                  "pairs": int(len(z))}
    return out


def success_at(params, center: float, speed: float, after: bool) -> float:
    b0, b1, b2, b3 = params
    eta = b0 + b1 * (speed - center) + (b2 + b3 * (speed - center)) * after
    return float(1 / (1 + np.exp(-eta)))


def break_even_speed(params, center: float, be: float) -> dict:
    """Sprint speed at which the pooled success model reaches the break-even rate, before and after the rules."""
    b0, b1, b2, b3 = params
    lg = float(np.log(be / (1 - be)))
    return {"before": round(center + (lg - b0) / b1, 2), "after": round(center + (lg - b0 - b2) / (b1 + b3), 2)}


# ---------------------------------------------------------------- figures

def figures(lg: pd.DataFrame, d: pd.DataFrame, center: float, be_2b: float, f: dict) -> None:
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

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=200, facecolor="white")
    x = lg[lg.season != 2020]
    for ax, col, lab in ((a1, "attempts_per_team_game", "Steal attempts per team-game"),
                         (a2, "success", "Success rate")):
        ax.set_facecolor("white")
        for seg in (x[x.season < 2020], x[x.season > 2020]):     # no line across the missing 2020
            ax.plot(seg.season, seg[col], color=INK, lw=1.6, zorder=3)
        ax.scatter(x.season, x[col], color=[GREEN if s >= 2023 else MUTED for s in x.season], s=36, zorder=4)
        ax.axvline(2022.5, color=CLAY, ls="--", lw=1.1)
        ax.text(2022.4, 0.04, "2023 rules ", color=CLAY, fontsize=9, ha="right", va="bottom",
                transform=ax.get_xaxis_transform())
        ax.set_title(lab, loc="left", fontsize=12, fontweight="bold", color=INK)
        ax.grid(True, color=GRID, lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xticks(SEASONS)
        ax.set_xticklabels([str(s)[2:] if s != 2020 else "" for s in SEASONS])
    a2.axhline(be_2b, color=MUTED, ls=":", lw=1.1)
    a2.text(2016, be_2b, f" break-even, steal of 2nd ({100 * be_2b:.0f}%)", color=MUTED, fontsize=8.5, va="bottom")
    a2.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    fig.suptitle("The running game since the 2023 rules", x=0.06, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.06, 0.01, "Data: MLB Stats API team hitting, regular seasons 2016-26 (2020 left out); break-even from my run "
             "expectancy, Statcast 2024-26. Chart: Dylan Fanelli", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(FIG / "2026-stolen-bases-trend.png", facecolor="white")
    plt.close(fig)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), dpi=200, facecolor="white")
    bins = np.arange(24, 31.5, 0.5)
    grid = pd.DataFrame({"sprint_speed": np.linspace(25, 30.5, 60)})
    for era, col in (("before", MUTED), ("after", GREEN)):
        z = d[d.era == era].dropna(subset=["sprint_speed"])
        zb = z.assign(b=pd.cut(z.sprint_speed, bins, labels=bins[:-1] + 0.25))
        s = zb[zb.att > 0].groupby("b", observed=True)[["n_sb", "att"]].sum()
        s = s[s.att >= 30]
        a1.scatter(s.index.astype(float), s.n_sb / s.att, s=14 + s.att / 15, color=col, alpha=0.75, zorder=3)
        a1.plot(grid.sprint_speed, predict(era_fit(d, era, center, "success"), grid, center, "success"), color=col, lw=2,
                label="2016-22" if era == "before" else "2023-26")
        o = zb[zb.n_init >= MIN_OPP].groupby("b", observed=True)[["att", "n_init"]].sum()
        o = o[o.n_init >= 500]
        a2.scatter(o.index.astype(float), o.att / o.n_init, s=14 + o.n_init / 400, color=col, alpha=0.75, zorder=3)
        a2.plot(grid.sprint_speed, predict(era_fit(d, era, center, "attempt"), grid, center, "attempt"), color=col, lw=2)
    a1.set_title("Success rate by sprint speed", loc="left", fontsize=12, fontweight="bold", color=INK)
    a2.set_title("Attempts per opportunity by sprint speed", loc="left", fontsize=12, fontweight="bold", color=INK)
    a1.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    a2.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    for ax in (a1, a2):
        ax.set_facecolor("white")
        ax.set_xlabel("Sprint speed (ft/s)")
        ax.grid(True, color=GRID, lw=0.8)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    a1.legend(frameon=False, loc="lower right")
    fig.suptitle("Same speed, more steals, more often safe", x=0.06, ha="left", fontsize=14, fontweight="bold", color=INK)
    fig.text(0.06, 0.01, "Data: Baseball Savant basestealing run value and sprint speed leaderboards, runner-seasons 2016-26 "
             "(2020 left out). Lines: binomial fits by era; dots: half-ft/s bins. Chart: Dylan Fanelli", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(FIG / "2026-stolen-bases-speed.png", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- build

def _r(x, k=4):
    return None if x is None else round(float(x), k)


def main() -> dict:
    rng = np.random.default_rng(2023)
    lg = league_table()
    d = runner_table()
    pop = poptime_table()
    w = d[(d.att > 0) & (d.era != "2020")].dropna(subset=["sprint_speed"])
    center = float(np.average(w.sprint_speed, weights=w.att))
    d = d.dropna(subset=["sprint_speed"]) if d.sprint_speed.isna().mean() < 0.02 else d

    re_by = {}
    be_by = {}
    pas = []
    for y in RE_SEASONS:
        if not list(RAW.glob(f"league_{y}_*.parquet")):
            continue
        pa = load_pas(y)
        pas.append(pa)
        re = run_expectancy(pa)
        re_by[y] = {f"{b}|{o}": round(float(v), 3) for (b, o), v in re.items()}
        be_by[y] = {k: round(v, 3) for k, v in break_even(re).items()}
    pooled = pd.concat(pas)
    re_all = run_expectancy(pooled)
    be_all = {k: round(v, 3) for k, v in break_even(re_all).items()}

    sm_, _ = success_model(d[d.era != "2020"], center)
    succ = decompose(d, center, "success")
    att = decompose(d, center, "attempt")
    succ_ci = boot_decompose(d[d.era != "2020"], center, "success", rng)
    att_ci = boot_decompose(d[d.era != "2020"], center, "attempt", rng)
    yy = year_to_year(d, rng)

    era_lg = {e: lg[lg.season.isin(s)] for e, s in (("before", BEFORE), ("after", AFTER))}
    era_sum = {e: {"attempts_per_team_game": float((x.sb.sum() + x.cs.sum()) / x.team_games.sum()),
                   "success": float(x.sb.sum() / (x.sb.sum() + x.cs.sum()))} for e, x in era_lg.items()}
    def _leads(x):
        a = x.dropna(subset=["r_primary_lead_sbx", "r_secondary_lead_sbx"])
        a = a[a.att > 0]
        return pd.Series({"primary": np.average(x.r_primary_lead, weights=x.n_init),
                          "secondary": np.average(x.r_secondary_lead, weights=x.n_init),
                          "primary_on_attempts": np.average(a.r_primary_lead_sbx, weights=a.att),
                          "secondary_on_attempts": np.average(a.r_secondary_lead_sbx, weights=a.att)})
    lead = d[d.era != "2020"].groupby("era").apply(_leads, include_groups=False)
    speed_att = d[(d.era != "2020") & (d.att > 0)].groupby("era").apply(
        lambda x: np.average(x.sprint_speed, weights=x.att), include_groups=False)
    cov = {}
    for e, s in (("before", BEFORE), ("after", AFTER)):
        cov[e] = float(d[d.season.isin(s)].att.sum() / lg[lg.season.isin(s)].eval("sb + cs").sum())
    pk = d[d.era != "2020"].groupby("era").apply(lambda x: x.n_pk.sum() / x.n_init.sum() * 1000, include_groups=False)

    cur = d[d.season == max(SEASONS)].copy()
    lead26 = cur.sort_values("runs", ascending=False).head(10)
    be_2b_1 = be_all["2b_1"]
    f = {
        "built": date.today().isoformat(),
        "sources": {"league": "MLB Stats API team hitting, regular season", "runners": "Baseball Savant basestealing run value leaderboard (type=Batter)",
                    "speed": "Baseball Savant sprint speed leaderboard", "poptime": "Baseball Savant catcher pop time leaderboard",
                    "run_expectancy": "my rebuild from Statcast regular-season pitches", "pulled": json.loads((RUN / "manifest.json").read_text())["teams_2026.csv"]["pulled"]},
        "eras": {"before": BEFORE, "after": AFTER},
        "league": [{k: (_r(v) if isinstance(v, float) else v) for k, v in row.items()} for row in lg.to_dict("records")],
        "league_era": {e: {k: _r(v) for k, v in s.items()} for e, s in era_sum.items()},
        "attempts_ratio": _r(era_sum["after"]["attempts_per_team_game"] / era_sum["before"]["attempts_per_team_game"], 3),
        "run_expectancy": re_by,
        "break_even_by_season": be_by,
        "break_even": be_all,
        "re_plate_appearances": int(len(pooled)),
        "run_expectancy_pooled": {f"{b}|{o}": round(float(v), 3) for (b, o), v in re_all.items()},
        "runner_coverage": {e: _r(v, 3) for e, v in cov.items()},
        "runner_seasons": int(len(d[d.era != "2020"])), "runners": int(d[d.era != "2020"].player_id.nunique()),
        "speed_center": _r(center, 2),
        "success_model": {"coef": [_r(c) for c in sm_.params], "se": [_r(s) for s in sm_.bse],
                          "names": ["const", "speed", "after", "speed_x_after"],
                          "after_odds_ratio": _r(np.exp(sm_.params[2]), 3),
                          "after_odds_ratio_ci": [_r(np.exp(sm_.params[2] - 1.96 * sm_.bse[2]), 3), _r(np.exp(sm_.params[2] + 1.96 * sm_.bse[2]), 3)],
                          "speed_x_after_p": _r(sm_.pvalues[3], 4)},
        "break_even_speed": break_even_speed(sm_.params, center, be_2b_1),
        "break_even_speed_ci": boot_break_even_speed(d[d.era != "2020"], center, be_2b_1, rng),
        "runner_n_init_min": int(d[d.era != "2020"].n_init.min()), "runners_per_season": int(round(d.groupby("season").size().mean())),
        "share_faster_than_break_even_2026": {e: _r((cur[cur.n_init >= 100].sprint_speed > v).mean(), 3)
                                              for e, v in break_even_speed(sm_.params, center, be_2b_1).items()},
        "runners_2026_100opp": int((cur.n_init >= 100).sum()),
        "success_by_speed": {str(s): {e: _r(success_at(sm_.params, center, s, e == "after"), 3) for e in ("before", "after")}
                             for s in (25.0, 26.5, 28.0, 29.5)},
        "success_decomp": {**{k: _r(v) for k, v in succ.items()}, "ci": {k: [_r(a) for a in v] if isinstance(v, list) else v for k, v in succ_ci.items()}},
        "attempt_decomp": {**{k: _r(v, 5) for k, v in att.items()}, "ci": {k: [_r(a, 5) for a in v] if isinstance(v, list) else v for k, v in att_ci.items()}},
        "attempters_speed": {e: _r(v, 2) for e, v in speed_att.items()},
        "leads_ft": {e: {k: _r(v, 2) for k, v in r.items()} for e, r in lead.iterrows()},
        "pickoffs_per_1000_opp": {e: _r(v, 2) for e, v in pk.items()},
        "poptime": [{k: (_r(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in pop.to_dict("records")],
        "poptime_era": {e: _r(np.average(pop[pop.season.isin(s)].pop_2b, weights=pop[pop.season.isin(s)].throws), 3) for e, s in (("before", BEFORE), ("after", AFTER))},
        "year_to_year": yy,
        "leaders_2026": [{"player": r.player_name, "team": r.team_name, "runs": _r(r.runs, 2), "sb": int(r.n_sb), "cs": int(r.n_cs),
                          "pk": int(r.n_pk), "sprint_speed": _r(r.sprint_speed, 1)} for r in lead26.itertuples()],
        "league_runs_2026": _r(cur.runs.sum(), 1),
        "league_runs_by_season": {int(y): _r(x.runs.sum(), 1) for y, x in d.groupby("season")},
    }
    figures(lg, d[d.era != "2020"], center, be_2b_1, f)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(f, indent=1))
    return f


if __name__ == "__main__":
    out = main()
    print(json.dumps({k: out[k] for k in ("league_era", "attempts_ratio", "break_even", "re_plate_appearances", "runner_coverage", "success_model",
                                          "success_decomp", "attempt_decomp", "attempters_speed", "leads_ft",
                                          "pickoffs_per_1000_opp", "poptime_era", "year_to_year", "league_runs_by_season")}, indent=1))
    print(json.dumps(out["leaders_2026"][:5], indent=1))
