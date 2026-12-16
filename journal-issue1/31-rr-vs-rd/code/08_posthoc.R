# POST HOC analyses (not in PLAN.txt; added at write-up, after the planned results were seen).
#  1. Inverse-variance fixed-effect RR and RD (separates the weighting from the random-effects variance).
#  2. Yardsticks: how often other analytic choices change the significance verdict on the same analyses.
#  3. Observed minus simulated significance discordance (paired, cluster bootstrap).
#  4. Direction discordance by whether either estimate is significant.
# Usage: PAIRWISE70_DIR=<folder> Rscript 08_posthoc.R   (after 01, 02, 03 and 03b)
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
source(file.path(HERE, "common.R"))
RES <- normalizePath(file.path(HERE, "..", "results"))
S <- read.csv(file.path(RES, "primary_set.csv"), stringsAsFactors = FALSE)
S$cd <- sub("_pub.*", "", S$review)
FE <- matrix(NA_real_, nrow(S), 4, dimnames = list(NULL, c("fe_RR_est", "fe_RR_p", "fe_RD_est", "fe_RD_p")))
cur <- ""
for (i in seq_len(nrow(S))) {
  s <- S[i, ]
  if (s$review != cur) { e <- new.env(); load(file.path(DATA, paste0(s$review, ".rda")), envir = e); d <- get(ls(e)[1], e); cur <- s$review }
  x <- d[d$Analysis.group == s$group & d$Analysis.number == s$number, ]
  a1 <- as.numeric(x$Experimental.cases); n1 <- as.numeric(x$Experimental.N); a2 <- as.numeric(x$Control.cases); n2 <- as.numeric(x$Control.N)
  use <- is.finite(a1) & is.finite(n1) & is.finite(a2) & is.finite(n2) & n1 > 0 & n2 > 0 & a1 >= 0 & a2 >= 0 & a1 <= n1 & a2 <= n2
  use <- use & !((a1 == 0 & a2 == 0) | (a1 == n1 & a2 == n2))
  r <- fit1(a1[use], n1[use], a2[use], n2[use], "RR", method = "FE")
  q <- fit1(a1[use], n1[use], a2[use], n2[use], "RD", method = "FE")
  FE[i, ] <- c(r$est, r$p, q$est, q$p)
}
S <- cbind(S, FE)
write.csv(S[, c("review", "group", "number", colnames(FE))], file.path(RES, "posthoc_fixed_iv.csv"), row.names = FALSE)

set.seed(20261209)
boot <- function(x, cl, B = 2000) {      # cluster percentile bootstrap of a mean, resampling review ids
  ok <- !is.na(x); x <- x[ok]; idx <- split(seq_along(x), cl[ok])
  num <- vapply(idx, function(i) sum(x[i]), 0); den <- vapply(idx, length, 0); n <- length(idx)
  bs <- replicate(B, { k <- sample.int(n, n, TRUE); sum(num[k]) / sum(den[k]) })
  list(est = sum(num) / sum(den), lo = unname(quantile(bs, .025)), hi = unname(quantile(bs, .975)), num = sum(num), n = sum(den))
}
sg <- function(v) S[[v]] < 0.05
differ <- function(a, b) as.numeric(sg(a) != sg(b))
pairs <- list(
  "RR vs RD, Mantel-Haenszel fixed effect"        = c("mh_RR_p", "mh_RD_p"),
  "RR vs RD, inverse-variance fixed effect"       = c("fe_RR_p", "fe_RD_p"),
  "RR vs RD, DerSimonian-Laird random effects"    = c("dl_RR_p", "dl_RD_p"),
  "RR vs RD, REML random effects (primary)"       = c("reml_RR_p", "reml_RD_p"),
  "RR vs RD, REML with Hartung-Knapp"             = c("knha_RR_p", "knha_RD_p"),
  "RR vs OR, REML random effects"                 = c("reml_RR_p", "reml_OR_p"),
  "RR of events vs RR of non-events, REML"        = c("reml_RR_p", "flip_RR_p"),
  "RR: REML random effects vs Mantel-Haenszel fixed effect" = c("reml_RR_p", "mh_RR_p"),
  "RD: REML random effects vs Mantel-Haenszel fixed effect" = c("reml_RD_p", "mh_RD_p"),
  "RR: REML vs DerSimonian-Laird"                 = c("reml_RR_p", "dl_RR_p"),
  "RR: REML without vs with Hartung-Knapp"        = c("reml_RR_p", "knha_RR_p"))
Y <- do.call(rbind, lapply(names(pairs), function(nm) data.frame(comparison = nm, boot(differ(pairs[[nm]][1], pairs[[nm]][2]), S$cd))))
write.csv(Y, file.path(RES, "posthoc_yardsticks.csv"), row.names = FALSE); print(Y)

dirx <- function(a, b) as.numeric(sign(S[[a]]) != sign(S[[b]]))
D <- data.frame(method = c("Mantel-Haenszel fixed effect", "inverse-variance fixed effect", "DerSimonian-Laird", "REML random effects"),
  do.call(rbind, lapply(list(c("mh_RR_est", "mh_RD_est"), c("fe_RR_est", "fe_RD_est"), c("dl_RR_est", "dl_RD_est"), c("reml_RR_est", "reml_RD_est")),
                        function(v) data.frame(boot(dirx(v[1], v[2]), S$cd)))))
write.csv(D, file.path(RES, "posthoc_direction.csv"), row.names = FALSE); print(D)

dd <- sign(S$reml_RR_est) != sign(S$reml_RD_est)
both_ci_null <- !sg("reml_RR_p") & !sg("reml_RD_p")
J <- list(n_direction_discordant = sum(dd), n_direction_discordant_neither_significant = sum(dd & both_ci_null),
          n_direction_discordant_any_significant = sum(dd & !both_ci_null),
          n_mh_missing_RR = sum(is.na(S$mh_RR_p)), n_mh_missing_RD = sum(is.na(S$mh_RD_p)))

# observed minus simulated, same 1,500 analyses (paired by analysis, resampling review ids)
samp <- read.csv(file.path(RES, "sim_sample.csv"))
Sm <- do.call(rbind, lapply(list.files(file.path(RES, "sim"), pattern = "rds$", full.names = TRUE), readRDS))
obs <- merge(samp, S[, c("review", "group", "number", "cd", "reml_RR_p", "reml_RD_p")], by = c("review", "group", "number"))
obs$o <- as.numeric((obs$reml_RR_p < .05) != (obs$reml_RD_p < .05))
ex <- list()
for (sc in c("RRconst", "RDconst", "null")) {
  m <- merge(obs, Sm[Sm$scenario == sc, c("review", "group", "number", "sigx")], by = c("review", "group", "number"))
  ex[[sc]] <- boot(m$o - m$sigx, m$cd)
}
J$observed_minus_simulated <- ex
J$sim_analyses <- nrow(obs); J$sim_replicates_min <- min(Sm$reps_ok); J$sim_replicates_median <- median(Sm$reps_ok)
J$sim_rows_per_scenario <- as.list(table(Sm$scenario))
write(toJSON(J, digits = 6, auto_unbox = TRUE, pretty = TRUE), file.path(RES, "posthoc.json")); print(J)

# PLANNED negative control (PLAN N2), reported late: RR of non-events against RD. Computed last so that the random
# number sequence, and therefore every interval above, is the same as before.
Y <- rbind(Y, data.frame(comparison = "RR of non-events vs RD, REML random effects", boot(differ("flip_RR_p", "reml_RD_p"), S$cd)))
write.csv(Y, file.path(RES, "posthoc_yardsticks.csv"), row.names = FALSE)
