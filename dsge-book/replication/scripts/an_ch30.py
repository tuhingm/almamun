import numpy as np, json, re, scipy.stats as st
from booklib import *
import bayes2, est, est2
N = Nums("30")
M = json.load(open(os.path.join(RES, "mode30.json")))
dat = {"A": np.loadtxt(os.path.join(RES, "est_data.csv"), delimiter=",", skiprows=1), "B": np.loadtxt(os.path.join(RES, "hab_data.csv"), delimiter=",", skiprows=1)}
log = open(os.path.join(OUT, "run_ch30_log.txt")).read(); dyn = {k: float(v) for k, v in re.findall(r"LAPLACE est30_(\w\w) (-?[\d.]+)", log)}
def hess(f, x, h=1e-4):
    n = len(x); H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            hi = h * max(abs(x[i]), .1); hj = h * max(abs(x[j]), .1); z = []
            for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                a = x.copy(); a[i] += si * hi; a[j] += sj * hj; z.append(f(a))
            H[i, j] = H[j, i] = (z[0] - z[1] - z[2] + z[3]) / (4 * hi * hj)
    return H
res = {}
for key in ("0A", "0B", "1A", "1B"):
    m = int(key[0]); tag = key[1]; d = dat[tag]; mode = np.array(M[key]["mode"]); k = len(mode)
    f = lambda th: bayes2.logpost(th, d, m)
    H = -hess(f, mode); sgn, ld = np.linalg.slogdet(H)
    lap = M[key]["lp"] + 0.5 * k * np.log(2 * np.pi) - 0.5 * ld
    # modified harmonic mean (Geweke 1999), posterior draws from the four chains, thinned
    C = np.load(os.path.join(RES, f"c30_{key}.npy"))[:, 2500:, :]; LP = np.load(os.path.join(RES, f"c30lp_{key}.npy"))[:, 2500:]
    X = C.reshape(-1, k)[::2]; LPx = LP.reshape(-1)[::2]
    mu = X.mean(0); S = np.cov(X.T); Si = np.linalg.inv(S); sg, lds = np.linalg.slogdet(S)
    q = np.einsum("ij,jk,ik->i", X - mu, Si, X - mu); mhm = {}
    for tau in (.5, .9):
        c = st.chi2.ppf(tau, k); ok = q <= c
        logf = -np.log(tau) - .5 * k * np.log(2 * np.pi) - .5 * lds - .5 * q   # truncated normal density
        # log of mean over draws of f/kernel, with f = 0 outside the ellipse; here kernel = log posterior at the draw
        t = np.where(ok, logf - LPx, -np.inf); mx = t[ok].max(); lm = mx + np.log(np.exp(t[ok] - mx).sum() / len(X))
        mhm[tau] = -lm
    res[key] = dict(lap=lap, dyn=dyn[key], mhm5=mhm[.5], mhm9=mhm[.9], k=k, n=len(X))
    for nm, v in (("lap", lap), ("dyn", dyn[key]), ("mhm5", mhm[.5]), ("mhm9", mhm[.9])): N.set(f"{nm}_{key}", v, 2)
    N.set(f"lap_dyn_diff_{key}", abs(lap - dyn[key]), 2); N.set(f"mhm_lap_diff_{key}", abs(mhm[.9] - lap), 2)
    N.set(f"acc_{key}", 100 * np.mean(json.load(open(os.path.join(RES, f"c30_{key}.json")))["acc"]), 0)
# log Bayes factors, equal prior odds; Laplace (own) and MHM(0.9)
for tag in "AB":
    bl = res["1" + tag]["lap"] - res["0" + tag]["lap"]; bm = res["1" + tag]["mhm9"] - res["0" + tag]["mhm9"]; bd = res["1" + tag]["dyn"] - res["0" + tag]["dyn"]
    N.set(f"bf_lap_{tag}", bl, 2, True); N.set(f"bf_mhm_{tag}", bm, 2, True); N.set(f"bf_dyn_{tag}", bd, 2, True)
    N.set(f"pm1_{tag}", 100 / (1 + np.exp(-bl)), 4); 
N.set("dyn_lap_prev", -366.719963, 3)
# sensitivity: wider/tighter prior on the two extra parameters (Laplace only; mode refit is skipped, prior density evaluated at the same mode)
# an additional prior-sensitivity check via posterior at the mode: how much of the BF penalty is the prior volume?
lpri = {k: bayes2.logprior(np.array(M[k]["mode"]), int(k[0])) for k in M}
for tag in "AB": N.set(f"occam_{tag}", (res["1" + tag]["lap"] - res["0" + tag]["lap"]) - (M["1" + tag]["lp"] - M["0" + tag]["lp"]), 2, True)
for tag in "AB": N.set(f"dlp_{tag}", M["1" + tag]["lp"] - M["0" + tag]["lp"], 2, True)
# table
rows = []
for tag, nm in (("A", "Data A (baseline model is true)"), ("B", "Data B (habit \\& indexation true)")):
    for m, mn in ((0, "Baseline (9 par.)"), (1, "Extended (11 par.)")):
        r = res[f"{m}{tag}"]; rows.append([nm if m == 0 else "", mn, f"{M[f'{m}{tag}']['lp']:.2f}", f"{r['lap']:.2f}", f"{r['dyn']:.2f}", f"{r['mhm9']:.2f}"])
table("tab30_mdd", ["Data", "Model", "Log kernel at mode", "Laplace (own)", "Laplace (Dynare)", "Mod.\\ harmonic mean"], rows, "llrrrr")
import re as _re
lg = open(os.path.join(OUT, "run_ch30b_log.txt")).read()
f1 = float(_re.search(r"LAPLACE_FIRST21 (-?[\d.]+)", lg).group(1)); f0 = float(_re.search(r"LAPLACE_FIRST21_BASE (-?[\d.]+)", lg).group(1))
N.set("fo_1", f1, 2); N.set("fo_0", f0, 2); N.set("bf_fo_same", f1 - f0, 2, True); N.set("bf_fo_mixed", f1 - dyn["0B"], 2, True); N.set("bf_full_B", dyn["1B"] - dyn["0B"], 2, True)
N.set("mix_err", (f1 - dyn["0B"]) - (dyn["1B"] - dyn["0B"]), 2, True)
brk_extract("run_ch30b_log.txt", "ch30_a", "break30_a.txt")
N.write(); print({k: v for k, v in N.d.items() if not k.startswith("m:")})
