import sys, os, numpy as np, time
from scipy.optimize import minimize
import est, ms
p0 = dict(est.TRUE); Z = est.Zmat(["pi", "x", "i"]); NS = int(sys.argv[1]); T = int(sys.argv[2]); out = []
def mk(th, k):
    p = dict(p0); p["kappa"], p["phipi"] = np.exp(th[0]), np.exp(th[1]); return p
def f_const(th, d):
    p = mk(th, 0); p["sigm"] = np.exp(th[2])
    try: P, Q = est.solve_model(p)
    except Exception: return 1e10
    return -est.kalman_loglik(P, Q, Z, d)
def f_ms(th, d):
    p = mk(th, 0); p["sigm"] = np.exp(th[2]); sig = (np.exp(th[2]), np.exp(th[3]))
    if sig[1] < sig[0]: return 1e10
    try: P, Qs = ms.mats_reg(p, sig)
    except Exception: return 1e10
    return -ms.loglik_ms(P, Qs, Z, d, ms.PTR)
def hess_se(f, x, d, h=1e-3):
    n = len(x); H = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            e = np.zeros(n); g = np.zeros(n); e[i] = h; g[j] = h
            H[i, j] = (f(x + e + g, d) - f(x + e - g, d) - f(x - e + g, d) + f(x - e - g, d)) / (4 * h * h)
    try: C = np.linalg.inv(H); return np.sqrt(np.diag(C))
    except Exception: return np.full(n, np.nan)
true_log = np.log([est.TRUE["kappa"], est.TRUE["phipi"], ms.SIG[0], ms.SIG[1]])
for s in range(NS):
    Y, S = ms.simulate(p0, T, 100 + s); d = Y[:, :3]
    x0 = true_log[:3] + 0.0
    rc = minimize(f_const, x0, args=(d,), method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-6, maxiter=1500))
    rm = minimize(f_ms, true_log, args=(d,), method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-6, maxiter=2500))
    sc = hess_se(f_const, rc.x, d); sm = hess_se(f_ms, rm.x, d)
    out.append([s, np.exp(rc.x[0]), np.exp(rc.x[1]), np.exp(rc.x[2]), sc[1], np.exp(rm.x[0]), np.exp(rm.x[1]), np.exp(rm.x[2]), np.exp(rm.x[3]), sm[1], -rc.fun, -rm.fun])
    print(s, out[-1], flush=True)
    np.save("/home/claude/book_src/results/ms_mc.npy", np.array(out))
