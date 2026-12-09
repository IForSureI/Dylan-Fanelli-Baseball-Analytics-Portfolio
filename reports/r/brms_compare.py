"""Score the brms fit (reports/r/whiff_brms.R) against the PyMC fit and the Atlas, on the same 2026 hitters, with
the PyMC study's own scoring code (reports/bayes/whiff_hierarchical.py: the league-shift convention, the
randomized PIT for coverage and the Atlas's closed form). Writes reports/r/output/brms_whiff.json.

Run from the repo root, after the PyMC script and the R script:
    uv run --group bayes python reports/bayes/whiff_hierarchical.py
    Rscript reports/r/whiff_brms.R
    uv run python reports/r/brms_compare.py
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("wh", ROOT / "reports" / "bayes" / "whiff_hierarchical.py")
wh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wh)

BAYES_OUT = ROOT / "reports" / "bayes" / "out"
DATA = ROOT / "data" / "r"
OUT = ROOT / "reports" / "r" / "output" / "brms_whiff.json"
SEED = 2026
BRMS = {"one_season": "brms one-season (talent fixed)", "one_season_rho": "brms 2025 only + learned rho",
        "two_season": "brms two-season (learned rho)"}
PYMC = {"pymc_one-season": "PyMC one-season (talent fixed)", "pymc_2025_only_plus_learned_rho": "PyMC 2025 only + learned rho",
        "pymc_two-season": "PyMC two-season (learned rho)", "atlas_closed_form": "Atlas closed form"}


def targets():
    c = pd.read_csv(BAYES_OUT / "whiff_counts_2024_2026.csv")
    h25, h26 = wh.hitters(c, 2025), wh.hitters(c, 2026)
    lg25, lg26 = wh.league_mean(h25), wh.league_mean(h26)
    t = h25[["batter", "player_name", "swings", "whiffs"]].merge(h26[["batter", "swings", "whiffs"]], on="batter",
                                                                 suffixes=("25", "26"))
    t = t[t["swings26"] >= wh.ATLAS["M"] / 5].reset_index(drop=True)
    t["obs25"], t["obs26"] = t["whiffs25"] / t["swings25"], t["whiffs26"] / t["swings26"]
    t["bucket"] = wh.bucket(t["swings25"] / (t["swings25"] + wh.ATLAS["M"]))
    return c, h25, t, lg25, lg26


def brms_methods(t, lg25, lg26, rng) -> dict:
    """The same steps as add_bayes() in the PyMC script: shift each draw by the league's logit move, then the
    randomized PIT of his 2026 whiffs under the Binomial(his 2026 swings, p) mixture."""
    def logit(x):
        return np.log(x / (1 - x))
    dl = logit(lg26) - logit(lg25)
    n2, y2 = t["swings26"].to_numpy(), t["whiffs26"].to_numpy()
    out = {}
    for key, name in BRMS.items():
        p = pd.read_parquet(DATA / f"brms_p2026_{key}.parquet")
        p26 = p[[str(int(b)) for b in t["batter"]]].to_numpy()
        p26 = 1 / (1 + np.exp(-(logit(np.clip(p26, 1e-9, 1 - 1e-9)) + dl)))
        pit = wh.pit_binomial_mixture(y2, n2, p26, rng)
        sims = rng.binomial(n2[None, :], p26) / n2[None, :]
        out[name] = {"est": p26.mean(0), "cov80": np.abs(pit - 0.5) < 0.40, "cov95": np.abs(pit - 0.5) < 0.475,
                     "w80": np.quantile(sims, 0.9, 0) - np.quantile(sims, 0.1, 0), "pit": pit}
    return out


def pymc_methods(t) -> dict:
    f = pd.read_csv(BAYES_OUT / "forecasts_2026.csv")
    assert f["batter"].tolist() == t["batter"].tolist(), "the PyMC forecasts are for different hitters"
    return {name: {"est": f[f"{k}_est"].to_numpy(), "cov80": f[f"{k}_cov80"].astype(bool).to_numpy(),
                   "cov95": f[f"{k}_cov95"].astype(bool).to_numpy()} for k, name in PYMC.items()}


def paired_rmse(t, a: np.ndarray, b: np.ndarray, reps: int = 2000, seed: int = SEED) -> dict:
    """RMSE of a minus RMSE of b, in points, with a bootstrap over hitters."""
    y = t["obs26"].to_numpy()
    ea, eb = (a - y) ** 2, (b - y) ** 2
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(y), (reps, len(y)))
    d = 100 * (np.sqrt(ea[idx].mean(1)) - np.sqrt(eb[idx].mean(1)))
    return {"diff_pts": float(100 * (np.sqrt(ea.mean()) - np.sqrt(eb.mean()))),
            "lo95": float(np.quantile(d, 0.025)), "hi95": float(np.quantile(d, 0.975))}


def main() -> dict:
    c, h25, t, lg25, lg26 = targets()
    rng = np.random.default_rng(SEED)
    methods = {**pymc_methods(t), **brms_methods(t, lg25, lg26, rng)}
    s = wh.score(t, methods)
    pairs = {"brms_vs_pymc_2025_rho": paired_rmse(t, methods["brms 2025 only + learned rho"]["est"],
                                                  methods["PyMC 2025 only + learned rho"]["est"]),
             "brms_vs_atlas_2025_rho": paired_rmse(t, methods["brms 2025 only + learned rho"]["est"],
                                                   methods["Atlas closed form"]["est"]),
             "brms_vs_pymc_two_season": paired_rmse(t, methods["brms two-season (learned rho)"]["est"],
                                                    methods["PyMC two-season (learned rho)"]["est"])}
    # the forecasts themselves, hitter by hitter
    agree = {}
    for a, b in (("brms 2025 only + learned rho", "PyMC 2025 only + learned rho"),
                 ("brms two-season (learned rho)", "PyMC two-season (learned rho)"),
                 ("brms one-season (talent fixed)", "PyMC one-season (talent fixed)")):
        d = 100 * np.abs(methods[a]["est"] - methods[b]["est"])
        agree[a] = {"mean_abs_diff_pts": float(d.mean()), "max_abs_diff_pts": float(d.max()),
                    "coverage95_same_call": float((methods[a]["cov95"] == methods[b]["cov95"]).mean())}
    # 2025 posterior means against PyMC's and the Atlas's (by MLBAM id: the PyMC counts file's player_name column
    # holds the pitcher's name, since Savant's pitch rows name the pitcher, so it isn't used here)
    e = pd.read_csv(DATA / "brms_est_2025.csv").merge(
        pd.read_csv(BAYES_OUT / "estimates_2025.csv")[["batter", "bayes_est", "atlas_est", "bayes_lo95", "bayes_hi95"]],
        on="batter")
    d25 = 100 * (e["brms_est"] - e["bayes_est"])
    reg = e["swings"] >= 3 * wh.ATLAS["M"]
    worst = e.loc[d25.abs().idxmax()]
    est25 = {"hitters": int(len(e)), "mean_abs_diff_pts": float(d25.abs().mean()), "max_abs_diff_pts": float(d25.abs().max()),
             "regulars": int(reg.sum()), "regulars_mean_abs_diff_pts": float(d25[reg].abs().mean()),
             "regulars_max_abs_diff_pts": float(d25[reg].abs().max()),
             "width95_brms_pts": float(100 * (e["brms_hi95"] - e["brms_lo95"]).mean()),
             "width95_pymc_pts": float(100 * (e["bayes_hi95"] - e["bayes_lo95"]).mean()),
             "largest_gap": {"batter": int(worst["batter"]), "swings": int(worst["swings"]), "whiffs": int(worst["whiffs"]),
                             "brms_pct": float(100 * worst["brms_est"]), "pymc_pct": float(100 * worst["bayes_est"]),
                             "atlas_pct": float(100 * worst["atlas_est"])}}
    fit = json.loads((ROOT / "reports" / "r" / "output" / "brms_fit.json").read_text())
    pymc = json.loads((BAYES_OUT / "summary.json").read_text())
    res = {"built": pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d"), "targets_2026": int(len(t)),
           "league_2025": lg25, "league_2026": lg26,
           "score": s[s["bucket"].eq("all")].drop(columns="bucket").to_dict("records"),
           "score_by_bucket": s.to_dict("records"), "paired_rmse": pairs, "forecast_agreement": agree,
           "estimates_2025": est25,
           "parameters": {"brms": {"mu": fit["one_season"]["mu"]["mean"], "sigma": fit["one_season"]["sigma"]["mean"],
                                   "rho": fit["two_season"]["rho"]},
                          "pymc": {"mu": pymc["one_season"]["mu"], "sigma": pymc["one_season"]["sigma_logit"],
                                   "rho": pymc["two_season"]["rho"]}},
           "pymc_diagnostics": {"one_season": pymc["one_season"]["diagnostics"], "two_season": pymc["two_season"]["diagnostics"]},
           "brms_fit": fit}
    OUT.write_text(json.dumps(res, indent=1, default=float))
    print(s[s["bucket"].eq("all")].round(2).to_string(index=False))
    print(json.dumps({k: res[k] for k in ("paired_rmse", "forecast_agreement", "estimates_2025", "parameters")}, indent=1, default=float))
    return res


if __name__ == "__main__":
    main()
