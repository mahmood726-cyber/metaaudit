# Step 2c-bis: combine simulation chunks; compare with observed rates on the same sample (plan S2).
suppressMessages(library(jsonlite))
HERE <- dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))
RES <- normalizePath(file.path(HERE, "..", "results"))
Sm <- do.call(rbind, lapply(list.files(file.path(RES, "sim"), pattern = "rds$", full.names = TRUE), readRDS))
samp <- read.csv(file.path(RES, "sim_sample.csv")); P <- read.csv(file.path(RES, "primary_set.csv"))
O <- merge(samp, P, by = c("review", "group", "number")); O$cd <- sub("_pub.*", "", O$review)
obs <- data.frame(scenario = "observed", n = nrow(O), dir = mean(sign(O$reml_RR_est) != sign(O$reml_RD_est) & O$reml_RR_est != 0 & O$reml_RD_est != 0),
  sigx = mean((O$reml_RR_p < 0.05) != (O$reml_RD_p < 0.05)), thr = mean((exp(O$reml_RR_est) < 0.8 | exp(O$reml_RR_est) > 1.25) != (abs(O$reml_RD_est) >= 0.02)))
cdmap <- setNames(sub("_pub.*", "", Sm$review), NULL); Sm$cd <- cdmap
agg <- function(d) data.frame(n = nrow(d), dir = mean(d$dir), sigx = mean(d$sigx), thr = mean(d$thr), sigRR = mean(d$sigRR), sigRD = mean(d$sigRD),
  mcse = sqrt(sum(d$sigx * (1 - d$sigx) / pmax(d$reps_ok - 1, 1))) / nrow(d))   # Monte Carlo SE of sigx
simsum <- do.call(rbind, lapply(split(Sm, Sm$scenario), function(d) { a <- agg(d); a$scenario <- d$scenario[1]
  # cluster bootstrap over CD ids for sigx
  idx <- split(seq_len(nrow(d)), d$cd); num <- vapply(idx, function(i) sum(d$sigx[i]), 0); den <- vapply(idx, length, 0)
  set.seed(1); bs <- replicate(1000, { s <- sample.int(length(idx), length(idx), TRUE); sum(num[s]) / sum(den[s]) }); a$sigx_lo <- quantile(bs, .025); a$sigx_hi <- quantile(bs, .975); a }))
# observed sigx boot on the same sample
idx <- split(seq_len(nrow(O)), O$cd); x <- as.numeric((O$reml_RR_p < 0.05) != (O$reml_RD_p < 0.05)); num <- vapply(idx, function(i) sum(x[i]), 0); den <- vapply(idx, length, 0)
set.seed(1); bs <- replicate(1000, { s <- sample.int(length(idx), length(idx), TRUE); sum(num[s]) / sum(den[s]) }); obs$sigx_lo <- quantile(bs, .025); obs$sigx_hi <- quantile(bs, .975)
obs$mcse <- NA
obs$sigRR <- mean(O$reml_RR_p < 0.05); obs$sigRD <- mean(O$reml_RD_p < 0.05)
out <- rbind(obs[names(simsum)[names(simsum) %in% names(obs)]], simsum[names(simsum)[names(simsum) %in% names(obs)]])
rownames(out) <- NULL; write.csv(out, file.path(RES, "sim_summary.csv"), row.names = FALSE); print(out)
# by control-risk spread category: observed vs simulated sigx
O$cat <- cut(O$ctrl_sd, c(-Inf, .05, .10, Inf), labels = c("<=0.05", "0.05-0.10", ">0.10"))
Sm <- merge(Sm, O[, c("review", "group", "number", "cat")], by = c("review", "group", "number"))
bycat <- do.call(rbind, lapply(levels(O$cat), function(l) data.frame(cat = l, n_obs = sum(O$cat == l), observed = mean(x[O$cat == l]),
  RRconst = mean(Sm$sigx[Sm$cat == l & Sm$scenario == "RRconst"]), RDconst = mean(Sm$sigx[Sm$cat == l & Sm$scenario == "RDconst"]), null = mean(Sm$sigx[Sm$cat == l & Sm$scenario == "null"]))))
write.csv(bycat, file.path(RES, "sim_by_ctrl_sd.csv"), row.names = FALSE); print(bycat)
