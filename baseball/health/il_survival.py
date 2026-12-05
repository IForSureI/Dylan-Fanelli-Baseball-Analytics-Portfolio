"""A time-to-event version of the IL early-warning study: a discrete-time hazard on pitcher-outing intervals.

The logistic models in `il_warning` ask "is there an arm IL placement in the 14 days after this outing?" and treat
every outing as its own trial. This module asks the survival question instead: given everything known at this
outing, what is his daily hazard of an arm IL placement until he pitches again?

Rows (counting-process form, one per eligible outing; the same outings `il_warning.model_frame` scores)
- The interval starts on the outing's date t and ends at the first of: his next outing, t + 14 days, or the last
  day of that regular season.
- Event: an arm IL placement takes effect in (t, end]. The interval stops at that date.
- Censored: a non-arm IL placement takes effect first (he leaves the risk set for another reason), or the season
  ends, or the 14 days run out with no outing. The interval stops at that date with no event.
- Exposure = the interval's length in days (at least 1). Covariates are the ones known at the outing: they change
  from one interval to the next, which is what makes them time-varying.

Model
- Complementary log-log on the interval's event with log(exposure) as an offset:
  P(event in the interval) = 1 - exp(-exp(x'b) * days). exp(x'b) is the daily hazard, constant within an interval
  (a grouped proportional-hazards model). Fit by Fisher scoring; standard errors clustered by pitcher.
- Baseline hazard: the month dummies already in the naive inputs, so the hazard can rise and fall over a season.
- Three versions, all fit on 2024-25 only and scored on 2026:
  baseline = role, age, IL history, workload, rest and month (`il_warning.NAIVE`);
  flag = baseline + the fastball-drop flag (this outing's velocity 2.0 mph or more below his baseline, the
  threshold the original study chose on 2024-25);
  tracking = baseline + every velocity, spin, ride and release drop (`il_warning.TRACK`).

Scoring (2026)
- The 14-day risk after each outing: 1 - exp(-14 * daily hazard), against what happened (an arm IL placement
  within 14 days, the original study's outcome). Scored outings are the ones whose 14 days
  fit inside the regular season and were not cut short by a non-arm IL placement first (`observed_14`).
- Discrimination (14-day cumulative/dynamic AUC), Brier, log loss, calibration slope and intercept, deciles, and
  a pitcher-clustered bootstrap for each model against the baseline.
- A decision view: risk cutoffs set on 2024-25 to give 5, 10 and 20 alerts a week league-wide, applied to 2026.
- The watch list a staff would read: pitcher, date, 14-day risk and the inputs pushing it up most.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from baseball.health import il_warning as w

OUT_DIR = w.DATA / "edge" / "il_survival"
REPORT_OUT = Path(__file__).resolve().parents[2] / "reports" / "outputs" / "il-survival-2026.json"
HORIZON = 14
FLAG_MPH = 2.0                  # the original study's alert threshold, chosen on 2024-25 (il-warning-2026.json)
ALERTS_PER_WEEK = (5, 10, 20)
MODELS = {"baseline": w.NAIVE, "flag": w.NAIVE + ["velo_flag"], "tracking": w.NAIVE + w.TRACK}
LABELS = {"starter": "starter", "age": "age", "il_365": "IL stint in the last year", "pitches100": "pitches this outing",
          "pitch_ratio": "pitches vs his recent norm", "log_rest": "days of rest", "velo_flag": "velocity down 2+ mph",
          "z_velo_1": "velocity drop, this outing", "z_velo_3": "velocity drop, last 3", "z_spin_1": "spin drop, this outing",
          "z_spin_3": "spin drop, last 3", "z_ivb_3": "ride drop, last 3", "z_ext_3": "extension drop, last 3",
          "z_relz_3": "release height drop, last 3", "z_arm_3": "arm angle drop, last 3",
          **{f"m{k}": "month" for k in range(4, 10)}}


# ---------------------------------------------------------------- intervals

def intervals(d: pd.DataFrame, all_outings: pd.DataFrame, il: pd.DataFrame, horizon: int = HORIZON) -> pd.DataFrame:
    """One interval per row of d (eligible outings). `all_outings` gives every outing, so 'his next outing' counts
    outings that are not scored too, and each season's last game date. Adds: end, days, event, censor_reason."""
    d = d.sort_values(["pitcher", "game_date", "game_pk"]).copy()
    allo = all_outings.sort_values(["pitcher", "game_date", "game_pk"])
    season_end = allo.groupby("season")["game_date"].max()
    nxt = {}
    for pid, g in allo.groupby("pitcher"):
        nxt[pid] = np.unique(g["game_date"].to_numpy())
    arm = il[il["category"].eq("arm")].groupby("person")["effective"].apply(lambda s: np.sort(s.to_numpy()))
    other = il[~il["category"].eq("arm")].groupby("person")["effective"].apply(lambda s: np.sort(s.to_numpy()))
    H = np.timedelta64(horizon, "D")
    one = np.timedelta64(1, "D")
    ends, events, reasons = [], [], []
    for pid, t, s in zip(d["pitcher"].to_numpy(), d["game_date"].to_numpy(), d["season"].to_numpy()):
        cands = [(t + H, "horizon"), (season_end[s].to_datetime64(), "season_end")]
        dates = nxt.get(pid)
        if dates is not None:
            j = np.searchsorted(dates, t, side="right")
            if j < len(dates):
                cands.append((dates[j], "next_outing"))
        end, why = min(cands, key=lambda c: c[0])
        ev = 0
        e = arm.get(pid)
        first_arm = None
        if e is not None:
            j = np.searchsorted(e, t, side="right")
            if j < len(e) and e[j] <= end:
                first_arm = e[j]
        o = other.get(pid)
        first_other = None
        if o is not None:
            j = np.searchsorted(o, t, side="right")
            if j < len(o) and o[j] <= end:
                first_other = o[j]
        if first_arm is not None and (first_other is None or first_arm <= first_other):
            end, why, ev = first_arm, "arm_il", 1
        elif first_other is not None:
            end, why = first_other, "other_il"
        ends.append(end)
        events.append(ev)
        reasons.append(why)
    d["end"] = pd.to_datetime(np.array(ends, dtype="datetime64[ns]"))
    d["days"] = np.maximum((d["end"] - d["game_date"]).dt.days.to_numpy(), 1)
    d["event"] = np.array(events, dtype=int)
    d["censor_reason"] = reasons
    return d


def observed_14(d: pd.DataFrame, all_outings: pd.DataFrame, il: pd.DataFrame, horizon: int = HORIZON) -> pd.Series:
    """True where the 14-day outcome is known without looking at it: the 14 days fit inside the regular season, and
    no non-arm IL placement took effect in them before an arm one. (Keeping a late-season outing only when an arm
    placement followed it would pick rows by their outcome.)"""
    season_end = all_outings.groupby("season")["game_date"].max()
    inside = (d["game_date"] + pd.Timedelta(days=horizon)) <= d["season"].map(season_end)
    other = il[~il["category"].eq("arm")].groupby("person")["effective"].apply(lambda s: np.sort(s.to_numpy()))
    oth = np.zeros(len(d), dtype=bool)
    for i, (pid, t, eff, y) in enumerate(zip(d["pitcher"].to_numpy(), d["game_date"].to_numpy(),
                                             d["y_effective"].to_numpy(), d["y"].to_numpy())):
        o = other.get(pid)
        if o is None:
            continue
        j = np.searchsorted(o, t, side="right")
        if j < len(o) and (o[j] - t) <= np.timedelta64(horizon, "D") and not (y == 1 and eff <= o[j]):
            oth[i] = True
    return pd.Series(inside.to_numpy() & ~oth, index=d.index)


# ---------------------------------------------------------------- the model

def cloglog_fit(X: np.ndarray, y: np.ndarray, offset: np.ndarray, clusters=None, iters: int = 100,
                tol: float = 1e-10) -> dict:
    """Binary regression with the complementary log-log link and an offset, by Fisher scoring:
    P(y = 1) = 1 - exp(-exp(X b + offset)). Standard errors clustered by group (sandwich, G / (G - 1) factor), or
    the inverse information when clusters is None."""
    X, y, off = np.asarray(X, float), np.asarray(y, float), np.asarray(offset, float)

    def loglik(b):
        p = np.clip(-np.expm1(-np.exp(np.clip(X @ b + off, -30, 5))), 1e-12, 1 - 1e-12)
        return float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))

    b = np.zeros(X.shape[1])
    b[0] = math.log(max(y.mean(), 1e-6) / max(np.exp(off).mean(), 1e-9))
    ll = loglik(b)
    for _ in range(iters):
        mu = np.exp(np.clip(X @ b + off, -30, 5))
        p = np.clip(-np.expm1(-mu), 1e-12, 1 - 1e-12)
        dp = mu * np.exp(-mu)
        wt = dp ** 2 / (p * (1 - p))
        score = X.T @ ((y - p) * dp / (p * (1 - p)))
        info = X.T @ (X * wt[:, None])
        step = np.linalg.solve(info, score)
        for _ in range(40):                      # step-halving: never accept a step that lowers the likelihood
            new = loglik(b + step)
            if new >= ll - 1e-12:
                break
            step = step / 2
        b, ll = b + step, new
        if np.max(np.abs(step)) < tol:
            break
    mu = np.exp(np.clip(X @ b + off, -30, 5))
    p = np.clip(-np.expm1(-mu), 1e-12, 1 - 1e-12)
    dp = mu * np.exp(-mu)
    info = X.T @ (X * (dp ** 2 / (p * (1 - p)))[:, None])
    bread = np.linalg.inv(info)
    if clusters is None:
        cov = bread
    else:
        u = X * ((y - p) * dp / (p * (1 - p)))[:, None]
        g = pd.DataFrame(u).groupby(np.asarray(clusters)).sum().to_numpy()
        G = len(g)
        cov = bread @ (g.T @ g) @ bread * G / (G - 1)
    ll = float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))
    return {"coef": b, "se": np.sqrt(np.diag(cov)), "cov": cov, "loglik": ll}


def daily_hazard(fit: dict, X: np.ndarray) -> np.ndarray:
    return np.exp(np.clip(X @ fit["coef"], -30, 5))


def risk(fit: dict, X: np.ndarray, days: float = HORIZON) -> np.ndarray:
    """The chance of an arm IL placement within `days` of the outing, the daily hazard held at this outing's."""
    return -np.expm1(-daily_hazard(fit, X) * days)


def add_flag(d: pd.DataFrame, mph: float = FLAG_MPH) -> pd.DataFrame:
    d = d.copy()
    d["velo_flag"] = (d["drop_velo_1"] >= mph).astype(int)
    return d


def contributions(fit: dict, d: pd.DataFrame, cols: list[str], ref: pd.Series, top: int = 3) -> list[list[dict]]:
    """For each row, the inputs pushing the log hazard up most against the training-season average outing:
    coef * (x - mean), largest first (months combined into one term). Only positive pushes are listed."""
    b = pd.Series(fit["coef"][1:], index=cols)
    push = (d[cols] - ref[cols]) * b
    months = [c for c in cols if c.startswith("m") and c[1:].isdigit()]
    if months:
        push["month"] = push[months].sum(axis=1)
        push = push.drop(columns=months)
    out = []
    for _, r in push.iterrows():
        r = r[r > 0].sort_values(ascending=False).head(top)
        out.append([{"input": k, "label": LABELS.get(k, k), "log_hazard": float(v), "hazard_ratio": float(np.exp(v))}
                    for k, v in r.items()])
    return out


# ---------------------------------------------------------------- the decision view

def season_weeks(rows: pd.DataFrame) -> float:
    """Weeks covered by the scored outings: each season's first to last scored date."""
    g = rows.groupby("season")["game_date"].agg(["min", "max"])
    return float(((g["max"] - g["min"]).dt.days + 1).sum() / 7.0)


def alert_cut(p_train: np.ndarray, per_week: float, weeks: float) -> float:
    """The risk cutoff that gives `per_week` alerts a week league-wide on the training seasons."""
    k = int(round(per_week * weeks))
    s = np.sort(np.asarray(p_train))[::-1]
    return float(s[min(max(k, 1), len(s)) - 1])


def decision_view(d_test: pd.DataFrame, p_test: np.ndarray, cut: float, weeks_test: float) -> dict:
    flag = np.asarray(p_test) >= cut
    t = w.alert_table(d_test, flag)
    t["alerts_per_week"] = t["alerts"] / weeks_test
    t["false_alarms_per_week"] = (t["alerts"] - t["true_alerts"]) / weeks_test
    t["cut"] = cut
    return t


# ---------------------------------------------------------------- the study

def prepare(B: dict, train=(2024, 2025), test: int = 2026) -> dict:
    a, il = B["outings"], B["il"]
    mf = add_flag(w.label(w.model_frame(a), il, HORIZON, ["arm"]))
    iv = intervals(mf, a, il)
    iv["known_14"] = observed_14(iv, a, il).to_numpy()
    return {"rows": iv, "train": iv[iv["season"].isin(train)], "test": iv[iv["season"].eq(test)]}


def evaluate(P: dict, outings: pd.DataFrame, train=(2024, 2025), test: int = 2026, reps: int = 1000) -> dict:
    tr, te = P["train"], P["test"]
    fits, coefs = {}, []
    for name, cols in MODELS.items():
        f = cloglog_fit(w.design(tr, cols), tr["event"], np.log(tr["days"]), tr["pitcher"])
        fits[name] = f
        for i, c in enumerate(["const"] + cols):
            z = f["coef"][i] / f["se"][i]
            coefs.append({"model": name, "term": c, "coef": float(f["coef"][i]), "se": float(f["se"][i]),
                          "hazard_ratio": float(np.exp(f["coef"][i])),
                          "hr_lo": float(np.exp(f["coef"][i] - 1.96 * f["se"][i])),
                          "hr_hi": float(np.exp(f["coef"][i] + 1.96 * f["se"][i])),
                          "p": float(math.erfc(abs(z) / math.sqrt(2)))})
    ev = te[te["known_14"]].copy()
    p = {name: risk(fits[name], w.design(ev, cols)) for name, cols in MODELS.items()}
    # the original study's logistic models, refit here on the same training outings and scored on the same rows
    lg0 = w.logit_fit(w.design(tr, w.NAIVE), tr["y"], tr["pitcher"])
    lg1 = w.logit_fit(w.design(tr, w.NAIVE + w.TRACK), tr["y"], tr["pitcher"])
    p["logistic_naive"] = w.predict(lg0, w.design(ev, w.NAIVE))
    p["logistic_tracking"] = w.predict(lg1, w.design(ev, w.NAIVE + w.TRACK))
    y = ev["y"].to_numpy()
    metrics = {k: {"auc": w.auc(y, v), "brier": w.brier(y, v), "log_loss": w.log_loss(y, v),
                   "calibration": w.recalibration(y, v)} for k, v in p.items()}
    compare = {"flag_vs_baseline": w.bootstrap_compare(y, p["baseline"], p["flag"], ev["pitcher"], reps=reps, seed=2),
               "tracking_vs_baseline": w.bootstrap_compare(y, p["baseline"], p["tracking"], ev["pitcher"], reps=reps, seed=3),
               "baseline_vs_logistic_naive": w.bootstrap_compare(y, p["logistic_naive"], p["baseline"], ev["pitcher"], reps=reps, seed=4)}
    dec = {k: w.deciles(y, p[k]).to_dict("records") for k in ("baseline", "flag", "tracking")}

    # the decision view: cutoffs set on 2024-25, applied to 2026
    trk = tr[tr["known_14"]]
    wk_tr, wk_te = season_weeks(trk), season_weeks(ev)
    decision = {}
    for name in ("baseline", "flag", "tracking"):
        ptr = risk(fits[name], w.design(trk, MODELS[name]))
        for k in ALERTS_PER_WEEK:
            cut = alert_cut(ptr, k, wk_tr)
            decision[f"{name}_{k}_per_week"] = {"target_per_week": k, "train": decision_view(trk, ptr, cut, wk_tr),
                                               "test": decision_view(ev, p[name], cut, wk_te)}

    sample = {"intervals_train": int(len(tr)), "intervals_test": int(len(te)),
              "events_train": int(tr["event"].sum()), "events_test": int(te["event"].sum()),
              "pitchers_train": int(tr["pitcher"].nunique()), "pitchers_test": int(te["pitcher"].nunique()),
              "pitcher_days_train": int(tr["days"].sum()), "pitcher_days_test": int(te["days"].sum()),
              "censoring_test": {k: int(v) for k, v in te["censor_reason"].value_counts().items()},
              "censoring_train": {k: int(v) for k, v in tr["censor_reason"].value_counts().items()},
              "scored_test": int(len(ev)), "scored_test_events": int(ev["y"].sum()),
              "scored_test_stints": int(ev[ev["y"].eq(1)].groupby(["pitcher", "y_effective"]).ngroups),
              "dropped_unknown_14": int((~te["known_14"]).sum()),
              "flag_intervals_train": int(tr["velo_flag"].sum()), "flag_intervals_test": int(te["velo_flag"].sum()),
              "weeks_train": wk_tr, "weeks_test": wk_te}
    return {"fits": fits, "coefficients": coefs, "metrics": metrics, "compare": compare, "deciles": dec,
            "decision": decision, "sample": sample, "_scored": ev.assign(**{f"p_{k}": v for k, v in p.items()})}


def names(ids) -> dict:
    f = w.DATA / "people" / "people.parquet"
    if not f.exists():
        return {}
    pe = pd.read_parquet(f, columns=["key_mlbam", "name"]).dropna()
    pe = pe[pe["key_mlbam"].isin(set(int(i) for i in ids))]
    return dict(zip(pe["key_mlbam"].astype(int), pe["name"]))


def watch_week(R: dict, last_days: int = 7) -> dict:
    """The week the watch list is drawn from: dates, scored outings and how many were followed by an arm placement."""
    ev = R["_scored"]
    end = ev["game_date"].max()
    wk = ev[ev["game_date"] > end - pd.Timedelta(days=last_days)]
    return {"start": wk["game_date"].min().strftime("%Y-%m-%d"), "end": end.strftime("%Y-%m-%d"),
            "outings": int(len(wk)), "events": int(wk["y"].sum())}


def watch_list(R: dict, train_rows: pd.DataFrame, last_days: int = 7, top: int = 15, model: str = "tracking") -> list[dict]:
    """One week as a staff would have read it: the last week of 2026 whose 14 days fit inside the season (so what
    happened next is known for every row), the outings with the highest 14-day risk, and what happened after."""
    ev = R["_scored"]
    end = ev["game_date"].max()
    wk = ev[ev["game_date"] > end - pd.Timedelta(days=last_days)].sort_values(f"p_{model}", ascending=False).head(top)
    ref = train_rows[MODELS[model]].mean()
    why = contributions(R["fits"][model], wk, MODELS[model], ref)
    nm = names(wk["pitcher"])
    rows = []
    for (_, r), c in zip(wk.iterrows(), why):
        rows.append({"pitcher": int(r["pitcher"]), "name": nm.get(int(r["pitcher"]), f"#{int(r['pitcher'])}"),
                     "team": r["team"], "date": r["game_date"].strftime("%Y-%m-%d"),
                     "role": "SP" if r["starter"] == 1 else "RP", "pitches": int(r["pitches"]), "risk_14d": float(r[f"p_{model}"]),
                     "risk_baseline": float(r["p_baseline"]), "velo_drop_mph": float(r["drop_velo_1"]),
                     "top_inputs": c, "arm_il_within_14d": int(r["y"])})
    return rows


def season_watch_list(R: dict, train_rows: pd.DataFrame, top: int = 25, model: str = "tracking") -> list[dict]:
    """The 2026 outings with the highest 14-day risk all season, with what happened after."""
    ev = R["_scored"].sort_values(f"p_{model}", ascending=False).head(top)
    ref = train_rows[MODELS[model]].mean()
    why = contributions(R["fits"][model], ev, MODELS[model], ref)
    nm = names(ev["pitcher"])
    return [{"pitcher": int(r["pitcher"]), "name": nm.get(int(r["pitcher"]), f"#{int(r['pitcher'])}"), "team": r["team"],
             "date": r["game_date"].strftime("%Y-%m-%d"), "role": "SP" if r["starter"] == 1 else "RP",
             "pitches": int(r["pitches"]), "risk_14d": float(r[f"p_{model}"]), "velo_drop_mph": float(r["drop_velo_1"]), "top_inputs": c,
             "arm_il_within_14d": int(r["y"])} for (_, r), c in zip(ev.iterrows(), why)]


def run(test: int = 2026, train=(2024, 2025), out_dir: Path | None = None, reps: int = 1000, log=print,
        B: dict | None = None, write_report_table: bool = True) -> dict:
    D = Path(out_dir or OUT_DIR)
    D.mkdir(parents=True, exist_ok=True)
    if B is None:
        B = w.build(tuple(sorted(set(train) | {test})), train, log=log)
    P = prepare(B, train, test)
    log(f"{len(P['train']):,} training intervals, {len(P['test']):,} test intervals")
    R = evaluate(P, B["outings"], train, test, reps=reps)
    saved = json.loads(w.REPORT_OUT.read_text()) if w.REPORT_OUT.exists() else None
    original = None
    if saved:
        m = saved["specs"]["arm_14"]
        original = {"built": saved["built"], "outings": m["test"]["outings"], "events": m["test"]["events"],
                    "auc": m["auc"], "brier": m["brier"],
                    "calibration_slope": {k: v["slope"] for k, v in m["calibration"].items()}}
    summary = {"built": pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"), "train": list(train), "test": test,
               "horizon_days": HORIZON, "flag_mph": FLAG_MPH, "sample": R["sample"], "metrics": R["metrics"],
               "compare": R["compare"], "deciles": R["deciles"], "decision": R["decision"],
               "coefficients": R["coefficients"], "original_logistic_saved": original,
               "watch_week": watch_week(R), "watch_list_last_week": watch_list(R, P["train"]),
               "watch_list_season_top": season_watch_list(R, P["train"])}
    (D / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    sc = R["_scored"]
    sc[["pitcher", "game_pk", "game_date", "team", "starter", "drop_velo_1", "y", "p_baseline", "p_flag", "p_tracking"]] \
        .to_csv(D / "scores_2026.csv", index=False)
    if write_report_table:
        REPORT_OUT.write_text(json.dumps(summary, indent=1, default=float))
    figure(summary, D / "il-survival.png")
    if write_report_table:
        figure(summary)
    log(f"wrote {D / 'summary.json'}")
    return summary


def figure(summary: dict | None = None, out_path: Path | None = None) -> Path:
    """2026 calibration of the three hazard models: observed against predicted 14-day arm-IL risk, by decile."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from baseball.house import GRID, SERIES
    s = summary or json.loads(REPORT_OUT.read_text())
    out = Path(out_path or Path(__file__).resolve().parents[2] / "reports" / "figures" / "2026-il-survival.png")
    NAIVE, TRACK = SERIES[0], SERIES[1]     # the house style (baseball/house.py), as in il_warning.figure
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    hi = 0.0
    for name, col, mk, lab in (("baseline", NAIVE, "s", "Baseline (role, age, IL history, workload)"),
                               ("tracking", TRACK, "o", "Baseline + velocity and stuff drops")):
        d = pd.DataFrame(s["deciles"][name])
        sl = s["metrics"][name]["calibration"]["slope"]
        ax.errorbar(100 * d["predicted"], 100 * d["observed"],
                    yerr=[100 * (d["observed"] - d["lo"]), 100 * (d["hi"] - d["observed"])],
                    fmt=mk, color=col, ms=5, lw=1, capsize=2, label=f"{lab}; slope {sl:.2f}")
        hi = max(hi, float(d["hi"].max()), float(d["predicted"].max()))
    ax.plot([0, 100 * hi], [0, 100 * hi], color=GRID, lw=1.2, ls="--", zorder=0)
    ax.set_xlabel("Predicted chance of an arm IL placement within 14 days (%), decile mean")
    ax.set_ylabel("Observed share (%), 95% interval")
    ax.set_title("2026 calibration of the hazard models (fit on 2024-25)", loc="left", fontsize=13)
    ax.legend(fontsize=10, loc="upper left")
    ax.grid(color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=170)
    plt.close(fig)
    return out
