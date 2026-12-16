# Step 2f: exploratory (not in plan Q1-Q7; labelled exploratory in the paper). Where does significance discordance sit?
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
RES <- normalizePath(file.path(HERE, "..", "results"))
S <- read.csv(file.path(RES, "primary_set.csv")); S$cd <- sub("_pub.*", "", S$review)
zr <- qnorm(S$reml_RR_p / 2, lower.tail = FALSE); zd <- qnorm(S$reml_RD_p / 2, lower.tail = FALSE); sx <- (zr > 1.96) != (zd > 1.96)
J <- list()
J$max_z_discordant_summary <- as.list(summary(pmax(zr, zd)[sx])); J$min_z_discordant_summary <- as.list(summary(pmin(zr, zd)[sx]))
J$share_discordant_with_both_z_between_1_and_3 <- mean(pmin(zr, zd)[sx] > 1 & pmax(zr, zd)[sx] < 3)
J$share_discordant_with_one_z_within_0.5_of_1.96 <- mean(abs(pmax(zr,zd)[sx] - 1.96) < .5 | abs(pmin(zr,zd)[sx] - 1.96) < .5)
# proportion of ALL analyses with both z within [1.46, 2.46]
J$share_all_with_max_z_gt_1.46 <- mean(pmax(zr, zd) > 1.46)
dI <- S$reml_RD_I2 - S$reml_RR_I2; c1 <- cut(dI, c(-Inf, -5, 5, 25, Inf), labels = c("RD lower by >5", "within 5", "RD higher 5-25", "RD higher >25"))
J$sigx_by_I2_gap <- as.data.frame(table(gap = c1, disc = sx)); 
J$sigx_by_tau2zero <- as.data.frame(table(both_tau2_zero = (S$reml_RR_tau2 == 0 & S$reml_RD_tau2 == 0), disc = sx))
# by review measure, from the data-reader validation table
val <- read.csv(file.path(HERE, "..", "inputs", "validation_by_analysis.csv")); M <- merge(S, val[, c("review", "group", "number", "fixed_measure")], by = c("review", "group", "number"), all.x = TRUE)
J$review_measure_counts <- as.data.frame(table(M$fixed_measure, useNA = "a")); M$sx <- as.numeric((M$reml_RR_p < .05) != (M$reml_RD_p < .05)); J$sigx_by_review_measure <- data.frame(measure = sort(unique(M$fixed_measure)), n = as.vector(table(M$fixed_measure)), rate = as.vector(tapply(M$sx, M$fixed_measure, mean)))
# fixed-effect IV (tau2 forced 0) significance discordance is approximated by tau2==0 analyses
J$sigx_tau2_0_both <- mean(sx[S$reml_RR_tau2 == 0 & S$reml_RD_tau2 == 0]); J$n_tau2_0_both <- sum(S$reml_RR_tau2 == 0 & S$reml_RD_tau2 == 0)
# attrition
A <- read.csv(file.path(RES, "all_fits.csv")); J$attrition <- list(binary = nrow(A), usable_rows_lt3 = sum(A$usable_rows < 3), k_p1_lt3_after_dz = sum(A$k_p1 < 3), k_p1_lt3_because_dz = sum(A$usable_rows >= 3 & A$k_p1 < 3),
  k_ge3 = sum(A$k_p1 >= 3), multi_sub = sum(A$k_p1 >= 3 & A$n_subgroups > 1), dup_only = sum(A$k_p1 >= 3 & A$n_subgroups <= 1 & A$dup_study), primary = sum(A$k_p1 >= 3 & A$n_subgroups <= 1 & !A$dup_study))
# reviews: analyses per CD
J$analyses_per_cd <- as.list(summary(as.vector(table(S$cd))))
J$total_events_summary <- as.list(summary(S$total_events)); J$total_n_summary <- as.list(summary(S$total_n))
J$ctrl_mean_summary <- as.list(summary(S$ctrl_mean))
write(toJSON(J, digits = 5, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "mechanism.json")); print(J)
