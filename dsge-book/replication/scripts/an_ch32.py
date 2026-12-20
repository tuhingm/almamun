import numpy as np, pandas as pd, time
from scipy.optimize import minimize
from booklib import *
import est, est2
N = Nums("32"); names = est.NAMES
for k in "ab": brk_extract("run_ch32b_log.txt" if k == "b" else "run_ch32_log.txt", f"ch32_{k}", f"break32_{k}.txt")
# ---- pseudo-true parameters: fit the baseline (wrong) model to a long sample from the extended model
Tl = 3000; yl = est2.simulate2(est2.TRUE2, Tl, 5)[:, :3]
fb = lambda th, data: -est.loglik(np.exp(th), data, ["pi", "x", "i"])
x0 = np.log([est.TRUE[k] for k in names]); t0 = time.time()
r = minimize(fb, x0, args=(yl,), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-6, fatol=1e-7)); r = minimize(fb, r.x, args=(yl,), method="BFGS")
W3000 = dict(zip(names, np.exp(r.x))); N.set("t_fit", time.time() - t0, 0)
d200 = np.loadtxt(os.path.join(RES, "hab_data.csv"), delimiter=",", skiprows=1)
r2 = minimize(fb, x0, args=(d200,), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-6, fatol=1e-7)); r2 = minimize(fb, r2.x, args=(d200,), method="BFGS"); W200 = dict(zip(names, np.exp(r2.x)))
# likelihood per observation: truth (extended) vs fitted wrong model on the long sample
llT = est2.loglik2([est2.TRUE2[k] for k in est2.NAMES2], yl); llW = -r.fun
N.set("ll_gap_per_obs", (llT - llW) / Tl, 3); N.set("T_long", Tl, 0)
rows = []
for k in names: rows.append([k, f"{est2.TRUE2[k]:g}", f"{W200[k]:.3f}", f"{W3000[k]:.3f}"])
rows += [["$h$", "0.5", "(0)", "(0)"], ["$\\gamma$", "0.5", "(0)", "(0)"]]
table("tab32_par", ["Parameter", "True (extended)", "Baseline fitted, $T=200$", "Baseline fitted, $T=3000$"], rows, "lrrr")
for k in names: N.set(f"w_{k}", W3000[k], 3)
# ---- moments: does the wrong model match the variances?
def var3(P, Q):
    S = est.lyap(P, Q @ Q.T); return np.diag(S)[:3]
PT, QT = est2.solve_model2(est2.TRUE2); PW, QW = est.solve_model(W3000); vt = var3(PT, QT); vw = var3(PW, QW)
for i, s in enumerate(["pi", "x", "i"]): N.set(f"vr_{s}", vw[i] / vt[i], 2)
# ---- impulse responses to the policy shock and to the cost-push shock
def irf(P, Q, j, T=20):
    y = Q[:, j]; out = [y]
    for _ in range(T - 1): y = P @ y; out.append(y)
    return np.array(out)
for nm, j, lab in (("m", 2, "policy"), ("u", 1, "costpush")):
    It = irf(PT, QT, j); Iw = irf(PW, QW, j)
    # unit shock: scale each model's response by its own shock std to compare responses to a 1 pp (not one-sd) shock? use one-sd of the TRUE shock for both
    sT = QT[:, j] / QT[j + 0 if False else (4 if j == 1 else 2), j] if False else None
    uT = It / [0.25, .2][0 if j == 2 else 1]; uW = Iw / (W3000["sigm"] if j == 2 else W3000["sigu"])   # responses to a one-standard-deviation shock in each model; rescale to unit
    N.set(f"{nm}_pi0_T", uT[0, 0], 3); N.set(f"{nm}_pi0_W", uW[0, 0], 3); N.set(f"{nm}_x0_T", uT[0, 1], 3); N.set(f"{nm}_x0_W", uW[0, 1], 3)
    N.set(f"{nm}_pipk_T", uT[:, 0][np.abs(uT[:, 0]).argmax()], 3); N.set(f"{nm}_pipk_W", uW[:, 0][np.abs(uW[:, 0]).argmax()], 3)
    N.set(f"{nm}_pipkq_T", int(np.abs(uT[:, 0]).argmax()) + 1, 0); N.set(f"{nm}_pipkq_W", int(np.abs(uW[:, 0]).argmax()) + 1, 0)
    N.set(f"{nm}_cum_T", uT[:, 0].sum(), 3); N.set(f"{nm}_cum_W", uW[:, 0].sum(), 3)
    N.set(f"{nm}_xcum_T", uT[:, 1].sum(), 3); N.set(f"{nm}_xcum_W", uW[:, 1].sum(), 3)
    if nm == "m": ITm, IWm = uT, uW
    else: ITu, IWu = uT, uW
# ---- optimal simple rule: loss = var(pi) + alpha_x var(x), alpha_x = kappa/epsilon (Chapter 10), same rule family (rho_i = 0.7, phi_x = 0.125)
EPS = 6.0; AI = 0.1; N.set("alpha_i", AI, 2)
grid = np.concatenate([np.arange(1.05, 3, .05), np.arange(3, 10.01, .25), np.arange(10.5, 40.01, .5)])
def loss(p, mats, g, kap):
    q = dict(p); q["phipi"] = g
    try: P, Q = mats(q)
    except Exception: return np.nan
    S = est.lyap(P, Q @ Q.T); return S[0, 0] + kap / EPS * S[1, 1] + AI * S[2, 2]
LT = np.array([loss(est2.TRUE2, est2.solve_model2, g, .17) for g in grid]); LW = np.array([loss(W3000, est.solve_model, g, W3000["kappa"]) for g in grid])
gT = grid[np.nanargmin(LT)]; gW = grid[np.nanargmin(LW)]
N.set("phi_star_T", gT, 2); N.set("phi_star_W", gW, 2)
LT_at_gW = LT[np.nanargmin(LW)]; N.set("regret", 100 * (LT_at_gW / np.nanmin(LT) - 1), 1)
N.set("loss_T_opt", np.nanmin(LT), 4); N.set("loss_W_pred", np.nanmin(LW), 4); N.set("loss_T_at_gW", LT_at_gW, 4)
N.set("pred_err", 100 * (np.nanmin(LW) / LT_at_gW - 1), 0, True)
# robust rule: minimise the larger of the two models' relative regrets
rr = np.maximum(LT / np.nanmin(LT), LW / np.nanmin(LW)); gR = grid[np.nanargmin(rr)]
N.set("phi_robust", gR, 2); N.set("rob_T", 100 * (LT[np.nanargmin(rr)] / np.nanmin(LT) - 1), 1); N.set("rob_W", 100 * (LW[np.nanargmin(rr)] / np.nanmin(LW) - 1), 1)
# weak-rule loss in the true model at the Chapter 10 benchmark rule 1.5
N.set("loss_T_15", LT[np.argmin(abs(grid - 1.5))], 3); N.set("loss_W_15", LW[np.argmin(abs(grid - 1.5))], 3)
# ---- check against Dynare variances at seven values of phi_pi
D = pd.read_csv(os.path.join(RES, "pol_var.csv")); mxd = 0
for _, row in D.iterrows():
    q = dict(est2.TRUE2); q["phipi"] = row.phipi; P_, Q_ = est2.solve_model2(q); S = est.lyap(P_, Q_ @ Q_.T); mxd = max(mxd, abs(S[0, 0] - row.var_pi), abs(S[1, 1] - row.var_x), abs(S[2, 2] - row.var_i))
N.d["pol_chk"] = f"{mxd:.0e}"; N.d["m:pol_chk"] = N.d["pol_chk"]
# own solver's message at phi_pi = 0.5
try: est.solve_model(dict(est.TRUE, phipi=.5))
except Exception as e: open(os.path.join(OUT, "break32_c.txt"), "w").write("ERRMSG: " + str(e) + "\n")
rows = [["Policy shock: impact on $\\pi$", N.d["m_pi0_T"], N.d["m_pi0_W"]], ["Policy shock: impact on $x$", N.d["m_x0_T"], N.d["m_x0_W"]], ["Policy shock: peak of $\\pi$", N.d["m_pipk_T"], N.d["m_pipk_W"]], ["Policy shock: sum of $\\pi$, 20 quarters", N.d["m_cum_T"], N.d["m_cum_W"]], ["Cost-push shock: impact on $\\pi$", N.d["u_pi0_T"], N.d["u_pi0_W"]], ["Cost-push shock: peak of $\\pi$", N.d["u_pipk_T"], N.d["u_pipk_W"]], ["Cost-push shock: sum of $\\pi$, 20 quarters", N.d["u_cum_T"], N.d["u_cum_W"]]]
table("tab32_irf", ["Response to a one-s.d. shock (pp)", "True (extended)", "Fitted baseline"], rows, "lrr")
N.write()
import matplotlib.pyplot as plt
f, ax = plt.subplots(1, 3, figsize=(10, 2.9))
q = np.arange(1, 21); ax[0].plot(q, ITm[:, 0], color=COL[0], label="true"); ax[0].plot(q, IWm[:, 0], "--", color=COL[1], label="fitted baseline"); ax[0].set_title("inflation, policy shock", fontsize=8); ax[0].legend(fontsize=7, frameon=False)
ax[1].plot(q, ITu[:, 0], color=COL[0]); ax[1].plot(q, IWu[:, 0], "--", color=COL[1]); ax[1].set_title("inflation, cost-push shock", fontsize=8)
ax[2].plot(grid, LT / np.nanmin(LT), color=COL[0], label="true model"); ax[2].plot(grid, LW / np.nanmin(LW), "--", color=COL[1], label="fitted baseline"); ax[2].set_ylim(1, 1.6); ax[2].set_xlim(1, 20); ax[2].set_xlabel("$\\phi_\\pi$"); ax[2].set_title("loss relative to own optimum", fontsize=8); ax[2].legend(fontsize=7, frameon=False)
for a in ax[:2]: a.set_xlabel("quarters")
f.tight_layout(); f.savefig(os.path.join(FIG, "ms_irf.pdf")); plt.close(f)
print({k: v for k, v in N.d.items() if not k.startswith("m:")}); print(W3000, W200)
