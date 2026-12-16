# POST HOC analyses added after review (16 December 2026). Usage: PAIRWISE70_DIR=<folder> Rscript 14_posthoc_panel.R
#  1. Mantel-Haenszel random effects, as defined in "Statistical algorithms in Review Manager" (Deeks and Higgins):
#     inverse-variance weights 1/(SE^2 + tau2); DerSimonian-Laird tau2 with Q taken about the Mantel-Haenszel
#     fixed-effect estimate; Wald z interval. Study estimates use the same zero-cell rule as the main analysis.
#     The Mantel-Haenszel estimate is computed (a) without and (b) with 0.5 added to studies that have a zero cell.
#     The inverse-variance DerSimonian-Laird result is recomputed by the same code and compared with metafor's.
#  2. RR against RD by whether the counted event is the rarer or the commoner one (pooled control risk at most 0.5).
#  3. Significance disagreement by the difference in I-squared (RD minus RR).
#  4. Observed minus simulated disagreement in the group with the least spread of control-group risk.
#  5. Where the counted event is rare: the RR of non-events is close to a rescaled RD (no resampling).
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(HERE, "common.R"))
RES <- normalizePath(file.path(HERE, "..", "results"))
S <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
S$cd <- sub("_pub.*", "", S$review)

mh_est <- function(a, n1, c, n2, m) {
  N <- n1 + n2
  if (m == "RR") { R <- sum(a * n2 / N); Q <- sum(c * n1 / N); if (R <= 0 || Q <= 0) return(NA_real_); log(R / Q) }
  else sum((a * n2 - c * n1) / N) / sum(n1 * n2 / N)
}
dl_pool <- function(y, v, about) {      # DL tau2 with Q about `about`
  w <- 1 / v; Q <- sum(w * (y - about)^2)
  tau2 <- max(0, (Q - (length(y) - 1)) / (sum(w) - sum(w^2) / sum(w)))
  ws <- 1 / (v + tau2); mu <- sum(ws * y) / sum(ws)
  c(mu, 2 * pnorm(-abs(mu) * sqrt(sum(ws))))
}
cols <- c("est", "p")
nm <- as.vector(t(outer(c("mhre_RR", "mhre_RD", "mhrec_RR", "mhrec_RD", "ivdl_RR", "ivdl_RD"), cols, paste, sep = "_")))
M <- matrix(NA_real_, nrow(S), length(nm), dimnames = list(NULL, nm))
mh_gap <- 0
cur <- ""
for (i in seq_len(nrow(S))) {
  s <- S[i, ]
  if (s$review != cur) { e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e); cur <- s$review }
  x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, ]
  a <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); c_ <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
  use <- is.finite(a) & is.finite(n1) & is.finite(c_) & is.finite(n2) & n1 > 0 & n2 > 0 & a >= 0 & c_ >= 0 & a <= n1 & c_ <= n2
  use <- use & !((a == 0 & c_ == 0) | (a == n1 & c_ == n2))
  a <- a[use]; n1 <- n1[use]; c_ <- c_[use]; n2 <- n2[use]
  stopifnot(length(a) == s$k_p1)
  ad <- ifelse(a == 0 | c_ == 0 | a == n1 | c_ == n2, 0.5, 0)
  for (m in c("RR", "RD")) {
    es <- escalc(measure = m, ai = a, n1i = n1, ci = c_, n2i = n2, add = 1/2, to = "only0", drop00 = FALSE)
    ok <- is.finite(es$yi) & is.finite(es$vi) & es$vi > 0
    y <- es$yi[ok]; v <- es$vi[ok]
    raw <- mh_est(a, n1, c_, n2, m)
    if (m == "RR" && is.finite(raw) && is.finite(s$mh_RR_est)) mh_gap <- max(mh_gap, abs(raw - s$mh_RR_est))
    if (m == "RD") mh_gap <- max(mh_gap, abs(raw - s$mh_RD_est))
    if (is.finite(raw)) M[i, paste0("mhre_", m, "_", cols)] <- dl_pool(y, v, raw)
    cor <- mh_est(a + ad, n1 + 2 * ad, c_ + ad, n2 + 2 * ad, m)
    M[i, paste0("mhrec_", m, "_", cols)] <- dl_pool(y, v, cor)
    M[i, paste0("ivdl_", m, "_", cols)] <- dl_pool(y, v, sum(y / v) / sum(1 / v))
  }
}
S <- cbind(S, M)
write.csv(S[, c("review", "group", "number", nm)], file.path(RES, "posthoc_mh_random.csv"), row.names = FALSE)

set.seed(20261216)
boot <- function(x, cl, B = 2000) {      # cluster percentile bootstrap of a mean, resampling review ids
  ok <- !is.na(x); x <- x[ok]; idx <- split(seq_along(x), cl[ok])
  num <- vapply(idx, function(i) sum(x[i]), 0); den <- vapply(idx, length, 0); n <- length(idx)
  bs <- replicate(B, { k <- sample.int(n, n, TRUE); sum(num[k]) / sum(den[k]) })
  list(est = sum(num) / sum(den), lo = unname(quantile(bs, .025)), hi = unname(quantile(bs, .975)), num = sum(num), n = sum(den))
}
sg <- function(p) p < 0.05
J <- list()
mhr <- function(tag) {
  rr <- S[[paste0(tag, "_RR_p")]]; rd <- S[[paste0(tag, "_RD_p")]]
  list(sig = boot(as.numeric(sg(rr) != sg(rd)), S$cd),
       dir = boot(as.numeric(sign(S[[paste0(tag, "_RR_est")]]) != sign(S[[paste0(tag, "_RD_est")]])), S$cd))
}
J$mh_random <- mhr("mhre"); J$mh_random_corrected <- mhr("mhrec")
J$check_max_abs_diff_mh_fixed_vs_metafor <- mh_gap
J$check_ivdl_max_abs_diff_p_vs_metafor <- max(abs(S$ivdl_RR_p - S$dl_RR_p), abs(S$ivdl_RD_p - S$dl_RD_p))
J$check_ivdl_verdicts_differing <- sum(sg(S$ivdl_RR_p) != sg(S$dl_RR_p)) + sum(sg(S$ivdl_RD_p) != sg(S$dl_RD_p))

rare <- S$ctrl_mean <= 0.5              # the counted event is the rarer outcome
ev <- sg(S$reml_RR_p); non <- sg(S$flip_RR_p); rd <- sg(S$reml_RD_p)
stopifnot(!anyNA(rare), !anyNA(non))
grp <- function(x, i) boot(as.numeric(x[i]), S$cd[i])
J$rarity <- list(
  event_rarer = list(events = grp(ev != rd, rare), non_events = grp(non != rd, rare)),
  event_commoner = list(events = grp(ev != rd, !rare), non_events = grp(non != rd, !rare)),
  recoded_to_rarer = boot(as.numeric(ifelse(rare, ev, non) != rd), S$cd),
  recoded_to_commoner = boot(as.numeric(ifelse(rare, non, ev) != rd), S$cd))

dI <- S$reml_RD_I2 - S$reml_RR_I2
gap <- cut(dI, c(-Inf, -5, 5, 25, Inf), labels = c("lower_by_5_or_more", "within_5", "higher_5_to_25", "higher_over_25"))
J$i2_gap <- lapply(split(seq_len(nrow(S)), gap), function(i) grp(sg(S$reml_RR_p) != rd, i))

# lowest-spread group: observed minus simulated, paired by analysis
low <- S$ctrl_sd <= 0.05
obs <- data.frame(key = paste(S$review, S$group, S$number), cd = S$cd, o = as.numeric(sg(S$reml_RR_p) != rd), low = low)
Sm <- do.call(rbind, lapply(list.files(file.path(RES, "sim_matched"), "rds$", full.names = TRUE), readRDS))
fac <- fromJSON(file.path(RES, "sim_matched.json"))$matched_factor
J$lowest_spread <- lapply(setNames(c("RR", "RD"), c("RR", "RD")), function(t) {
  d <- Sm[Sm$scenario == paste0(t, "_", fac), ]; j <- match(paste(d$review, d$group, d$number), obs$key)
  k <- obs$low[j]; boot(obs$o[j][k] - d$sigx[k], obs$cd[j][k])
})
z <- function(p) qnorm(p / 2, lower.tail = FALSE)
low_risk <- S$ctrl_mean <= 0.10
one <- function(p) list(num = sum(sg(p[low_risk]) != rd[low_risk]), n = sum(low_risk), est = mean(sg(p[low_risk]) != rd[low_risk]),
  median_abs_z_difference = median(abs(z(p[low_risk]) - z(S$reml_RD_p[low_risk]))))
J$control_risk_at_most_0.10 <- list(events = one(S$reml_RR_p), non_events = one(S$flip_RR_p))
write(toJSON(J, digits = 8, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "posthoc_panel.json"))
cat(toJSON(J, digits = 4, auto_unbox = TRUE, pretty = TRUE))
