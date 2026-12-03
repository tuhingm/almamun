import numpy as np, pandas as pd
from booklib import *
N = Nums("23")
for k, lg in (("a", "e"), ("b", "e"), ("c", "f")): brk_extract(f"run_ch23{lg}_log.txt", f"ch23_{k}", f"break23_{k}.txt")
def rd(n): return pd.read_csv(os.path.join(RES, n + ".csv"))
eff, dis, wr, sil, sim = rd("ch23_eff"), rd("ch23_dis"), rd("ch23_wrong"), rd("ch23_silent"), rd("ch23_sim")
be, eps_, lam = .99, 6, (1 - .75) * (1 - .99 * .75) / .75; kap = 2 * lam
SS0 = np.loadtxt(os.path.join(RES, "ch23_ss0.csv"), delimiter=","); Wbar_e = -50.0; Wbar_d = float(SS0[2])
def lc(W, Wb): return 100 * (np.exp((1 - be) * (Wb - W)) - 1)           # consumption-equivalent loss, % per period
def lq(df): return .5 * (eps_ / lam * df.o1_sd_lpi ** 2 + 2 * df.o1_sd_xg ** 2) * 100   # quadratic loss as % of consumption
def l10(df): return .5 * ((100 * df.o1_sd_lpi) ** 2 + kap / eps_ * (100 * df.o1_sd_xg) ** 2)   # Chapter 10 loss, %^2
eff["lc"] = lc(eff.m_W, Wbar_e); eff["lq"] = lq(eff); eff["l10"] = l10(eff); eff["ratio"] = eff.lc / eff.lq
dis["dW"] = dis.m_W - Wbar_d
eff["dW"] = eff.m_W - Wbar_e
# ---- checks
base = eff[(eff.phipi == 1.5) & (eff.phix == .125)].iloc[0]
N.set("chk_sdpi", 100 * base.o1_sd_lpi, 2); N.set("chk_sdx", 100 * base.o1_sd_xg, 2); N.set("chk_l10", base.l10, 3)
N.set("imp_pi", 1.282599, 4); N.set("imp_x", -2.052159, 4)
N.set("ss_n", float(SS0[0]), 10)
N.set("ss_closed", (5 / 6) ** .5, 10)
sim["dth"] = sim.sim_meanW
th = pd.concat([eff[(eff.phipi == 1.5) & (eff.phix == .125)], eff[(eff.phipi == 5) & (eff.phix == 0)], eff[(eff.phipi == 10) & (eff.phix == 0)]])
dd = np.abs(sim.sim_meanW.values - th.m_W.values); N.set("sim_maxdiff", dd.max(), 3)
N.set("sim_sdpi", 100 * np.abs(sim.sim_sdlpi.values / th.sd_lpi.values - 1).max(), 1)
N.set("sim_sdx", 100 * np.abs(sim.sim_sdxg.values / th.sd_xg.values - 1).max(), 1)
for k, (a, b) in enumerate(((1.5, .125), (5, 0), (10, 0))): N.set(f"sim_W{k}", sim.sim_meanW.values[k], 3, True); N.set(f"th_W{k}", th.m_W.values[k], 3, True)
N.set("sim_T", 100000, 0)
N.set("ratio_min", eff.ratio.min(), 3); N.set("ratio_max", eff.ratio.max(), 3)
# ---- main table (phi_x = 0 grid + the phi_x rows)
rows = []
for _, r in eff.iterrows():
    d = dis[(dis.phipi == r.phipi) & (dis.phix == r.phix)].iloc[0]
    rows.append([f"{r.phipi:g}", f"{r.phix:g}", f"{100*r.o1_sd_lpi:.2f}", f"{100*r.o1_sd_xg:.2f}", f"{r.l10:.3f}", f"{r.lc:.3f}", f"{r.m_C:.4f}", f"{d.dW:.3f}"])
table("tab23_main", ["$\\phi_\\pi$", "$\\phi_x$", "sd $\\pi$ (\\%)", "sd $x$ (\\%)", "Ch.~10 loss ($\\%^2$)", "Welfare cost (\\% of $C$)", "$E[C]$", "$W-\\bar W$, distorted"], rows, "rrrrrrrr")
def rk(df, col, asc): 
    d = df[df.phix == 0].sort_values(col, ascending=asc); return [int(x) if x == int(x) else x for x in d.phipi]
N.set("best_eff", eff[eff.phix == 0].sort_values("m_W", ascending=False).iloc[0].phipi, 0)
N.set("best_dis", dis[dis.phix == 0].sort_values("m_W", ascending=False).iloc[0].phipi, 0)
N.set("best_l10", eff[eff.phix == 0].sort_values("l10").iloc[0].phipi, 0)
e0 = eff[eff.phix == 0].set_index("phipi"); d0 = dis[dis.phix == 0].set_index("phipi")
N.set("lc5", e0.loc[5, "lc"], 3); N.set("lc10", e0.loc[10, "lc"], 3); N.set("lc15", e0.loc[1.5, "lc"], 3)
N.set("lq5", e0.loc[5, "lq"], 3); N.set("lq10", e0.loc[10, "lq"], 3)
N.set("dW5e", e0.loc[5, "m_W"] - e0.loc[10, "m_W"], 4, True); N.set("dW5d", d0.loc[5, "m_W"] - d0.loc[10, "m_W"], 4, True)
N.set("lc_tay", base.lc, 3); N.set("lc_tay0", e0.loc[1.5, "lc"], 3)
N.set("mC5", e0.loc[5, "m_C"], 4); N.set("mC10", e0.loc[10, "m_C"], 4)
N.set("ssW_dis", Wbar_d, 3, True)
# ---- shock-size sweep
rows = []
for sg, nm in ((.0025, "s025"), (.01, "eff"), (.03, "s030")):
    d = eff if nm == "eff" else rd(f"ch23_{nm}")
    d = d.copy(); d["lc"] = lc(d.m_W, Wbar_e); d["lq"] = lq(d)
    for (a, b) in ((1.5, .125), (5, 0), (10, 0)):
        r = d[(d.phipi == a) & (d.phix == b)].iloc[0]
        rows.append([f"{100*sg:.2f}\\%", f"{a:g}", f"{b:g}", f"{r.lq:.4f}", f"{r.lc:.4f}", f"{r.lc/r.lq:.3f}"])
    w = {a: d[(d.phipi == a) & (d.phix == 0)].m_W.values[0] for a in (5, 10)}
    N.set(f"best_{nm}", 5 if w[5] > w[10] else 10, 0)
    N.set(f"ratio_{nm}", d[(d.phipi == 5) & (d.phix == 0)].eval("lc/lq").values[0], 3)
    N.set(f"dW_{nm}", w[5] - w[10], 5, True)
table("tab23_sig", ["Shock sd", "$\\phi_\\pi$", "$\\phi_x$", "Quadratic loss (\\% of $C$)", "Second-order welfare cost (\\% of $C$)", "Ratio"], rows, "rrrrrr")
# ---- silent errors
o1 = sil[sil.case == "o1"]; N.set("o1_W", o1.m_W.values[0], 1, True); N.set("o1_tie", o1.m_W.max() - o1.m_W.min(), 6)
wrow = wr.set_index("phipi")
N.set("wr_sdpi", 100 * wr.sd_lpi.values[0], 2); N.set("wr_sdx", 100 * wr.sd_xg.values[0], 2); N.set("wr_best", 5 if wrow.loc[5, "m_W"] > wrow.loc[10, "m_W"] else 10, 0)
N.set("wr_lc", lc(wr.m_W.values[0], Wbar_e), 3)
N.set("wr_lc5", lc(wr.m_W.values[1], Wbar_e), 3)
N.set("mxg_d5", 100*d0.loc[5,"m_xg"], 2, True); N.set("mxg_d10", 100*d0.loc[10,"m_xg"], 2, True); N.set("mxg_d15", 100*d0.loc[1.5,"m_xg"], 2, True)
N.write()
tab = [["Sim. mean $W$ (T=100{,}000)"] + [f"${x:.3f}$" for x in sim.sim_meanW], ["Theory mean $W$"] + [f"${x:.3f}$" for x in th.m_W]]
table("tab23_checks", ["Check", "(1.5, 0.125)", "(5, 0)", "(10, 0)"], tab, "lrrr")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(10.5, 2.8)); g = e0.index.values
ax[0].plot(g, e0.lc, "o-", color=COL[1], label="second-order welfare"); ax[0].plot(g, e0.lq, "s--", color=COL[0], label="quadratic loss"); ax[0].set_xscale("log"); ax[0].set_title("Cost of the rule (% of $C$), efficient SS", fontsize=8); ax[0].legend(fontsize=6.5, frameon=False); ax[0].set_xlabel("$\\phi_\\pi$ ($\\phi_x=0$)")
ax[1].plot(g, e0.m_W - e0.m_W.max(), "o-", color=COL[1], label="efficient SS"); ax[1].plot(g, d0.m_W - d0.m_W.max(), "s-", color=COL[4], label="distorted SS"); ax[1].set_xscale("log"); ax[1].set_title("Welfare relative to best rule on grid", fontsize=8); ax[1].legend(fontsize=6.5, frameon=False); ax[1].set_xlabel("$\\phi_\\pi$ ($\\phi_x=0$)")
ax[2].plot(g, e0.m_C, "o-", color=COL[2], label="$E[C]$ (efficient SS)"); ax[2].set_xscale("log"); ax[2].set_title("Mean consumption", fontsize=8); ax[2].set_xlabel("$\\phi_\\pi$ ($\\phi_x=0$)")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "wf_cost.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
print(eff[["phipi","phix","lc","lq","ratio","l10"]]); print(rk(eff,'m_W',False), rk(dis,'m_W',False), rk(eff,'l10',True))
