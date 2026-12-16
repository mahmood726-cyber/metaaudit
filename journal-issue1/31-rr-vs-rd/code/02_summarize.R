# Step 2b: discordance summaries with cluster bootstrap by review (CD id). Plan Q1-Q7, C1-C3, sensitivity (i)-(x), N1-N4.
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
RES <- normalizePath(file.path(HERE, "..", "results"))
fl <- list.files(file.path(RES, "fits"), pattern = "rds$", full.names = TRUE)
L <- lapply(fl, readRDS); cols <- unique(unlist(lapply(L, names)))
L <- lapply(L, function(r) { for (cc in setdiff(cols, names(r))) r[[cc]] <- NA; r[cols] })
A <- do.call(rbind, L); A$cd <- sub("_pub.*", "", A$review)
A$single_est <- A$n_subgroups <= 1 & !A$dup_study
A <- A[order(A$review, A$group, A$number), ]
write.csv(A, file.path(RES, "all_fits.csv"), row.names = FALSE)
set.seed(20261209)
cat("analyses:", nrow(A), " files:", length(unique(A$review)), " CD ids:", length(unique(A$cd)), "\n")

ok <- function(A, v, ms = c("RR", "RD")) Reduce(`&`, lapply(ms, function(m) is.finite(A[[paste0(v, "_", m, "_est")]]) & is.finite(A[[paste0(v, "_", m, "_p")]])))
disc <- function(A, v, alpha = 0.05, rrlim = 0.8, rdlim = 0.02, m1 = "RR", m2 = "RD") {
  e1 <- A[[paste0(v, "_", m1, "_est")]]; p1 <- A[[paste0(v, "_", m1, "_p")]]
  e2 <- A[[paste0(v, "_", m2, "_est")]]; p2 <- A[[paste0(v, "_", m2, "_p")]]
  s1 <- p1 < alpha; s2 <- p2 < alpha
  data.frame(
    dir = ifelse(e1 != 0 & e2 != 0, sign(e1) != sign(e2), NA),
    sigx = s1 != s2, sig1only = s1 & !s2, sig2only = s2 & !s1, opp = s1 & s2 & sign(e1) != sign(e2),
    sigany = s1 | s2, sigboth = s1 & s2,
    thr = if (m2 == "RD") (exp(e1) < rrlim | exp(e1) > 1 / rrlim) != (abs(e2) >= rdlim) else NA,
    rrimp = exp(e1) < rrlim | exp(e1) > 1 / rrlim, rdimp = if (m2 == "RD") abs(e2) >= rdlim else NA)
}
# cluster bootstrap proportion
cboot <- function(D, cl, B = 2000) {
  out <- list(); cls <- unique(cl); idx <- split(seq_along(cl), cl)
  for (nm in names(D)) {
    x <- D[[nm]]; num <- vapply(idx, function(i) sum(x[i], na.rm = TRUE), 0); den <- vapply(idx, function(i) sum(!is.na(x[i])), 0)
    est <- sum(num) / sum(den); n <- length(idx)
    bs <- replicate(B, { s <- sample.int(n, n, TRUE); sum(num[s]) / sum(den[s]) })
    out[[nm]] <- c(est = est, lo = unname(quantile(bs, 0.025, na.rm = TRUE)), hi = unname(quantile(bs, 0.975, na.rm = TRUE)), num = sum(num), den = sum(den))
  }
  as.data.frame(do.call(rbind, out))
}
prim <- function(A, v = "reml", ...) { s <- A[A$k_p1 >= 3 & A$single_est & ok(A, v), ]; list(df = s, D = disc(s, v, ...)) }
T <- list()
P <- prim(A); S <- P$df
cat("primary eligible analyses:", nrow(S), "reviews(CD):", length(unique(S$cd)), "\n")
T$eligibility <- data.frame(binary_analyses = nrow(A), k_p1_ge3 = sum(A$k_p1 >= 3, na.rm = TRUE), k_p1_ge3_single = sum(A$k_p1 >= 3 & A$single_est, na.rm = TRUE),
  primary_converged = nrow(S), reviews_cd = length(unique(S$cd)), files = length(unique(S$review)),
  not_single = sum(A$k_p1 >= 3 & !A$single_est, na.rm = TRUE), k_lt3 = sum(!(A$k_p1 >= 3), na.rm = TRUE),
  doublezero_studies_dropped = sum(S$n_doublezero), analyses_with_zero_cell = sum(S$any_zero_cell_p1), median_k = median(S$k_p1))
# C1 headline
b0 <- cboot(P$D, S$cd); T$primary <- cbind(measure = rownames(b0), b0)
# C3 macro mean by review: mean of per-CD proportions
macro <- function(D, cl) sapply(D, function(x) mean(tapply(x, cl, function(z) mean(z, na.rm = TRUE)), na.rm = TRUE))
T$macro <- data.frame(measure = names(P$D), macro_mean = macro(P$D, S$cd))
# C2 one-per-review
first <- S[!duplicated(S$cd), ]; first <- first[0, ]
S2 <- S[order(S$cd, S$group, S$number), ]; f1 <- S2[!duplicated(S2$cd), ]
Df1 <- disc(f1, "reml"); b3 <- cboot(Df1, f1$cd, 1000); T$first_per_review <- cbind(measure = rownames(b3), b3)
rp <- replicate(200, { ix <- tapply(seq_len(nrow(S)), S$cd, function(i) i[sample.int(length(i), 1)]); colMeans(disc(S[unlist(ix), ], "reml")[c("dir", "sigx", "opp", "thr", "sigany")], na.rm = TRUE) })
T$random_one_per_review <- data.frame(measure = rownames(rp), mean = rowMeans(rp), min = apply(rp, 1, min), max = apply(rp, 1, max))
# strata
S$ctrl_sd_cat <- cut(S$ctrl_sd, c(-Inf, 0.05, 0.10, Inf), labels = c("<=0.05", "0.05-0.10", ">0.10"))
S$ctrl_mean_cat <- cut(S$ctrl_mean, c(-Inf, 0.05, 0.20, Inf), labels = c("<=0.05", "0.05-0.20", ">0.20"))
S$k_cat <- cut(S$k_p1, c(2, 4, 9, 19, Inf), labels = c("3-4", "5-9", "10-19", ">=20"))
S$I2_cat <- cut(S$reml_RR_I2, c(-Inf, 25, 75, Inf), labels = c("<=25", "25-75", ">75"))
S$rare <- S$ctrl_max < 0.02
S$sparse <- S$any_zero_cell_p1
S$events_cat <- cut(S$total_events, c(-Inf, 20, 100, 500, Inf), labels = c("<=20", "21-100", "101-500", ">500"))
D <- P$D
strat <- function(var) { do.call(rbind, lapply(levels(factor(S[[var]])), function(l) { i <- which(as.character(S[[var]]) == l); if (!length(i)) return(NULL)
  b <- cboot(D[i, c("dir", "sigx", "thr", "sigany")], S$cd[i], 500); data.frame(stratum = var, level = l, n = length(i), outcome = rownames(b), b, row.names = NULL) })) }
T$strata <- do.call(rbind, lapply(c("ctrl_sd_cat", "ctrl_mean_cat", "k_cat", "I2_cat", "rare", "sparse", "events_cat"), strat))
# Q6 heterogeneity replication
dI <- S$reml_RD_I2 - S$reml_RR_I2
T$heterogeneity <- data.frame(n = nrow(S), median_I2_RR = median(S$reml_RR_I2, na.rm = TRUE), median_I2_RD = median(S$reml_RD_I2, na.rm = TRUE),
  share_RD_gt_RR_by5 = mean(dI > 5, na.rm = TRUE), share_RR_gt_RD_by5 = mean(dI < -5, na.rm = TRUE), share_tau2_0_RR = mean(S$reml_RR_tau2 == 0), share_tau2_0_RD = mean(S$reml_RD_tau2 == 0),
  median_I2_OR = median(S$reml_OR_I2, na.rm = TRUE))
# Q7
rrsig <- S$reml_RR_p < 0.05
T$q7 <- data.frame(n_rr_sig = sum(rrsig), share_rd_ci_includes_null = mean(S$reml_RD_p[rrsig] >= 0.05),
  n_rd_sig = sum(S$reml_RD_p < 0.05), share_rr_ci_includes_null_among_rd_sig = mean(S$reml_RR_p[S$reml_RD_p < 0.05] >= 0.05),
  median_abs_zRD_over_zRR = median(abs(qnorm(S$reml_RD_p / 2, lower.tail = FALSE) / qnorm(S$reml_RR_p / 2, lower.tail = FALSE)), na.rm = TRUE))
# 2x2 table & kappa
tab <- table(RRsig = S$reml_RR_p < 0.05, RDsig = S$reml_RD_p < 0.05); T$table2x2 <- as.data.frame(tab)
po <- sum(diag(tab)) / sum(tab); pe <- sum(rowSums(tab) * colSums(tab)) / sum(tab)^2; T$kappa <- data.frame(kappa = (po - pe) / (1 - pe), agreement = po)
# Negative controls N1 (RR vs OR), N2 (flipped RR vs RD), N3 rare stratum is in strata
N <- list()
Dn1 <- disc(S, "reml", m1 = "RR", m2 = "OR"); b1 <- cboot(Dn1[c("dir", "sigx", "sigany")], S$cd, 500); N$RR_vs_OR <- cbind(measure = rownames(b1), b1)
Sf <- A[A$k_p1 >= 3 & A$single_est & ok(A, "flip") & ok(A, "reml"), ]
Dfl <- data.frame(sigx_flipRR_vs_RD = (Sf$flip_RR_p < 0.05) != (Sf$reml_RD_p < 0.05), sigx_orig = (Sf$reml_RR_p < 0.05) != (Sf$reml_RD_p < 0.05),
                  sig_changes_by_flip = (Sf$flip_RR_p < 0.05) != (Sf$reml_RR_p < 0.05))
b2 <- cboot(Dfl, Sf$cd, 500); N$flip <- cbind(measure = rownames(b2), b2); T$negctrl <- N
# Sensitivity analyses
sens <- list()
add <- function(nm, df, v, ...) { if (nrow(df) == 0) return(); Dd <- disc(df, v, ...); b <- cboot(Dd[c("dir", "sigx", "opp", "thr")], df$cd, 500); sens[[nm]] <<- cbind(analysis = nm, n = nrow(df), measure = rownames(b), b, row.names = NULL) }
add("primary", S, "reml")
add("HKSJ (knha, no floor)", A[A$k_p1 >= 3 & A$single_est & ok(A, "knha"), ], "knha")
add("DL tau2", A[A$k_p1 >= 3 & A$single_est & ok(A, "dl"), ], "dl")
add("M-H fixed effect", A[A$k_p1 >= 3 & A$single_est & ok(A, "mh"), ], "mh")
add("S-all (no subgroup rule)", A[A$k_p1 >= 3 & ok(A, "reml"), ], "reml")
Sz <- A[A$k_p1 >= 3 & A$single_est & ok(A, "reml") & is.finite(A$dz_RD_est), ]; Sz$x_RD_est <- Sz$dz_RD_est; Sz$x_RD_p <- Sz$dz_RD_p; Sz$x_RR_est <- Sz$reml_RR_est; Sz$x_RR_p <- Sz$reml_RR_p
add("S-dz (RD keeps double-zero studies)", Sz, "x")
add("S-nocc (no correction, all 4 cells>0)", A[A$single_est & A$k_nocc >= 3 & ok(A, "nocc"), ], "nocc")
add("k>=10", S[S$k_p1 >= 10, ], "reml")
add("RD>=0.01, RR 0.9/1.11", S, "reml", rdlim = 0.01, rrlim = 0.9)
add("RD>=0.05, RR 0.8/1.25", S, "reml", rdlim = 0.05)
add("alpha=0.01", S, "reml", alpha = 0.01)
pubn <- suppressWarnings(as.numeric(sub(".*_pub([0-9]+)_.*", "\\1", S$review))); pubn[is.na(pubn)] <- 0
mx <- ave(pubn, S$cd, FUN = max); add("latest version per CD only", S[pubn == mx, ], "reml")
T$sensitivity <- do.call(rbind, sens)
# Descriptive: distribution of control sd
T$ctrl_desc <- data.frame(share_sd_gt_0.1 = mean(S$ctrl_sd > 0.1, na.rm = TRUE), share_sd_le_0.05 = mean(S$ctrl_sd <= 0.05, na.rm = TRUE), median_ctrl_mean = median(S$ctrl_mean), stored_rr_match_mean = mean(S$stored_rr_match, na.rm = TRUE),
  conv_fail_primary = sum(A$k_p1 >= 3 & A$single_est & !ok(A, "reml"), na.rm = TRUE))
for (nm in names(T)) { x <- T[[nm]]; if (is.data.frame(x)) write.csv(x, file.path(RES, paste0("sum_", nm, ".csv")), row.names = FALSE) }
write(toJSON(T, digits = 6, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "summary.json"))
write.csv(S, file.path(RES, "primary_set.csv"), row.names = FALSE)
cat("done\n")
