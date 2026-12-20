import numpy as np, pandas as pd, json
from booklib import *
import est, smooth
N = Nums("31"); Z3 = est.Zmat(["pi", "x", "i"]); Z2 = est.Zmat(["pi", "i"])
d = np.loadtxt(os.path.join(RES, "est_data.csv"), delimiter=",", skiprows=1); ts = pd.read_csv(os.path.join(RES, "est_true_states.csv")).values; te = pd.read_csv(os.path.join(RES, "est_true_shocks.csv")).values
for k in "ab": brk_extract("run_ch31b_log.txt", f"ch31_{k}", f"break31_{k}.txt")
sig = np.array([est.TRUE["sigr"], est.TRUE["sigu"], est.TRUE["sigm"]])
P, Q = est.solve_model(est.TRUE)
def run(P, Q, Z, data):
    ef, es, ss, sf = smooth.filt_smooth(P, Q, Z, data); return ef, es, ss
ef, es, ss = run(P, Q, Z3, d)
def stats(e, a=2):   # corr and rmse against true standardised shocks, skipping the first `a` quarters
    return [np.corrcoef(e[a:, j], te[a:, j])[0, 1] for j in range(3)], [np.sqrt(np.mean((e[a:, j] - te[a:, j]) ** 2)) for j in range(3)]
sd_ = ["r", "u", "m"]
# ---- check 1: against Dynare's smoother (shocks in model units -> divide by sigma; variables)
Dsh = pd.read_csv(os.path.join(RES, "sm_shocks.csv")).values / sig; Dv = pd.read_csv(os.path.join(RES, "sm_vars.csv"))
N.set("d_shock", np.abs(Dsh[2:] - es[2:]).max(), 0); N.d["d_shock"] = f"{np.abs(Dsh[2:] - es[2:]).max():.0e}"; N.d["m:d_shock"] = N.d["d_shock"]
Dvv = Dv[est.VARS].values; N.d["d_state"] = f"{np.abs(Dvv - ss).max():.0e}"; N.d["m:d_state"] = N.d["d_state"]
N.d["d_shock_first"] = f"{np.abs(Dsh[:2] - es[:2]).max():.2f}"; N.d["m:d_shock_first"] = N.d["d_shock_first"]
# ---- check 2: reconstruct the data from the smoothed shocks
rec = np.zeros(5); R = []
for t in range(len(d)): rec = P @ rec + Q @ es[t]; R.append(rec.copy())
N.set("rec_err", np.abs(np.array(R)[:, :3][10:] - d[10:]).max(), 2); N.d["rec_err"] = f"{np.abs(np.array(R)[:,:3][10:]-d[10:]).max():.0e}"; N.d["m:rec_err"] = N.d["rec_err"]
# ---- accuracy
for lab, e in (("filt", ef), ("smooth", es)):
    c, r = stats(e)
    for j, s in enumerate(sd_): N.set(f"corr_{lab}_{s}", c[j], 3); N.set(f"rmse_{lab}_{s}", r[j], 3)
# true state recovery
N.set("rmse_state_rn", np.sqrt(np.mean((ss[:, 3] - ts[:, 3]) ** 2)), 3); N.set("rmse_state_u", np.sqrt(np.mean((ss[:, 4] - ts[:, 4]) ** 2)), 3)
# ---- historical decomposition of inflation
Cj = np.zeros((len(d), 3, 5)); c = np.zeros((3, 5))
for t in range(len(d)):
    for j in range(3): c[j] = P @ c[j] + Q[:, j] * es[t, j]
    Cj[t] = c
init = ss[:, 0] - Cj[:, :, 0].sum(1)
shd = pd.read_csv(os.path.join(RES, "shd_pi.csv"), header=None).values   # columns: e_r e_u e_m initial smoothed
N.d["shd_diff"] = f"{np.abs(shd[:, :3][10:] - Cj[10:, :, 0]).max():.0e}"; N.d["m:shd_diff"] = N.d["shd_diff"]; N.set("shd_early", np.abs(shd[:, :3][:10] - Cj[:10, :, 0]).max(), 2)
N.set("init_decay", np.abs(init[40:]).max(), 3); N.set("init_first", np.abs(init[0]), 2)
# true contributions
Tj = np.zeros((len(d), 3, 5)); c = np.zeros((3, 5))
for t in range(len(d)):
    for j in range(3): c[j] = P @ c[j] + Q[:, j] * te[t, j]
    Tj[t] = c
N.set("hd_rmse_r", np.sqrt(np.mean((Cj[2:, 0, 0] - Tj[2:, 0, 0]) ** 2)), 3); N.set("hd_rmse_u", np.sqrt(np.mean((Cj[2:, 1, 0] - Tj[2:, 1, 0]) ** 2)), 3); N.set("hd_rmse_m", np.sqrt(np.mean((Cj[2:, 2, 0] - Tj[2:, 2, 0]) ** 2)), 3)
# share of inflation variance explained by each shock (sample variance of contributions / variance of inflation)
vp = d[:, 0].var(); 
for j, s in enumerate(sd_): N.set(f"share_{s}", 100 * Cj[:, j, 0].var() / vp, 0); N.set(f"tshare_{s}", 100 * Tj[:, j, 0].var() / vp, 0)
N.set("pi_sd", np.sqrt(vp), 2)
# ---- parameter uncertainty: posterior mean parameters from Chapter 28
C = np.load(os.path.join(RES, "chains_base.npy"))[:, 3000:, :].reshape(-1, 9); pm = dict(zip(est.NAMES, C.mean(0)))
Pm, Qm = est.solve_model(pm); _, esm, _ = run(Pm, Qm, Z3, d); c, r = stats(esm)
for j, s in enumerate(sd_): N.set(f"rmse_pm_{s}", r[j], 3)
# ---- silent mistakes
def report(tag, e):
    c, r = stats(e)
    for j, s in enumerate(sd_): N.set(f"{tag}_rmse_{s}", r[j], 2); N.set(f"{tag}_corr_{s}", c[j], 2)
# 1: only inflation and the rate observed (3 shocks, 2 series)
_, e2, _ = run(P, Q, Z2, d[:, [0, 2]]); report("two", e2)
# 2: wrong kappa (doubled), shocks recovered from the wrong model
pw = dict(est.TRUE); pw["kappa"] *= 2; Pw, Qw = est.solve_model(pw); _, ew, _ = run(Pw, Qw, Z3, d); report("wk", ew)
# 3: mean 0.5 left in inflation
d2 = d.copy(); d2[:, 0] += .5; _, em, _ = run(P, Q, Z3, d2); report("mean", em)
N.set("mean_bias_u", (em[:, 1] - te[:, 1]).mean(), 2, True)
# 4: shocks read in model units instead of standard units
N.set("scale_err", np.sqrt(np.mean((es[:, 0] * sig[0] - te[:, 0]) ** 2)), 2)
# 5: smoothed states used as if they were the true state in an impulse-response claim: variance of the smoothed shock series vs 1
for j, s in enumerate(sd_): N.set(f"sdsm_{s}", es[2:, j].std(), 2)
rows = [[f"$\\varepsilon^{s}$", f"{N.d['corr_filt_'+s]}", f"{N.d['rmse_filt_'+s]}", f"{N.d['corr_smooth_'+s]}", f"{N.d['rmse_smooth_'+s]}", f"{N.d['rmse_pm_'+s]}"] for s in sd_]
table("tab31_acc", ["Shock", "Filtered: corr.", "Filtered: RMSE", "Smoothed: corr.", "Smoothed: RMSE", "Smoothed, posterior-mean parameters: RMSE"], rows, "lrrrrr")
N.write()
import matplotlib.pyplot as plt
f, ax = plt.subplots(1, 2, figsize=(9, 3), gridspec_kw=dict(width_ratios=[1.0, 1.2]))
ax[0].plot(te[:, 0], es[:, 0], ".", ms=3, color=COL[1], label="smoothed"); ax[0].plot(te[:, 0], ef[:, 0], ".", ms=3, color=COL[0], alpha=.5, label="filtered"); ax[0].plot([-3, 3], [-3, 3], "k", lw=.5); ax[0].set_xlabel("true natural-rate shock"); ax[0].set_ylabel("estimate"); ax[0].legend(fontsize=7, frameon=False)
x = np.arange(len(d)); b = np.zeros(len(d)); bn = np.zeros(len(d))
for j, (nm, col) in enumerate((("natural rate", COL[0]), ("cost push", COL[1]), ("policy", COL[2]))):
    y = Cj[:, j, 0]; pos = np.where(y > 0, y, 0); neg = np.where(y < 0, y, 0); ax[1].bar(x, pos, bottom=b, width=1, color=col, label=nm); ax[1].bar(x, neg, bottom=bn, width=1, color=col); b += pos; bn += neg
ax[1].plot(x, d[:, 0], "k", lw=.8, label="inflation"); ax[1].set_xlabel("quarter"); ax[1].set_ylabel("percentage points"); ax[1].legend(fontsize=6, frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(.5, 1.2))
f.tight_layout(); f.savefig(os.path.join(FIG, "sm_hd.pdf")); plt.close(f)
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
