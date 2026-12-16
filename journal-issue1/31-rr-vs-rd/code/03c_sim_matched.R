# POST HOC simulation (added after the original run 03_sim.R, which is kept and still reported).
# All primary analyses, 40 replicates. Differences from 03_sim.R: control-group risk smoothed to (c+0.5)/(n+1), so a
# study with no observed control events can still have events (under a common RR it was always double-zero before);
# pooled log RR / RD multiplied by 1, 0.8, 0.7 or 0.6, to match how often results are significant.
# Seeds: 20261212 + index of the analysis in primary_set.csv, so results do not depend on the number of workers.
# Usage: PAIRWISE70_DIR=<folder> Rscript 03c_sim_matched.R <worker 0..W-1> <n_workers>
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
args <- commandArgs(TRUE); wi <- as.integer(args[1]); nw <- as.integer(args[2])
source(file.path(HERE, "fastreml.R"))
RES <- normalizePath(file.path(HERE, "..", "results")); dir.create(file.path(RES, "sim_matched"), showWarnings = FALSE)
DATA <- Sys.getenv("PAIRWISE70_DIR")
if (!nzchar(DATA)) stop("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
S <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
REPS <- 40; FACTORS <- c(1, 0.8, 0.7, 0.6)
mine <- which((seq_len(nrow(S)) - 1) %% nw == wi)
out <- list(); cur <- ""
for (i in mine) {
  s <- S[i, ]
  if (s$review != cur) { e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e); cur <- s$review }
  x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, ]
  a1 <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); a2 <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
  use <- is.finite(a1) & is.finite(n1) & is.finite(a2) & is.finite(n2) & n1 > 0 & n2 > 0 & a1 >= 0 & a2 >= 0 & a1 <= n1 & a2 <= n2
  use <- use & !((a1 == 0 & a2 == 0) | (a1 == n1 & a2 == n2))
  n1 <- n1[use]; n2 <- n2[use]; p2 <- (a2[use] + 0.5) / (n2 + 1)
  stopifnot(length(n1) == s$k_p1)
  scen <- list(null = p2)
  for (f in FACTORS) {
    scen[[sprintf("RR_%.1f", f)]] <- pmin(0.99, exp(f * s$reml_RR_est) * p2)
    scen[[sprintf("RD_%.1f", f)]] <- pmin(0.999, pmax(0.001, p2 + f * s$reml_RD_est))
  }
  set.seed(20261212 + i)
  for (sc in names(scen)) {
    p1 <- scen[[sc]]; res <- matrix(NA, REPS, 6)
    for (r in seq_len(REPS)) {
      b1 <- rbinom(length(n1), n1, p1); b2 <- rbinom(length(n2), n2, p2)
      z <- (b1 == 0 & b2 == 0) | (b1 == n1 & b2 == n2); if (sum(!z) < 3) next
      res[r, ] <- fast_rr_rd(b1[!z], n1[!z], b2[!z], n2[!z])
    }
    v <- !is.na(res[, 1])
    if (sum(v) == 0) next
    sRR <- res[v, 2] < 0.05; sRD <- res[v, 4] < 0.05
    out[[length(out) + 1]] <- data.frame(review = s$review, group = s$group, number = s$number, scenario = sc, reps_ok = sum(v),
      dir = mean(sign(res[v, 1]) != sign(res[v, 3]) & res[v, 1] != 0 & res[v, 3] != 0), sigx = mean(sRR != sRD), sigRR = mean(sRR), sigRD = mean(sRD),
      sigany = mean(sRR | sRD), thr = mean((exp(res[v, 1]) < 0.8 | exp(res[v, 1]) > 1.25) != (abs(res[v, 3]) >= 0.02)))
  }
}
saveRDS(do.call(rbind, out), file.path(RES, "sim_matched", sprintf("worker%02d_of_%02d.rds", wi, nw)))
cat("worker", wi, "done\n")
