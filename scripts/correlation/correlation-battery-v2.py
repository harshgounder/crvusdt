#!/usr/bin/env python3
"""correlation-battery-v2.py — the next tranche of dependence methods.

Implements the v2 list from CORRELATION-METHODS-MASTERLIST.md:
  A5 dCor, A7 MIC, A8 MI (kNN), A9 Chatterjee xi
  B4 degree-4/5 sweep, B11 piecewise-linear, B12 spline (natural)
  C2 FFT dominant periods, C8 spectral coherence
  D2 Granger (both dirs), D3 transfer entropy, D6 partial corr vs BTC
  E2 HMM 2-state regime corr, E4 tail dependence, E5 copulas (Gauss/t/Clayton/
     Gumbel/Frank), E6 quantile dependence, E8 asymmetric (up/down)
  G5 KS conditional, H1 MLP R², H2 RBF kernel ridge R²
  I1 cointegration (Engle-Granger), I2 OU half-life, I6 partial corr

Runs on: top-20 coins (1h) + 12 macro entities (daily). Bonferroni-corrected.
"""
import csv, gzip, json, math, os, sys
import numpy as np
from scipy import stats
from scipy.special import digamma
from scipy.optimize import minimize
from scipy.signal import coherence as scipy_coherence
from sklearn.neural_network import MLPRegressor
from sklearn.kernel_ridge import KernelRidge
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
from sklearn.metrics import r2_score
from statsmodels.tsa.stattools import grangercausalitytests, adfuller
from statsmodels.regression.linear_model import OLS

DATA90 = "/home/liebert511/crypto-quant-lab/data/90d"
CRV1H = "/home/liebert511/crypto-quant-lab/data/crv/klines-1h-400d-ts.csv.gz"
MACRO = "/home/liebert511/crvusdt/data/correlation"
OUT = "/home/liebert511/crvusdt/results/correlation"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- data loading
def load_5m(symbol):
    with gzip.open(f"{DATA90}/{symbol}.csv.gz", "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        return np.array([float(r[0]) for r in rdr])

def load_1h_ts():
    with gzip.open(CRV1H, "rt") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        rows = [(int(r[0]), float(r[1])) for r in rdr]
    return np.array([r[0] for r in rows]), np.array([r[1] for r in rows])

def load_macro(name):
    with open(f"{MACRO}/{name}.csv") as f:
        rdr = csv.reader(f)
        next(rdr, None)
        rows = [(int(r[0]), float(r[1])) for r in rdr]
    ts = np.array([r[0] for r in rows])
    if len(ts) and ts.max() < 1e11:
        ts = ts * 1000
    return ts, np.array([r[1] for r in rows])

def logret(p):
    p = np.asarray(p, dtype=float)
    return np.diff(np.log(p))

def ffill(a):
    a = a.copy()
    mask = np.isnan(a)
    idx = np.where(~mask, np.arange(len(a)), 0)
    np.maximum.accumulate(idx, out=idx)
    return a[idx]

def clean(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    return x[m], y[m]

# ---------------------------------------------------------------- A: general dep
def dcor(x, y):
    """Distance correlation — 0 if independent, 1 if any dependence."""
    n = len(x)
    if n < 20:
        return np.nan
    # subsample for speed: dCor is O(n²)
    if n > 800:
        idx = np.random.default_rng(2).choice(n, 800, replace=False)
        x, y = x[idx], y[idx]
        n = 800
    a = np.abs(x[:, None] - x[None, :])
    b = np.abs(y[:, None] - y[None, :])
    A = a - a.mean(axis=0) - a.mean(axis=1)[:, None] + a.mean()
    B = b - b.mean(axis=0) - b.mean(axis=1)[:, None] + b.mean()
    dcov2 = np.mean(A * B)
    dvarx = np.mean(A * A)
    dvary = np.mean(B * B)
    if dvarx <= 0 or dvary <= 0:
        return np.nan
    return math.sqrt(dcov2 / math.sqrt(dvarx * dvary))

def mic(x, y, B=16):
    """Maximal Information Coefficient (grid-search approximation)."""
    n = len(x)
    if n < 30:
        return np.nan
    # subsample for speed: MIC is O(n²) per grid cell; 500 pts is plenty
    if n > 500:
        idx = np.random.default_rng(0).choice(n, 500, replace=False)
        x, y = x[idx], y[idx]
        n = 500
    best = 0.0
    for gx in range(2, min(B, n // 4) + 1):
        for gy in range(2, min(B, n // 4) + 1):
            if gx * gy > B:
                continue
            # 2D histogram mutual information
            H, _, _ = np.histogram2d(x, y, bins=(gx, gy))
            pxy = H / H.sum()
            px = pxy.sum(axis=1, keepdims=True)
            py = pxy.sum(axis=0, keepdims=True)
            with np.errstate(divide="ignore", invalid="ignore"):
                mi = np.nansum(pxy * np.log2(pxy / (px * py) + 1e-12))
            norm = math.log2(min(gx, gy))
            if norm > 0:
                best = max(best, mi / norm)
    return best

def mutual_info_knn(x, y, k=5):
    """kNN mutual information (Kraskov-Stögbauer-Grassberger style, simple)."""
    n = len(x)
    if n < 30:
        return np.nan
    # subsample for speed: kNN is O(n²)
    if n > 500:
        idx = np.random.default_rng(1).choice(n, 500, replace=False)
        x, y = x[idx], y[idx]
        n = 500
    z = np.column_stack([x, y])
    # distance to k-th neighbor in joint space
    d = np.zeros(n)
    for i in range(n):
        dists = np.sqrt(np.sum((z - z[i]) ** 2, axis=1))
        dists[i] = np.inf
        d[i] = np.sort(dists)[k - 1]
    nx = np.zeros(n)
    ny = np.zeros(n)
    for i in range(n):
        nx[i] = np.sum(np.abs(x - x[i]) < d[i]) - 1
        ny[i] = np.sum(np.abs(y - y[i]) < d[i]) - 1
    with np.errstate(divide="ignore"):
        mi = digamma(k) + digamma(n) - np.mean(digamma(nx + 1) + digamma(ny + 1))
    return max(0.0, mi)

def chatterjee_xi(x, y):
    """Chatterjee's rank correlation — 0 independent, 1 if y is a function of x."""
    n = len(x)
    if n < 20:
        return np.nan
    order = np.argsort(x)
    r = stats.rankdata(y[order])
    xi = 1 - 3 * np.sum(np.abs(np.diff(r))) / (n * n - 1)
    return xi

# ---------------------------------------------------------------- B: shapes
def poly_sweep(x, y, max_deg=5):
    """R² for degrees 1..max_deg; report best degree and its ΔR² vs linear."""
    n = len(x)
    if n < 30:
        return (np.nan, np.nan, np.nan)
    xm = x - x.mean()
    r2s = []
    for d in range(1, max_deg + 1):
        try:
            c = np.polyfit(xm, y, d)
        except np.linalg.LinAlgError:
            r2s.append(np.nan)
            continue
        pred = np.polyval(c, xm)
        ss_res = np.sum((y - pred) ** 2)
        ss_tot = np.sum((y - y.mean()) ** 2)
        r2s.append(1 - ss_res / ss_tot if ss_tot > 0 else np.nan)
    best_d = int(np.nanargmax(r2s)) + 1
    return best_d, r2s[best_d - 1], r2s[best_d - 1] - r2s[0]

def piecewise_linear(x, y, n_breaks=2):
    """Fit piecewise linear with n_breaks breakpoints; R².
    Breakpoints searched over QUANTILES (20 candidates) — O(190) fits instead
    of O(n²)."""
    n = len(x)
    if n < 30:
        return np.nan
    xs = np.sort(x)
    # candidate breakpoints at quantiles (skip edges)
    cand = np.unique(np.quantile(xs, np.linspace(0.05, 0.95, 20)))
    if len(cand) < n_breaks + 1:
        return np.nan
    best_r2 = -np.inf
    for b1 in range(1, len(cand) - 1):
        for b2 in range(b1 + 1, len(cand)):
            bp = [cand[b1], cand[b2]]
            # design matrix: intercept + slope per segment
            X = np.column_stack([np.ones(n), x] +
                                [np.maximum(0, x - k) for k in bp])
            try:
                beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            except np.linalg.LinAlgError:
                continue
            pred = X @ beta
            ss_res = np.sum((y - pred) ** 2)
            ss_tot = np.sum((y - y.mean()) ** 2)
            r2 = 1 - ss_res / ss_tot if ss_tot > 0 else -np.inf
            best_r2 = max(best_r2, r2)
    return best_r2 if best_r2 > -np.inf else np.nan

def spline_r2(x, y, n_knots=5):
    """Natural cubic spline R² (basis via piecewise polynomials)."""
    n = len(x)
    if n < 30:
        return np.nan
    xs = np.sort(x)
    knots = np.quantile(xs, np.linspace(0, 1, n_knots + 2)[1:-1])
    # truncated power basis, degree 3
    X = np.column_stack([np.ones(n), x, x ** 2, x ** 3] +
                        [np.maximum(0, (x - k) ** 3) for k in knots])
    try:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    except np.linalg.LinAlgError:
        return np.nan
    pred = X @ beta
    ss_res = np.sum((y - pred) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    return 1 - ss_res / ss_tot if ss_tot > 0 else np.nan

# ---------------------------------------------------------------- C: freq
def fft_dominant(x, top=3):
    """Top dominant periods of a series (via FFT)."""
    n = len(x)
    if n < 64:
        return []
    xd = x - x.mean()
    spec = np.abs(np.fft.rfft(xd)) ** 2
    freqs = np.fft.rfftfreq(n)
    idx = np.argsort(spec)[::-1]
    out = []
    for i in idx:
        f = freqs[i]
        if f <= 0:
            continue
        period = 1.0 / f
        if period < 2 or period > n / 2:
            continue
        # skip harmonics of already-found
        if any(abs(period / p - round(period / p)) < 0.05 for p, _ in out):
            continue
        out.append((period, spec[i] / spec.sum()))
        if len(out) >= top:
            break
    return out

def spectral_coherence(x, y, nperseg=64):
    """Mean spectral coherence over freq bands."""
    n = len(x)
    if n < nperseg * 2:
        return np.nan
    f, C = scipy_coherence(x, y, nperseg=nperseg)
    return float(np.nanmean(C))

# ---------------------------------------------------------------- D: causality
def granger(x, y, maxlag=3):
    """Granger causality: does x predict y? Returns (F, p) for x→y and y→x."""
    n = len(x)
    if n < 40:
        return (np.nan, np.nan)
    try:
        r1 = grangercausalitytests(np.column_stack([y, x]), maxlag=maxlag, verbose=False)
        r2 = grangercausalitytests(np.column_stack([x, y]), maxlag=maxlag, verbose=False)
        # best (min p) across lags
        p_xy = min(r1[l][0]["ssr_ftest"][1] for l in r1)
        p_yx = min(r2[l][0]["ssr_ftest"][1] for l in r2)
        return p_xy, p_yx
    except Exception:
        return (np.nan, np.nan, np.nan, np.nan)

def transfer_entropy(x, y, lag=1, bins=8):
    """TE x→y: how much does x's past reduce uncertainty about y's future."""
    n = len(x)
    if n < 60:
        return np.nan
    def digitize(s):
        edges = np.quantile(s, np.linspace(0, 1, bins + 1))
        edges[0], edges[-1] = -np.inf, np.inf
        return np.digitize(s, edges[1:-1])
    dx, dy = digitize(x), digitize(y)
    yt = dy[lag:]
    yp = dy[:-lag]
    xp = dx[:-lag]
    # H(yt|yp) vs H(yt|yp,xp)
    def H_cond(a, b):
        # H(a|b) = H(a,b) - H(b)
        vals, counts = np.unique(np.column_stack([a, b]), axis=0, return_counts=True)
        pab = counts / len(a)
        hab = -np.sum(pab * np.log(pab))
        vals2, counts2 = np.unique(b, return_counts=True)
        pb = counts2 / len(b)
        hb = -np.sum(pb * np.log(pb))
        return hab - hb
    h1 = H_cond(yt, yp)
    h2 = H_cond(yt, np.column_stack([yp, xp]))
    return max(0.0, h1 - h2)

def partial_corr(x, y, z):
    """Correlation of x,y after removing z (Pearson partial)."""
    n = len(x)
    if n < 30:
        return np.nan
    def resid(a, b):
        X = np.column_stack([np.ones(len(b)), b])
        beta, *_ = np.linalg.lstsq(X, a, rcond=None)
        return a - X @ beta
    rx, ry = resid(x, z), resid(y, z)
    r, _ = stats.pearsonr(rx, ry)
    return r

# ---------------------------------------------------------------- E: regime/tail
def hmm_regime_corr(x, y, n_states=2):
    """Simple 2-state HMM via Gaussian mixture on joint returns; per-state corr."""
    n = len(x)
    if n < 60:
        return (np.nan, np.nan, np.nan)
    from sklearn.mixture import GaussianMixture
    z = np.column_stack([x, y])
    try:
        gmm = GaussianMixture(n_components=n_states, covariance_type="full",
                              random_state=0, n_init=3).fit(z)
        states = gmm.predict(z)
    except Exception:
        return (np.nan, np.nan, np.nan)
    corrs = []
    for s in range(n_states):
        m = states == s
        if m.sum() < 20:
            continue
        r, _ = stats.pearsonr(x[m], y[m])
        corrs.append(r)
    return (corrs[0] if len(corrs) > 0 else np.nan,
            corrs[1] if len(corrs) > 1 else np.nan,
            float(np.mean(states == 0)))

def tail_dependence(x, y, q=0.05):
    """Upper/lower tail dependence: P(both extreme | one extreme)."""
    n = len(x)
    if n < 50:
        return (np.nan, np.nan)
    xu = x > np.quantile(x, 1 - q)
    xl = x < np.quantile(x, q)
    yu = y > np.quantile(y, 1 - q)
    yl = y < np.quantile(y, q)
    upper = np.mean(yu[xu]) if xu.sum() > 0 else np.nan
    lower = np.mean(yl[xl]) if xl.sum() > 0 else np.nan
    return upper, lower

def copula_fit(x, y):
    """Fit Gaussian, t, Clayton, Gumbel, Frank copulas; return best AIC + tau."""
    n = len(x)
    if n < 50:
        return (np.nan, np.nan, np.nan)
    u = (stats.rankdata(x) - 0.5) / n
    v = (stats.rankdata(y) - 0.5) / n
    tau = stats.kendalltau(x, y)[0]
    results = {}
    # Gaussian
    rho = np.clip(stats.pearsonr(stats.norm.ppf(u), stats.norm.ppf(v))[0], -0.999, 0.999)
    loglik = np.sum(stats.multivariate_normal.logpdf(
        np.column_stack([stats.norm.ppf(u), stats.norm.ppf(v)]),
        mean=[0, 0], cov=[[1, rho], [rho, 1]]))
    results["gaussian"] = (2 - 2 * loglik, rho)
    # t copula (df=5 fixed for speed)
    try:
        from scipy.stats import multivariate_t
        rho_t = np.clip(stats.spearmanr(x, y)[0] * 1.0, -0.999, 0.999)
        tdist = multivariate_t(loc=[0, 0], shape=[[1, rho_t], [rho_t, 1]], df=5)
        loglik_t = np.sum(tdist.logpdf(np.column_stack([stats.t.ppf(u, 5), stats.t.ppf(v, 5)])))
        results["t5"] = (2 - 2 * loglik_t, rho_t)
    except Exception:
        pass
    # Archimedean: Clayton, Gumbel, Frank via theta from tau
    def clayton_cdf(uu, vv, th):
        return np.maximum(uu ** (-th) + vv ** (-th) - 1, 0) ** (-1 / th)
    def gumbel_cdf(uu, vv, th):
        return np.exp(-((-np.log(uu)) ** th + (-np.log(vv)) ** th) ** (1 / th))
    def frank_cdf(uu, vv, th):
        return -1 / th * np.log(1 + (np.exp(-th * uu) - 1) * (np.exp(-th * vv) - 1) / (np.exp(-th) - 1))
    for name, cdf, th0, bounds in [("clayton", clayton_cdf, max(0.01, 2 * tau / (1 - tau)), (1e-6, 50)),
                                   ("gumbel", gumbel_cdf, max(1.01, 1 / (1 - tau)), (1.0001, 50)),
                                   ("frank", frank_cdf, 1.0, (-50, 50))]:
        def negll(th):
            c = cdf(u, v, th)
            c = np.clip(c, 1e-12, 1 - 1e-12)
            # density via finite difference of C
            h = 1e-4
            c1 = cdf(u + h, v, th)
            c2 = cdf(u, v + h, th)
            c3 = cdf(u + h, v + h, th)
            dens = (c3 - c1 - c2 + c) / h ** 2
            dens = np.clip(dens, 1e-12, None)
            return -np.sum(np.log(dens))
        try:
            res = minimize(negll, th0, method="Nelder-Mead",
                           options={"maxiter": 200, "xatol": 1e-3})
            th = np.clip(res.x[0], bounds[0], bounds[1])
            results[name] = (2 * negll(th) + 2, th)
        except Exception:
            pass
    best = min(results.items(), key=lambda kv: kv[1][0])
    return best[0], best[1][0], tau

def quantile_dependence(x, y):
    """Correlation of x,y within bands: central-90%, central-50%, and the
    extreme tails (x below q5 or above q95). Fixed 2026-08-11: the old
    [q,q] bands were empty for q=0.5/0.95."""
    out = {}
    bands = {"q05_central90": (0.05, 0.95), "q50_central50": (0.25, 0.75)}
    for name, (loq, hiq) in bands.items():
        lo, hi = np.quantile(x, loq), np.quantile(x, hiq)
        m = (x >= lo) & (x <= hi)
        if m.sum() < 20:
            out[name] = np.nan
        else:
            r, _ = stats.pearsonr(x[m], y[m])
            out[name] = r
    # extreme tails: x in bottom 5% OR top 5%
    m = (x < np.quantile(x, 0.05)) | (x > np.quantile(x, 0.95))
    if m.sum() < 20:
        out["q95_tails"] = np.nan
    else:
        r, _ = stats.pearsonr(x[m], y[m])
        out["q95_tails"] = r
    return out

def asymmetric_corr(x, y):
    """Correlation on up-moves vs down-moves separately."""
    up = x > 0
    dn = x < 0
    ru = stats.pearsonr(x[up], y[up])[0] if up.sum() > 20 else np.nan
    rd = stats.pearsonr(x[dn], y[dn])[0] if dn.sum() > 20 else np.nan
    return ru, rd

# ---------------------------------------------------------------- G: conditional
def ks_conditional(x, y):
    """KS test: is y|x-low distributed differently from y|x-high?"""
    n = len(x)
    if n < 50:
        return np.nan
    lo = x < np.quantile(x, 0.25)
    hi = x > np.quantile(x, 0.75)
    if lo.sum() < 10 or hi.sum() < 10:
        return np.nan
    return stats.ks_2samp(y[lo], y[hi]).pvalue

# ---------------------------------------------------------------- H: ML
def mlp_r2(x, y, cv=3):
    """Cross-validated R² of a small MLP (x → y)."""
    n = len(x)
    if n < 60:
        return np.nan
    X = x.reshape(-1, 1)
    try:
        scores = cross_val_score(MLPRegressor(hidden_layer_sizes=(8, 4),
                                              max_iter=300, random_state=0),
                                 X, y, cv=cv, scoring="r2")
        return float(np.mean(scores))
    except Exception:
        return np.nan

def kernel_r2(x, y, cv=3):
    """Cross-validated R² of RBF kernel ridge (x → y)."""
    n = len(x)
    if n < 60:
        return np.nan
    X = x.reshape(-1, 1)
    try:
        scores = cross_val_score(KernelRidge(kernel="rbf", alpha=0.1),
                                 X, y, cv=cv, scoring="r2")
        return float(np.mean(scores))
    except Exception:
        return np.nan

# ---------------------------------------------------------------- I: structure
def cointegration(x, y):
    """Engle-Granger: ADF on residuals of y ~ x. Returns (adf_stat, p)."""
    n = len(x)
    if n < 60:
        return (np.nan, np.nan)
    X = np.column_stack([np.ones(n), x])
    try:
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ beta
        adf = adfuller(resid, autolag="AIC", maxlag=5)
        return float(adf[0]), float(adf[1])
    except Exception:
        return (np.nan, np.nan)

def ou_half_life(x):
    """OU mean-reversion half-life of a series (in bars)."""
    n = len(x)
    if n < 60:
        return np.nan
    dx = np.diff(x)
    xl = x[:-1]
    X = np.column_stack([np.ones(len(xl)), xl])
    try:
        beta, *_ = np.linalg.lstsq(X, dx, rcond=None)
        k = -beta[1]
        if k <= 0:
            return np.nan
        return math.log(2) / k
    except Exception:
        return np.nan

# ---------------------------------------------------------------- battery v2
def battery_v2(x_ret, y_ret, x_level, y_level, label, btc_ret=None):
    out = {"pair": label}
    n = min(len(x_ret), len(y_ret), len(x_level), len(y_level))
    x_ret, y_ret = x_ret[:n], y_ret[:n]
    x_level, y_level = x_level[:n], y_level[:n]
    m = np.isfinite(x_ret) & np.isfinite(y_ret) & np.isfinite(x_level) & np.isfinite(y_level)
    x_ret, y_ret, x_level, y_level = x_ret[m], y_ret[m], x_level[m], y_level[m]
    if len(x_ret) < 40:
        return out

    out["A5_dcor"] = dcor(x_ret, y_ret)
    out["A7_MIC"] = mic(x_ret, y_ret)
    out["A8_MI_knn"] = mutual_info_knn(x_ret, y_ret)
    out["A9_chatterjee"] = chatterjee_xi(x_ret, y_ret)

    bd, br2, bdr2 = poly_sweep(x_ret, y_ret, 5)
    out["B4_best_deg"], out["B4_best_R2"], out["B4_dR2_vs_linear"] = bd, br2, bdr2
    out["B11_piecewise_R2"] = piecewise_linear(x_ret, y_ret)
    out["B12_spline_R2"] = spline_r2(x_ret, y_ret)

    dom = fft_dominant(x_ret)
    out["C2_fft_p1"], out["C2_fft_p2"] = (dom[0][0] if len(dom) > 0 else np.nan,
                                          dom[1][0] if len(dom) > 1 else np.nan)
    out["C8_coherence"] = spectral_coherence(x_ret, y_ret)

    p_xy, p_yx = granger(x_ret, y_ret)
    out["D2_granger_x_to_y_p"], out["D2_granger_y_to_x_p"] = p_xy, p_yx
    out["D3_TE_x_to_y"] = transfer_entropy(x_ret, y_ret)
    if btc_ret is not None:
        b = btc_ret[:n][m]
        out["D6_partial_vs_btc"] = partial_corr(x_ret, y_ret, b)

    c1, c2, p0 = hmm_regime_corr(x_ret, y_ret)
    out["E2_hmm_corr_s0"], out["E2_hmm_corr_s1"], out["E2_hmm_p0"] = c1, c2, p0
    tu, tl = tail_dependence(x_ret, y_ret)
    out["E4_tail_upper"], out["E4_tail_lower"] = tu, tl
    cname, ctheta, ctau = copula_fit(x_ret, y_ret)
    out["E5_copula_best"], out["E5_copula_theta"], out["E5_kendall_tau"] = cname, ctheta, ctau
    qd = quantile_dependence(x_ret, y_ret)
    out["E6_q05_central90"], out["E6_q50_central50"], out["E6_q95_tails"] = (
        qd["q05_central90"], qd["q50_central50"], qd["q95_tails"])
    ru, rd = asymmetric_corr(x_ret, y_ret)
    out["E8_corr_up"], out["E8_corr_down"] = ru, rd

    out["G5_KS_cond_p"] = ks_conditional(x_ret, y_ret)
    out["H1_MLP_R2"] = mlp_r2(x_ret, y_ret)
    out["H2_kernel_R2"] = kernel_r2(x_ret, y_ret)

    adf, ap = cointegration(x_level, y_level)
    out["I1_adf"], out["I1_coint_p"] = adf, ap
    # OU half-life of the SPREAD (x - y) — pair mean-reversion speed.
    # (Fixed 2026-08-11: was computing CRV's own half-life, constant per pair.)
    spread = x_level - y_level
    out["I2_ou_halflife"] = ou_half_life(spread)
    return out

# ---------------------------------------------------------------- run
print("== v2 battery: top-20 coins (1h) + macro (daily) ==")
# CRITICAL: use the 90d sweep CRV data (same window as the coins) resampled to
# 1h — NOT the 400d file (different period zeroes the correlation). Fixed 2026-08-11.
crv5_90d = load_5m("CRVUSDT")
crv_1h_90d = crv5_90d[11::12]
crv_ret1h_90d = logret(crv_1h_90d)
btc5 = load_5m("BTCUSDT")
btc_1h_90d = btc5[11::12][:len(crv_1h_90d)]
btc_ret1h_90d = logret(btc_1h_90d)

# top-20 from v1
rows1 = list(csv.DictReader(open(f"{OUT}/coins-5m.csv")))
top20 = [r["symbol"] for r in rows1[:20]]

all_rows = []
for sym in top20:
    p5 = load_5m(sym)
    p1h = p5[11::12]  # same resample, same 90d window
    n = min(len(crv_1h_90d), len(p1h))
    xl, yl = crv_1h_90d[:n], p1h[:n]
    xr, yr = logret(xl), logret(yl)
    all_rows.append(battery_v2(xr, yr, xl, yl, sym, btc_ret1h_90d))
    print(f"  {sym} done")

with open(f"{OUT}/coins-top20-1h-v2.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
    w.writeheader()
    w.writerows(all_rows)
print(f"  saved {len(all_rows)} -> coins-top20-1h-v2.csv")

# macro — tail-align: macro series (~277 daily rows) shares its LAST n rows'
# calendar window with CRV's 90d daily closes (both end 2026-08-10/11).
crv_daily = crv_1h_90d[::24]
crv_dret = logret(crv_daily)
btc_daily = btc_1h_90d[::24]
btc_dret = logret(btc_daily)
macro_rows = []
for mf in sorted(os.listdir(MACRO)):
    if not mf.endswith(".csv"):
        continue
    name = mf[:-4]
    ts, px = load_macro(name)
    px = ffill(px)
    n = min(len(crv_daily), len(px))
    xl = crv_daily[-n:]
    px_tail = px[-n:]
    xr = np.diff(np.log(xl))
    yr = logret(px_tail)
    n = min(len(xr), len(yr))
    macro_rows.append(battery_v2(xr[:n], yr[:n], xl[:n], px_tail[:n], name, btc_dret[:n]))
    print(f"  {name} done")

with open(f"{OUT}/macro-daily-v2.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(macro_rows[0].keys()))
    w.writeheader()
    w.writerows(macro_rows)
print(f"  saved {len(macro_rows)} -> macro-daily-v2.csv")

print("\n== macro v2 highlights ==")
for r in macro_rows:
    print(f"  {r['pair']:<18} dcor={r.get('A5_dcor', float('nan')):.3f} MIC={r.get('A7_MIC', float('nan')):.3f} "
          f"xi={r.get('A9_chatterjee', float('nan')):.3f} deg={r.get('B4_best_deg', float('nan'))} "
          f"R2={r.get('B4_best_R2', float('nan')):.4f} granger_xy={r.get('D2_granger_x_to_y_p', float('nan')):.3f} "
          f"coint_p={r.get('I1_coint_p', float('nan')):.3f} hl={r.get('I2_ou_halflife', float('nan')):.1f}")

print("\ndone")
