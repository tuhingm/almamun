import numpy as np, pandas as pd, time, scipy.stats as st
from scipy.optimize import minimize
from booklib import *
import est, est2, own_solver
N = Nums("29"); n2 = est2.NAMES2; tr2 = np.array([est2.TRUE2[k] for k in n2])
d = np.loadtxt(os.path.join(RES, "hab_data.csv"), delimiter=",", skiprows=1)
ll_true = est2.loglik2(tr2, d); N.set("ll_true", ll_true, 4, True)
r = [.99, 2.99, 1, .95, .99, .99, .95, 1, 2.99, 2.99, 2.99]; const = -np.sum(np.log(r)); N.set("pconst", const, 4, True)
N.set("ll_plus", ll_true + const, 4, True); N.set("dyn_kernel", -263.5417, 4, True)
# ---- check 2: IRFs, own solver vs Dynare, and the .mod parsed independently
P, Q = est2.solve_model2(est2.TRUE2); mx = 0; mx2 = 0
var, exo, env, eqs, std = own_solver.parse(os.path.join(BASE, "dynare", "est_hab.mod")) if "BASE" in globals() else own_solver.parse("../dynare/est_hab.mod")
A = own_solver.build(var, exo, env, eqs); Pp, Qp, _ = own_solver.solve(*A)
order = [var.index(v) for v in est.VARS]
for sh in ("e_r", "e_u", "e_m"):
    D = pd.read_csv(os.path.join(RES, f"irf_hab_{sh}.csv")); j = ["e_r", "e_u", "e_m"].index(sh); sig = [.4, .2, .25][j]
    jp = exo.index(sh)
    for t in range(20):
        mine = np.linalg.matrix_power(P, t) @ Q[:, j] / sig * sig  # Q already includes sigma
        for v_i, v in enumerate(est.VARS):
            if v in D.columns: mx = max(mx, abs(mine[v_i] - D[v].iloc[t]))
        par = np.linalg.matrix_power(Pp, t) @ Qp[:, jp] * sig
        mx2 = max(mx2, np.abs(par[order] - np.linalg.matrix_power(P, t) @ Q[:, j]).max())
N.set("irf_dyn", mx, 0); N.d["irf_dyn"] = f"{mx:.0e}"; N.d["m:irf_dyn"] = N.d["irf_dyn"]
N.d["irf_parse"] = f"{mx2:.0e}"; N.d["m:irf_parse"] = N.d["irf_parse"]
# ---- MLE of the extended model (in logs), Hessian standard errors
def hess(fun, x, h=1e-3):
    n = len(x); H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            f = []
            for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                z = x.copy(); z[i] += si * h; z[j] += sj * h; f.append(fun(z))
            H[i, j] = H[j, i] = (f[0] - f[1] - f[2] + f[3]) / (4 * h * h)
    return H
fl = lambda th: -est2.loglik2(np.exp(th), d)
t0 = time.time(); x0 = np.log(tr2)
r1 = minimize(fl, x0, method="Nelder-Mead", options=dict(maxiter=6000, xatol=1e-6, fatol=1e-8))
r1 = minimize(fl, r1.x, method="BFGS"); mle = np.exp(r1.x)
N.set("t_mle", time.time() - t0, 0); N.set("ll_mle", -r1.fun, 4, True)
H = hess(lambda z: -fl(z), r1.x); se = np.sqrt(np.diag(np.linalg.inv(-H)))
ev = np.linalg.eigvalsh(-H); N.set("hess_cond", ev.max() / ev.min(), 0)
for k, m, s in zip(n2, mle, se): N.set(f"mle_{k}", m, 3); N.set(f"se_{k}", 100 * s, 0)
N.set("n_in90", sum(abs(np.log(mle) - np.log(tr2)) < 1.645 * se), 0)
# ---- baseline model (Ch26) fitted to the same data
fb = lambda th: -est.loglik(np.exp(th), d, ["pi", "x", "i"])
xb = np.log([est.TRUE[k] for k in est.NAMES]); rb = minimize(fb, xb, method="Nelder-Mead", options=dict(maxiter=5000, xatol=1e-6, fatol=1e-8)); rb = minimize(fb, rb.x, method="BFGS")
llb = -rb.fun; N.set("ll_base", llb, 2); N.set("lr", 2 * (-r1.fun - llb), 1); N.set("lr_p", st.chi2.sf(2 * (-r1.fun - llb), 2), 3)
N.set("aic_gain", 2 * (-r1.fun - llb) - 4, 1, True)
for k, v in zip(est.NAMES, np.exp(rb.x)): N.set(f"b_{k}", v, 3)
# ---- profile likelihood for h and gam
def profile(idx, grid):
    out = []; z0 = r1.x.copy()
    for g in grid:
        free = [j for j in range(11) if j != idx]
        def fn(z):
            th = r1.x.copy(); th[idx] = np.log(g); th[free] = z; return -est2.loglik2(np.exp(th), d) if True else 0
        rr = minimize(fn, r1.x[free], method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-4, fatol=1e-5)); out.append(-rr.fun)
    return np.array(out) + r1.fun
gh = np.array([.02, .1, .2, .35, .5, .65, .8, .9]); gg = np.array([.02, .1, .25, .5, .75, .9, .98])
t0 = time.time(); ph = profile(8 - 1 + 0 if False else n2.index("h"), gh); pg = profile(n2.index("gam"), gg); N.set("t_prof", time.time() - t0, 0)
N.set("h_drop0", ph[0], 1, True); N.set("g_drop0", pg[0], 1, True); N.set("h_drop_hi", ph[-1], 1, True); N.set("g_drop_hi", pg[-1], 1, True)
# ---- silent mistakes (computed at the true parameters unless said)
def llp(p): 
    P_, Q_ = est2.solve_model2(p); return est.kalman_loglik(P_, Q_, est.Zmat(["pi", "x", "i"]), d)
# (a) pi(+2) typo is in Dynare; effect recorded there
N.set("prior_shift", -263.593 - (-263.5417), 4, True); N.set("prior_expect", np.log(.95), 4, True)
brk_extract("run_ch29_log.txt", "ch29_a", "break29_a.txt")
N.set("dyn_typo", -275.1699 - (-263.5417), 2, True)
# (b) slope not divided by (1+beta*gam): equivalent to kappa -> kappa*(1+beta*gam) in the curve
p = dict(est2.TRUE2); p["kappa"] = est2.TRUE2["kappa"] * (1 + .99 * .5); N.set("ll_noscale", llp(p) - ll_true, 2, True)
# re-estimate with the wrong curve: slope coefficient reported by the likelihood is kappa/(1+beta gam)*... here kappa estimate in the right model
N.set("kfac", 1 + .99 * mle[n2.index("gam")], 2); N.set("k_true_eff", est2.TRUE2["kappa"] / (1 + .99 * .5), 3)
# (c) habit on the wrong side: x(-1) coefficient replaced by x(+1) weight swap -> evaluate with h applied to the rate term only
import copy
def mats_bad(p):
    A0, A1, A2, B = est2.mats2(p); h = p["h"]; c = (1 - h) / (1 + h)
    A0[1, 1], A2[1, 1] = h / (1 + h), 1 / (1 + h)   # forward and backward weights swapped
    return A0, A1, A2, B
Pb, Qb, _ = own_solver.solve(*mats_bad(est2.TRUE2)); Qb = Qb @ np.diag([.4, .2, .25])
N.set("ll_swap", est.kalman_loglik(Pb, Qb, est.Zmat(["pi", "x", "i"]), d) - ll_true, 2, True)
# (d) habit set to zero and indexation set to zero when the truth is 0.5 (the baseline model, same other parameters)
p = dict(est2.TRUE2); p["h"] = 0.0; p["gam"] = 0.0; N.set("ll_nohg", llp(p) - ll_true, 2, True)
# ---- tables
rows = [[k, f"{est2.TRUE2[k]:g}", f"{mle[i]:.3f}", f"{100*se[i]:.0f}\\%", ("yes" if abs(np.log(mle[i]) - np.log(est2.TRUE2[k])) < 1.645 * se[i] else "no")] for i, k in enumerate(n2)]
table("tab29_mle", ["Parameter", "True", "MLE", "Std.\\ error (\\% of value)", "Truth within 90\\%"], rows, "lrrrr")
N.write()
import matplotlib.pyplot as plt
f, ax = plt.subplots(1, 2, figsize=(9, 2.9))
for a, g, pr, tv, nm in ((ax[0], gh, ph, .5, "$h$ (habit)"), (ax[1], gg, pg, .5, "$\\gamma$ (indexation)")):
    a.plot(g, pr, "o-", color=COL[1]); a.axvline(tv, color="k", lw=.6, ls=":"); a.axhline(-1.92, color="gray", lw=.6); a.set_xlabel(nm); a.set_ylabel("profile log-likelihood (max = 0)"); a.set_ylim(-25, 1)
f.tight_layout(); f.savefig(os.path.join(FIG, "hab_prof.pdf")); plt.close(f)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
