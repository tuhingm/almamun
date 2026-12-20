import numpy as np, pandas as pd, time
from scipy.optimize import minimize
from booklib import *
import est
N = Nums("26"); names = est.NAMES; true = np.array([est.TRUE[k] for k in names])
def autocov(p, Z, L=8):
    P, Q = est.solve_model(p); S = est.lyap(P, Q @ Q.T); out = []; Sh = S
    for h in range(L + 1):
        G = Z @ Sh @ Z.T; out.append(G.ravel() if h else G[np.triu_indices(Z.shape[0])]); Sh = P @ Sh
    return np.concatenate(out)
def jac(names_, base, obs, L=8):
    Z = est.Zmat(obs); th0 = np.log([base[k] for k in names_]); J = []
    for j in range(len(names_)):
        e = 1e-5; f = []
        for sgn in (1, -1):
            th = th0.copy(); th[j] += sgn * e; p = dict(base); p.update({k: np.exp(v) for k, v in zip(names_, th)}); f.append(autocov(p, Z, L))
        J.append((f[0] - f[1]) / (2 * e))
    return np.array(J).T
res = {}
for lab, obs in (("pxi", ["pi", "x", "i"]), ("pi_", ["pi", "i"])):
    J = jac(names, est.TRUE, obs); sv = np.linalg.svd(J / np.linalg.norm(J, axis=0), compute_uv=False)
    res[lab] = sv; N.set(f"sv_{lab}_min", sv.min(), 4); N.set(f"sv_{lab}_max", sv.max(), 2); N.set(f"rank_{lab}", int((sv > 1e-6 * sv.max()).sum()), 0)
    N.set(f"cond_{lab}", sv.max() / sv.min(), 0)
b = dict(est.TRUE); b["beta"] = 0.99
Jb = jac(names + ["beta"], b, ["pi", "x", "i"]); svb = np.linalg.svd(Jb / np.linalg.norm(Jb, axis=0), compute_uv=False)
N.set("sv_beta_min", svb.min(), 4); N.set("cond_beta", svb.max() / svb.min(), 0)
# weakest direction of the 3-observable case
J = jac(names, est.TRUE, ["pi", "x", "i"]); Jn = J / np.linalg.norm(J, axis=0); U, sv, Vt = np.linalg.svd(Jn); w = Vt[-1]
order = np.argsort(-np.abs(w)); N.set("weak1", 0, 0); N.d["weak1"] = names[order[0]]; N.d["weak2"] = names[order[1]]; N.d["m:weak1"] = N.d["weak1"]; N.d["m:weak2"] = N.d["weak2"]
N.set("weak1_w", abs(w[order[0]]), 2); N.set("weak2_w", abs(w[order[1]]), 2)
# observed information (Hessian of loglik in logs) at the truth, T=200 and T=5000
def hess(fun, x, h=1e-3):
    n = len(x); H = np.zeros((n, n)); f0 = fun(x)
    for i in range(n):
        for j in range(i, n):
            xpp = x.copy(); xpm = x.copy(); xmp = x.copy(); xmm = x.copy()
            xpp[i] += h; xpp[j] += h; xpm[i] += h; xpm[j] -= h; xmp[i] -= h; xmp[j] += h; xmm[i] -= h; xmm[j] -= h
            H[i, j] = H[j, i] = (fun(xpp) - fun(xpm) - fun(xmp) + fun(xmm)) / (4 * h * h)
    return H
obs3 = ["pi", "x", "i"]
for T in (200, 5000):
    y, _ = est.simulate(est.TRUE, T, 7); d = y[:, :3]
    f = lambda th: est.loglik(np.exp(th), d, obs3)
    H = -hess(f, np.log(true)); ev = np.linalg.eigvalsh(H); N.set(f"eig_min_{T}", ev.min(), 1); N.set(f"eig_max_{T}", ev.max(), 0)
    se = np.sqrt(np.diag(np.linalg.inv(H)))
    for k, s in zip(names, se): N.set(f"se_{k}_{T}", 100 * s, 0)
    if T == 200: Hs = H
# ---- profile likelihoods (T=200 dataset used throughout Part VII) and T=2000
d200 = np.loadtxt(os.path.join(RES, "est_data.csv"), delimiter=",", skiprows=1)
y2k, _ = est.simulate(est.TRUE, 2000, 11); d2k = y2k[:, :3]
def profile(data, idx, grid, label):
    out = []; x0 = np.log(true)
    for g in grid:
        free = [j for j in range(9) if j != idx]
        def fn(z):
            th = x0.copy(); th[idx] = np.log(g); th[free] = z; return -est.loglik(np.exp(th), data, obs3)
        r = minimize(fn, x0[free], method="Nelder-Mead", options=dict(maxiter=900, xatol=1e-4, fatol=1e-4)); out.append(-r.fun)
        x0 = x0.copy()
    return np.array(out)
gk = np.array([.04, .08, .12, .17, .25, .40, .70]); gp = np.array([1.1, 1.3, 1.5, 1.8, 2.2, 3.0])
prof = {}
t0 = time.time()
prof["k200"] = profile(d200, 0, gk, "k"); prof["k2000"] = profile(d2k, 0, gk, "k")
prof["p200"] = profile(d200, 1, gp, "p"); prof["p2000"] = profile(d2k, 1, gp, "p")
N.set("t_prof", time.time() - t0, 0)
for key in prof: prof[key] = prof[key] - prof[key].max()
N.set("k_drop_low200", prof["k200"][0], 1, True); N.set("k_drop_hi200", prof["k200"][-1], 1, True); N.set("k_drop_low2k", prof["k2000"][0], 1, True); N.set("k_drop_hi2k", prof["k2000"][-1], 1, True)
N.set("p_drop_low200", prof["p200"][0], 1, True); N.set("p_drop_hi200", prof["p200"][-1], 1, True); N.set("p_drop_low2k", prof["p2000"][0], 1, True); N.set("p_drop_hi2k", prof["p2000"][-1], 1, True)
# ---- tables
rows = [[k, f"{t:g}", f"{100*N.d['se_'+k+'_200'] and float(N.d['se_'+k+'_200'])/100:.0f}\\%" if False else f"{N.d['se_'+k+'_200']}\\%", f"{N.d['se_'+k+'_5000']}\\%"] for k, t in zip(names, true)]
table("tab26_se", ["Parameter", "True value", "Std.\\ error, $T=200$ (\\% of value)", "Std.\\ error, $T=5000$ (\\% of value)"], rows, "lrrr")
rows = [["$\\pi,x,i$", f"{int(N.d['rank_pxi'])}", f"{N.d['sv_pxi_min']}", f"{N.d['cond_pxi']}"], ["$\\pi,i$", f"{int(N.d['rank_pi_'])}", f"{N.d['sv_pi__min']}", f"{N.d['cond_pi_']}"], ["$\\pi,x,i$ with $\\beta$ free", "10 of 10" if int((svb > 1e-6 * svb.max()).sum()) == 10 else f"{int((svb>1e-6*svb.max()).sum())} of 10", f"{N.d['sv_beta_min']}", f"{N.d['cond_beta']}"]]
table("tab26_rank", ["Observables", "Rank (of 9 parameters)", "Smallest singular value", "Condition number"], rows, "lrrr")
N.write()
import matplotlib.pyplot as plt
f, ax = plt.subplots(1, 2, figsize=(9, 2.9))
for a, g, k, tv, nm in ((ax[0], gk, "k", .17, "$\\kappa$"), (ax[1], gp, "p", 1.5, "$\\phi_\\pi$")):
    a.plot(g, prof[k + "200"], "o-", color=COL[1], label="$T=200$"); a.plot(g, prof[k + "2000"], "s--", color=COL[0], label="$T=2000$"); a.axvline(tv, color="k", lw=.6, ls=":"); a.axhline(-1.92, color="gray", lw=.6); a.set_xlabel(nm); a.set_ylabel("profile log-likelihood (max = 0)"); a.legend(fontsize=7, frameon=False); a.set_ylim(-40, 1)
f.tight_layout(); f.savefig(os.path.join(FIG, "id_prof.pdf")); plt.close(f)
print({k: v for k, v in N.d.items() if not k.startswith("m:")}); print(res["pxi"].round(5)); print(res["pi_"].round(5)); print(svb.round(6))
