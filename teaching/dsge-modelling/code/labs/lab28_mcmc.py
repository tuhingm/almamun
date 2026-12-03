# Lab 28: a random-walk Metropolis sampler for the posterior (single chain, short; simulated data)
import numpy as np, est
from scipy.optimize import minimize
names = est.NAMES; true = np.array([est.TRUE[k] for k in names])
d = np.loadtxt('../data/est_data.csv', delimiter=',', skiprows=1); obs = ["pi", "x", "i"]
pm = np.array([0.20, 1.5, 0.20, 0.6, 0.7, 0.5, 0.3, 0.3, 0.3]); psd = np.array([0.10, 0.25, 0.10, 0.15, 0.15, 0.20, 0.15, 0.15, 0.15])
def logprior(th):   # independent normal priors on the parameters (illustrative), truncated at zero / below one for persistence
    if np.any(th <= 0) or np.any(th[3:6] >= 0.98): return -np.inf
    return -0.5 * np.sum(((th - pm) / psd) ** 2)
def logpost(th):
    lp = logprior(th)
    return lp + est.loglik(th, d, obs) if np.isfinite(lp) else -np.inf
r = minimize(lambda t: -logpost(t), true, method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-5, fatol=1e-8))
mode = r.x; print("posterior mode:", np.round(mode, 3))
def chain(seed, scale, n=3000, start=None):
    rng = np.random.default_rng(seed); th = mode.copy() if start is None else start; lp = logpost(th); out = []; acc = 0
    step = scale * np.maximum(psd, 0.05)
    for i in range(n):
        prop = th + step * rng.standard_normal(9); lpp = logpost(prop)
        if np.log(rng.random()) < lpp - lp: th, lp = prop, lpp; acc += 1
        out.append(th.copy())
    return np.array(out), acc / n
def rhat(C):                       # C: chains x draws
    m, n = C.shape; B = n * C.mean(1).var(ddof=1); W = C.var(1, ddof=1).mean()
    return np.sqrt(((n - 1) / n * W + B / n) / W)
def ess(x):                        # effective sample size from the autocorrelation up to the first negative lag
    x = x - x.mean(); n = len(x); f = np.fft.rfft(x, 2 * n); ac = np.fft.irfft(f * np.conj(f))[:n]; ac /= ac[0]
    s = 0.0
    for k in range(1, n):
        if ac[k] < 0: break
        s += ac[k]
    return n / (1 + 2 * s)
for scale in (0.02, 0.10, 0.40):
    runs = [chain(sd, scale, start=mode * (1 + 0.05 * np.random.default_rng(sd).standard_normal(9))) for sd in range(4)]
    acc = np.mean([a for _, a in runs]); C = np.array([c[1000:] for c, _ in runs])      # 4 chains x 2000 draws x 9
    j = names.index("phipi")
    print("proposal scale %.2f: acceptance %3.0f%%, max R-hat %.3f, min ESS %5.0f, phipi mean %.3f" % (scale, 100 * acc, max(rhat(C[:, :, q]) for q in range(9)), min(sum(ess(c[:, q]) for c in C) for q in range(9)), C[:, :, j].mean()))
    if scale == 0.10:
        D = C.reshape(-1, 9); print("%-8s %6s %9s %9s %18s %8s" % ("param", "true", "post mean", "post sd", "90% interval", "R-hat"))
        for q, k in enumerate(names):
            lo, hi = np.percentile(D[:, q], [5, 95]); print("%-8s %6.3f %9.3f %9.3f   [%6.3f, %6.3f] %8.3f" % (k, true[q], D[:, q].mean(), D[:, q].std(), lo, hi, rhat(C[:, :, q])))
