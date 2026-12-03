import numpy as np, pandas as pd
from scipy.optimize import brentq
from booklib import *
N = Nums("19")
ss = {t: pd.read_csv(os.path.join(RES, f"ss_{t}.csv")).set_index("name").value for t in ("d0", "dhm")}
eig_block("run_ch19_log.txt", "dm_check.txt", 1)
grab("run_ch19_log.txt", "Residuals of the static equations", 14, "dm_resid.txt")
for k in "adeg": brk_extract("run_ch19_log.txt", f"ch19_{k}", f"break19_{k}.txt")
beta, s, xi, eta, ft, tht = .99, .10, .5, .5, .5, 1.0
mu = ft / tht ** (1 - xi)
def calib(b):
    q = mu * tht ** (-xi); kap = q * beta * (1 - eta) * (1 - b) / (1 - beta * (1 - s) + q * beta * eta * tht); return kap
def sstheta(a, b, kap):
    g = lambda th: kap * th ** xi / mu * (1 - beta * (1 - s)) - beta * ((1 - eta) * (a - b) - eta * kap * th)
    return brentq(g, 1e-6, 50)
def eps_formula(b, kap):
    return (1 - eta) * 1 / (xi * ((1 - eta) * (1 - b) - eta * kap * tht) + eta * kap * tht)
def hat(tag, v, e="e_a"): return irf(tag, e)[v].values
for tag, b, nm in (("d0", .40, "s"), ("dhm", .955, "h")):
    kap = calib(b); N.set(f"kap_{nm}", kap, 3)
    eps_dyn = hat(tag, "th")[0] / ss[tag].th / 0.01; N.set(f"eps_{nm}", eps_dyn, 2)
    N.set(f"epsf_{nm}", eps_formula(b, kap), 2)
    h = 1e-5; N.set(f"epsn_{nm}", (np.log(sstheta(1 + h, b, kap)) - np.log(sstheta(1 - h, b, kap))) / (np.log(1 + h) - np.log(1 - h)), 2)
    N.set(f"u_{nm}", 100 * ss[tag].u, 1); N.set(f"w_{nm}", ss[tag].w, 3)
# rigid wage elasticity
N.set("eps_r", hat("drig", "th")[0] / ss["d0"].th / 0.01, 2)
# check: near-permanent shock (rho = 0.9999), long-horizon Dynare response versus the steady-state comparative statics
for tag, nm, sst in (("dpers", "s", ss["d0"]), ("dpersh", "h", ss["dhm"])):
    dd = irf(tag, "e_a"); k = 1200; N.set(f"lr_{nm}", (dd.th.values[k] / sst.th) / dd.la.values[k], 2)
# check: nonlinear perfect foresight versus first order (temporary 1% and 10% shocks)
for tag, shock in (("dsmall", 0.01), ("dbig", 0.10)):
    dd = pd.read_csv(os.path.join(RES, f"pf_{tag}.csv")); sc = shock / 0.01
    for v in ("th", "u", "v"):
        nl = 100 * (dd[v].values[1:41] / ss["d0"][v] - 1); lin = sc * 100 * hat("d0", v) / ss["d0"][v]
        N.set(f"pf_{tag}_{v}", np.abs(nl - lin).max(), 3); k = np.abs(lin).argmax(); N.set(f"pf_{tag}_{v}_lin", lin[k], 2, True); N.set(f"pf_{tag}_{v}_nl", nl[k], 2, True)
# --- impact responses to a 1% rise in productivity
for tag, nm in (("d0", "s"), ("dhm", "h"), ("drig", "r")):
    for v in ("th", "u", "v", "f"): N.set(f"{nm}_{v}", 100 * hat(tag, v)[0] / ss["d0" if tag == "drig" else tag][v], 2, True)
    N.set(f"{nm}_w", 100 * hat(tag, "w")[0] / ss["d0" if tag == "drig" else tag].w, 2, True)
    N.set(f"{nm}_umin", (100 * hat(tag, "u") / ss["d0" if tag == "drig" else tag].u).min(), 2, True); N.set(f"{nm}_uq", int((hat(tag, "u")).argmin() + 1), 0)
# --- second moments
vars_ = ["us", "v", "m", "n", "u", "th", "q", "f", "w", "a", "la"]
rows = []
for tag, lab in (("d0", "Nash, $b=0.40$"), ("dhm", "Nash, $b=0.955$"), ("drig", "Rigid wage, $b=0.40$")):
    mm = pd.read_csv(os.path.join(RES, f"mom_{tag}.csv")).set_index("name"); C = pd.read_csv(os.path.join(RES, f"corr_{tag}.csv"), header=None).values
    sst = ss["dhm" if tag == "dhm" else "d0"]
    sd = {v: 100 * mm.loc[v, "sd"] / sst[v] for v in ("u", "v", "th", "w")}; sd["a"] = 100 * mm.loc["a", "sd"]
    cuv = C[vars_.index("u"), vars_.index("v")]
    rows.append([lab, f"{sd['a']:.2f}", f"{sd['u']:.2f}", f"{sd['v']:.2f}", f"{sd['th']:.2f}", f"{sd['w']:.2f}", f"{cuv:.2f}"])
    nm = {"d0": "s", "dhm": "h", "drig": "r"}[tag]; N.set(f"{nm}_sdth_a", sd["th"] / sd["a"], 1); N.set(f"{nm}_cuv", cuv, 2)
table("tab19_mom", ["Calibration", "sd $a$", "sd $u$", "sd $v$", "sd $\\theta$", "sd $w$", "corr$(u,v)$"], rows, "lrrrrrr")
# silent errors
for tag, nm in (("s_cur", "sc"), ("s_exp", "sx"), ("s_beta", "sb"), ("s_b101", "sg")):
    N.set(f"{nm}_th", 100 * hat(tag, "th")[0] / ss["d0"].th, 2, True); N.set(f"{nm}_diff", 100 * max(np.abs(hat(tag, v) / ss["d0"][v] - hat("d0", v) / ss["d0"][v]).max() for v in ("th", "u", "v")), 2)
for tag, nm in (("s_ft", "ft"), ("s_eta", "et")):
    sst = pd.read_csv(os.path.join(RES, f"ss_{tag}.csv")).set_index("name").value; N.set(f"{nm}_u", 100 * sst.u, 2, True); N.set(f"{nm}_w", sst.w, 3); N.set(f"{nm}_q", sst.q, 2)
N.write()
tabrows = []
table("tab19_checks", ["Check", "What it tests", "Result"],
      [["Steady-state residuals", "closed-form steady state in all 11 equations", "0.000000 in all 11"],
       ["Elasticity, three ways", "$\\mathrm d\\log\\theta/\\mathrm d\\log a$ for a permanent change at $b=0.40$ and $b=0.955$: formula, numerical steady-state solve, Dynare impact response (temporary shock, so only the first two should agree exactly)", f"{N.d['epsf_s']}, {N.d['epsn_s']}, {N.d['eps_s']}; {N.d['epsf_h']}, {N.d['epsn_h']}, {N.d['eps_h']}"],
       ["Near-permanent shock ($\\rho=0.9999$)", "Dynare long-horizon ratio of the responses of $\\log\\theta$ and $\\log a$ (quarter 1200), same two calibrations", f"{N.d['lr_s']}, {N.d['lr_h']}"],
       ["Nonlinear path, 1\\% shock", "perfect foresight versus first order: $\\theta,u,v$ (max gap, pp)", f"{N.d['pf_dsmall_th']}, {N.d['pf_dsmall_u']}, {N.d['pf_dsmall_v']}"],
       ["Nonlinear path, 10\\% shock", "same", f"{N.d['pf_dbig_th']}, {N.d['pf_dbig_u']}, {N.d['pf_dbig_v']}"]], "llr")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 4, figsize=(11, 2.6)); q = np.arange(1, 41)
S = [("Nash, $b=0.40$", "d0", dict(color=COL[0])), ("Nash, $b=0.955$", "dhm", dict(color=COL[1])), ("Rigid wage", "drig", dict(color=COL[2], ls="--"))]
for a, (ttl, v) in zip(ax, [("Tightness (%)", "th"), ("Unemployment (%)", "u"), ("Vacancies (%)", "v"), ("Wage (%)", "w")]):
    for lab, t, st in S: a.plot(q, 100 * hat(t, v) / ss["dhm" if t == "dhm" else "d0"][v], label=lab, **st)
    a.axhline(0, color="k", lw=.6); a.set_title(ttl, fontsize=8); a.set_xlabel("quarters")
ax[0].legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "dm_irf.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:") and not k.startswith("pf_")})
