# Hitter whiff rate in brms (Stan, cmdstanr backend): the same hierarchical model as reports/bayes/, fit in R.
#
# Data: the counts the PyMC script writes (reports/bayes/out/whiff_counts_2024_2026.csv: season, batter,
# player_name, pitch_group, swings, whiffs from Statcast regular seasons), summed to hitter x season.
#
# Models (all binomial on the logit scale, whiffs | trials(swings)):
#   pooled      2025, one rate for everyone:            ~ 1
#   no pooling  2025, every hitter on his own:           ~ 0 + batter   (each with a weak N(-1.1, 1.5) prior)
#   hierarchical 2025, the PyMC one-season model:        ~ 1 + (1 | batter)
#   two-season  2024 and 2025, the PyMC two-season model: ~ 0 + season + (0 + season | batter)
#               The correlation of a hitter's two season effects is rho, the year-to-year talent correlation.
# Priors match the PyMC script: intercepts N(logit 0.25 = -1.1, 1); talent spreads HalfNormal(0.5) on the logit
# scale; rho uniform on (-1, 1) (LKJ(1) on a 2 x 2 correlation matrix).
#
# Writes
#   reports/r/output/brms_fit.json         diagnostics, posterior summaries, LOO (small; committed)
#   reports/r/whiff_brms_prior.png         prior predictive check
#   reports/r/whiff_brms_ppc.png           posterior predictive check
#   data/r/brms_p2026_<model>.parquet      2026 forecast draws per hitter (large; not committed)
#   data/r/brms_est_2025.csv               2025 posterior means and intervals per hitter (not committed)
# Then reports/r/brms_compare.py scores the 2026 forecasts with the PyMC study's own scoring code.
#
# Run from the repo root (about 10 minutes on 4 cores):
#   Rscript reports/r/whiff_brms.R
suppressPackageStartupMessages({
  library(brms)
  library(cmdstanr)
  library(posterior)
  library(loo)
  library(bayesplot)
  library(ggplot2)
  library(dplyr)
  library(jsonlite)
  library(arrow)
})

SEED <- 2026
set.seed(SEED)
COUNTS <- "reports/bayes/out/whiff_counts_2024_2026.csv"
OUT <- "reports/r/output"
DATA <- "data/r"
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
dir.create(DATA, showWarnings = FALSE, recursive = TRUE)
options(mc.cores = 4, brms.backend = "cmdstanr")
CHAINS <- 4; ITER <- 2000; WARMUP <- 1000; ADAPT <- 0.9

c <- read.csv(COUNTS) |>
  group_by(season, batter) |>
  summarise(swings = sum(swings), whiffs = sum(whiffs), .groups = "drop") |>
  filter(swings > 0)
h25 <- c |> filter(season == 2025) |> arrange(batter) |> mutate(batter_f = factor(batter))
h24 <- c |> filter(season == 2024)
cat(sprintf("2025: %d hitters, %s swings\n", nrow(h25), format(sum(h25$swings), big.mark = ",")))

pri_int <- prior(normal(-1.1, 1), class = Intercept)
pri_sd <- prior(normal(0, 0.5), class = sd)                    # half-normal: sd is bounded at 0

fit <- function(formula, data, prior, ...) {
  brm(formula, data = data, family = binomial(), prior = prior, chains = CHAINS, iter = ITER, warmup = WARMUP,
      seed = SEED, control = list(adapt_delta = ADAPT), refresh = 0, silent = 2, ...)
}

diag_of <- function(m) {
  s <- summarise_draws(as_draws_df(m), "rhat", "ess_bulk", "ess_tail")
  s <- s[!grepl("^(lp__|lprior)", s$variable), ]
  np <- nuts_params(m)
  list(max_rhat = max(s$rhat, na.rm = TRUE), min_ess_bulk = min(s$ess_bulk, na.rm = TRUE),
       min_ess_tail = min(s$ess_tail, na.rm = TRUE),
       divergences = sum(np$Value[np$Parameter == "divergent__"]), n_params_checked = nrow(s),
       chains = CHAINS, draws_per_chain = ITER - WARMUP, adapt_delta = ADAPT)
}

# ---------------------------------------------------------------- prior predictive check (hierarchical model)
m_prior <- fit(whiffs | trials(swings) ~ 1 + (1 | batter_f), h25, c(pri_int, pri_sd), sample_prior = "only")
yrep0 <- posterior_predict(m_prior, ndraws = 200)
rates0 <- sweep(yrep0, 2, h25$swings, "/")
reg <- h25$swings >= 166                                         # 3M: regulars, where sampling noise is small
prior_tbl <- data.frame(draw = rep(seq_len(nrow(rates0)), each = sum(reg)), rate = as.vector(t(rates0[, reg])))
qs0 <- quantile(apply(rates0[, reg], 1, mean), c(0.025, 0.5, 0.975))
sd0 <- quantile(apply(rates0[, reg], 1, sd), c(0.025, 0.5, 0.975))
obs_reg <- h25$whiffs[reg] / h25$swings[reg]
p0 <- ggplot() +
  geom_density(data = prior_tbl, aes(rate, group = draw), colour = "#285d9e", alpha = 0.08, linewidth = 0.3) +
  geom_density(aes(obs_reg), colour = "#c8392b", linewidth = 1) +
  labs(x = "Whiff rate of regulars (166+ swings in 2025)", y = "Density",
       title = "Prior predictive: 200 draws from the priors alone (blue) and the 2025 rates (red)") +
  theme_minimal(base_size = 11)
ggsave("reports/r/whiff_brms_prior.png", p0, width = 8, height = 4.2, dpi = 150, bg = "white")

# ---------------------------------------------------------------- the three 2025 models
m_pool <- fit(whiffs | trials(swings) ~ 1, h25, pri_int)
m_nopool <- fit(whiffs | trials(swings) ~ 0 + batter_f, h25, prior(normal(-1.1, 1.5), class = b))
m_hier <- fit(whiffs | trials(swings) ~ 1 + (1 | batter_f), h25, c(pri_int, pri_sd))

# LOO: each row is one hitter's season, so this is leave-one-hitter-out
loos <- list(pooled = loo(m_pool), no_pooling = loo(m_nopool), hierarchical = loo(m_hier))
cmp <- loo_compare(loos)
loo_tbl <- lapply(names(loos), function(k) {
  l <- loos[[k]]
  list(model = k, elpd_loo = l$estimates["elpd_loo", "Estimate"], se = l$estimates["elpd_loo", "SE"],
       p_loo = l$estimates["p_loo", "Estimate"], looic = l$estimates["looic", "Estimate"],
       elpd_diff_vs_best = cmp[k, "elpd_diff"], se_diff = cmp[k, "se_diff"],
       pareto_k_over_0.7 = sum(pareto_k_values(l) > 0.7), pareto_k_over_1 = sum(pareto_k_values(l) > 1))
})

# ---------------------------------------------------------------- posterior predictive check (hierarchical)
yrep <- posterior_predict(m_hier, ndraws = 200, seed = SEED)
rates <- sweep(yrep, 2, h25$swings, "/")
obs <- h25$whiffs / h25$swings
sd_rep_reg <- apply(rates[, reg], 1, sd)
sd_rep_all <- apply(rates, 1, sd)
p1 <- ppc_dens_overlay(obs[reg], rates[, reg]) +
  labs(x = "Whiff rate of regulars (166+ swings in 2025)",
       title = "Posterior predictive: 200 replicated seasons (light) against 2025 (dark)") +
  theme_minimal(base_size = 11)
ggsave("reports/r/whiff_brms_ppc.png", p1, width = 8, height = 4.2, dpi = 150, bg = "white")

# ---------------------------------------------------------------- the two-season model (2024 and 2025)
two <- bind_rows(h24, h25 |> select(-batter_f)) |>
  mutate(season_f = factor(season), batter_f = factor(batter))
m_two <- fit(whiffs | trials(swings) ~ 0 + season_f + (0 + season_f | batter_f), two,
             c(prior(normal(-1.1, 1), class = b), pri_sd, prior(lkj(1), class = cor)))

# ---------------------------------------------------------------- 2025 estimates and 2026 forecast draws
d1 <- as_draws_matrix(m_hier)
mu1 <- d1[, "b_Intercept"]; sig1 <- d1[, "sd_batter_f__Intercept"]
re1 <- d1[, sprintf("r_batter_f[%s,Intercept]", levels(h25$batter_f))]
z25 <- sweep(re1, 1, sig1, "/")
p25 <- plogis(sweep(re1, 1, mu1, "+"))
est <- data.frame(batter = as.numeric(levels(h25$batter_f)), swings = h25$swings, whiffs = h25$whiffs,
                  brms_est = colMeans(p25), brms_lo95 = apply(p25, 2, quantile, 0.025),
                  brms_hi95 = apply(p25, 2, quantile, 0.975), brms_lo80 = apply(p25, 2, quantile, 0.10),
                  brms_hi80 = apply(p25, 2, quantile, 0.90))
write.csv(est, file.path(DATA, "brms_est_2025.csv"), row.names = FALSE)

d2 <- as_draws_matrix(m_two)
rho <- as.numeric(d2[, "cor_batter_f__season_f2024__season_f2025"])
mu2 <- as.numeric(d2[, "b_season_f2025"]); sig2 <- as.numeric(d2[, "sd_batter_f__season_f2025"])
ids <- levels(h25$batter_f)
re2 <- d2[, sprintf("r_batter_f[%s,season_f2025]", ids)]           # his 2025 effect, with his 2024 swings in
z1 <- sweep(re2, 1, sig2, "/")
S <- nrow(z25)
step <- function(z, r) r * z + sqrt(1 - r^2) * matrix(rnorm(length(z)), nrow(z))
save_p <- function(p, name) {
  colnames(p) <- ids
  write_parquet(as.data.frame(p), file.path(DATA, sprintf("brms_p2026_%s.parquet", name)))
}
save_p(as.matrix(p25), "one_season")                                          # talent fixed
r_perm <- sample(rho, S)
save_p(plogis(as.numeric(mu1) + as.numeric(sig1) * step(as.matrix(z25), r_perm)), "one_season_rho")
save_p(plogis(mu2 + sig2 * step(as.matrix(z1), rho)), "two_season")

# ---------------------------------------------------------------- the saved summary
sm <- function(x) list(mean = mean(x), lo95 = unname(quantile(x, 0.025)), hi95 = unname(quantile(x, 0.975)))
res <- list(
  built = format(Sys.Date()), seed = SEED, backend = m_hier$backend,
  versions = list(R = paste(R.version$major, R.version$minor, sep = "."), brms = as.character(packageVersion("brms")),
                  cmdstanr = as.character(packageVersion("cmdstanr")), cmdstan = cmdstan_version(),
                  loo = as.character(packageVersion("loo"))),
  data = list(hitters_2025 = nrow(h25), swings_2025 = sum(h25$swings), hitters_2024 = nrow(h24),
              swings_2024 = sum(h24$swings)),
  priors = list(intercept = "normal(-1.1, 1)", talent_sd = "half-normal(0, 0.5)", rho = "lkj(1): uniform on (-1, 1)",
                no_pooling_b = "normal(-1.1, 1.5)"),
  prior_predictive = list(regulars = sum(reg), league_mean_regulars = as.list(qs0), spread_sd_regulars = as.list(sd0),
                          observed_mean = mean(obs_reg), observed_sd = sd(obs_reg)),
  posterior_predictive = list(sd_regulars_rep = as.list(quantile(sd_rep_reg, c(0.025, 0.5, 0.975))),
                              sd_regulars_obs = sd(obs[reg]),
                              p_sd_regulars = mean(sd_rep_reg >= sd(obs[reg])),
                              sd_all_rep = as.list(quantile(sd_rep_all, c(0.025, 0.5, 0.975))),
                              sd_all_obs = sd(obs), p_sd_all = mean(sd_rep_all >= sd(obs))),
  one_season = list(mu = sm(as.numeric(mu1)), sigma = sm(as.numeric(sig1)), diagnostics = diag_of(m_hier)),
  two_season = list(rho = sm(rho), mu_2025 = sm(mu2), sigma_2025 = sm(sig2), diagnostics = diag_of(m_two)),
  pooled = list(diagnostics = diag_of(m_pool)), no_pooling = list(diagnostics = diag_of(m_nopool)),
  loo = loo_tbl)
write_json(res, file.path(OUT, "brms_fit.json"), auto_unbox = TRUE, digits = NA, pretty = TRUE)
cat("wrote", file.path(OUT, "brms_fit.json"), "\n")
print(cmp)
str(res[c("one_season", "two_season")])
