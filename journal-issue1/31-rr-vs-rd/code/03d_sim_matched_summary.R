# Summarise 03c_sim_matched.R (POST HOC). Matched factor = the factor whose average of RR and RD significance frequency,
# over both constant-effect truths, is closest to the observed average. Usage: Rscript 03d_sim_matched_summary.R
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
RES <- normalizePath(file.path(HERE, "..", "results"))
Sm <- do.call(rbind, lapply(list.files(file.path(RES, "sim_matched"), pattern = "rds$", full.names = TRUE), readRDS))
P <- read.csv(file.path(RES, "primary_set.csv")); P$cd <- sub("_pub.*", "", P$review)
key <- function(d) paste(d$review, d$group, d$number)
sr <- P$reml_RR_p < 0.05; sd_ <- P$reml_RD_p < 0.05
P$sigx <- as.numeric(sr != sd_)
boot <- function(x, cl, B = 2000) {
  set.seed(20261212); idx <- split(seq_along(x), cl); num <- vapply(idx, function(i) sum(x[i]), 0); den <- vapply(idx, length, 0); n <- length(idx)
  bs <- replicate(B, { k <- sample.int(n, n, TRUE); sum(num[k]) / sum(den[k]) })
  list(est = sum(num) / sum(den), lo = unname(quantile(bs, .025)), hi = unname(quantile(bs, .975)))
}
ob <- boot(P$sigx, P$cd)
rows <- list(data.frame(scenario = "observed", n = nrow(P), dir = mean(sign(P$reml_RR_est) != sign(P$reml_RD_est)), sigx = ob$est, sigx_lo = ob$lo, sigx_hi = ob$hi,
  mcse = NA, sigRR = mean(sr), sigRD = mean(sd_), one_of_any = sum(P$sigx) / sum(sr | sd_), thr = mean((exp(P$reml_RR_est) < 0.8 | exp(P$reml_RR_est) > 1.25) != (abs(P$reml_RD_est) >= 0.02)),
  diff = NA, diff_lo = NA, diff_hi = NA, reps_median = NA))
for (sc in unique(Sm$scenario)) {
  d <- Sm[Sm$scenario == sc, ]; j <- match(key(d), key(P)); stopifnot(!anyNA(j))
  b <- boot(d$sigx, P$cd[j]); df <- boot(P$sigx[j] - d$sigx, P$cd[j])
  rows[[length(rows) + 1]] <- data.frame(scenario = sc, n = nrow(d), dir = mean(d$dir), sigx = b$est, sigx_lo = b$lo, sigx_hi = b$hi,
    mcse = sqrt(sum(d$sigx * (1 - d$sigx) / pmax(d$reps_ok - 1, 1))) / nrow(d), sigRR = mean(d$sigRR), sigRD = mean(d$sigRD),
    one_of_any = sum(d$sigx) / sum(d$sigany), thr = mean(d$thr), diff = df$est, diff_lo = df$lo, diff_hi = df$hi, reps_median = median(d$reps_ok))
}
T <- do.call(rbind, rows)
write.csv(T, file.path(RES, "sim_matched_summary.csv"), row.names = FALSE); print(T)
obs_sig <- mean(c(T$sigRR[1], T$sigRD[1]))
fac <- c("1.0", "0.8", "0.7", "0.6")
gap <- sapply(fac, function(f) { r <- T[T$scenario %in% paste0(c("RR_", "RD_"), f), ]; mean(c(r$sigRR, r$sigRD)) - obs_sig })
best <- fac[which.min(abs(gap))]
P$cat <- cut(P$ctrl_sd, c(-Inf, .05, .10, Inf), labels = c("<=0.05", "0.05-0.10", ">0.10"))
Sm$cat <- P$cat[match(key(Sm), key(P))]
bycat <- do.call(rbind, lapply(levels(P$cat), function(l) { g <- function(sc) mean(Sm$sigx[Sm$cat == l & Sm$scenario == sc])
  data.frame(cat = l, n_obs = sum(P$cat == l), observed = mean(P$sigx[P$cat == l]), RRconst = g(paste0("RR_", best)), RDconst = g(paste0("RD_", best)), null = g("null")) }))
write.csv(bycat, file.path(RES, "sim_matched_by_ctrl_sd.csv"), row.names = FALSE); print(bycat)
write(toJSON(list(matched_factor = best, mean_significance_gap = as.list(gap), reps = 40, max_mcse = max(T$mcse, na.rm = TRUE),
  r_version = as.character(getRversion())), auto_unbox = TRUE, digits = 8, pretty = TRUE), file.path(RES, "sim_matched.json"))
