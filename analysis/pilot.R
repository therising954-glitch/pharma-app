# Reproducible analysis for the PharmaMnemonic retention pilot.
# Primary: paired-samples Hedges' g with 10k-resample bootstrap 95% CI.
# Robustness: linear mixed-effects model with participant as random intercept.
#
# Usage:
#   Rscript analysis/pilot.R data/pilot.csv
#
# Expected columns in pilot.csv:
#   participant_id, condition (pm|control), day7_acc, day14_acc,
#   nasa_mental, nasa_effort, confidence

suppressPackageStartupMessages({
  library(boot)
  library(dplyr)
  library(tidyr)
  library(lme4)
  library(lmerTest)
})

args <- commandArgs(trailingOnly = TRUE)
path <- if (length(args) > 0) args[1] else "data/pilot.csv"
d <- read.csv(path, stringsAsFactors = FALSE)

set.seed(20260720L)

# --- Hedges' g on paired within-subject differences ---
hedges_g_paired <- function(x, y) {
  diff <- x - y
  m <- mean(diff); sd_d <- sd(diff); n <- length(diff)
  # Small-sample bias correction (Hedges 1981).
  J <- 1 - 3 / (4 * (n - 1) - 1)
  (m / sd_d) * J
}

paired_boot <- function(x, y, R = 10000) {
  stat <- function(data, idx) hedges_g_paired(data$x[idx], data$y[idx])
  bs <- boot(data = data.frame(x = x, y = y), statistic = stat, R = R)
  ci <- boot.ci(bs, type = "perc")$percent[4:5]
  list(g = as.numeric(bs$t0), lo = ci[1], hi = ci[2])
}

wide <- d %>%
  pivot_wider(id_cols = participant_id, names_from = condition,
              values_from = c(day7_acc, day14_acc, nasa_mental,
                              nasa_effort, confidence))

outcomes <- list(
  "Day 7 cued recall"  = c("day7_acc_pm",  "day7_acc_control"),
  "Day 14 free recall" = c("day14_acc_pm", "day14_acc_control"),
  "NASA Mental Demand" = c("nasa_mental_pm", "nasa_mental_control"),
  "NASA Effort"        = c("nasa_effort_pm", "nasa_effort_control"),
  "Confidence"         = c("confidence_pm", "confidence_control"))

cat("Primary paired-samples Hedges' g with 10k-resample bootstrap 95% CI\n")
cat(strrep("=", 68), "\n", sep = "")
for (name in names(outcomes)) {
  cols <- outcomes[[name]]
  r <- paired_boot(wide[[cols[1]]], wide[[cols[2]]], R = 10000)
  cat(sprintf("%-22s  g = %5.2f   95%% CI [%5.2f, %5.2f]\n",
              name, r$g, r$lo, r$hi))
}

# --- Robustness: linear mixed-effects model ---
cat("\nLinear mixed-effects robustness check (day 7 accuracy)\n")
cat(strrep("-", 68), "\n", sep = "")
long <- d %>%
  mutate(condition = factor(condition, levels = c("control", "pm")))
m7  <- lmer(day7_acc  ~ condition + (1 | participant_id), data = long)
m14 <- lmer(day14_acc ~ condition + (1 | participant_id), data = long)
print(summary(m7)$coefficients)
cat("\nDay 14 accuracy\n")
print(summary(m14)$coefficients)
