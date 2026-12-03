import numpy as np, pandas as pd
from booklib import *
N = Nums("22")
ss = pd.read_csv(os.path.join(RES, "ss_gk0.csv")).set_index("name").value
for k in "abcd": brk_extract("run_ch22d_log.txt", f"ch22_{k}", f"break22_{k}.txt")
def rd(n): return pd.read_csv(os.path.join(RES, n + ".csv"))
pf = rd("pf_big"); pfs = rd("pf_small"); s1 = rd("sim1")
V = ["Y", "I", "Q", "N"]
def pct(d, v, ssd=None): return 100 * (d[v].values[1:41] / ss[v] - 1)
# check: the first-order simulation reproduces Dynare's IRF (sign reversed)
g0 = irf("gk0", "e_xi"); gap = max(np.abs((s1[v].values[1:41] - ss[v]) - (-g0[v].values[0:40])).max() / abs(ss[v]) for v in V); N.set("sim1_vs_irf", f"{gap:.0e}")
rows = []; R = {}
for lab, f in (("1st", None), ("2nd, unpruned", ("sim2_pr0_z0", "sim2_pr0_z1")), ("2nd, pruned", ("sim2_pr1_z0", "sim2_pr1_z1"))):
    if f is None: x = {v: pct(s1, v) for v in V}
    else:
        a, b = rd(f[0]), rd(f[1]); x = {v: 100 * ((a[v].values - b[v].values)[1:41] / ss[v]) for v in V}
    R[lab] = x
    gaps = {v: np.abs(x[v] - pct(pf, v)).max() for v in V}
    rows.append([lab] + [f"${x[v].min():.2f}$" for v in V] + [f"{gaps[v]:.2f}" for v in V])
    key = {"1st": "o1", "2nd, unpruned": "u2", "2nd, pruned": "p2"}[lab]
    for v in V: N.set(f"{key}_gap_{v}", gaps[v], 2); N.set(f"{key}_min_{v}", x[v].min(), 2, True)
for v in V: N.set(f"pf_min_{v}", pct(pf, v).min(), 2, True)
N.set("amp_N", 100 * (1 - 0.32 / 2.67), 0)
# gap closed for net worth and investment by pruned second order
N.set("close_N", 100 * (1 - N.d["p2_gap_N"].replace("$", "") if False else 100 * (1 - float(N.d["p2_gap_N"]) / float(N.d["o1_gap_N"])) / 100 * 1), 0); N.d["close_N"] = f"{100*(1-float(N.d['p2_gap_N'])/float(N.d['o1_gap_N'])):.0f}"; N.d["m:close_N"] = N.d["close_N"]
N.d["close_I"] = f"{100*(1-float(N.d['p2_gap_I'])/float(N.d['o1_gap_I'])):.0f}"; N.d["m:close_I"] = N.d["close_I"]
# drift: stochastic steady state versus deterministic (zero-shock path end), pruned 2nd order, sigma = 5%
z = rd("sim2_pr1_z1")
for v in ("Y", "I", "Q", "N", "phi", "Rk"): N.set(f"drift_{v}", 100 * (z[v].values[-1] / ss[v] - 1), 3, True)
# reading the path without subtracting the drift (silent error)
a = rd("sim2_pr1_z0")
for v in ("I", "N"): N.set(f"nodrift_min_{v}", (100 * (a[v].values[1:41] / ss[v] - 1)).min(), 2, True); N.set(f"nodrift_gap_{v}", np.abs(100 * (a[v].values[1:41] / ss[v] - 1) - pct(pf, v)).max(), 2)
# small shock (1%): first order good enough? use the Chapter 16 numbers recomputed here
N.set("small_o1_N", np.abs(100 * (rd("pf_small")["N"].values[1:41] / ss["N"] - 1) - 0.2 * 100 * g0["N"].values[:40] / ss["N"] * -1).max(), 2)
# --- Brock-Mirman against the exact solution
al, be, rho = .33, .99, .9; kss = (al * be) ** (1 / (1 - al))
def exact(sz, T=61):
    k = [kss]
    for t in range(T - 1): k.append(al * be * np.exp(sz * rho ** t) * k[-1] ** al)
    return np.array(k)
rows2 = []; E = {}
for sz in (5, 20, 50):
    ex = exact(sz / 100); row = [f"{sz}\\%", f"{100*(ex-kss).max()/kss:.1f}"]
    for o, p, key in ((1, 0, "1"), (2, 1, "2")):
        a = rd(f"bm_s{sz}_o{o}_p{p}_z0"); b = rd(f"bm_s{sz}_o{o}_p{p}_z1"); r = (a.k.values - b.k.values)[:61]
        e = 100 * np.abs(r - (ex - kss))[1:41].max() / kss; row.append(f"{e:.3f}"); N.set(f"bm{sz}_o{key}", e, 3); E[(sz, key)] = r
    N.set(f"bm{sz}_peak", 100 * (ex - kss).max() / kss, 1); N.set(f"bm{sz}_ratio", float(N.d[f"bm{sz}_o1"]) / float(N.d[f"bm{sz}_o2"]), 0); row.append(f"{float(N.d[f'bm{sz}_o1'])/float(N.d[f'bm{sz}_o2']):.0f}")
    rows2.append(row)
table("tab22_bm", ["Shock to $\\log A$", "Exact peak response of $k$ (\\%)", "Error, 1st order (pp)", "Error, 2nd order, pruned (pp)", "Ratio"], rows2, "rrrrr")
table("tab22_gk", ["Solution", "$Y$ trough", "$I$ trough", "$Q$ trough", "$N$ trough", "gap $Y$", "gap $I$", "gap $Q$", "gap $N$"], rows + [["Nonlinear path"] + [f"${pct(pf,v).min():.2f}$" for v in V] + ["--"] * 4], "lrrrrrrrr")
N.write()
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(10.5, 2.8)); q = np.arange(1, 41)
for a, v, ttl in ((ax[0], "I", "Investment (%)"), (ax[1], "N", "Banks' net worth (%)")):
    a.plot(q, pct(pf, v), color="k", label="nonlinear path"); a.plot(q, R["1st"][v], color=COL[0], ls="--", label="1st order"); a.plot(q, R["2nd, pruned"][v], color=COL[1], label="2nd, pruned"); a.plot(q, R["2nd, unpruned"][v], color=COL[4], ls=":", label="2nd, unpruned")
    a.set_title(ttl, fontsize=8); a.set_xlabel("quarters"); a.axhline(0, color="k", lw=.5)
ax[0].legend(fontsize=6.5, frameon=False)
a = ax[2]; ex = exact(0.2); a.plot(range(40), 100 * (ex - kss)[1:41] / kss, color="k", label="exact"); a.plot(range(40), 100 * E[(20, "1")][1:41] / kss, color=COL[0], ls="--", label="1st"); a.plot(range(40), 100 * E[(20, "2")][1:41] / kss, color=COL[1], label="2nd, pruned"); a.set_title("Brock--Mirman, 20% shock: $k$ (%)", fontsize=8); a.legend(fontsize=6.5, frameon=False); a.set_xlabel("quarters")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "ho_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
