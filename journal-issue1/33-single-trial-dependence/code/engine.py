"""Random-effects meta-analysis, leave-one-study-out and chance benchmarks (numba).

Models (index m):
  0 handbook  REML; Hartung-Knapp (HKSJ) interval if tau2 > 0 and k > 2, otherwise Wald (z)   [PRIMARY]
  1 wald      REML, Wald
  2 hksj      REML, HKSJ always (no floor)
  3 hksj_floor REML, HKSJ with the variance factor floored at 1
  4 dl_wald   DerSimonian-Laird, Wald
  5 fixed     inverse-variance fixed effect, Wald
  6 handbook_p01  model 0 at alpha 0.01
  7 handbook_p10  model 0 at alpha 0.10
A "state" is +1 (significant, estimate > 0), -1 (significant, estimate < 0) or 0.
"""
import numpy as np
from numba import njit
from scipy.stats import t as tdist, norm

NM = 8
ALPHA = np.array([.05, .05, .05, .05, .05, .05, .01, .10])
MODEL_NAMES = ["handbook", "wald", "hksj", "hksj_floor", "dl_wald", "fixed", "handbook_p01", "handbook_p10"]
MAXDF = 3000


def crit_tables():
    """z critical values per model and t critical values per (model, df)."""
    z = norm.ppf(1 - ALPHA / 2)
    tt = np.zeros((NM, MAXDF + 1))
    for m in range(NM):
        tt[m, 1:] = tdist.ppf(1 - ALPHA[m] / 2, np.arange(1, MAXDF + 1))
    return z, tt


@njit(cache=True)
def reml_ll(y, v, tau2):
    """restricted log likelihood, up to a constant."""
    s1 = 0.0; sy = 0.0; sl = 0.0
    for i in range(y.shape[0]):
        w = 1.0 / (v[i] + tau2)
        s1 += w; sy += w * y[i]; sl += np.log(v[i] + tau2)
    mu = sy / s1
    q = 0.0
    for i in range(y.shape[0]):
        d = y[i] - mu
        q += d * d / (v[i] + tau2)
    return -0.5 * (sl + np.log(s1) + q)


@njit(cache=True)
def reml_search(y, v):
    """grid plus golden-section maximisation; used only when Fisher scoring does not converge."""
    lo = np.min(v); hi = np.max(v) + np.var(y)
    n = 80
    a0 = np.log(lo * 1e-6); a1 = np.log(hi * 100.0)
    best = -np.inf; ib = 0
    for g in range(n):
        val = reml_ll(y, v, np.exp(a0 + (a1 - a0) * g / (n - 1)))
        if val > best:
            best = val; ib = g
    a = a0 + (a1 - a0) * max(ib - 1, 0) / (n - 1)
    b = a0 + (a1 - a0) * min(ib + 1, n - 1) / (n - 1)
    r = 0.6180339887498949
    for it in range(60):
        c = b - r * (b - a); d = a + r * (b - a)
        if reml_ll(y, v, np.exp(c)) > reml_ll(y, v, np.exp(d)):
            b = d
        else:
            a = c
    return np.exp(0.5 * (a + b))


@njit(cache=True)
def reml_tau2(y, v, start):
    """REML between-study variance: Fisher scoring with step halving, a direct search if that does not
    converge, and a final check against the boundary tau2 = 0."""
    k = y.shape[0]
    tau2 = max(0.0, start)
    conv = False
    for it in range(200):
        s1 = 0.0; s2 = 0.0; s3 = 0.0; sy = 0.0
        for i in range(k):
            w = 1.0 / (v[i] + tau2)
            s1 += w; s2 += w * w; s3 += w * w * w; sy += w * y[i]
        mu = sy / s1
        yppy = 0.0
        for i in range(k):
            w = 1.0 / (v[i] + tau2)
            d = w * (y[i] - mu)
            yppy += d * d
        trp = s1 - s2 / s1
        trpp = s2 - 2.0 * s3 / s1 + (s2 / s1) ** 2
        score = yppy - trp
        if tau2 == 0.0 and score <= 0.0:
            conv = True
            break
        step = score / trpp
        new = tau2 + step
        h = 0
        while new < 0.0 and h < 60:
            step *= 0.5
            new = tau2 + step
            h += 1
        if new < 0.0:
            new = 0.0
        # relative criterion, so that the result does not depend on the outcome's units
        done = abs(new - tau2) <= 1e-10 * (new + trp / trpp)
        tau2 = new
        if done:
            conv = True
            break
    if not conv:
        tau2 = reml_search(y, v)
    if tau2 > 0.0 and (tau2 < 1e-7 * np.min(v) or reml_ll(y, v, 0.0) >= reml_ll(y, v, tau2)):
        tau2 = 0.0
    return tau2, True


@njit(cache=True)
def pooled(y, v, tau2):
    """weighted mean, sum of weights, weighted residual sum of squares."""
    s1 = 0.0; sy = 0.0
    for i in range(y.shape[0]):
        w = 1.0 / (v[i] + tau2)
        s1 += w; sy += w * y[i]
    mu = sy / s1
    q = 0.0
    for i in range(y.shape[0]):
        d = y[i] - mu
        q += d * d / (v[i] + tau2)
    return mu, s1, q


@njit(cache=True)
def states(y, v, z, tt, out):
    """fill out[0:NM] with the state under each model; return (tau2_reml, converged)."""
    k = y.shape[0]
    mu0, s10, q0 = pooled(y, v, 0.0)
    s2 = 0.0
    for i in range(k):
        s2 += (1.0 / v[i]) ** 2
    c = s10 - s2 / s10
    dl = max(0.0, (q0 - (k - 1)) / c)
    tau2, conv = reml_tau2(y, v, dl)
    mu, s1, q = pooled(y, v, tau2)
    mud, s1d, qd = pooled(y, v, dl)
    se_w = np.sqrt(1.0 / s1)
    fac = q / (k - 1)
    se_h = np.sqrt(fac / s1)
    se_f = np.sqrt(max(1.0, fac) / s1)
    df = min(k - 1, tt.shape[1] - 1)
    for m in range(NM):
        est = mu
        if m == 0 or m >= 6:
            if tau2 > 0.0 and k > 2:
                sig = abs(mu) > tt[m, df] * se_h
            else:
                sig = abs(mu) > z[m] * se_w
        elif m == 1:
            sig = abs(mu) > z[m] * se_w
        elif m == 2:
            sig = abs(mu) > tt[m, df] * se_h
        elif m == 3:
            sig = abs(mu) > tt[m, df] * se_f
        elif m == 4:
            est = mud
            sig = abs(mud) > z[m] * np.sqrt(1.0 / s1d)
        else:
            est = mu0
            sig = abs(mu0) > z[m] * np.sqrt(1.0 / s10)
        if sig and est > 0:
            out[m] = 1
        elif sig and est < 0:
            out[m] = -1
        else:
            out[m] = 0
    return tau2, conv


@njit(cache=True)
def loo_states(y, v, z, tt):
    """state of every leave-one-out analysis: array (k, NM). Also number of non-converged fits."""
    k = y.shape[0]
    res = np.zeros((k, NM), np.int8)
    yy = np.empty(k - 1); vv = np.empty(k - 1)
    bad = 0
    for j in range(k):
        n = 0
        for i in range(k):
            if i != j:
                yy[n] = y[i]; vv[n] = v[i]; n += 1
        t2, conv = states(yy, vv, z, tt, res[j])
        if not conv:
            bad += 1
    return res, bad


@njit(cache=True)
def benchmark(y, v, z, tt, obs_full, conditional, seed, target, maxdraw):
    """Chance benchmark for one analysis.

    conditional=True  (primary): residuals are redrawn from N(0, v_i + tau2), re-centred so the weighted
        mean equals the observed pooled estimate and rescaled so the weighted residual sum of squares
        equals the observed one.
    conditional=False (plug-in): y* ~ N(mu_hat, v_i + tau2_hat).
    A draw counts for model m only if its full-data state equals the observed state obs_full[m].
    Returns counts per model: [n_matching, n_any, n_largest] where
      observed significant:     n_any = some removal loses significance; n_largest = removing the
                                smallest-variance study loses significance
      observed non-significant: n_any = some removal gives significance; n_largest likewise.
    Draws continue until every model has `target` matching draws, or `maxdraw`.
    """
    np.random.seed(seed)
    k = y.shape[0]
    tmp = np.zeros(NM, np.int8)
    tau2, _ = states(y, v, z, tt, tmp)
    mu, s1, q = pooled(y, v, tau2)
    big = 0
    for i in range(1, k):
        if v[i] < v[big]:
            big = i
    cnt = np.zeros((NM, 3), np.int64)
    ys = np.empty(k); e = np.empty(k)
    full = np.zeros(NM, np.int8); one = np.zeros(NM, np.int8)
    yy = np.empty(k - 1); vv = np.empty(k - 1)
    flag = np.zeros(NM, np.bool_); want = np.zeros(NM, np.bool_); lrg = np.zeros(NM, np.bool_)
    draws = 0
    while draws < maxdraw:
        done = True
        for m in range(NM):
            if cnt[m, 0] < target:
                done = False
        if done:
            break
        draws += 1
        sw = 0.0; swe = 0.0
        for i in range(k):
            e[i] = np.random.standard_normal() * np.sqrt(v[i] + tau2)
            sw += 1.0 / (v[i] + tau2); swe += e[i] / (v[i] + tau2)
        if conditional:
            eb = swe / sw
            qs = 0.0
            for i in range(k):
                e[i] -= eb
                qs += e[i] * e[i] / (v[i] + tau2)
            f = np.sqrt(q / qs) if qs > 0 else 0.0
            for i in range(k):
                ys[i] = mu + f * e[i]
        else:
            for i in range(k):
                ys[i] = mu + e[i]
        states(ys, v, z, tt, full)
        any_need = False
        for m in range(NM):
            want[m] = full[m] == obs_full[m] and cnt[m, 0] < target
            flag[m] = False; lrg[m] = False
            if want[m]:
                any_need = True
        if not any_need:
            continue
        for j in range(k):
            n = 0
            for i in range(k):
                if i != j:
                    yy[n] = ys[i]; vv[n] = v[i]; n += 1
            states(yy, vv, z, tt, one)
            for m in range(NM):
                if obs_full[m] != 0:
                    hit = one[m] != obs_full[m]
                else:
                    hit = one[m] != 0
                if hit:
                    flag[m] = True
                    if j == big:
                        lrg[m] = True
        for m in range(NM):
            if want[m]:
                cnt[m, 0] += 1
                if flag[m]:
                    cnt[m, 1] += 1
                if lrg[m]:
                    cnt[m, 2] += 1
    return cnt, draws
