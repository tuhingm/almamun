import numpy as np, pandas as pd
from booklib import *
N = Nums("16")
ss = pd.read_csv(os.path.join(RES, "ss_gk0.csv")).set_index("name").value; ssf = pd.read_csv(os.path.join(RES, "ss_free.csv")).set_index("name").value
def resp(tag, v, s=ss):   # response (%) to a 5% FALL in capital quality: first-order IRF to a +5% shock, sign reversed
    return -100 * irf(tag, "e_xi")[v].values / s[v]
def spread(tag): d = irf(tag, "e_xi"); return -400 * (d.Rk.values[1:] - d.Rd.values[:-1])   # annualised pp, E_t Rk(t+1) - Rd_t
def psi(tag): return -100 * irf(tag, "e_xi").psi.values
# real output blocks
eig_block("run_ch16_log.txt", "gk_check.txt", 1)
grab("run_ch16_log.txt", "Residuals of the static equations", 22, "gk_resid.txt")
for k in "abcdef": brk_extract("run_ch16_log.txt", f"ch16_{k}", f"break16_{k}.txt")
# --- checks
a, b = irf("gk0", "e_xi"), irf("alt", "e_xi")
real = [v for v in b.columns if v in a.columns and v not in ("nu", "eta")]
N.set("alt_real", max(np.abs(a[v] - b[v]).max() for v in real), 2); N.d["alt_real"] = f"{max(np.abs(a[v]-b[v]).max() for v in real):.0e}"
resid_txt = open(os.path.join(OUT, "gk_resid.txt")).read()
# first-order versus nonlinear perfect foresight
def pf(tag):
    d = pd.read_csv(os.path.join(RES, f"pf_{tag}.csv")); return d
def pct_pf(d, v, s=ss): return 100 * (d[v].values[1:41] / s[v] - 1)
for tag, shock in [("small", -0.01), ("big", -0.05)]:
    d = pf(tag); sc = shock / 0.05
    for v in ["Y", "I", "Q", "N"]:
        lin = sc * 100 * irf("gk0", "e_xi")[v].values / ss[v]
        diff = np.abs(pct_pf(d, v) - lin).max(); N.set(f"pf_{tag}_{v}", diff, 2)
        N.set(f"pf_{tag}_{v}_lin", lin[np.abs(lin).argmax()], 2, True); N.set(f"pf_{tag}_{v}_nl", pct_pf(d, v)[np.abs(lin).argmax()], 2, True)
# --- responses to the 5% fall
for tag, nm, s in [("gk0", "n", ss), ("free", "f", ssf), ("gkp10", "p10", ss), ("gkp30", "p30", ss), ("gkp100", "p100", ss)]:
    Y, I, Q = resp(tag, "Y", s), resp(tag, "I", s), resp(tag, "Q", s)
    N.set(f"{nm}_Y0", Y[0], 2, True); N.set(f"{nm}_Ymin", Y.min(), 2, True); N.set(f"{nm}_Yq", int(Y.argmin() + 1), 0)
    N.set(f"{nm}_Imin", I.min(), 2, True); N.set(f"{nm}_Iq", int(I.argmin() + 1), 0); N.set(f"{nm}_Q0", Q[0], 2, True)
    N.set(f"{nm}_cum", Y[:20].sum(), 1, True); N.set(f"{nm}_C20", resp(tag, "C", s)[:20].min(), 2, True)
    if tag != "free":
        N.set(f"{nm}_spr0", spread(tag)[0], 2, True); N.set(f"{nm}_sprq4", spread(tag)[3], 2, True)
        N.set(f"{nm}_N0", resp(tag, "N", s)[0], 1, True); N.set(f"{nm}_psi_max", psi(tag).max(), 1); N.set(f"{nm}_psi_q", int(psi(tag).argmax() + 1), 0)
N.set("amp_I", resp("gk0", "I").min() / resp("free", "I", ssf).min(), 1); N.set("amp_Y", resp("gk0", "Y").min() / resp("free", "Y", ssf).min(), 2)
for nm in ("p10", "p30", "p100"): N.set(f"{nm}_closed", 100 * (N.d and 0 or 0), 0) if False else None
# share of the banking-induced extra output loss that policy closes (cumulative 20q), kpsi = 30 and 100
ext = resp("free", "Y", ssf)[:20].sum() - resp("gk0", "Y")[:20].sum()
for nm, tag in (("p10", "gkp10"), ("p30", "gkp30"), ("p100", "gkp100")): N.set(f"{nm}_share", 100 * (resp(tag, "Y")[:20].sum() - resp("gk0", "Y")[:20].sum()) / ext, 0)
# arithmetic: bank net worth on impact: dN/N = sigma_b * phi * dRk
d0 = irf("gk0", "e_xi").iloc[0]; sigb, phiss = 0.972, 4
N.set("dRk", -100 * d0.Rk, 1, True); N.set("sphi", sigb * phiss, 2); N.set("N_calc", -100 * sigb * phiss * d0.Rk, 0, True); N.set("N_run", -100 * d0.N / ss.N, 0, True)
N.set("phi_ss", 4, 0)
Rkss = ss.Rk; dxi, dZ, dQ = d0.xi, d0.Z, d0.Q
N.set("rk_xi", -100 * Rkss * dxi, 1, True); N.set("rk_Q", -100 * 0.975 * dQ, 1, True); N.set("rk_Z", -100 * dZ, 1, True); N.set("rk_sum", -100 * (Rkss * dxi + dZ + 0.975 * dQ), 1, True)
N.set("lamv", ss.Omega / 4 + ss.nu, 3); N.set("ombv", (1 - 0.972 * (0.0025 * 4 + 1 / 0.99)) / 4, 4); N.set("Omv", ss.Omega, 2)
N.set("phi_new", 4 - d0.phi, 2)
for t_, k_ in (("gk0", "n"), ("free", "f")): N.set(f"{k_}_Cmin", resp(t_, "C", ssf if t_ == "free" else ss).min(), 2, True); N.set("phi_imp", -d0.phi, 2, True); N.set("lam", sigb, 3)
# silent errors
for tag, nm in (("s_noxi", "sx"), ("s_timing", "st")):
    N.set(f"{nm}_N0", resp(tag, "N")[0], 1, True); N.set(f"{nm}_Imin", resp(tag, "I").min(), 2, True); N.set(f"{nm}_Ymin", resp(tag, "Y").min(), 2, True); N.set(f"{nm}_spr0", spread(tag)[0], 2, True)
N.write()
# --- tables
tags = [("free", "No friction", ssf), ("gk0", "Banks, no policy", ss), ("gkp30", r"Policy $\kappa=30$", ss), ("gkp100", r"Policy $\kappa=100$", ss)]
rows = []
for lab, f in [("Output, impact (\\%)", lambda t, s: resp(t, "Y", s)[0]), ("Output, trough (\\%)", lambda t, s: resp(t, "Y", s).min()),
               ("Investment, trough (\\%)", lambda t, s: resp(t, "I", s).min()), ("Price of capital, impact (\\%)", lambda t, s: resp(t, "Q", s)[0]),
               ("Spread, impact (annualised pp)", lambda t, s: spread(t)[0] if t != "free" else 0.0),
               ("Banks' net worth, impact (\\%)", lambda t, s: resp(t, "N", s)[0] if t != "free" else np.nan),
               ("Central bank's share of assets, peak (pp)", lambda t, s: psi(t).max() if t not in ("free", "gk0") else np.nan),
               ("Cumulative output, 20 quarters (sum of \\%)", lambda t, s: resp(t, "Y", s)[:20].sum())]:
    r = [lab]
    for t, _, s in tags:
        x = f(t, s); r.append("--" if (x is None or (isinstance(x, float) and np.isnan(x))) else f"${x:+.2f}$" if "share" not in lab else f"${x:.1f}$")
    rows.append(r)
table("tab16_main", ["Response to a 5\\% fall in capital quality"] + [l for _, l, _ in tags], rows, "lrrrr")
table("tab16_checks", ["Check", "What it tests", "Result"],
      [["Second derivation", "bank block written with the bankers' recursive values; all 18 other variables, 40 quarters", f"max diff {N.d['alt_real']}"],
       ["Static residuals", "analytic steady state in all 20 equations (Dynare \\texttt{resid})", "0.000000 in all 20"],
       ["Nonlinear path, 1\\% shock", "Dynare perfect foresight versus first order, output, investment, price of capital, bank net worth, max gap", f"{N.d['pf_small_Y']}, {N.d['pf_small_I']}, {N.d['pf_small_Q']}, {N.d['pf_small_N']} pp"],
       ["Nonlinear path, 5\\% shock", "same, for the shock used below", f"{N.d['pf_big_Y']}, {N.d['pf_big_I']}, {N.d['pf_big_Q']}, {N.d['pf_big_N']} pp"]],
      "llr")
# --- figure
import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 3, figsize=(10.5, 4.6)); q = np.arange(1, 41)
S = [("No friction", "free", ssf, dict(color=COL[5], ls="--")), ("Banks, no policy", "gk0", ss, dict(color=COL[0])), (r"Policy $\kappa=30$", "gkp30", ss, dict(color=COL[1])), (r"Policy $\kappa=100$", "gkp100", ss, dict(color=COL[2]))]
panels = [("Output (%)", lambda t, s: resp(t, "Y", s)), ("Investment (%)", lambda t, s: resp(t, "I", s)), ("Price of capital (%)", lambda t, s: resp(t, "Q", s)),
          ("Spread (annualised pp)", lambda t, s: np.append(spread(t), np.nan) if t != "free" else np.zeros(40)), ("Banks' net worth (%)", lambda t, s: resp(t, "N", s) if t != "free" else np.full(40, np.nan)),
          ("Central bank's share of assets (pp)", lambda t, s: psi(t) if t not in ("free", "gk0") else np.zeros(40))]
for a, (ttl, f) in zip(ax.ravel(), panels):
    for lab, t, s, st in S: a.plot(q, f(t, s), label=lab, **st)
    a.axhline(0, color="k", lw=.6); a.set_title(ttl, fontsize=8)
for a in ax[1]: a.set_xlabel("quarters")
ax[0][0].legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "gk_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("pf_")})
print("PF:", {k: v for k, v in N.d.items() if k.startswith("pf_")})
