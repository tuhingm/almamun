import numpy as np, pandas as pd, sys
from booklib import *
import own_zlb as oz
import importlib, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import own_ss2 as s2
N = Nums("24")
def rd(n): return pd.read_csv(os.path.join(RES, n + ".csv"))
for k in "abc": brk_extract("run_ch24c_1.txt", f"ch24_{k}", f"break24_{k}.txt")
g = rd("ch24_grid"); ss2 = rd("ch24_ss2")
# ---- checks: Occbin versus own solver, all 16 cases
dmax = 0; nsol = []; dures = []
for _, r in g.iterrows():
    sols = oz.path(r.shock, r.phipi, r.phix, r.rho); nsol.append(len(sols)); H, pi, x, i = sols[0]
    dmax = max(dmax, abs(pi.min() - r.pi_pw), abs(x.min() - r.x_pw)); dures.append(int(H) == int(r.dur))
N.set("own_maxdiff", dmax, 0); N.d["own_maxdiff"] = f"{dmax:.0e}"; N.d["m:own_maxdiff"] = N.d["own_maxdiff"]
N.set("own_ncases", len(g), 0); N.set("own_dur_ok", sum(dures), 0); N.set("own_unique", sum(1 for n in nsol if n == 1), 0)
base = g[(g.phipi == 1.5) & (g.phix == .125) & (g.rho == .85)].set_index("shock")
small = base.loc[[-0.002, -0.005]]; N.set("small_diff", float(np.abs(small.x_pw - small.x_lin).max()), 0); N.d["small_diff"] = f"{float(np.abs(small.x_pw-small.x_lin).max()):.0e}"; N.d["m:small_diff"] = N.d["small_diff"]
# ---- second steady state
t = ss2.set_index("guess"); a, b = t.loc[1.0], t.loc[0.99]
N.set("ss_hi_pi", 100 * (a.pi - 1), 4, True); N.set("ss_lo_pi", 100 * (b.pi - 1), 3, True); N.set("ss_lo_pi_ann", 400 * (b.pi - 1), 2, True)
N.set("ss_lo_Y", 100 * (b.Y / a.Y - 1), 3, True); N.set("ss_lo_Delta", b.Delta, 5); N.set("ss_lo_N", b.N, 5)
tr = s2.ss_given_pi(s2.beta)
N.set("py_Y", tr["Y"], 5); N.set("py_Delta", tr["Delta"], 5); N.set("py_N", tr["N"], 5); N.set("py_pi", 100 * (tr["pi"] - 1), 3, True)
N.set("rule_lo", s2.Rrule(tr), 4); N.set("resid_ss2", float(max(t.loc[[1.0, .99, .98], "maxresid"])), 0); N.d["resid_ss2"] = f"{float(max(t.loc[[1.0,.99,.98],'maxresid'])):.0e}"; N.d["m:resid_ss2"] = N.d["resid_ss2"]
N.set("conv_hi", sum(abs(t.loc[[1.0, .995, 1.01], "pi"] - 1) < 1e-6), 0); N.set("conv_lo", sum(abs(t.loc[[.99, .98], "pi"] - .99) < 1e-6), 0)
# ---- shock sweep table
rows = []
for sh, r in base.iterrows():
    ratio = r.x_pw / r.x_lin
    rows.append([f"{100*sh:.1f}", f"{400*sh:.1f}", f"{int(r.dur)}", f"${100*r.i_lin:.2f}$", f"${100*r.x_lin:.2f}$", f"${100*r.x_pw:.2f}$", f"${100*r.pi_lin:.2f}$", f"${100*r.pi_pw:.2f}$", f"{ratio:.1f}"])
table("tab24_sweep", ["Shock (pp, qtr)", "annualised", "Quarters at bound", "Rate, linear (\\%)", "Gap, linear (\\%)", "Gap, Occbin (\\%)", "Inflation, linear (\\%)", "Inflation, Occbin (\\%)", "Ratio of gaps"], rows, "rrrrrrrrr")
b1 = base.loc[-0.01]; b2 = base.loc[-0.02]; b3 = base.loc[-0.03]
for nm, rr in (("m1", b1), ("m2", b2), ("m3", b3)):
    N.set(f"{nm}_dur", rr.dur, 0); N.set(f"{nm}_xl", 100 * rr.x_lin, 2, True); N.set(f"{nm}_xp", 100 * rr.x_pw, 2, True); N.set(f"{nm}_pl", 100 * rr.pi_lin, 2, True); N.set(f"{nm}_pp", 100 * rr.pi_pw, 2, True); N.set(f"{nm}_il", 100 * rr.i_lin, 2, True)
    N.set(f"{nm}_ratio", rr.x_pw / rr.x_lin, 1); N.set(f"{nm}_lratio", rr.loss_pw / rr.loss_lin, 1)
N.set("m2_ann", 400 * -0.02, 0, True); N.set("m1_ann", 400 * -0.01, 0, True)
N.set("ibar_ann", 400 * (1 / .99 - 1), 2); N.set("ibar_q", 100 * (1 / .99 - 1), 2)
# ---- rules table
rows = []
sel = g[(g.phix == .125) & (g.rho == .85) & (g.shock.isin([-0.01, -0.02]))].sort_values(["shock", "phipi"], ascending=[False, True])
for _, r in sel.iterrows():
    rows.append([f"{100*r.shock:.0f}", f"{r.phipi:g}", f"{int(r.dur)}", f"${100*r.i_lin:.2f}$", f"${100*r.x_pw:.2f}$", f"{1e4*r.loss_lin:.2f}", f"{1e4*r.loss_pw:.2f}", f"{r.loss_pw/r.loss_lin:.1f}"])
table("tab24_rules", ["Shock (pp)", "$\\phi_\\pi$", "Quarters at bound", "Rate, linear (\\%)", "Gap, Occbin (\\%)", "Loss, linear ($10^{-4}$)", "Loss, Occbin ($10^{-4}$)", "Ratio"], rows, "rrrrrrrr")
for k, pp in enumerate((1.5, 3, 5, 10)):
    for sh, nm in ((-0.01, "a"), (-0.02, "b")):
        r = g[(g.phipi == pp) & (g.phix == .125) & (g.rho == .85) & (g.shock == sh)].iloc[0]
        N.set(f"L{nm}_{int(pp*10)}", 1e4 * r.loss_pw, 2); N.set(f"Ll{nm}_{int(pp*10)}", 1e4 * r.loss_lin, 2); N.set(f"D{nm}_{int(pp*10)}", r.dur, 0)
r15 = g[(g.phipi == 1.5) & (g.phix == .125) & (g.rho == .85) & (g.shock == -0.02)].iloc[0]; r5 = g[(g.phipi == 5) & (g.shock == -0.02)].iloc[0]
N.set("fac_b", r15.loss_pw / r5.loss_pw, 0); N.set("fac_b_lin", r15.loss_lin / r5.loss_lin, 0)
r15a = g[(g.phipi == 1.5) & (g.phix == .125) & (g.rho == .85) & (g.shock == -0.01)].iloc[0]; r5a = g[(g.phipi == 5) & (g.shock == -0.01)].iloc[0]
N.set("fac_a", r15a.loss_pw / r5a.loss_pw, 0); N.set("fac_a_lin", r15a.loss_lin / r5a.loss_lin, 0)
# phi_x and persistence rows
for nm, sel_ in (("px0", g[(g.phix == 0)]), ("px5", g[(g.phix == .5)])):
    r = sel_.iloc[0]; N.set(f"{nm}_dur", r.dur, 0); N.set(f"{nm}_L", 1e4 * r.loss_pw, 1); N.set(f"{nm}_xp", 100 * r.x_pw, 2, True)
for rho in (.7, .9):
    r = g[(g.rho == rho)].iloc[0]; N.set(f"rho{int(rho*10)}_dur", r.dur, 0); N.set(f"rho{int(rho*10)}_xp", 100 * r.x_pw, 2, True); N.set(f"rho{int(rho*10)}_xl", 100 * r.x_lin, 2, True)
# ---- silent errors
for c in (1, 2, 3, 4):
    d = pd.read_csv(os.path.join(RES, f"ch24_silent_{c}.csv"), header=None); N.set(f"sil{c}_err", d.iloc[0, 2], 0)
d2 = pd.read_csv(os.path.join(RES, "ch24_silent_2.csv"), header=None); N.set("sil2_dur", d2.iloc[0, 3], 0); N.set("sil2_npw", d2.iloc[0, 7], 0); N.set("sil2_xp", 100 * d2.iloc[0, 5], 2, True)
tr = rd("zlb_base"); N.set("base_nper", len(tr), 0)
N.write()
tab = [["Occbin against own solver, 16 cases", "largest gap in trough of $\\pi$ and $x$", N.d["own_maxdiff"]],
       ["Regime sequence", "binding quarters equal in own solver and Occbin", f"{N.d['own_dur_ok']} of {N.d['own_ncases']}"],
       ["Uniqueness", "only one consistent regime sequence in own solver", f"{N.d['own_unique']} of {N.d['own_ncases']}"],
       ["No binding, no difference", "Occbin and linear at shocks of $-0.2$ and $-0.5$ pp", N.d["small_diff"]],
       ["Steady states, two ways", "Dynare from different guesses versus closed form: $Y,\\Delta,N$ at $\\pi=\\beta$", f"{N.d['ss_lo_Y']}\\%, {N.d['ss_lo_Delta']}, {N.d['ss_lo_N']}"],
       ["Steady-state residuals", "static model at both steady states", N.d["resid_ss2"]]]
table("tab24_checks", ["Check", "What it tests", "Result"], tab, "p{0.27\\textwidth}p{0.47\\textwidth}p{0.2\\textwidth}")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(10.5, 2.8)); q = np.arange(len(tr))[:30]
for a, v, tt in ((ax[0], "pi", "Inflation (%)"), (ax[1], "x", "Output gap (%)"), (ax[2], "i", "Policy rate, deviation (%)")):
    a.plot(q, 100 * tr["pw_" + v][:30], color=COL[1], label="Occbin"); a.plot(q, 100 * tr["lin_" + v][:30], color=COL[0], ls="--", label="linear, no bound"); a.set_title(tt, fontsize=8); a.axhline(0, color="k", lw=.5); a.set_xlabel("quarters")
ax[2].axhline(-100 * (1 / .99 - 1), color="k", lw=.8, ls=":"); ax[0].legend(fontsize=6.5, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "zl_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
