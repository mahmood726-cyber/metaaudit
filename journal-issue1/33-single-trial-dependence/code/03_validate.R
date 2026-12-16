# metafor repeat of the full and every leave-one-out fit. state: +1 / -1 significant by sign, 0 not significant.
suppressMessages({library(metafor); library(jsonlite)})
a <- commandArgs(trailingOnly = TRUE)
d <- fromJSON(a[1], simplifyVector = FALSE)
ctl <- list(threshold = 1e-10, maxiter = 1000, stepadj = 0.5)
st <- function(f) if (!is.na(f$pval) && f$pval < 0.05) sign(as.numeric(f$beta)) else 0
one <- function(y, v) {
  r <- tryCatch(rma(yi = y, vi = v, method = "REML", control = ctl), error = function(e) NULL)
  h <- tryCatch(rma(yi = y, vi = v, method = "REML", test = "knha", control = ctl), error = function(e) NULL)
  g <- rma(yi = y, vi = v, method = "DL")
  if (is.null(r) || is.null(h)) return(c(NA, NA, NA, NA, NA))
  # metafor can return a tiny positive value (for example 1e-11) at the boundary: treat it as zero
  hand <- if (r$tau2 > 1e-7 * min(v) && length(y) > 2) st(h) else st(r)
  c(r$tau2, hand, st(r), st(h), st(g))
}
out <- list(); n <- 0
for (e in d) {
  y <- unlist(e$yi); v <- unlist(e$vi)
  for (j in 0:length(y)) {
    keep <- if (j == 0) seq_along(y) else seq_along(y)[-j]
    res <- one(y[keep], v[keep]); n <- n + 1
    out[[n]] <- data.frame(ma_id = e$ma_id, omit = j, tau2 = res[1], handbook = res[2], wald = res[3], hksj = res[4], dl_wald = res[5])
  }
}
write.csv(do.call(rbind, out), a[2], row.names = FALSE)
writeLines(paste(R.version.string, "; metafor", as.character(packageVersion("metafor"))), paste0(a[2], ".version"))
