# Hitter whiff rate in R

Two studies: the Reliability Atlas regress step rebuilt in R (below), and the [hierarchical whiff model in brms](#the-hierarchical-whiff-model-in-brms-stan).

## The Reliability Atlas regress step

**What it shows.** One step of the [Reliability Atlas](../2026-reliability-atlas.md), rebuilt in R
(tidyverse + DuckDB), gives the same answer as the Python original.

- **The question:** after n swings, how much of a hitter's whiff rate is really him?
- **The answer (2026 regular season, 340,712 swings, 661 hitters):** whiff per swing is half signal at
  **M = 54.5 swings** (95% interval 48.6-61.2). Python's code on the same swings: **54.7** (48.0-62.4).
  The atlas's shipped 2024-26 constant: 55.4 (49.0-62.7).
- **What to do with it:** regress. A hitter at 40% whiffs in 50 swings, league 25.1%, is best read as a
  32.2% whiffer (95% interval 23.4-40.9%). Same as the atlas.

### Does R match Python?

Yes. 79 of 79 checks pass ([output/check-results.md](output/check-results.md)).

| Check | What is compared | Result | Tolerance |
|---|---|---|---|
| A. Same splits | r(n) at 18 sample sizes, from the same 20 random game splits | identical (largest gap 7e-15) | 1e-10 |
| B. Same points | M fitted in R vs Python on Python's curve | 54.732 vs 54.732 | 1e-6 relative |
| C. Same constants | `regress()` estimate, interval, weight on 6 examples | identical (largest gap 5e-16) | 1e-9 |
| D. Independent runs | M, tau, r(n), regressed estimates, each side with its own 200 random splits | M 54.52 vs 54.73; r(64) 0.532 vs 0.528; estimates within 0.02 points | M 1.5%, r 0.0075, estimates 0.1 point |

Check D can't be exact: each language draws its own random splits. Its bars are about 1.5 times how far
Python moves from itself when only the seed changes (M ranged 54.16-54.79 over 11 seeds).

### The method, in six lines

1. Split each hitter's season **by game**: shuffle his games, deal them alternately into two halves.
2. Fill each half until it holds exactly n swings.
3. Correlate the halves across hitters. That is the reliability of n swings, r(n). Repeat 200 times.
4. Fit r(n) = n / (n + M). M is where r = 0.5.
5. Talent spread: tau = sqrt(noise per swing / M) = 0.062 (6.2 points of whiff rate).
6. Regress: estimate = league + w (observed - league), w = n / (n + M), interval = estimate +/- 1.96 tau sqrt(1 - w).

### Files

| File | What it does |
|---|---|
| `pull_swings.R` | Pulls one season of regular-season swings from Baseball Savant into DuckDB (one request per day). |
| `whiff_regress.R` | The study: load (SQL via DBI), split by game, correlate, fit M, regress. Run it or `source()` it. |
| `whiff-regress-r.Rmd` / `.md` | The report, step by step, rendered with the curve plot. |
| `python_reference.py` | Runs the repo's own `baseball/evaluation/reliability.py` on the same DuckDB file. |
| `check_against_python.R` | Checks A-D above; writes `output/check-results.md`; fails if any check fails. |
| `output/*.json` | Both sides' numbers. |

### Run it (repo root)

```bash
Rscript -e 'install.packages(c("tidyverse", "DBI", "duckdb", "jsonlite", "testthat", "rmarkdown", "rprojroot"))'
Rscript reports/r/pull_swings.R 2026 data/r/swings_2026.duckdb            # about 20-30 minutes, polite to Savant
uv run python reports/r/python_reference.py 2026 data/r/swings_2026.duckdb
Rscript reports/r/whiff_regress.R 2026 data/r/swings_2026.duckdb           # about 1 minute
Rscript reports/r/check_against_python.R 2026 data/r/swings_2026.duckdb
Rscript -e 'rmarkdown::render("reports/r/whiff-regress-r.Rmd")'
```

The DuckDB file and the shared-splits CSV live in `data/r/` and are not committed (`.gitignore`).

### Limits

- **One season (2026), not the atlas's three.** It checks the method, not the shipped constant.
- **Swings only.** The pull skips pitches without a swing. Python ran on the same file, so the
  comparison is like for like.
- **No year-to-year persistence (rho) or in-season drift.** `regress()` takes them as inputs
  (`horizon = "next_season"`, `"rest_of_season"`), but this study doesn't measure them.
- **The prior is the league mean.** A better prior for part-timers was not tested.

*Built 2026-10-28. Data: Statcast via Baseball Savant, 2026 regular season (March 25 - September 27),
pulled 2026-10-28. R 4.3.3, duckdb 2.0.0, dplyr 1.1.4; Python 3.13, pandas 3.0.5, numpy 2.5.3, duckdb 2.0.0.*

## The hierarchical whiff model in brms (Stan)

**What it shows.** The [hierarchical Bayesian whiff model](../bayes/README.md), refit in R with brms on Stan,
gives the same forecasts as the PyMC fit on the same data, to within a few hundredths of a point.

- **The question:** does the PyMC result depend on PyMC? It's the same model written a second time, in a
  second language, on a second sampler, and scored by the same code.
- **The answer:** it doesn't. On the 520 hitters with a 2025 swing and at least 11 swings in 2026, brms and
  PyMC forecast 2026 whiff rate with RMSEs within 0.01 points of each other, and the 95% intervals make the
  same hit-or-miss call on 519 of 520 hitters. Both match the Atlas's closed form with one season, and both beat it with two.
- **What to do with it:** use whichever tool the staff already runs. The model is the decision, not the
  library.

### brms against PyMC and the Atlas, 2026 out of sample

Every row is scored by `reports/bayes/whiff_hierarchical.py`'s own code: the league's logit shift from
2025 to 2026 (25.25% to 25.07%), the randomized PIT for coverage, and the Atlas at M 55.4, tau 0.0618,
rho 0.931.

| Forecast | RMSE (pts) | 80% coverage | 95% coverage |
|---|---|---|---|
| Atlas closed form | 4.95 | 80.8% | 95.8% |
| PyMC 2025 + learned rho | 4.94 | 82.3% | 96.0% |
| **brms 2025 + learned rho** | **4.93** | **81.9%** | **95.8%** |
| PyMC two-season (2024 and 2025) | 4.69 | 82.9% | 96.2% |
| **brms two-season (2024 and 2025)** | **4.69** | **83.3%** | **96.0%** |
| PyMC one-season, talent fixed | 4.98 | 69.2% | 86.3% |
| brms one-season, talent fixed | 4.97 | 69.0% | 86.3% |

- **RMSE, paired over hitters (2,000 bootstrap draws):** brms minus PyMC is -0.006 points (95% interval
  -0.013 to +0.000) with one season and -0.001 (-0.006 to +0.004) with two. brms minus the Atlas is -0.02
  (-0.08 to +0.04). None of those is a difference.
- **Hitter by hitter:** the brms and PyMC forecasts differ by 0.05 points on average and 0.23 at most. The
  2025 talent estimates differ by 0.04 points on average and 0.25 at most (a hitter with 3 swings); for the
  469 hitters with 3M (166) or more swings, 0.03 on average and 0.13 at most. The average 95% interval is 10.26 points wide in brms and
  10.25 in PyMC.
- **The parameters:** league mean on the logit -1.053 (PyMC -1.052); talent spread 0.353 (0.353); the
  year-to-year talent correlation rho 0.917, 95% interval 0.892 to 0.939 (PyMC 0.918, 0.893 to 0.939).
- **Where they differ:** only in Monte Carlo noise. The 80% coverage moves by up to 0.4 points between the
  two, about what a single rerun of either one moves. The PyMC numbers here are tonight's rerun of its
  script on the same rebuilt pitch files; the RMSEs match its README to the hundredth, and its coverage
  moved by up to 0.8 points (two-season 80% coverage 82.9% against 83.5% published), because MCMC draws
  don't repeat exactly across machines.

### The checks

**Sampler.** 4 chains with 1,000 warmup draws, adapt_delta 0.9, seed 2026, cmdstanr backend. The 2025
models keep 1,000 draws per chain. The two-season model keeps 4,000: its two league means mix slowly
(R-hat 1.020 at 1,000 draws and 1.017 at 2,000), and at 4,000 the worst R-hat is 1.005.

| Model | Max R-hat | Min bulk ESS | Min tail ESS | Divergences |
|---|---|---|---|---|
| Pooled | 1.003 | 1,518 | 1,486 | 0 |
| No pooling | 1.005 | 3,943 | 2,139 | 0 |
| Hierarchical (2025) | 1.010 | 688 | 1,206 | 0 |
| Two-season (2024-25) | 1.005 | 1,089 | 2,322 | 0 |

PyMC's diagnostics on the same models, in tonight's rerun: max R-hat 1.006 and 1.008, minimum bulk ESS
284 and 385.

**Prior predictive** ([whiff_brms_prior.png](whiff_brms_prior.png)). From the priors alone, the league
mean of the 471 regulars (166+ swings) runs from 4% to 69% (95% of draws) and their spread from 1 to 21
points. The real 25.5% and 6.3 points sit well inside, so the priors rule out nothing plausible and the
data decide.

**Posterior predictive** ([whiff_brms_ppc.png](whiff_brms_ppc.png)). For regulars the replicated spread
of whiff rates is 6.2 to 6.7 points against 6.3 observed (p = 0.76), so the model fits the hitters who
matter. Across all 672 hitters it misses: 8.0 to 9.6 points replicated against 10.2 observed, and none of
200 replicated seasons spread as wide. Since the regulars fit, the excess is in the 201 hitters under 166
swings, whose rates spread wider than one normal talent curve plus binomial noise allows. PyMC's model is
the same, so it shares the miss.

**LOO, and why it isn't the comparison here.** Each row is one hitter's season, so leave-one-out is
leave-one-hitter-out. PSIS-LOO puts hierarchical ahead of no pooling by only 11 points of elpd (SE 13),
but it flags 605 of 672 hitters (Pareto k above 0.7) for no pooling and 481 for the hierarchical model:
with one parameter per hitter, dropping a hitter moves his own parameter too far for importance sampling.
So I ran exact 10-fold cross-validation: refit on 90% of hitters and score the other 10%. For no pooling a
held-out hitter has only his prior, so his score is that integral, done by quadrature.

| Model | elpd, 10-fold | vs hierarchical |
|---|---|---|
| Hierarchical | -3,031.9 | 0 |
| No pooling | -3,844.2 | -812.3 (SE 47.6) |
| Pooled | -5,698.4 | -2,666.5 (SE 274.2) |

For a hitter the model hasn't seen, pooling is worth 812 points of log score. PSIS-LOO's 11 was the
approximation breaking, not a close race.

### When I'd use brms and when PyMC, on a staff

I'd use brms when the model is a standard multilevel GLM and the people who'll keep it are R users. The
whole two-season model is one formula, `whiffs | trials(swings) ~ 0 + season + (0 + season | batter)`;
the priors, LOO, k-fold and posterior predictive checks come built in; and anyone who has fit `lme4` can
read it. That's most of what an R&D group fits: a rate, a few groupings, a correlation across seasons. I'd
use PyMC when the model leaves the formula: a custom likelihood, a forecast step written by hand like the
Atlas's rho, or a model that has to sit inside a Python pipeline and ship with the rest of the code. Here
the Python repo, the scoring and the Atlas are all Python, so PyMC is the one I'd maintain. brms is the
check that the answer isn't an artifact of the tool, and the faster way to try a new grouping before
writing it out longhand.

### Files (brms)

| File | What it does |
|---|---|
| `whiff_brms.R` | Fits the four models, the prior and posterior predictive checks, PSIS-LOO and 10-fold CV; writes the 2026 forecast draws and `output/brms_fit.json`. |
| `brms_compare.py` | Scores the brms forecasts with the PyMC script's own code against PyMC and the Atlas; writes `output/brms_whiff.json`. |
| `renv.lock` | The R packages this study ran on (R 4.3.3, brms 2.24.0, cmdstanr 0.9.0, CmdStan 2.36.0). |
| `whiff_brms_prior.png`, `whiff_brms_ppc.png` | The prior and posterior predictive checks. |
| `output/brms_fit.json`, `output/brms_whiff.json` | Every number above. `tests/test_brms_whiff.py` checks this page against them. |

### Run it (brms, repo root)

```bash
uv run --group bayes python reports/bayes/whiff_hierarchical.py   # the PyMC fit; writes the counts and its forecasts
Rscript -e 'renv::restore(lockfile = "reports/r/renv.lock")'
Rscript -e 'cmdstanr::install_cmdstan(version = "2.36.0")'
Rscript reports/r/whiff_brms.R                                     # about 5 minutes on 4 cores
uv run python reports/r/brms_compare.py
```

The PyMC script needs the 2024-26 pitch files in `data/seq/` (`uv run bb seq <season>`). Forecast draws
and cached fits go to `data/r/` and are not committed.

*Built 2026-12-06. Data: Statcast via Baseball Savant, 2024-26 regular seasons, pulled 2026-12-05 and
2026-12-06. R 4.3.3, brms 2.24.0, cmdstanr 0.9.0, CmdStan 2.36.0, loo 2.10.1; the PyMC side as in
[reports/bayes/](../bayes/README.md).*
