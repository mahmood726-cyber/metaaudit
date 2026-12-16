# Step 2c: simulation benchmark (plan S1-S3). Uses an own fast REML (agreement with metafor is checked over every analysis by 07_independent_check.py).
# Usage: Rscript 03_sim.R <worker 0..W-1> <n_workers>   (needs results/primary_set.csv from 02_summarize.R)
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
args <- commandArgs(TRUE); wi <- as.integer(args[1]); nw <- as.integer(args[2])
source(file.path(HERE, "fastreml.R"))
RES <- normalizePath(file.path(HERE, "..", "results")); dir.create(file.path(RES, "sim"), showWarnings = FALSE)
DATA <- Sys.getenv("PAIRWISE70_DIR")
if (!nzchar(DATA)) stop("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
S <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
set.seed(20261209); N <- min(1500, nrow(S)); samp <- S[sort(sample.int(nrow(S), N)), ]
if (wi == 0) write.csv(samp[, c("review", "group", "number")], file.path(RES, "sim_sample.csv"), row.names = FALSE)
chunks <- split(seq_len(N), ceiling(seq_len(N) / 25)); REPS <- 100
for (ci in seq_along(chunks)) {
  if ((ci - 1) %% nw != wi) next
  of <- file.path(RES, "sim", sprintf("chunk%03d.rds", ci)); if (file.exists(of)) next
  out <- list(); set.seed(20261209 + ci)
  for (i in chunks[[ci]]) {
    s <- samp[i, ]; e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e)
    x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, ]
    a1 <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); a2 <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
    use <- is.finite(a1) & is.finite(n1) & is.finite(a2) & is.finite(n2) & n1 > 0 & n2 > 0 & a1 >= 0 & a2 >= 0 & a1 <= n1 & a2 <= n2
    a1 <- a1[use]; n1 <- n1[use]; a2 <- a2[use]; n2 <- n2[use]
    dz <- (a1 == 0 & a2 == 0) | (a1 == n1 & a2 == n2); a1 <- a1[!dz]; n1 <- n1[!dz]; a2 <- a2[!dz]; n2 <- n2[!dz]
    p2 <- a2 / n2; rr <- exp(s$reml_RR_est); rd <- s$reml_RD_est
    # clipping as written in the plan (S1); the first run clipped to [0, 1] instead
    scen <- list(RRconst = pmin(0.99, rr * p2), RDconst = pmin(0.999, pmax(0.001, p2 + rd)), null = p2)
    for (sc in names(scen)) {
      p1 <- scen[[sc]]; res <- matrix(NA, REPS, 6)
      for (r in seq_len(REPS)) {
        b1 <- rbinom(length(n1), n1, p1); b2 <- rbinom(length(n2), n2, p2)
        z <- (b1 == 0 & b2 == 0) | (b1 == n1 & b2 == n2); if (sum(!z) < 3) next
        f <- fast_rr_rd(b1[!z], n1[!z], b2[!z], n2[!z]); res[r, ] <- f
      }
      v <- !is.na(res[, 1])
      if (sum(v) == 0) next
      sRR <- res[v, 2] < 0.05; sRD <- res[v, 4] < 0.05
      out[[length(out) + 1]] <- data.frame(review = s$review, group = s$group, number = s$number, scenario = sc, reps_ok = sum(v),
        dir = mean(sign(res[v, 1]) != sign(res[v, 3]) & res[v, 1] != 0 & res[v, 3] != 0), sigx = mean(sRR != sRD), sigRR = mean(sRR), sigRD = mean(sRD),
        thr = mean((exp(res[v, 1]) < 0.8 | exp(res[v, 1]) > 1.25) != (abs(res[v, 3]) >= 0.02)))
    }
  }
  saveRDS(do.call(rbind, out), of); cat(format(Sys.time(), "%H:%M:%S"), "chunk", ci, "\n")
}
