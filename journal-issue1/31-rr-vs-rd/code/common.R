# Shared helpers for the RR vs RD study. Read-only use of the corpus.
suppressMessages(library(metafor))
ZCRIT <- qnorm(0.975)
DATA <- Sys.getenv("PAIRWISE70_DIR")
if (!nzchar(DATA)) stop("set PAIRWISE70_DIR to the folder holding the Pairwise70 .rda files")
# REML convergence. metafor's default threshold (1e-5, absolute) is too coarse for tau2 of risk differences,
# which is often of order 1e-3 or smaller; the first run (results/v1_default_tolerance) used the default.
# Fisher scoring is now started at the tau2 that maximises the restricted likelihood over a grid
# (fastreml.R; this also avoids stopping at a local maximum) and run to a threshold of 1e-10.
source(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), "fastreml.R"))
reml_ctl <- function(y, v) list(tau2.init = max(0, fast_reml(y, v)[["tau2"]]), threshold = 1e-10, maxiter = 1000, stepadj = 0.5)

# one fit: returns est, se, lo, hi, p, tau2, I2, k for a measure given counts
fit1 <- function(a1, n1, a2, n2, measure, method = "REML", knha = FALSE, mh = FALSE) {
  na <- list(est = NA_real_, se = NA_real_, lo = NA_real_, hi = NA_real_, p = NA_real_, tau2 = NA_real_, I2 = NA_real_, k = length(a1), conv = FALSE)
  if (length(a1) < 2) return(na)
  res <- tryCatch({
    if (mh) {
      m <- rma.mh(ai = a1, n1i = n1, ci = a2, n2i = n2, measure = measure, add = 1/2, to = "only0", drop00 = FALSE)
      list(est = as.numeric(m$beta), se = m$se, lo = m$ci.lb, hi = m$ci.ub, p = m$pval, tau2 = 0, I2 = NA_real_, k = m$k, conv = TRUE)
    } else {
      d <- escalc(measure = measure, ai = a1, n1i = n1, ci = a2, n2i = n2, add = 1/2, to = "only0", drop00 = FALSE)
      ok <- is.finite(d$yi) & is.finite(d$vi) & d$vi > 0
      d <- d[ok, ]
      if (nrow(d) < 2) stop("fewer than 2 usable")
      tst <- if (knha) "knha" else "z"
      ctl <- if (method == "REML") reml_ctl(d$yi, d$vi) else list()
      m <- tryCatch(rma(yi, vi, data = d, method = method, test = tst, control = ctl),
                    error = function(e) rma(yi, vi, data = d, method = method, test = tst,
                                            control = list(threshold = 1e-8, maxiter = 10000, stepadj = 0.25)))
      list(est = as.numeric(m$beta), se = m$se, lo = m$ci.lb, hi = m$ci.ub, p = m$pval, tau2 = m$tau2, I2 = m$I2, k = m$k, conv = TRUE)
    }
  }, error = function(e) na)
  res
}

flat <- function(prefix, r) { x <- r; names(x) <- paste0(prefix, "_", names(r)); x }
