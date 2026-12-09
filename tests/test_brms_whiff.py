"""The brms refit of the hierarchical whiff model (reports/r/): the page's numbers against the saved output, the
sampler diagnostics, and agreement with the PyMC fit and the Atlas."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
OUT = json.loads((ROOT / "reports" / "r" / "output" / "brms_whiff.json").read_text())
FIT = OUT["brms_fit"]
PAGE = (ROOT / "reports" / "r" / "README.md").read_text()
TEXT = " ".join(PAGE.split())          # prose with its line breaks folded
SCORE = {r["method"]: r for r in OUT["score"]}
MODELS = ("pooled", "no_pooling", "one_season", "two_season")


def pct(x):
    return f"{x:.1f}%"


def test_every_model_converged():
    for k in MODELS:
        d = FIT[k]["diagnostics"]
        assert d["max_rhat"] < 1.01, (k, d["max_rhat"])
        assert d["divergences"] == 0, k
        assert d["min_ess_bulk"] > 400 and d["min_ess_tail"] > 400, k
        assert d["chains"] == 4 and d["adapt_delta"] == 0.9
    assert FIT["two_season"]["diagnostics"]["draws_per_chain"] == 4000
    assert FIT["one_season"]["diagnostics"]["draws_per_chain"] == 1000
    assert FIT["backend"] == "cmdstanr" and FIT["seed"] == 2026


def test_diagnostics_table_matches_the_fit():
    names = {"pooled": "Pooled", "no_pooling": "No pooling", "one_season": "Hierarchical (2025)",
             "two_season": "Two-season (2024-25)"}
    for k, label in names.items():
        d = FIT[k]["diagnostics"]
        row = (f"| {label} | {d['max_rhat']:.3f} | {round(d['min_ess_bulk']):,} | {round(d['min_ess_tail']):,} | "
               f"{d['divergences']} |")
        assert row in PAGE, row


def test_score_table_matches_the_saved_scores():
    rows = {"Atlas closed form": "Atlas closed form", "PyMC 2025 + learned rho": "PyMC 2025 only + learned rho",
            "**brms 2025 + learned rho**": "brms 2025 only + learned rho",
            "PyMC two-season (2024 and 2025)": "PyMC two-season (learned rho)",
            "**brms two-season (2024 and 2025)**": "brms two-season (learned rho)",
            "PyMC one-season, talent fixed": "PyMC one-season (talent fixed)",
            "brms one-season, talent fixed": "brms one-season (talent fixed)"}
    for label, method in rows.items():
        r = SCORE[method]
        b = "**" if label.startswith("**") else ""
        row = f"| {label} | {b}{r['rmse_pts']:.2f}{b} | {b}{pct(r['cov80'])}{b} | {b}{pct(r['cov95'])}{b} |"
        assert row in PAGE, row
    assert OUT["targets_2026"] == 520 and "the 520 hitters" in PAGE


def test_brms_and_pymc_agree():
    # same forecasts: RMSE within 0.02 points, paired intervals covering zero, the same 95% call on 519 of 520
    for a, b in (("brms 2025 only + learned rho", "PyMC 2025 only + learned rho"),
                 ("brms two-season (learned rho)", "PyMC two-season (learned rho)"),
                 ("brms one-season (talent fixed)", "PyMC one-season (talent fixed)")):
        assert abs(SCORE[a]["rmse_pts"] - SCORE[b]["rmse_pts"]) < 0.02
        assert abs(SCORE[a]["cov95"] - SCORE[b]["cov95"]) < 1.0
    for k in ("brms_vs_pymc_2025_rho", "brms_vs_pymc_two_season", "brms_vs_atlas_2025_rho"):
        p = OUT["paired_rmse"][k]
        assert p["lo95"] <= 0.001 and p["hi95"] >= -0.001, k
    for a in ("brms 2025 only + learned rho", "brms two-season (learned rho)"):
        assert round(520 * OUT["forecast_agreement"][a]["coverage95_same_call"]) == 519
    assert "on 519 of 520 hitters" in TEXT
    bp, pp = OUT["parameters"]["brms"], OUT["parameters"]["pymc"]
    assert bp["mu"] == pytest.approx(pp["mu"], abs=0.01) and bp["sigma"] == pytest.approx(pp["sigma"], abs=0.01)
    assert bp["rho"]["mean"] == pytest.approx(pp["rho"]["mean"], abs=0.01)
    text = TEXT
    assert f"rho {bp['rho']['mean']:.3f}, 95% interval {bp['rho']['lo95']:.3f} to {bp['rho']['hi95']:.3f}" in text
    assert f"(PyMC {pp['rho']['mean']:.3f}, {pp['rho']['lo95']:.3f} to {pp['rho']['hi95']:.3f})" in text


def test_two_seasons_beat_one_and_the_atlas():
    two, one, atlas = (SCORE[m]["rmse_pts"] for m in
                       ("brms two-season (learned rho)", "brms 2025 only + learned rho", "Atlas closed form"))
    assert two < one and two < atlas
    # talent fixed misses the 95% band far more than 5% of the time; the learned-rho forecasts don't
    assert SCORE["brms one-season (talent fixed)"]["cov95"] < 90 < SCORE["brms 2025 only + learned rho"]["cov95"]


def test_loo_and_kfold_as_written():
    loo = {r["model"]: r for r in FIT["loo"]}
    text = TEXT
    assert loo["no_pooling"]["pareto_k_over_0.7"] == 605 and loo["hierarchical"]["pareto_k_over_0.7"] == 481
    assert f"by only {-loo['no_pooling']['elpd_diff_vs_best']:.0f} points of elpd (SE {loo['no_pooling']['se_diff']:.0f})" in text
    for k, label in (("hierarchical", "Hierarchical"), ("no_pooling", "No pooling"), ("pooled", "Pooled")):
        r = loo[k]
        cell = "0" if k == "hierarchical" else f"{r['kfold10_diff_vs_best']:,.1f} (SE {r['kfold10_se_diff']:.1f})"
        assert f"| {label} | {r['elpd_kfold10']:,.1f} | {cell} |" in PAGE
    # exact cross-validation ranks the models, and the gap is far outside its standard error
    assert loo["no_pooling"]["kfold10_diff_vs_best"] < -5 * loo["no_pooling"]["kfold10_se_diff"]


def test_predictive_checks_as_written():
    pr, po = FIT["prior_predictive"], FIT["posterior_predictive"]
    assert pr["league_mean_regulars"]["2.5%"] < pr["observed_mean"] < pr["league_mean_regulars"]["97.5%"]
    assert pr["spread_sd_regulars"]["2.5%"] < pr["observed_sd"] < pr["spread_sd_regulars"]["97.5%"]
    assert po["sd_regulars_rep"]["2.5%"] < po["sd_regulars_obs"] < po["sd_regulars_rep"]["97.5%"]
    assert po["sd_all_obs"] > po["sd_all_rep"]["97.5%"] and po["p_sd_all"] == 0
    text = TEXT
    assert f"(p = {po['p_sd_regulars']:.2f})" in text
    assert f"against {100 * po['sd_all_obs']:.1f} observed" in text
    for f in ("whiff_brms_prior.png", "whiff_brms_ppc.png", "renv.lock"):
        assert (ROOT / "reports" / "r" / f).exists()


def test_lockfile_pins_the_versions_on_the_page():
    lock = json.loads((ROOT / "reports" / "r" / "renv.lock").read_text())
    v = FIT["versions"]
    assert lock["R"]["Version"] == v["R"]
    assert lock["Packages"]["brms"]["Version"] == v["brms"] and lock["Packages"]["cmdstanr"]["Version"] == v["cmdstanr"]
    assert f"brms {v['brms']}, cmdstanr {v['cmdstanr']}, CmdStan {v['cmdstan']}" in PAGE
