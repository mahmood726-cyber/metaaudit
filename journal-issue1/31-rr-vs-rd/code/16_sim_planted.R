# POST HOC positive control for the constant-effect benchmark (added 17 December 2026).
# Question: would the benchmark's disagreement rise if the treatment effect did vary between studies?
# Same 2,877 analyses, control-group risks, matched factor 0.7 and 40 replicates as 03c_sim_matched.R, with a study-specific
# effect drawn afresh in every replicate:
#   RR truth: log RR_i = 0.7*log(RR) + u_i,  u_i ~ N(0, s^2), s = 0, 0.1, 0.3, 0.5
#   RD truth: RD_i     = 0.7*RD      + u_i,  u_i ~ N(0, s^2), s = 0, 0.01, 0.03, 0.05
# Treated risks are limited as in 03c. s = 0 is the constant-effect case drawn again with these seeds.
# Reading rule, written before the first run: the benchmark is said to respond to a planted variation if disagreement
# exceeds the s = 0 value by more than 1.5 points (about the half-width of the observed-minus-simulated intervals).
# Seeds: 20261217 + index of the analysis in primary_set.csv.
# Usage: PAIRWISE70_DIR=<folder> Rscript 16_sim_planted.R <worker 0..W-1> <n_workers>; then Rscript 16_sim_planted.R summary
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
args <- commandArgs(TRUE)
source(file.path(HERE, "fastreml.R"))
RES <- normalizePath(file.path(HERE, "..", "results")); OUT <- file.path(RES, "sim_planted"); dir.create(OUT, showWarnings = FALSE)
S <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
REPS <- 40
SPREAD <- list(RR = c(0, 0.1, 0.3, 0.5), RD = c(0, 0.01, 0.03, 0.05))

if (args[1] != "summary") {
  wi <- as.integer(args[1]); nw <- as.integer(args[2])
  DATA <- Sys.getenv("PAIRWISE70_DIR")
  if (!nzchar(DATA)) stop("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
  out <- list(); cur <- ""
  for (i in which((seq_len(nrow(S)) - 1) %% nw == wi)) {
    s <- S[i, ]
    if (s$review != cur) { e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e); cur <- s$review }
    x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, ]
    a1 <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); a2 <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
    use <- is.finite(a1) & is.finite(n1) & is.finite(a2) & is.finite(n2) & n1 > 0 & n2 > 0 & a1 >= 0 & a2 >= 0 & a1 <= n1 & a2 <= n2
    use <- use & !((a1 == 0 & a2 == 0) | (a1 == n1 & a2 == n2))
    n1 <- n1[use]; n2 <- n2[use]; p2 <- (a2[use] + 0.5) / (n2 + 1); k <- length(n1)
    stopifnot(k == s$k_p1)
    set.seed(20261217 + i)
    for (truth in names(SPREAD)) for (sp in SPREAD[[truth]]) {
      res <- matrix(NA, REPS, 6)
      for (r in seq_len(REPS)) {
        u <- rnorm(k, 0, sp)
        p1 <- if (truth == "RR") pmin(0.99, exp(0.7 * s$reml_RR_est + u) * p2) else pmin(0.999, pmax(0.001, p2 + 0.7 * s$reml_RD_est + u))
        b1 <- rbinom(k, n1, p1); b2 <- rbinom(k, n2, p2)
        z <- (b1 == 0 & b2 == 0) | (b1 == n1 & b2 == n2); if (sum(!z) < 3) next
        res[r, ] <- fast_rr_rd(b1[!z], n1[!z], b2[!z], n2[!z])
      }
      v <- !is.na(res[, 1])
      if (sum(v) == 0) next
      sRR <- res[v, 2] < 0.05; sRD <- res[v, 4] < 0.05
      out[[length(out) + 1]] <- data.frame(review = s$review, group = s$group, number = s$number, truth = truth, spread = sp,
        reps_ok = sum(v), sigx = mean(sRR != sRD), sigRR = mean(sRR), sigRD = mean(sRD), sigany = mean(sRR | sRD))
    }
  }
  saveRDS(do.call(rbind, out), file.path(OUT, sprintf("worker%02d_of_%02d.rds", wi, nw)))
  cat("worker", wi, "done\n")
} else {
  Sm <- do.call(rbind, lapply(list.files(OUT, pattern = "rds$", full.names = TRUE), readRDS))
  key <- function(d) paste(d$review, d$group, d$number)
  S$cd <- sub("_pub.*", "", S$review)
  obs <- mean((S$reml_RR_p < 0.05) != (S$reml_RD_p < 0.05))
  boot <- function(x, cl, B = 2000) {   # resample reviews
    set.seed(20261217); idx <- split(seq_along(x), cl); num <- vapply(idx, function(i) sum(x[i]), 0); den <- vapply(idx, length, 0); n <- length(idx)
    bs <- replicate(B, { k <- sample.int(n, n, TRUE); sum(num[k]) / sum(den[k]) })
    list(est = sum(num) / sum(den), lo = unname(quantile(bs, .025)), hi = unname(quantile(bs, .975)))
  }
  rows <- list()
  for (truth in names(SPREAD)) {
    base <- Sm[Sm$truth == truth & Sm$spread == 0, ]
    for (sp in SPREAD[[truth]]) {
      d <- Sm[Sm$truth == truth & Sm$spread == sp, ]
      j <- match(key(d), key(base)); cl <- S$cd[match(key(d), key(S))]
      both <- !is.na(j)
      rise <- boot(d$sigx[both] - base$sigx[j[both]], cl[both])
      rows[[length(rows) + 1]] <- data.frame(truth = truth, spread = sp, n = nrow(d), sigx = mean(d$sigx), sigRR = mean(d$sigRR), sigRD = mean(d$sigRD),
        one_of_any = sum(d$sigx) / sum(d$sigany), rise = rise$est, rise_lo = rise$lo, rise_hi = rise$hi,
        mcse = sqrt(sum(d$sigx * (1 - d$sigx) / pmax(d$reps_ok - 1, 1))) / nrow(d))
    }
  }
  T <- do.call(rbind, rows); print(T)
  write(toJSON(list(observed = obs, reps = REPS, rule_points = 1.5, scenarios = T), auto_unbox = TRUE, digits = 8, pretty = TRUE),
        file.path(RES, "sim_planted.json"))
}
