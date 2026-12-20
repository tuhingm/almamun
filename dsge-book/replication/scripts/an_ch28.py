import numpy as np, json, time
from scipy.optimize import minimize
from booklib import *
import est, bayes
N = Nums("28"); names = est.NAMES; true = np.array([est.TRUE[k] for k in names])
for k in "ab": brk_extract("run_ch28b_log.txt", f"ch28_{k}", f"break28_{k}.txt")
d = np.loadtxt(os.path.join(RES, "est_data.csv"), delimiter=",", skiprows=1)
M = json.load(open(os.path.join(RES, "bayes_mode.json"))); mode = np.array(M["mode"]); mle = np.array(M["mle"])
def rhat(ch):  # ch: chains x n x 1
    m, n = ch.shape; W = ch.var(1, ddof=1).mean(); B = n * ch.mean(1).var(ddof=1); return np.sqrt(((n - 1) / n * W + B / n) / W)
def ess(x):
    x = x - x.mean(); n = len(x); f = np.fft.rfft(x, 2 * n); ac = np.fft.irfft(f * np.conj(f))[:n]; ac /= ac[0]
    s = 0
    for k in range(1, n // 3):
        if ac[k] < 0.05: break
        s += ac[k]
    return n / (1 + 2 * s)
C = np.load(os.path.join(RES, "chains_base.npy")); burn = 3000; Cp = C[:, burn:, :]; J = json.load(open(os.path.join(RES, "chains_base.json")))
N.set("acc", 100 * np.mean(J["acc"]), 0); N.set("secs", J["secs"], 0); N.set("ndraw", C.shape[1] - burn, 0); N.set("nch", C.shape[0], 0); N.set("burn", burn, 0)
rows = []; cover = 0; rh = []; es = []
for j, k in enumerate(names):
    x = Cp[:, :, j]; pm = x.mean(); lo, hi = np.percentile(x, [5, 95]); r = rhat(x); e = sum(ess(x[c]) for c in range(x.shape[0])); rh.append(r); es.append(e)
    inside = lo <= true[j] <= hi; cover += inside
    pr = bayes.PRI[k]; rows.append([k, f"{true[j]:g}", f"{pr.mean():.3f}", f"{mle[j]:.3f}", f"{mode[j]:.3f}", f"{pm:.3f}", f"[{lo:.3f}, {hi:.3f}]", "yes" if inside else "no", f"{r:.3f}", f"{e:.0f}"])
    N.set(f"pm_{k}", pm, 3); N.set(f"mle_{k}", mle[j], 3); N.set(f"mode_{k}", mode[j], 3)
table("tab28_post", ["Parameter", "True", "Prior mean", "MLE", "Post.\\ mode", "Post.\\ mean", "90\\% interval", "Contains truth", "$\\hat R$", "ESS"], rows, "lrrrrrlrrr")
N.set("cover", cover, 0); N.set("rhat_max", max(rh), 3); N.set("ess_min", min(es), 0); N.set("ess_min_name", 0, 0); N.d["ess_min_name"] = names[int(np.argmin(es))]; N.d["m:ess_min_name"] = N.d["ess_min_name"]
N.set("lp_mode", M["lp"], 4, True); N.set("lp_dyn", -343.6247, 4, True)
N.set("lap_dyn", -366.719963, 3, True)
dy = np.array([0.189580,1.424894,0.229523,0.697644,0.759111,0.490377,0.473018,0.213017,0.267102]); dd = np.abs(dy - mode).max(); N.set("dyn_mode_diff", dd, 0); N.d["dyn_mode_diff"] = f"{dd:.0e}"; N.d["m:dyn_mode_diff"] = N.d["dyn_mode_diff"]
# prior vs posterior sd for the weak parameter
x = Cp[:, :, 2].ravel(); N.set("phix_psd", x.std(), 3); N.set("phix_prsd", bayes.PRI["phix"].std(), 3); N.set("phix_mle", mle[2], 3); N.set("phix_true", 0.125, 3)
N.set("phipi_mle", mle[1], 3); N.set("phipi_pm", Cp[:, :, 1].mean(), 3)
# step size
for tag, nm in (("small", "small"), ("large", "large")):
    Cs = np.load(os.path.join(RES, f"chains_{tag}.npy")); Js = json.load(open(os.path.join(RES, f"chains_{tag}.json"))); x = Cs[:, 1000:, 1]
    N.set(f"{nm}_acc", 100 * np.mean(Js["acc"]), 1 if tag == "large" else 0); N.set(f"{nm}_rhat", rhat(x), 2); N.set(f"{nm}_ess", sum(ess(x[c]) for c in range(x.shape[0])), 0)
    N.set(f"{nm}_pm", x.mean(), 2)
# short burn-in, single chain
x1 = C[0, :300, 1]; N.set("short_pm", x1.mean(), 3); N.set("short_burn", 300, 0)
# tight wrong prior: kappa ~ gamma(.6, .05), posterior mode
import scipy.stats as st
old = bayes.PRI["kappa"]; bayes.PRI["kappa"] = bayes.gam(.6, .05)
f = lambda z: -bayes.logpost(np.exp(z), d) if np.isfinite(bayes.logpost(np.exp(z), d)) else 1e10
r = minimize(f, np.log(mode), method="Nelder-Mead", options=dict(maxiter=5000, xatol=1e-6, fatol=1e-7)); wrong = np.exp(r.x)
N.set("wk_kappa", wrong[0], 3); N.set("wk_phix", wrong[2], 3); N.set("wk_phipi", wrong[1], 3)
bayes.PRI["kappa"] = old
# lp comparison: likelihood at mode vs at true
N.set("ll_true", est.loglik(true, d, ["pi", "x", "i"]), 2, True); N.set("ll_mode", M["ll_mode"], 2, True); N.set("ll_mle", M["ll_mle"], 2, True)
N.write()
import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(10.5, 2.8))
for a, j, nm in ((ax[0], 0, "$\\kappa$"), (ax[1], 1, "$\\phi_\\pi$"), (ax[2], 2, "$\\phi_x$")):
    x = Cp[:, :, j].ravel(); a.hist(x, bins=60, density=True, color=COL[1], alpha=.7, label="posterior")
    g = np.linspace(max(x.min() * .5, 1e-3), x.max() * 1.2, 300); a.plot(g, bayes.PRI[names[j]].pdf(g), color=COL[0], label="prior"); a.axvline(true[j], color="k", ls=":", lw=1); a.axvline(mle[j], color=COL[4], ls="--", lw=1); a.set_title(nm, fontsize=8)
ax[0].legend(fontsize=6.5, frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FIG, "by_post.pdf")); plt.close(fig)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
