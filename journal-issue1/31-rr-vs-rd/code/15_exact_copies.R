# POST HOC sensitivity analysis added 17 Dec 2026 after review: exact copies.
# An exact copy is an analysis whose informative studies have the same 2x2 counts, study by study (in any order),
# as an earlier analysis of the same review (review number; a few reviews have more than one version in the files). The first of each set (order of primary_set.csv) is kept.
# The observed results and the already-saved constant-effect simulations (03c, not re-run) are summarised on the
# same reduced set. Writes aggregate numbers only (results/exact_copies.json); no per-analysis file is written.
# Needs primary_set.csv, posthoc_fixed_iv.csv, posthoc_mh_random.csv, sim_matched/*.rds and the data files.
# Usage: PAIRWISE70_DIR=<folder> Rscript 15_exact_copies.R
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
RES <- normalizePath(file.path(HERE, "..", "results"))
DATA <- Sys.getenv("PAIRWISE70_DIR")
if (!nzchar(DATA)) stop("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
P <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
P$cd <- sub("_pub.*", "", P$review)
key <- function(d) paste(d$review, d$group, d$number)

sig_ <- character(nrow(P)); cur <- ""
for (i in seq_len(nrow(P))) {
  s <- P[i, ]
  if (s$review != cur) { e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e); cur <- s$review }
  x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, ]
  a1 <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); a2 <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
  use <- is.finite(a1) & is.finite(n1) & is.finite(a2) & is.finite(n2) & n1 > 0 & n2 > 0 & a1 >= 0 & a2 >= 0 & a1 <= n1 & a2 <= n2
  use <- use & !((a1 == 0 & a2 == 0) | (a1 == n1 & a2 == n2))
  stopifnot(sum(use) == s$k_p1)
  sig_[i] <- paste(s$cd, paste(sort(paste(a1[use], n1[use], a2[use], n2[use])), collapse = ";"), sep = "|")
}
keep <- !duplicated(sig_)
Q <- P[keep, ]

boot <- function(x, cl, B = 2000) {
  set.seed(20261212); idx <- split(seq_along(x), cl); num <- vapply(idx, function(i) sum(x[i]), 0); den <- vapply(idx, length, 0); n <- length(idx)
  bs <- replicate(B, { k <- sample.int(n, n, TRUE); sum(num[k]) / sum(den[k]) })
  list(est = sum(num) / sum(den), lo = unname(quantile(bs, .025)), hi = unname(quantile(bs, .975)), num = sum(num), n = sum(den))
}

outcomes <- function(D) {
  sr <- D$reml_RR_p < 0.05; sd_ <- D$reml_RD_p < 0.05
  imp_rr <- exp(D$reml_RR_est) < 0.8 | exp(D$reml_RR_est) > 1.25; imp_rd <- abs(D$reml_RD_est) >= 0.02
  list(n = nrow(D), reviews = length(unique(D$cd)),
       dir = boot(as.numeric(sign(D$reml_RR_est) != sign(D$reml_RD_est)), D$cd),
       sigx = boot(as.numeric(sr != sd_), D$cd), thr = boot(as.numeric(imp_rr != imp_rd), D$cd),
       any_significant = sum(sr | sd_), one_only_share = sum(sr != sd_) / sum(sr | sd_),
       dir_with_any_significant = sum(sign(D$reml_RR_est) != sign(D$reml_RD_est) & (sr | sd_)))
}

# other pooling methods
disc <- function(D, rrp, rdp, rre, rde) {
  ok <- is.finite(D[[rrp]]) & is.finite(D[[rdp]])
  list(sig = boot(as.numeric((D[[rrp]][ok] < 0.05) != (D[[rdp]][ok] < 0.05)), D$cd[ok]),
       dir = mean(sign(D[[rre]][ok]) != sign(D[[rde]][ok]) & D[[rre]][ok] != 0 & D[[rde]][ok] != 0))
}
attach_ <- function(D, file) { X <- read.csv(file.path(RES, file), stringsAsFactors = FALSE); j <- match(key(D), key(X)); stopifnot(!anyNA(j)); cbind(D, X[j, -(1:3)]) }
methods <- function(D) {
  D <- attach_(attach_(D, "posthoc_fixed_iv.csv"), "posthoc_mh_random.csv")
  list(mh_fixed = disc(D, "mh_RR_p", "mh_RD_p", "mh_RR_est", "mh_RD_est"),
       mh_random = disc(D, "mhre_RR_p", "mhre_RD_p", "mhre_RR_est", "mhre_RD_est"),
       iv_fixed = disc(D, "fe_RR_p", "fe_RD_p", "fe_RR_est", "fe_RD_est"),
       dl = disc(D, "dl_RR_p", "dl_RD_p", "dl_RR_est", "dl_RD_est"),
       reml = disc(D, "reml_RR_p", "reml_RD_p", "reml_RR_est", "reml_RD_est"),
       knha = disc(D, "knha_RR_p", "knha_RD_p", "knha_RR_est", "knha_RD_est"))
}

# rarer against commoner counted outcome (same definition as 14: pooled control-group risk 0.5 or less)
rarity <- function(D) {
  rare <- D$ctrl_mean <= 0.5
  ev <- D$reml_RR_p < 0.05; ne <- D$flip_RR_p < 0.05; rd <- D$reml_RD_p < 0.05
  list(recoded_to_rarer = boot(as.numeric(ifelse(rare, ev, ne) != rd), D$cd),
       recoded_to_commoner = boot(as.numeric(ifelse(rare, ne, ev) != rd), D$cd),
       non_events_vs_rd = boot(as.numeric(ne != rd), D$cd))
}

# saved simulations, restricted to the same analyses
Sm <- do.call(rbind, lapply(list.files(file.path(RES, "sim_matched"), pattern = "rds$", full.names = TRUE), readRDS))
simsum <- function(D) {
  obs <- as.numeric((D$reml_RR_p < 0.05) != (D$reml_RD_p < 0.05))
  obs_sig <- mean(c(mean(D$reml_RR_p < 0.05), mean(D$reml_RD_p < 0.05)))
  one <- function(sc) {
    d <- Sm[Sm$scenario == sc, ]; j <- match(key(d), key(D)); d <- d[!is.na(j), ]; j <- j[!is.na(j)]
    stopifnot(nrow(d) == nrow(D))
    list(sigx = boot(d$sigx, D$cd[j]), observed_minus_simulated = boot(obs[j] - d$sigx, D$cd[j]),
         sigRR = mean(d$sigRR), sigRD = mean(d$sigRD), one_of_any = sum(d$sigx) / sum(d$sigany),
         mcse = sqrt(sum(d$sigx * (1 - d$sigx) / pmax(d$reps_ok - 1, 1))) / nrow(d))
  }
  sc <- unique(Sm$scenario); r <- setNames(lapply(sc, one), sc)
  fac <- c("1.0", "0.8", "0.7", "0.6")
  gap <- sapply(fac, function(f) mean(sapply(paste0(c("RR_", "RD_"), f), function(s) mean(c(r[[s]]$sigRR, r[[s]]$sigRD)))) - obs_sig)
  list(scenarios = r, significance_gap = as.list(gap), best_factor = fac[which.min(abs(gap))])
}

out <- list(definition = "identical 2x2 counts in every informative study, within one review (review number, across versions)",
            analyses_all = nrow(P), analyses_one_copy = nrow(Q), analyses_removed = nrow(P) - nrow(Q),
            analyses_in_a_set_with_copies = sum(sig_ %in% sig_[duplicated(sig_)]),
            reviews_with_copies = length(unique(P$cd[!keep])),
            all = outcomes(P), one_copy = outcomes(Q), methods = methods(Q), methods_all = methods(P),
            rarity = rarity(Q), sim_all = simsum(P), sim_one_copy = simsum(Q), r_version = as.character(getRversion()))
write(toJSON(out, auto_unbox = TRUE, digits = 10, pretty = TRUE), file.path(RES, "exact_copies.json"))
cat("all", nrow(P), "one copy", nrow(Q), "removed", nrow(P) - nrow(Q), "\n")
