# Sensitivity of the significance verdict to the choice of heterogeneity estimator and interval.
# Input: JSON from 10_sensitivity_export.py.  Output: one row per analysis and variant (CSV).
# Baseline = DerSimonian-Laird with Wald z interval (as in the first article).  Comparators:
#   REML_HKSJ_floor  = REML + Hartung-Knapp-Sidik-Jonkman (t, k-1), SE floored at the Wald SE at the same tau2 (the first article's rule)
#   REML_HKSJ_nofloor= REML + HKSJ, no floor (metafor test="knha")
#   REML_Wald        = REML + Wald z
#   DL_HKSJ_floor / DL_HKSJ_nofloor = DL tau2 + HKSJ
#   PM_HKSJ_floor / PM_HKSJ_nofloor = Paule-Mandel tau2 + HKSJ ; ML_Wald ; SJ_Wald
# Usage: Rscript 10_sensitivity.R in.json out.csv [light]   ("light" fits only DL Wald and REML HKSJ with/without floor)
suppressMessages({library(jsonlite); library(metafor)})
a <- commandArgs(trailingOnly = TRUE)
mas <- fromJSON(a[1], simplifyVector = FALSE)
light <- length(a) >= 3 && a[3] == "light"
fit <- function(yi, vi, m, test) tryCatch(suppressWarnings(rma(yi = yi, vi = vi, method = m, test = test)), error = function(e) NULL)
row <- function(id, v, r, k, ci_lo = r$ci.lb, ci_hi = r$ci.ub, se = r$se) data.frame(ma_id = id, variant = v, k = k,
  est = as.numeric(r$beta[1]), se = as.numeric(se), lo = as.numeric(ci_lo), hi = as.numeric(ci_hi), tau2 = as.numeric(r$tau2), stringsAsFactors = FALSE)
hk <- function(id, yi, vi, k, m, nm) {
  z <- fit(yi, vi, m, "z"); h <- fit(yi, vi, m, "knha"); out <- list()
  if (!is.null(h)) out[[1]] <- row(id, paste0(nm, "_HKSJ_nofloor"), h, k)
  if (!is.null(h) && !is.null(z)) {
    se <- as.numeric(h$se); lo <- h$ci.lb; hi <- h$ci.ub
    if (se < as.numeric(z$se)) { se <- as.numeric(z$se); tc <- qt(0.975, k - 1); lo <- as.numeric(z$beta[1]) - tc * se; hi <- as.numeric(z$beta[1]) + tc * se }
    out[[2]] <- row(id, paste0(nm, "_HKSJ_floor"), h, k, lo, hi, se)
  }
  out
}
res <- vector("list", length(mas) * 9); n <- 0
for (one in mas) {
  yi <- as.numeric(unlist(one$yi)); vi <- as.numeric(unlist(one$vi)); k <- length(yi); id <- one$ma_id
  if (k < 2) next
  b <- fit(yi, vi, "DL", "z"); if (is.null(b)) next
  n <- n + 1; res[[n]] <- row(id, "DL_Wald", b, k)
  for (nm in (if (light) "REML" else c("REML", "DL", "PM"))) for (r in hk(id, yi, vi, k, nm, nm)) { n <- n + 1; res[[n]] <- r }
  for (pr in (if (light) list() else list(c("REML", "REML_Wald"), c("ML", "ML_Wald"), c("SJ", "SJ_Wald")))) {
    r <- fit(yi, vi, pr[1], "z"); if (!is.null(r)) { n <- n + 1; res[[n]] <- row(id, pr[2], r, k) }
  }
}
out <- do.call(rbind, res[seq_len(n)])
write.csv(out, a[2], row.names = FALSE)
cat("rows", nrow(out), "\n")
