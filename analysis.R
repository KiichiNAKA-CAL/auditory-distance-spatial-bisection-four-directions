#!/usr/bin/env Rscript
# ==============================================================================
# Auditory distance perception in front, rear, above, and below: spatial bisection task
#
# This script reproduces the results of the spatial bisection task reported in the
# article: the numbers of participants and data sets, Table I, Table II, and Fig. 2.
#
# Run:      Rscript analysis.R      (from any folder; paths are relative to this file)
#
# Input:    data/spatial_bisection_trials.csv             all trials of the 100 data sets
#
# Output:   output/tables/individual_fits.csv             psychometric function of each data set
#           output/tables/sample_counts.csv               participants and data sets
#           output/tables/table1_descriptives.csv         Table I
#           output/tables/table2_condition_effect.csv     Table II, effect of condition
#           output/tables/table2_pairwise_comparisons.csv Table II, pairwise comparisons
#           output/tables/table2_bias_vs_zero.csv         Table II, bias tested against zero
#           output/figures/figure2_psychometric_bias_threshold.png    Fig. 2
#           output/sessionInfo.txt                        R and package versions
#
# Packages: readr, dplyr, tidyr, ggplot2, patchwork, lme4, lmerTest, emmeans
#
# A data set is one participant in one condition. The front and rear conditions were tested
# in the same experiment (front_rear); the above and below conditions were tested in one
# experiment each. Some participants took part in more than one experiment and have the same
# code in all of them.
# ==============================================================================

invisible(Sys.setlocale("LC_ALL", "en_US.UTF-8"))
suppressPackageStartupMessages({
  library(readr); library(dplyr); library(tidyr)
  library(ggplot2); library(patchwork)
  library(lme4); library(lmerTest); library(emmeans)
})
emm_options(lmer.df = "satterthwaite")

# ---- Paths ---------------------------------------------------------------------------------
script <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE))
script <- gsub("~+~", " ", script, fixed = TRUE)          # Rscript encodes spaces in the path
root   <- if (length(script)) dirname(normalizePath(script[1])) else getwd()
trials_file <- file.path(root, "data", "spatial_bisection_trials.csv")
table_dir   <- file.path(root, "output", "tables")
figure_dir  <- file.path(root, "output", "figures")
for (d in c(table_dir, figure_dir)) dir.create(d, showWarnings = FALSE, recursive = TRUE)

# ---- Conditions, colors, and symbols -------------------------------------------------------
CONDITIONS <- c("front", "rear", "above", "below")
MIDPOINT   <- 62                                          # physical midpoint of 20 and 104 cm
PROBES     <- c(32, 44, 56, 68, 80, 92)                   # probe distances (cm)

# Okabe-Ito colors; the bars are filled with a light opaque tint of the same color.
COLORS <- setNames(unname(palette.colors(palette = "Okabe-Ito", names = TRUE)[
  c("vermillion", "blue", "bluishgreen", "reddishpurple")]), CONDITIONS)
tint <- function(col, a = 0.55) {
  m <- grDevices::col2rgb(col) / 255
  setNames(grDevices::rgb(t(a * m + (1 - a))), names(col))
}
BAR_COLORS <- tint(COLORS)
SYMBOLS    <- setNames(c(21, 22, 24, 25), CONDITIONS)     # circle, square, triangles up and down

# Fig. 2 is drawn at its published size (two columns, 17 cm wide): text of 8 and 9 pt, and lines
# of at least 0.5 pt (a linewidth of 1 is 2.13 pt, so 0.24 is 0.51 pt).
FIG_WIDTH  <- 17 / 2.54                                   # inches
FIG_HEIGHT <- 2.4                                         # inches
THIN_LINE  <- 0.24

theme_set(theme_classic(base_size = 9, base_family = "Helvetica") +
  theme(panel.grid.major = element_line(colour = "grey85", linewidth = THIN_LINE),
        panel.grid.minor = element_blank(),
        axis.line = element_line(colour = "black", linewidth = 0.3),
        axis.ticks = element_line(colour = "black", linewidth = 0.3),
        axis.text = element_text(size = 8, colour = "black"),
        axis.title = element_text(size = 9, colour = "black"),
        plot.title = element_text(size = 9, colour = "black"),
        plot.title.position = "plot",
        plot.margin = margin(3, 3, 3, 3),
        legend.text = element_text(size = 8, colour = "black"),
        legend.key.size = unit(10, "pt")))


trials <- read_csv(trials_file, show_col_types = FALSE,
                   col_types = cols(is_practice = col_character())) |>
  filter(is_practice == "False")                          # practice trials are not analyzed

# ---- 1. Psychometric function of each data set --------------------------------------------
# Cumulative Gaussian fitted to the proportion of "far" responses at the six probe distances
# (binomial GLM with a probit link). PSE and threshold = mean and standard deviation of the
# fitted function; bias = PSE - 62 cm. Goodness of fit: R^2 between the observed and fitted
# proportions, tested on 4 df (number of probe distances minus two); the F test on (1, 4) df
# is the square of the t test on 4 df.
fit_psychometric <- function(d) {
  prop <- d |> group_by(probe_cm) |>
    summarise(k = sum(response_far), n = n(), .groups = "drop") |>
    mutate(p_obs = k / n)
  m <- glm(cbind(k, n - k) ~ probe_cm, family = binomial(link = "probit"), data = prop)
  a <- coef(m)[1]; b <- coef(m)[2]
  pse <- as.numeric(-a / b); sigma <- as.numeric(1 / b)
  p_fitted <- pnorm((prop$probe_cm - pse) / sigma)
  r2 <- 1 - sum((prop$p_obs - p_fitted)^2) / sum((prop$p_obs - mean(prop$p_obs))^2)
  f_fit <- (r2 / 1) / ((1 - r2) / (nrow(prop) - 2))
  tibble(n_trials = sum(prop$n), pse_cm = pse, bias_cm = pse - MIDPOINT, threshold_cm = sigma,
         r2 = r2, p_fit = pf(f_fit, 1, nrow(prop) - 2, lower.tail = FALSE),
         !!!setNames(as.list(prop$p_obs), paste0("prop_far_", prop$probe_cm, "cm")))
}

# Exclusion of single data sets: a negative slope (reversed responses) or a fit that is not
# significant (goodness-of-fit criterion). Other data sets of the same participant are kept.
fits <- trials |>
  group_by(experiment, participant, condition) |>
  group_modify(~ fit_psychometric(.x)) |>
  ungroup() |>
  mutate(excluded = case_when(threshold_cm < 0 ~ "negative slope",
                              p_fit > 0.05 ~ "goodness-of-fit criterion",
                              TRUE ~ "no"))
included <- fits |> filter(excluded == "no")

write_csv(fits |> arrange(participant, match(condition, CONDITIONS)) |> relocate(participant),
          file.path(table_dir, "individual_fits.csv"))

# ---- 2. Participants and data sets (Methods, Participants; Results, first paragraph) ------
n_experiments <- fits |> distinct(participant, experiment) |> count(participant) |> pull(n)
n_included    <- included |> count(participant) |> pull(n)
count_rows <- function(d, by, label) {
  n <- table(d[[by]])
  tibble(quantity = sprintf("%s: %s", label, names(n)), count = as.integer(n))
}
sample_counts <- bind_rows(
  tibble(quantity = "participants tested", count = length(n_experiments)),
  count_rows(fits |> distinct(participant, experiment) |>
               mutate(experiment = factor(experiment, c("front_rear", "above", "below"))),
             "experiment", "participants tested in the experiment"),
  tibble(quantity = c("participants tested in more than one experiment",
                      "participants tested in all three experiments",
                      "data sets"),
         count = c(sum(n_experiments > 1), sum(n_experiments == 3), nrow(fits))),
  count_rows(fits |> mutate(condition = factor(condition, CONDITIONS)),
             "condition", "data sets in the condition"),
  tibble(quantity = c("data sets excluded by the goodness-of-fit criterion",
                      "data sets excluded because of a negative slope",
                      "data sets analyzed",
                      "participants analyzed",
                      "participants analyzed in more than one condition"),
         count = c(sum(fits$excluded == "goodness-of-fit criterion"),
                   sum(fits$excluded == "negative slope"),
                   nrow(included), length(n_included), sum(n_included > 1))))
write_csv(sample_counts, file.path(table_dir, "sample_counts.csv"))

# ---- 3. Table I: means and between-participant 95% confidence intervals -------------------
ci95 <- function(x) qt(0.975, length(x) - 1) * sd(x) / sqrt(length(x))   # half-width

table1 <- included |>
  group_by(condition = factor(condition, CONDITIONS)) |>
  summarise(n = n(), mean_pse_cm = mean(pse_cm),
            mean_bias_cm = mean(bias_cm), bias_ci95_cm = ci95(bias_cm),
            mean_threshold_cm = mean(threshold_cm), threshold_ci95_cm = ci95(threshold_cm),
            mean_r2 = mean(r2), .groups = "drop")
write_csv(table1, file.path(table_dir, "table1_descriptives.csv"))

# ---- 4. Table II: linear mixed models of bias and threshold -------------------------------
# Fixed factor: condition. Random intercepts: participant, and participant within experiment
# (shared by the front and rear conditions). REML, Satterthwaite degrees of freedom.
# d = estimate / sqrt(sum of the variances of the two random intercepts and the residual).
# Confidence intervals are not corrected; p values are Holm-corrected over the six pairwise
# comparisons of each measure and over the four tests of the bias against zero.
fit_mixed_model <- function(measure, column) {
  d <- included |>
    transmute(participant = factor(participant), experiment = factor(experiment),
              condition = factor(condition, CONDITIONS), value = .data[[column]])
  m <- lmer(value ~ condition + (1 | participant) + (1 | participant:experiment),
            data = d, REML = TRUE)
  vc <- as.data.frame(VarCorr(m))
  variance <- setNames(vc$vcov, vc$grp)
  sd_total <- sqrt(variance[["participant"]] + variance[["participant:experiment"]] +
                     variance[["Residual"]])
  an <- anova(m)
  em <- emmeans(m, ~ condition)

  effect <- tibble(measure = measure, F = an[["F value"]][1], num_df = an$NumDF[1],
                   den_df = an$DenDF[1], p = an[["Pr(>F)"]][1],
                   sd_participant_cm = sqrt(variance[["participant"]]),
                   sd_participant_experiment_cm = sqrt(variance[["participant:experiment"]]),
                   sd_residual_cm = sqrt(variance[["Residual"]]), sd_total_cm = sd_total)
  pairwise <- as.data.frame(summary(pairs(em, adjust = "none"), infer = TRUE)) |>
    transmute(measure = measure, comparison = as.character(contrast), estimate_cm = estimate,
              se_cm = SE, df, ci95_lower_cm = lower.CL, ci95_upper_cm = upper.CL, t = t.ratio,
              p_uncorrected = p.value, p_holm = p.adjust(p.value, "holm"), d = estimate / sd_total)
  vs_zero <- as.data.frame(summary(em, infer = TRUE, null = 0, adjust = "none")) |>
    transmute(measure = measure, condition = as.character(condition), estimate_cm = emmean,
              se_cm = SE, df, ci95_lower_cm = lower.CL, ci95_upper_cm = upper.CL, t = t.ratio,
              p_uncorrected = p.value, p_holm = p.adjust(p.value, "holm"), d = emmean / sd_total)
  list(effect = effect, pairwise = pairwise, vs_zero = vs_zero)
}
lmm_bias      <- fit_mixed_model("bias", "bias_cm")
lmm_threshold <- fit_mixed_model("threshold", "threshold_cm")

table2_condition <- bind_rows(lmm_bias$effect, lmm_threshold$effect)
table2_pairwise  <- bind_rows(lmm_bias$pairwise, lmm_threshold$pairwise)
table2_vs_zero   <- lmm_bias$vs_zero
write_csv(table2_condition, file.path(table_dir, "table2_condition_effect.csv"))
write_csv(table2_pairwise, file.path(table_dir, "table2_pairwise_comparisons.csv"))
write_csv(table2_vs_zero, file.path(table_dir, "table2_bias_vs_zero.csv"))

# ---- 5. Fig. 2: psychometric functions, bias, and threshold -------------------------------
mean_ci <- function(d) {
  d |> group_by(condition) |>
    summarise(mean = mean(value), ci = ci95(value), .groups = "drop") |>
    mutate(lo = mean - ci, hi = mean + ci)
}
fig_data <- included |> mutate(condition = factor(condition, CONDITIONS))

# (A) means across participants of the fitted functions (lines) and of the observed
# proportions (symbols, displaced horizontally)
curves <- fig_data |> select(participant, condition, pse_cm, threshold_cm) |>
  crossing(x = seq(26, 98, by = 0.5)) |>
  mutate(value = pnorm((x - pse_cm) / threshold_cm)) |>
  group_by(x) |> group_modify(~ mean_ci(.x)) |> ungroup()
points <- fig_data |> select(participant, condition, starts_with("prop_far_")) |>
  pivot_longer(starts_with("prop_far_"), names_to = "probe_cm", values_to = "value") |>
  mutate(probe_cm = as.numeric(gsub("prop_far_|cm", "", probe_cm))) |>
  group_by(probe_cm) |> group_modify(~ mean_ci(.x)) |> ungroup() |>
  mutate(x = probe_cm + (as.numeric(condition) - (length(CONDITIONS) + 1) / 2) * 1.2)

fig2a <- ggplot() +
  geom_hline(yintercept = 0.5, linetype = "dotted", colour = "black", linewidth = THIN_LINE) +
  geom_vline(xintercept = MIDPOINT, linetype = "dotted", colour = "black",
             linewidth = THIN_LINE) +
  geom_ribbon(data = curves, aes(x, ymin = lo, ymax = hi, fill = condition), alpha = 0.22) +
  geom_line(data = curves, aes(x, mean, colour = condition), linewidth = 0.612) +
  geom_errorbar(data = points, aes(x, ymin = lo, ymax = hi, colour = condition),
                width = 1.5, linewidth = 0.272) +
  geom_point(data = points, aes(x, mean, colour = condition, shape = condition),
             fill = "white", size = 1.496, stroke = 0.612) +
  scale_colour_manual(values = COLORS, name = NULL, drop = FALSE) +
  scale_shape_manual(values = SYMBOLS, name = NULL, drop = FALSE) +
  scale_fill_manual(values = COLORS, name = NULL, drop = FALSE) +
  scale_x_continuous(breaks = PROBES) +
  labs(x = "Probe distance (cm)", y = "P(\"closer to far reference\")",
       title = "A  Mean psychometric function (95% CI)") +
  theme(legend.position = "inside", legend.position.inside = c(0.84, 0.2),
        legend.background = element_blank())

# (B, C) means (bars), 95% confidence intervals, and individual participants (gray points). The
# points are jittered horizontally at random (fixed seed, applied in the row order of `fig_data`:
# experiment, participant, condition); their horizontal positions carry no information.
bar_panel <- function(column, ylab, title, zero_line, y_scale) {
  d <- fig_data |> select(participant, condition, value = all_of(column))
  s <- mean_ci(d)
  ggplot() +
    geom_col(data = s, aes(condition, mean, fill = condition), width = 0.6) +
    { if (zero_line) geom_hline(yintercept = 0, colour = "black", linewidth = THIN_LINE) } +
    geom_point(data = d, aes(condition, value),
               position = position_jitter(width = 0.12, height = 0, seed = 1),
               colour = "black", alpha = 0.2, size = 1.02) +
    geom_errorbar(data = s, aes(condition, ymin = lo, ymax = hi),
                  width = 0.15, linewidth = 0.408, colour = "black") +
    scale_fill_manual(values = BAR_COLORS, guide = "none", drop = FALSE) +
    scale_x_discrete(drop = FALSE) +
    y_scale +
    labs(x = NULL, y = ylab, title = title)
}
fig2b <- bar_panel("bias_cm", "Bias = PSE \u2212 62 cm (cm)", "B  Bias (PSE \u2212 midpoint)",
                   zero_line = TRUE,
                   y_scale = scale_y_continuous(expand = expansion(mult = c(0.05, 0.05))))
fig2c <- bar_panel("threshold_cm", "\u03c3 (cm)", "C  Threshold (\u03c3)", zero_line = FALSE,
                   y_scale = scale_y_continuous(limits = c(0, NA),
                                                expand = expansion(mult = c(0, 0.05))))

ggsave(file.path(figure_dir, "figure2_psychometric_bias_threshold.png"),
       (fig2a | fig2b | fig2c) + plot_layout(widths = c(1.5, 1, 1)),
       width = FIG_WIDTH, height = FIG_HEIGHT, dpi = 600, bg = "white")


# ---- 6. Session information and summary ----------------------------------------------------
writeLines(capture.output(sessionInfo()), file.path(root, "output", "sessionInfo.txt"))

options(width = 120)
show_table <- function(title, d, digits) {
  cat("\n", title, "\n", sep = "")
  d <- d |> mutate(across(any_of(c("p", "p_holm")),
                          ~ ifelse(.x < 0.001, "< .001", formatC(.x, digits = 3, format = "f"))),
                   across(where(is.double), ~ formatC(.x, digits = digits, format = "f")))
  print(as.data.frame(d), row.names = FALSE)
}
show_table("Participants and data sets", sample_counts, 0)
show_table("Table I (means and 95% CI half-widths)", table1, 2)
show_table("Table II: effect of condition",
           table2_condition |> transmute(measure, F, num_df = as.integer(num_df), den_df, p), 3)
show_table("Table II: pairwise comparisons", table2_pairwise |> select(-se_cm, -p_uncorrected), 3)
show_table("Table II: estimated marginal means of the bias vs. 0",
           table2_vs_zero |> select(-measure, -se_cm, -p_uncorrected), 3)
cat("\nTables and figures written to ", file.path(root, "output"), "\n", sep = "")
