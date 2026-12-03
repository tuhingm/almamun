import numpy as np, pandas as pd, own_solver as o
from booklib import *
N = Nums("17")
ss = pd.read_csv(os.path.join(RES, "ss_h0.csv")).set_index("name").value
ssn = pd.read_csv(os.path.join(RES, "ss_nd.csv")).set_index("name").value
eig_block("run_ch17_log.txt", "hs_check.txt", 1)
grab("run_ch17_log.txt", "Residuals of the static equations", 19, "hs_resid.txt")
for k in "abcdfg": brk_extract("run_ch17_log.txt", f"ch17_{k}", f"break17_{k}.txt")
V = ["cs", "cb", "Ls", "Lb", "Y", "ws", "wb", "q", "hs", "hb", "b", "R", "mu"]
def hat(tag, shock, v, s=ss): return irf(tag, shock)[v].values / s[v]   # log-deviation (fraction)
def sci(x): return f"{x:.0e}"
# --- check 1: own solver on the hand-linearised file vs Dynare on the same file
w1, _ = o.compare(os.path.join(ROOT, "dynare/housing_lin.mod"), os.path.join(RES, "irf_hl")); N.set("own1", f"{w1:.1e}")
# --- check 2: hand-linearised (Dynare) vs nonlinear model first order (Dynare), in log-deviations
w2 = 0
for e in ("e_a", "e_j"):
    L = irf("hl", e)
    for v in V: w2 = max(w2, np.abs(L[v].values - hat("h0", e, v)).max())
    w2 = max(w2, np.abs(L["A"].values - irf("h0", e)["lA"].values).max(), np.abs(L["j"].values - irf("h0", e)["ljv"].values).max())
N.set("deriv", f"{w2:.1e}")
# --- check 3: nesting m = 0 versus the model with no debt at all
w3 = 0
for e in ("e_a", "e_j"):
    for v in ["cs", "cb", "Ls", "Lb", "Y", "ws", "wb", "q", "hs", "hb"]:
        w3 = max(w3, np.abs(irf("hm0", e)[v].values - irf("nd", e)[v].values).max())
N.set("nest", f"{w3:.1e}")
w3s = max(abs(ss[v] - ssn[v]) for v in [])  if False else None
# steady states: m=0 variant has no ss csv; compare impact responses only
# --- check 4: resource constraint (not imposed) holds
w4 = 0
for e in ("e_a", "e_j"):
    d = irf("h0", e); w4 = max(w4, np.abs(d.Y - d.cs - d.cb).max())
N.set("walras", f"{w4:.1e}"); N.set("walras_ss", f"{abs(ss.Y-ss.cs-ss.cb):.1e}")
# --- check 5: nonlinear perfect foresight vs first order (log housing-demand shock)
def pf(tag): return pd.read_csv(os.path.join(RES, f"pf_{tag}.csv"))
for tag, shock in (("hsmall", -0.01), ("hbig", -0.10)):
    d = pf(tag); sc = shock / 0.10
    for v in ["q", "cb", "cs", "Y"]:
        nl = 100 * (d[v].values[1:41] / ss[v] - 1); lin = sc * 100 * hat("h0", "e_j", v)
        N.set(f"pf_{tag}_{v}", np.abs(nl - lin).max(), 2); k = np.abs(lin).argmax()
        N.set(f"pf_{tag}_{v}_lin", lin[k], 2, True); N.set(f"pf_{tag}_{v}_nl", nl[k], 2, True)
# --- check 6: grid for "the constraint binds iff betab < beta"
g = pd.read_csv(os.path.join(RES, "mu_grid.csv")); ok = all((r.mu > 1e-12) == (r.betab < 0.99 - 1e-12) for r in g.itertuples() if abs(r.betab - 0.99) > 1e-12)
N.set("grid_ok", "yes" if ok else "NO"); N.set("grid_n", len(g), 0)
N.set("mu_at_beta", g[np.isclose(g.betab, 0.99)].mu.iloc[0], 3)
# --- steady state and calibration outputs
N.set("q_ss", ss.q, 2); N.set("hb_ss", ss.hb, 3); N.set("b_ss", ss.b, 3); N.set("cs_ss", ss.cs, 3); N.set("cb_ss", ss.cb, 3); N.set("mu_ss", ss.mu, 3)
N.set("debt_y", ss.b / (4 * ss.Y), 2); N.set("hval_y", ss.q / (4 * ss.Y), 2); N.set("cb_cs", ss.cb / ss.cs, 2)
N.set("debt_val", ss.b / (ss.q * ss.hb), 2)
# --- housing-demand shock: a 10% FALL in the weight of housing (responses to +10% shock, sign reversed)
def r(tag, v, e="e_j", s=ss, k=0): return -100 * hat(tag, e, v, s)[k]
for tag, nm in (("h0", "b0"), ("hm0", "m0"), ("hm30", "m30"), ("hm80", "m80")):
    N.set(f"{nm}_q", r(tag, "q"), 2, True); N.set(f"{nm}_cb", r(tag, "cb"), 2, True); N.set(f"{nm}_cs", r(tag, "cs"), 2, True); N.set(f"{nm}_Y", r(tag, "Y"), 3, True)
    N.set(f"{nm}_hb", r(tag, "hb"), 2, True)
    if tag != "hm0": N.set(f"{nm}_b", r(tag, "b"), 2, True)
N.set("b0_ratio", r("h0", "cb") / r("h0", "q"), 2)
N.set("b0_qmin", (-100 * hat("h0", "e_j", "q")).min(), 2, True)
N.set("b0_cbmin", (-100 * hat("h0", "e_j", "cb")).min(), 2, True); N.set("b0_csmax", (-100 * hat("h0", "e_j", "cs")).max(), 2, True)
N.set("b0_cs_q4", r("h0", "cs", k=3), 2, True); N.set("b0_cb_q4", r("h0", "cb", k=3), 2, True)
N.set("b0_mu", r("h0", "mu"), 1, True)
# productivity shock: a 1% fall in A (responses to +1% shock, sign reversed)
for tag, nm in (("h0", "b0"), ("hm0", "m0"), ("hm80", "m80")):
    N.set(f"{nm}_aY", r(tag, "Y", "e_a"), 2, True); N.set(f"{nm}_aq", r(tag, "q", "e_a"), 2, True); N.set(f"{nm}_acb", r(tag, "cb", "e_a"), 2, True); N.set(f"{nm}_acs", r(tag, "cs", "e_a"), 2, True)
# silent errors
for tag, nm in (("s_cur", "sc"), ("s_foc", "sf"), ("s_bb1", "sb")):
    N.set(f"{nm}_q", r(tag, "q"), 2, True); N.set(f"{nm}_cb", r(tag, "cb"), 2, True); N.set(f"{nm}_cs", r(tag, "cs"), 2, True)
    d = irf(tag, "e_j"); N.set(f"{nm}_walras", np.abs(d.Y - d.cs - d.cb).max(), 1)
for tag, nm in (("s_cur", "sc"), ("s_foc", "sf")):
    dd = max(np.abs(hat(tag, e, v) - hat("h0", e, v)).max() for e in ("e_a", "e_j") for v in ["cs", "cb", "q", "hb", "b", "Y"]); N.set(f"{nm}_diff", dd * 100, 2)
    N.set(f"{nm}_aY", r(tag, "Y", "e_a"), 3, True); N.set(f"{nm}_acb", r(tag, "cb", "e_a"), 2, True); N.set(f"{nm}_aq", r(tag, "q", "e_a"), 2, True)
sbs = pd.read_csv(os.path.join(RES, "ss_h0.csv"))  # baseline for reference
N.set("sb_mu", g[np.isclose(g.betab, 1.0)].mu.iloc[0], 3, True)
N.write()
# --- tables
rows = []
for lab, key in (("House price $q$", "q"), ("Borrowers' consumption $c^b$", "cb"), ("Savers' consumption $c^s$", "cs"), ("Borrowers' housing $h^b$", "hb"), ("Output $Y$", "Y")):
    rows.append([lab] + [f"${r(t, key if key != 'Y' else 'Y'):+.2f}$" if key != "Y" else f"${r(t,'Y'):+.3f}$" for t in ("hm0", "hm30", "h0", "hm80")])
rows.append(["Borrowing $b$", "--"] + [f"${r(t,'b'):+.2f}$" for t in ("hm30", "h0", "hm80")])
table("tab17_main", ["Impact response to a 10\\% fall in housing demand (per cent)", "$m=0$", "$m=0.3$", "$m=0.55$", "$m=0.8$"], rows, "lrrrr")
table("tab17_checks", ["Check", "What it tests", "Result"],
      [["Own solver", "independent generalised-eigenvalue solver on the hand-linearised file versus Dynare on that file; all variables, 40 quarters, two shocks", f"max diff {N.d['own1']}"],
       ["Second derivation", "hand-linearised model in Dynare versus the nonlinear model at first order (log-deviations)", f"max diff {N.d['deriv']}"],
       ["Nesting", "$m=0$ versus a separate model with no loans and no multiplier; ten variables", f"max diff {N.d['nest']}"],
       ["Resource constraint", "$Y-c^s-c^b$ along the IRFs; the constraint is \\emph{not} imposed in the model", f"max {N.d['walras']}"],
       ["Nonlinear path, 1\\% shock", f"perfect foresight versus first order: $q$, $c^b$, $c^s$, $Y$ (max gap, pp)", f"{N.d['pf_hsmall_q']}, {N.d['pf_hsmall_cb']}, {N.d['pf_hsmall_cs']}, {N.d['pf_hsmall_Y']}"],
       ["Nonlinear path, 10\\% shock", "same", f"{N.d['pf_hbig_q']}, {N.d['pf_hbig_cb']}, {N.d['pf_hbig_cs']}, {N.d['pf_hbig_Y']}"],
       ["Grid", f"``constraint binds iff $\\beta^b<\\beta$'': sign of $\\mu$ at {N.d['grid_n']} values of $\\beta^b$ from 0.90 to 1.00", f"consistent: {N.d['grid_ok']}"]], "llr")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 4, figsize=(11, 2.6)); q = np.arange(1, 41)
S = [("$m=0$", "hm0", dict(color=COL[5], ls="--")), ("$m=0.55$", "h0", dict(color=COL[0])), ("$m=0.8$", "hm80", dict(color=COL[1]))]
for a, (ttl, v) in zip(ax, [("House price (%)", "q"), ("Borrowers' consumption (%)", "cb"), ("Savers' consumption (%)", "cs"), ("Borrowers' housing (%)", "hb")]):
    for lab, t, st in S: a.plot(q, -100 * hat(t, "e_j", v), label=lab, **st)
    a.axhline(0, color="k", lw=.6); a.set_title(ttl, fontsize=8); a.set_xlabel("quarters")
ax[0].legend(fontsize=7, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "hs_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
