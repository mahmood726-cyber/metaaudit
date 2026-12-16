# Own REML (Fisher scoring, truncated at 0) and RR/RD pipeline with the same corrections as the metafor analysis.
rll <- function(t, y, v) { w <- 1 / (v + t); mu <- sum(w * y) / sum(w); -0.5 * (sum(log(v + t)) + log(sum(w)) + sum(w * (y - mu)^2)) }
fast_reml <- function(y, v) {
  # Fisher scoring from the DL start (truncated at 0), then a safeguard: grid over tau2 plus optimize() in the best bracket;
  # the candidate with the highest restricted log-likelihood is kept (metafor's Fisher scoring can stop at a local maximum).
  k <- length(y); w0 <- 1 / v; mu0 <- sum(w0 * y) / sum(w0)
  tau2 <- max(0, (sum(w0 * (y - mu0)^2) - (k - 1)) / (sum(w0) - sum(w0^2) / sum(w0)))
  for (it in 1:200) {
    w <- 1 / (v + tau2); sw <- sum(w); mu <- sum(w * y) / sw
    score <- 0.5 * (sum(w^2 * (y - mu)^2) - sw + sum(w^2) / sw)
    info <- 0.5 * (sum(w^2) - 2 * sum(w^3) / sw + sum(w^2)^2 / sw^2)
    new <- max(0, tau2 + score / info)
    if (abs(new - tau2) < 1e-12) { tau2 <- new; break }
    tau2 <- new
  }
  up <- max(10 * var(y), 10 * max(v), 1e-8); g <- c(0, up * 10^seq(-8, 0, length.out = 60)); ll <- vapply(g, rll, 0, y = y, v = v)
  j <- which.max(ll); lo <- g[max(1, j - 1)]; hi <- g[min(length(g), j + 1)]
  op <- optimize(rll, c(lo, hi), y = y, v = v, maximum = TRUE, tol = 1e-12)
  cand <- c(tau2, op$maximum, 0); cl <- vapply(cand, rll, 0, y = y, v = v); tau2 <- cand[which.max(cl)]
  w <- 1 / (v + tau2); sw <- sum(w); mu <- sum(w * y) / sw; se <- sqrt(1 / sw)
  c(mu = mu, se = se, p = 2 * pnorm(-abs(mu / se)), tau2 = tau2)
}
yv <- function(a1, n1, a2, n2, m) {   # metafor escalc, add = 1/2, to = "only0"
  z <- a1 == 0 | a2 == 0 | a1 == n1 | a2 == n2
  b1 <- n1 - a1; b2 <- n2 - a2
  ad <- ifelse(z, 0.5, 0); A1 <- a1 + ad; B1 <- b1 + ad; A2 <- a2 + ad; B2 <- b2 + ad; N1 <- A1 + B1; N2 <- A2 + B2
  if (m == "RR") list(y = log(A1 / N1) - log(A2 / N2), v = 1 / A1 - 1 / N1 + 1 / A2 - 1 / N2)
  else list(y = A1 / N1 - A2 / N2, v = A1 * B1 / N1^3 + A2 * B2 / N2^3)
}
fast_rr_rd <- function(a1, n1, a2, n2) {
  r <- yv(a1, n1, a2, n2, "RR"); d <- yv(a1, n1, a2, n2, "RD")
  if (any(!is.finite(d$v)) || any(d$v <= 0)) { ok <- is.finite(d$v) & d$v > 0 & is.finite(r$v) & r$v > 0; if (sum(ok) < 3) return(rep(NA_real_, 6)); r$y <- r$y[ok]; r$v <- r$v[ok]; d$y <- d$y[ok]; d$v <- d$v[ok] }
  f1 <- fast_reml(r$y, r$v); f2 <- fast_reml(d$y, d$v)
  c(f1[["mu"]], f1[["p"]], f2[["mu"]], f2[["p"]], f1[["tau2"]], f2[["tau2"]])
}
