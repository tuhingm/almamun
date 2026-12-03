import numpy as np, pandas as pd
from scipy.optimize import fsolve
from booklib import *
N = Nums("21")
ss = pd.read_csv(os.path.join(RES, "ss_c0.csv")).set_index("name").value
eig_block("run_ch21_log.txt", "cl_check.txt", 1)
grab("run_ch21_log.txt", "Residuals of the static equations", 14, "cl_resid.txt")
for k in "abcdef": brk_extract("run_ch21_log.txt", f"ch21_{k}", f"break21_{k}.txt")
be, al, gm, de, ph, pe, tb, ze, rS = .99, .33, .04, .025, 1., 1., .20, 1., .99
rk = 1 / be - 1 + de; L0 = 1 / 3
RES_MAX = [0.0]
def sol(tau, dam, taubase=tb):
    nu = 1 - al - gm
    Y0 = ((al / rk) ** al * (gm / (pe * (1 + taubase))) ** gm * L0 ** nu) ** (1 / nu); E0 = gm * Y0 / (pe * (1 + taubase)); Sb = ze * E0 / (1 - rS); K0 = al * Y0 / rk; C0 = Y0 - de * K0 - pe * E0
    chi = nu * Y0 / L0 / (C0 * L0 ** ph)
    def f(x):
        L, Y = np.exp(x); E = gm * Y / (pe * (1 + tau)); S = ze * E / (1 - rS); K = al * Y / rk; C = Y - de * K - pe * E
        return [np.log(Y) - (-dam * (S - Sb) + al * np.log(K) + nu * np.log(L) + gm * np.log(E)), np.log(chi * L ** ph * C) - np.log(nu * Y / L)]
    x = fsolve(f, np.log([L0, Y0]), xtol=1e-12); RES_MAX[0] = max(RES_MAX[0], np.abs(f(x)).max()); L, Y = np.exp(x); E = gm * Y / (pe * (1 + tau)); S = ze * E / (1 - rS); K = al * Y / rk; C = Y - de * K - pe * E
    return dict(L=L, Y=Y, E=E, S=S, K=K, C=C)
b = sol(tb, 0.01); N.set("ss_diff", max(abs(b[k] / ss[k] - 1) for k in ("Y", "E", "C", "S", "K")), 2); N.d["ss_diff"] = f"{max(abs(b[k]/ss[k]-1) for k in ('Y','E','C','S','K')):.0e}"
# --- long-run elasticities: Python derivative vs Dynare near-permanent shock
h = 1e-5
for X in ("E", "Y", "C", "S", "K", "L"):
    el = (np.log(sol(tb * (1 + h), 0.01)[X]) - np.log(sol(tb * (1 - h), 0.01)[X])) / (np.log(1 + h) - np.log(1 - h))
    d = irf("cl", "e_t"); k = 1150; ltau = d.ltau.values[k]; dyn = (d[X].values[k] / ss[X]) / ltau
    N.set(f"el_py_{X}", el, 3, True); N.set(f"el_dyn_{X}", dyn, 3, True); N.set(f"el_gap_{X}", abs(el - dyn), 3); N.d[f"el_gap_{X}"] = f"{abs(el-dyn):.0e}"
# --- nonlinear perfect foresight vs first order
def pf(tag): return pd.read_csv(os.path.join(RES, f"pf_{tag}.csv"))
c0 = irf("c0", "e_t")
for tag, shock in (("csmall", 0.0693147), ("cbig", 0.693147)):
    d = pf(tag); sc = shock / 0.693147
    for v in ("E", "Y", "C", "K"):
        nl = 100 * (d[v].values[1:101] / ss[v] - 1); lin = sc * 100 * c0[v].values[:40] / ss[v] if False else None
c1 = irf("c1", "e_t")
for tag, shock in (("csmall", 0.0693147), ("cbig", 0.693147)):
    d = pf(tag); sc = shock / 0.693147
    for v in ("E", "Y", "C", "K"):
        nl = 100 * (d[v].values[1:101] / ss[v] - 1); lin = sc * 100 * c1[v].values[:100] / ss[v]
        N.set(f"pf_{tag}_{v}", np.abs(nl - lin).max(), 3); k = np.abs(lin).argmax(); N.set(f"pf_{tag}_{v}_lin", lin[k], 2, True); N.set(f"pf_{tag}_{v}_nl", nl[k], 2, True)
# --- the experiment: a doubling of the tax (rho = 0.98), responses in % (first order)
def r(tag, v, k): return 100 * irf(tag, "e_t")[v].values[k] / ss[v]
for v in ("E", "Y", "C", "I", "L", "K", "S"):
    N.set(f"i_{v}", r("c1", v, 0), 2, True); N.set(f"q40_{v}", r("c1", v, 39), 2, True); N.set(f"q200_{v}", r("c1", v, 199), 2, True)
N.set("tau_q40", 100 * c1.tau.values[39] / ss.tau, 1, True)
# --- permanent doubling: steady-state change (nonlinear, Python) with and without damages
rows = []
for dm, lab in ((0.01, "$d=0.01$ (baseline)"), (0.0, "$d=0$ (no damages)"), (0.5, "$d=0.5$")):
    s2 = sol(2 * tb, dm); s1 = sol(tb, dm); rows.append([lab] + [f"${100*(s2[k]/s1[k]-1):+.2f}$" for k in ("E", "S", "Y", "C", "L")])
    key = {0.01: "bl", 0.0: "nd", 0.5: "hd"}[dm]
    for k in ("E", "S", "Y", "C"): N.set(f"perm_{key}_{k}", 100 * (s2[k] / s1[k] - 1), 2, True)
table("tab21_perm", ["Permanent doubling of the tax: steady-state change (per cent)", "Emissions $E$", "Carbon stock $S$", "Output $Y$", "Consumption $C$", "Hours $L$"], rows, "lrrrrr")
# --- silent errors (impact and quarter 40, relative to baseline c1 horizon 40)
for tag, nm in (("s_notax", "sn"), ("s_dtime", "sd"), ("s_etime", "se"), ("s_dam0", "s0"), ("s_dam1", "s5")):
    d = irf(tag, "e_t")
    N.set(f"{nm}_E", 100 * d.E[0] / ss.E, 2, True); N.set(f"{nm}_Y", 100 * d.Y[0] / ss.Y, 2, True); N.set(f"{nm}_Y40", 100 * d.Y[39] / ss.Y, 3, True); N.set(f"{nm}_S40", 100 * d.S[39] / ss.S, 2, True)
    N.set(f"{nm}_diff", 100 * max(np.abs(d[v].values / ss[v] - c1[v].values[:40] / ss[v]).max() for v in ("E", "Y", "C", "S", "K")), 3)
N.set("base_Y40", r("c1", "Y", 39), 3, True); N.set("base_S40", r("c1", "S", 39), 2, True)
N.set('solve_res', RES_MAX[0], 2); N.d['solve_res'] = f"{RES_MAX[0]:.0e}"
N.write()
table("tab21_checks", ["Check", "What it tests", "Result"],
      [["Steady state", "closed form (Dynare) versus numerical solve (Python), five variables, max relative gap", f"{N.d['ss_diff']}"],
       ["Long-run elasticities", "Python finite-difference derivative of the steady state versus Dynare's near-permanent response ($\\rho=0.99995$, quarter 1150): $E,Y,C,S$, max gap", f"{max(float(N.d['el_gap_'+x]) for x in 'EYCS'):.0e}"],
       ["Nonlinear path, 7\\% tax rise", "perfect foresight versus first order: $E,Y,C,K$, max gap (pp)", f"{N.d['pf_csmall_E']}, {N.d['pf_csmall_Y']}, {N.d['pf_csmall_C']}, {N.d['pf_csmall_K']}"],
       ["Nonlinear path, doubled tax", "same", f"{N.d['pf_cbig_E']}, {N.d['pf_cbig_Y']}, {N.d['pf_cbig_C']}, {N.d['pf_cbig_K']}"]], "llr")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 4, figsize=(11, 2.6)); q = np.arange(1, 201)
for a, (ttl, v) in zip(ax, [("Emissions (%)", "E"), ("Output (%)", "Y"), ("Consumption (%)", "C"), ("Carbon stock (%)", "S")]):
    a.plot(q, 100 * c1[v].values[:200] / ss[v], color=COL[0]); a.axhline(0, color="k", lw=.6); a.set_title(ttl, fontsize=8); a.set_xlabel("quarters")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "cl_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:") and not k.startswith("pf_")})
