import numpy as np, pandas as pd
from booklib import *
N = Nums("18")
ss = pd.read_csv(os.path.join(RES, "ss_f0.csv")).set_index("name").value; ssg = pd.read_csv(os.path.join(RES, "ss_s_gy.csv")).set_index("name").value
eig_block("run_ch18_log.txt", "fs_check.txt", 1)
grab("run_ch18_log.txt", "Residuals of the static equations", 17, "fs_resid.txt")
for k in "abcdefg": brk_extract("run_ch18_log.txt", f"ch18_{k}", f"break18_{k}.txt")
def d(tag, v): return irf(tag, "e_g")[v].values
def mult(tag, h=None):
    y, g = d(tag, "Y"), d(tag, "G"); return y[0] / g[0], (y[:20].sum() / g[:20].sum())
V = ["c", "i", "L", "Y", "k", "w"]
def relmax(t1, t2): return max(np.abs(d(t1, v) / ss[v] - d(t2, v) / ss[v]).max() for v in V) * 100  # pp
# --- steady state facts
N.set("c_ss", ss.c, 3); N.set("k_y", ss.k / (4 * ss.Y), 2); N.set("cy", ss.c / ss.Y, 3); N.set("iy", ss.i / ss.Y, 3); N.set("cr_ss", ss.cr, 3); N.set("ch_ss", ss.ch, 3)
# --- check 1: analytic static multiplier
ds = irf("fs", "e_g"); L, G = 1 / 3, 0.2 / 3
N.set("stat_an", L / (2 * L - G), 4); N.set("stat_dyn", ds.Y[0] / ds.G[0], 4); N.set("stat_diff", abs(ds.Y[0] / ds.G[0] - L / (2 * L - G)) , 2); N.d["stat_diff"] = f"{abs(ds.Y[0]/ds.G[0]-L/(2*L-G)):.0e}"
# --- check 2: Ricardian equivalence at lam = 0 (balanced vs deficit financing)
N.set("rec0", relmax("f0", "fdef"), 2); N.d["rec0"] = f"{relmax('f0','fdef')/100:.0e}"
for lm in (10, 20, 30, 50): N.set(f"rec{lm}", relmax(f"fl{lm}", f"fld{lm}"), 3)
ok = relmax("f0", "fdef") < 1e-8 and all(relmax(f"fl{lm}", f"fld{lm}") > 1e-3 for lm in (10, 20, 30, 50))
N.set("grid_ok", "yes" if ok else "NO")
# deficit path: tax on impact
N.set("T_bal", 100 * d("f0", "T")[0] / ss["T"], 2); N.set("T_def0", 100 * d("fdef", "T")[0] / ss["T"], 2)
# --- check 3: nonlinear perfect foresight
def pf(tag): return pd.read_csv(os.path.join(RES, f"pf_{tag}.csv"))
for tag, shock in (("fsmall", 0.01), ("fbig", 0.10)):
    dd = pf(tag); sc = shock / 0.01
    for v in ("Y", "c", "i", "L"):
        nl = 100 * (dd[v].values[1:41] / ss[v] - 1); lin = sc * 100 * d("f0", v) / ss[v]
        N.set(f"pf_{tag}_{v}", np.abs(nl - lin).max(), 3); k = np.abs(lin).argmax(); N.set(f"pf_{tag}_{v}_lin", lin[k], 3, True); N.set(f"pf_{tag}_{v}_nl", nl[k], 3, True)
# --- multipliers
rows = []
for lab, tb, td in (("0", "f0", "fdef"), ("0.1", "fl10", "fld10"), ("0.2", "fl20", "fld20"), ("0.3", "fl30", "fld30"), ("0.5", "fl50", "fld50")):
    mb, md = mult(tb), mult(td); rows.append([f"$\\lambda={lab}$", f"${mb[0]:.3f}$", f"${mb[1]:.3f}$", f"${md[0]:.3f}$", f"${md[1]:.3f}$"])
    key = lab.replace("0.", "").replace("0", "0") if lab != "0" else "0"; key = "0" if lab == "0" else lab[2:]
    N.set(f"mb{key}", mb[0], 3); N.set(f"mbc{key}", mb[1], 3); N.set(f"md{key}", md[0], 3); N.set(f"mdc{key}", md[1], 3)
table("tab18_mult", ["Hand-to-mouth share", "Impact, balanced budget", "20q cumulative, balanced", "Impact, deficit", "20q cumulative, deficit"], rows, "lrrrr")
# components at lam = 0.3, balanced
for v, nm in (("cr", "cr"), ("ch", "ch"), ("c", "c"), ("i", "i"), ("L", "L")):
    N.set(f"l30_{nm}", 100 * d("fl30", v)[0] / ss[v], 3 if False else 2, True) if v not in ("ch",) else N.set("l30_ch", 100 * d("fl30", "ch")[0] / ss.ch, 2, True)
for v, nm in (("c", "c"), ("i", "i"), ("L", "L")): N.set(f"l0_{nm}", 100 * d("f0", v)[0] / ss[v], 2, True)
N.set("l0_cr", 100 * d("f0", "cr")[0] / ss.cr, 2, True)
N.set("l30d_c", 100 * d("fld30", "c")[0] / ss.c, 2, True); N.set("l30b_c", 100 * d("fl30", "c")[0] / ss.c, 2, True)
N.set("l30d_T", 100 * d("fld30", "T")[0] / ss["T"], 2, True); N.set("l30d_T8", 100 * d("fld30", "T")[7] / ss["T"], 2, True); N.set("l30d_dmax", d("fld30", "d").max() / (4 * ss.Y) * 100, 2)
# --- silent errors (lam = 0.3, deficit-financed): compare with correct fld30
for tag, nm in (("s_dtime", "sd"), ("s_taxd", "st")):
    m = mult(tag); N.set(f"{nm}_m", m[0], 3); N.set(f"{nm}_mc", m[1], 3)
    N.set(f"{nm}_diff", max(np.abs(d(tag, v) / ss[v] - d("fld30", v) / ss[v]).max() for v in V) * 100, 3)
N.set('sd_ddiff', np.abs(d('s_dtime','d')-d('fld30','d')).max()/(4*ss.Y)*100, 3)
N.set('sd_dmax', d('fld30','d').max()/(4*ss.Y)*100, 3)
m = mult("s_rt"); N.set("sr_m", m[0], 3); N.set("sr_mc", m[1], 3); N.set("sr_diff", relmax("s_rt", "f0"), 3)
N.set("sg_c", ssg.c, 3, True); N.set("sg_Y", ssg.Y, 3)
N.write()
# figure
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 4, figsize=(11, 2.6)); q = np.arange(1, 41)
S = [("$\\lambda=0$", "f0", dict(color=COL[5], ls="--")), ("$\\lambda=0.3$, balanced", "fl30", dict(color=COL[0])), ("$\\lambda=0.3$, deficit", "fld30", dict(color=COL[1]))]
for a, (ttl, v) in zip(ax, [("Output (%)", "Y"), ("Consumption (%)", "c"), ("Investment (%)", "i"), ("Taxes (%)", "T")]):
    for lab, t, st in S: a.plot(q, 100 * d(t, v) / ss[v], label=lab, **st)
    a.axhline(0, color="k", lw=.6); a.set_title(ttl, fontsize=8); a.set_xlabel("quarters")
ax[0].legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "fs_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
