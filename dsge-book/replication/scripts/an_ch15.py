import numpy as np, pandas as pd, own_solver as o
from booklib import *
N = Nums("15"); P = lambda tag, sh: irf(tag, sh) * 100
# --- real output blocks
eig_block("run_ch15_log.txt", "fa_check.txt", 1)
for k in "abcdef": brk_extract("run_ch15_log.txt", f"ch15_{k}", f"break15_{k}.txt")
# --- validation
w1, _ = o.compare(os.path.join(ROOT, "dynare/fa_bgg.mod"), os.path.join(RES, "irf_bgg0")); w2, _ = o.compare(os.path.join(ROOT, "dynare/fa_base.mod"), os.path.join(RES, "irf_base"))
def maxdiff(t1, t2): return max(np.abs(irf(t1, s)[v].values - irf(t2, s)[v].values).max() for s in ["e_a", "e_xi", "e_m"] for v in irf(t2, s).columns if v in irf(t1, s).columns)
nest = maxdiff("bgg_chi0", "base"); nest2 = maxdiff("chi0w1", "base")
for k, v in dict(own1=w1, own2=w2, nest=nest, nest2=nest2).items(): N.set(k, f"{v:.0e}".replace("e-0", "\\times10^{-").replace("e-", "\\times10^{-") + "}" if False else f"{v:.1e}")
# --- impact tables
tags = [("base", "No accelerator"), ("bgg0", r"$\omega=0$"), ("bgg_w5", r"$\omega=0.5$"), ("bgg_w10", r"$\omega=1$")]
def row(lab, var, sh, nd=2):
    out = [lab]
    for t, _ in tags:
        d = P(t, sh)
        out.append("--" if var not in d.columns else f"${d[var].iloc[0]:+.{nd}f}$")
    return out
for sh, nm, rows in [("e_xi", "tab15_xi", [("Nominal depreciation (\\%)", "e"), ("Terms of trade (\\%)", "tot"), ("Output (\\%)", "y"), ("Investment (\\%)", "inv"), ("Entrepreneurs' net worth (\\%)", "n"), ("Consumption (\\%)", "c")]),
                     ("e_a", "tab15_a", [("Output (\\%)", "y"), ("Investment (\\%)", "inv"), ("Net worth (\\%)", "n"), ("Real exchange rate: terms of trade (\\%)", "tot")]),
                     ("e_m", "tab15_m", [("Output (\\%)", "y"), ("Investment (\\%)", "inv"), ("Net worth (\\%)", "n")])]:
    table(nm, ["Impact response"] + [l for _, l in tags], [row(l, v, sh) for l, v in rows], "lrrrr")
# --- key numbers (percent)
for t, k in [("base", "b"), ("bgg0", "0"), ("bgg_w5", "5"), ("bgg_w10", "1")]:
    d = P(t, "e_xi")
    for v in ["y", "inv", "e", "tot", "c"] + (["n"] if t != "base" else []): N.set(f"xi_{v}_{k}", d[v].iloc[0], 2, True)
    neg = np.where(d.y.values < 0)[0]; N.set(f"xi_swq_{k}", int(neg[0] + 1) if len(neg) else 99, 0)
    N.set(f"xi_ytr_{k}", d.y.min(), 2); N.set(f"xi_ytrq_{k}", int(d.y.values.argmin() + 1), 0)
    d = P(t, "e_a"); N.set(f"a_y_{k}", d.y.iloc[0], 2, True); N.set(f"a_inv_{k}", d.inv.iloc[0], 2, True)
    if t != "base": N.set(f"a_n_{k}", d.n.iloc[0], 2, True)
    d = P(t, "e_m"); N.set(f"m_inv_{k}", d.inv.iloc[0], 2, True); N.set(f"m_y_{k}", d.y.iloc[0], 2, True)
    if t != "base": N.set(f"m_n_{k}", d.n.iloc[0], 2, True)
amp_a = P("bgg0", "e_a").inv.iloc[0] / P("base", "e_a").inv.iloc[0]; amp_m = P("bgg0", "e_m").inv.iloc[0] / P("base", "e_m").inv.iloc[0]
N.set("amp_a", amp_a, 2); N.set("amp_m", amp_m, 2)
# arithmetic of the net-worth equation at omega = 1, premium shock: n = ell*rk - (ell-1)*omega*tot
d = irf("bgg_w10", "e_xi").iloc[0] * 100
N.set("nw_rk", d.rk, 2, True); N.set("nw_ell_rk", 2 * d.rk, 2, True); N.set("nw_val", -1 * d.tot, 2, True); N.set("nw_sum", 2 * d.rk - d.tot, 2, True); N.set("nw_n", d.n, 2, True)
d0 = irf("bgg0", "e_xi").iloc[0] * 100; N.set("nw0_rk", d0.rk, 2, True); N.set("nw0_n", d0.n, 2, True); N.set("nw0_2rk", 2 * d0.rk, 2, True)
# sweep and threshold
sw = pd.read_csv(os.path.join(RES, "sweep15.csv")); x = sw.omega.values; y = sw.y_xi.values * 100
i = np.where(np.sign(y[:-1]) != np.sign(y[1:]))[0][0]; ws = x[i] + (0 - y[i]) * (x[i + 1] - x[i]) / (y[i + 1] - y[i])
N.set("omega_star", ws, 2); N.set("sw_ymin", y.min(), 2); N.set("sw_ymax", y.max(), 2)
# silent errors
ds = P("sign", "e_m"); N.set("sg_m_inv", ds.inv.iloc[0], 2, True); N.set("sg_m_n", ds.n.iloc[0], 2, True)
ds = P("sign", "e_a"); N.set("sg_a_inv", ds.inv.iloc[0], 2, True)
amp_sg = ds.inv.iloc[0] / P("base", "e_a").inv.iloc[0]; N.set("sg_amp_a", amp_sg, 2)
dv = P("valsign", "e_xi"); N.set("vs_y", dv.y.iloc[0], 2, True); N.set("vs_inv", dv.inv.iloc[0], 2, True); N.set("vs_n", dv.n.iloc[0], 2, True)
dt = P("bgg0", "e_xi"); N.set("vs_n_right", P("bgg_w10", "e_xi").n.iloc[0], 2, True)
dd = P("bgg_w10", "e_xi"); N.set("vs_inv_right", dd.inv.iloc[0], 2, True); N.set("vs_y_right", dd.y.iloc[0], 2, True)
tm = P('timing','e_a'); N.set('tm_inv', tm.inv.iloc[0], 2, True)
N.write()
# --- figures
S = [("No accelerator", lambda tag: None)]
ser = [("No accelerator", P("base", "e_xi"), dict(color=COL[5], ls="--")), (r"$\omega=0$", P("bgg0", "e_xi"), dict(color=COL[0])), (r"$\omega=0.5$", P("bgg_w5", "e_xi"), dict(color=COL[1])), (r"$\omega=1$", P("bgg_w10", "e_xi"), dict(color=COL[4]))]
import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 4, figsize=(11, 4.4))
for r, (sh, ttl) in enumerate([("e_xi", "Premium shock"), ("e_a", "Technology shock")]):
    for c, (var, lab) in enumerate([("y", "Output"), ("inv", "Investment"), ("n", "Net worth"), ("e", "Nominal exchange rate")]):
        a = ax[r][c]
        for (l, _, st), (t, _) in zip(ser, tags):
            d = P(t, sh)
            if var in d.columns: a.plot(np.arange(1, 41), d[var].values, label=l, **st)
        a.axhline(0, color="k", lw=0.6); a.set_title(f"{ttl}: {lab} (%)", fontsize=8)
        if r == 1: a.set_xlabel("quarters")
ax[0][0].legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "fa_irf.pdf")); plt.close(fig)
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6))
ax[0].plot(x, y, color=COL[0]); ax[0].axhline(0, color="k", lw=.6); ax[0].axvline(ws, color=COL[4], ls=":"); ax[0].set_xlabel(r"share of debt in foreign currency $\omega$"); ax[0].set_title("Impact response of output (%)", fontsize=8)
ax[1].plot(x, sw.inv_xi.values * 100, color=COL[1]); ax[1].set_xlabel(r"share of debt in foreign currency $\omega$"); ax[1].set_title("Impact response of investment (%)", fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fa_sweep.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items()})
