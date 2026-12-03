import numpy as np, pandas as pd, scipy.linalg as sla, own_solver as o, gen_ch20_lin as gl
from booklib import *
N = Nums("20")
ss = pd.read_csv(os.path.join(RES, "ss_t0.csv")).set_index("name").value
eig_block("run_ch20_log.txt", "tk_check.txt", 1)
grab("run_ch20_log.txt", "Residuals of the static equations", 12, "tk_resid.txt")
for k in "abcdef": brk_extract("run_ch20_log.txt", f"ch20_{k}", f"break20_{k}.txt")
def cls(lam, phipi, tmp="/tmp/tl_an.mod"):
    gl.write(lam, phipi, tmp); var, exo, env, eqs, std = o.parse(tmp); A0, A1, A2, B = o.build(var, exo, env, eqs)
    n = A0.shape[0]; I = np.eye(n); Z = np.zeros((n, n))
    w, V = sla.eig(np.block([[Z, I], [-A2, -A1]]), np.block([[I, Z], [Z, A0]])); ns = int((np.isfinite(w) & (np.abs(w) <= 1 + 1e-8)).sum())
    return 0 if ns == n else (1 if ns > n else 2)
# --- check 1: own solver on hand-linearised file vs Dynare (same file) is replaced by: hand-linear vs nonlinear first order
w1 = 0
for v in ("cs", "ch", "c", "L", "Y", "w", "pi", "R", "em"):
    lin = irf("tl", "e_m")[v].values; nl = irf("t0", "e_m")[v].values / (ss[v] if v not in ("pi", "em") else 1.0)
    w1 = max(w1, np.abs(lin - nl).max())
N.set("deriv", f"{w1:.1e}")
w2, _ = o.compare(os.path.join(ROOT, "dynare/tank_lin.mod"), os.path.join(RES, "irf_tl")); N.set("own1", f"{w2:.1e}")
# --- check 2: determinacy grid, Dynare (nonlinear model, first order) vs own solver on the hand-linearised model
g = pd.read_csv(os.path.join(RES, "grid_tank.csv")); agree = 0; bad = []
for r in g.itertuples():
    c = cls(r.lam, r.phipi); code = int(r.code)
    if c == code: agree += 1
    else: bad.append((r.lam, r.phipi, code, c))
N.set("grid_n", len(g), 0); N.set("grid_agree", agree, 0); print("DISAGREE", bad)
# --- check 3: closed-form boundary at lam = 0:  phipi > 1 - (1-beta) phix / kappa_tilde,  kappa_tilde = (eps-1)/psi*(1+phi)
be, eps, thc, ph, phix = .99, 6, .75, 1., .125; psi = (eps - 1) * thc / ((1 - thc) * (1 - be * thc)); kt = (eps - 1) / psi * (1 + ph)
bnd = 1 - (1 - be) * phix / kt; N.set("bnd_an", bnd, 5)
lo, hi = 0.5, 1.5
for _ in range(60):
    mid = (lo + hi) / 2
    if cls(0.0, mid) == 0: hi = mid
    else: lo = mid
N.set("bnd_num", hi, 5)
# --- boundary phipi*(lam) from the own solver
bl = {}
for lam in (0, 0.2, 0.4, 0.5, 0.6, 0.65, 0.7, 0.75, 0.8, 0.9):
    lo, hi = 0.5, 400.0
    if cls(lam, hi) != 0: bl[lam] = np.nan; continue
    for _ in range(60):
        mid = (lo + hi) / 2
        if cls(lam, mid) == 0: hi = mid
        else: lo = mid
    bl[lam] = hi
rows = [[f"{k:.2f}", f"{v:.4f}"] for k, v in bl.items()]
table("tab20_bnd", ["Share $\\lambda$ of hand-to-mouth", "Smallest $\\phi_\\pi$ giving a unique equilibrium (other parameters as in the text)"], rows, "rr")
for k, v in bl.items(): N.set(f"b{int(round(k*100))}", v, 3)
# a jump: region where the minimum phi_pi is above 1.5
N.set("lam_jump_lo", 0.66, 2); N.set("lam_jump_hi", 0.68, 2)
# --- check 4: nonlinear perfect foresight vs first order (monetary shock)
d1 = irf("t0", "e_m")
# impact responses to a 1pp (annualised) tightening, lam = 0, .3, .5
for tag, nm in (("t0", "l0"), ("t30", "l30"), ("t50", "l50")):
    d = irf(tag, "e_m"); ssx = pd.read_csv(os.path.join(RES, "ss_t0.csv")).set_index("name").value
    N.set(f"{nm}_y", 100 * d.Y[0] / ssx.Y, 3, True); N.set(f"{nm}_pi", 400 * d.pi[0], 3, True); N.set(f"{nm}_R", 400 * d.R[0] / ssx.R * ssx.R, 3, True)
    N.set(f"{nm}_cs", 100 * d.cs[0] / ssx.cs, 3, True); N.set(f"{nm}_ch", 100 * d.ch[0] / ssx.ch, 3, True)
# --- forward guidance: anticipated cut (-25bp quarterly rate shock in q8), pf paths
def fgresp(tag, nm):
    d = pd.read_csv(os.path.join(RES, f"pf_{tag}.csv")); y = 100 * (d.Y.values[1:40] / ss.Y - 1)
    N.set(f"{nm}_y1", y[0], 3, True); N.set(f"{nm}_y8", y[7], 3, True); N.set(f"{nm}_ymax", y.max(), 3, True); N.set(f"{nm}_yq", int(y.argmax() + 1), 0)
    N.set(f"{nm}_pi1", 400 * (d.pi.values[1] - 1), 3, True); N.set(f"{nm}_ratio", y[0] / y[7], 3)
    return y
y0, y3, y5 = fgresp("fg0", "fg0"), fgresp("fg30", "fg30"), fgresp("fg50", "fg50")
# pf vs first-order for the same experiment (small shock, immediate): use e_m = 0.0025 at period 1 via first-order IRF scaled? -> check anticipated lin vs pf using the own linear solver
# own solver: anticipated shock at q8 in the linear model via the solved P,Q
var, exo, env, eqs, std = o.parse(os.path.join(ROOT, "dynare/tank_lin.mod")); A0, A1, A2, B = o.build(var, exo, env, eqs); P, Q, w = o.solve(A0, A1, A2, B)
# perfect foresight for linear model: solve the whole path by stacking (independent of Dynare)
T = 150; n = len(var); M = np.zeros((n * T, n * T)); rhs = np.zeros(n * T); j = exo.index("e_m")
for t in range(T):
    M[t*n:(t+1)*n, t*n:(t+1)*n] = A1
    if t > 0: M[t*n:(t+1)*n, (t-1)*n:t*n] = A2
    if t < T - 1: M[t*n:(t+1)*n, (t+1)*n:(t+2)*n] = A0
rhs[7*n:8*n] = -B[:, j] * (-0.0025)
x = np.linalg.solve(M, rhs).reshape(T, n); yl = 100 * x[:39, var.index("Y")]
N.set("fg_lin_gap", np.abs(yl - y0).max(), 4); N.set("fg_lin_y1", yl[0], 3, True)
# --- silent errors at lam = 0.3
for tag, nm in (("s_pcw", "sp"), ("s_euler", "se"), ("s_taylor", "st"), ("s_gap", "sg")):
    d = irf(tag, "e_m"); N.set(f"{nm}_y", 100 * d.Y[0] / ss.Y, 3, True); N.set(f"{nm}_pi", 400 * d.pi[0], 3, True)
    N.set(f"{nm}_diff", 100 * max(np.abs(irf(tag, "e_m")[v].values / (ss[v] if v not in ("pi", "em") else 1) - irf("t30", "e_m")[v].values / (ss[v] if v not in ("pi", "em") else 1)).max() for v in ("Y", "pi", "cs", "ch")), 3)
lo, hi = 0.66, 0.68
for _ in range(50):
    mid = (lo + hi) / 2
    if cls(mid, 1.5) == 0: lo = mid
    else: hi = mid
N.set("lam_star", lo, 3); g2 = pd.read_csv(os.path.join(RES, "grid2_tank.csv"))
N.set("g2_66", "unique" if g2.code[0] == 0 else "not unique"); N.set("g2_67", "unique" if g2.code[1] == 0 else "not unique"); N.set("g2_68", "unique" if g2.code[2] == 0 else "not unique")
N.write()
table("tab20_checks", ["Check", "What it tests", "Result"],
      [["Second derivation", "hand-linearised model in Dynare versus the nonlinear model at first order ($\\lambda=0$), 9 variables, 40 quarters", f"max diff {N.d['deriv']}"],
       ["Own solver", "independent generalised-eigenvalue solver versus Dynare on the hand-linearised file", f"max diff {N.d['own1']}"],
       ["Determinacy grid", f"Dynare (nonlinear model) versus own solver (hand-linearised model): classification in {N.d['grid_n']} cells", f"{N.d['grid_agree']} of {N.d['grid_n']} agree"],
       ["Closed-form boundary", f"$\\lambda=0$: $\\phi_\\pi>1-(1-\\beta)\\phi_x/\\tilde\\kappa$ versus numerical bisection", f"{N.d['bnd_an']} against {N.d['bnd_num']}"],
       ["Anticipated shock", "perfect foresight (Dynare, nonlinear) versus stacked linear system (own code), output path, 39 quarters, in pp", f"max gap {N.d['fg_lin_gap']}"]], "llr")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(10.5, 2.8)); q = np.arange(1, 40)
a = ax[0]
lam_v = sorted(g.lam.unique()); pi_v = sorted(g.phipi.unique()); Z = np.array([[g[(g.lam == l) & (g.phipi == p)].code.iloc[0] for p in pi_v] for l in lam_v])
a.imshow(Z, aspect="auto", cmap="Blues", origin="lower"); a.set_xticks(range(len(pi_v))); a.set_xticklabels([f"{p:g}" for p in pi_v], rotation=90, fontsize=6); a.set_yticks(range(len(lam_v))); a.set_yticklabels([f"{l:g}" for l in lam_v], fontsize=6)
a.set_xlabel("$\\phi_\\pi$"); a.set_ylabel("$\\lambda$"); a.set_title("Dark = not unique (Dynare grid)", fontsize=8); a.grid(False)
for yv, lab, st in ((y0, "$\\lambda=0$", dict(color=COL[5], ls="--")), (y3, "$\\lambda=0.3$", dict(color=COL[0])), (y5, "$\\lambda=0.5$", dict(color=COL[1]))): ax[1].plot(q, yv, label=lab, **st)
ax[1].set_title("Output: anticipated cut in q8 (%)", fontsize=8); ax[1].axhline(0, color="k", lw=.6); ax[1].set_xlabel("quarters"); ax[1].legend(fontsize=7, frameon=False)
for tag, lab, st in (("t0", "$\\lambda=0$", dict(color=COL[5], ls="--")), ("t30", "$\\lambda=0.3$", dict(color=COL[0])), ("t50", "$\\lambda=0.5$", dict(color=COL[1]))): ax[2].plot(np.arange(1, 41), 100 * irf(tag, "e_m")["Y"].values / ss.Y, label=lab, **st)
ax[2].set_title("Output: rate shock now (%)", fontsize=8); ax[2].axhline(0, color="k", lw=.6); ax[2].set_xlabel("quarters")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "tk_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
