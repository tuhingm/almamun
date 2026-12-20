import numpy as np, pandas as pd
from booklib import *
import ml
N = Nums("35"); S0 = ml.exact_s(); N.set("s_exact", S0, 4); N.set("kss", ml.KSS, 4)
rng = np.random.default_rng(0); Ntr = 1500
def draw(n, lo, la_, seed): r = np.random.default_rng(seed); return r.uniform(-lo, lo, n), r.uniform(-la_, la_, n)
lk, la = draw(Ntr, .4, .14, 0); th, f, nit = ml.train(8, 1, lk, la); N.set("loss", f"{f:.0e}".replace("e-0", "e-")); N.set("nit", nit, 0)
def stats(th, H, lo, la_, seed=99, n=10000):
    a, b = draw(n, lo, la_, seed); s = ml.net(th, H, a, b); R = ml.resid(th, H, a, b)
    return np.abs(s - S0).max(), np.sqrt(np.mean((s - S0) ** 2)), np.abs(R).max(), np.sqrt(np.mean(R ** 2))
e_in = stats(th, 8, .4, .14); e_out = stats(th, 8, .8, .28)
N.set("pol_max", e_in[0], 5); N.set("pol_rms", e_in[1], 5); N.set("res_max", f"{e_in[2]:.0e}".replace("e-0", "e-")); N.set("res_rms", f"{e_in[3]:.0e}".replace("e-0", "e-"))
N.set("pol_max_out", e_out[0], 4); N.set("res_max_out", f"{e_out[2]:.0e}".replace("e-0", "e-"))
N.set("pol_max_pct", 100 * e_in[0] / S0, 2, ); N.set("n_par", len(th), 0); N.set("Ntr", Ntr, 0)
# exact residual of the exact policy is zero: check the residual function itself (check 2): put the exact policy in
ths = np.concatenate([np.zeros(16), np.zeros(8), np.zeros(8), [np.log(S0 / (1 - S0))]])   # W2=0, bias=logit(s*): constant policy equal to the exact one
a, b = draw(10000, .4, .14, 3); N.set("res_exact", f"{np.abs(ml.resid(ths, 8, a, b)).max():.0e}".replace("e-0", "e-"))
# wrong constant policy gives a nonzero residual
th_w = ths.copy(); th_w[-1] = np.log(0.5 / 0.5); N.set("res_wrong", np.abs(ml.resid(th_w, 8, a, b)).max(), 2)
# ---- impulse response to a one-standard-deviation TFP shock, no further shocks
def irf_path(sfun, T=20):
    lkk = 0.0; lA = ml.SIG; out = []
    for t in range(T):
        k = ml.KSS * np.exp(lkk); y = np.exp(lA) * k ** ml.AL; s = sfun(lkk, lA); kp = s * y; lkk = np.log(kp / ml.KSS); out.append(lkk); lA = ml.RHO * lA
    return np.array(out)
ex = irf_path(lambda a, b: S0); nn = irf_path(lambda a, b: float(ml.net(th, 8, np.array([a]), np.array([b]))[0]))
d = pd.read_csv(os.path.join(RES, "irf_bm35_e.csv")); kss_d = float(pd.read_csv(os.path.join(RES, "bm_ss.csv")).iloc[0, 0]); dy = d["k"].values / kss_d
N.set("kss_dyn", kss_d, 4); N.set("kss_dyn_diff", f"{abs(kss_d-ml.KSS):.0e}".replace("e-0", "e-"))
N.set("irf_nn_ex", np.abs(nn - ex).max(), 5); N.set("irf_dyn_ex", f"{np.abs(dy - ex).max():.0e}".replace("e-0", "e-")); N.set("irf_peak", ex.max(), 4); N.set("irf_nn_rel", 100 * np.abs(nn - ex).max() / ex.max(), 2)
fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.4)); g = np.linspace(-.4, .4, 81)
ax[0].plot(g, ml.net(th, 8, g, np.zeros_like(g)), label="network"); ax[0].axhline(S0, color="k", lw=.8, label="exact"); ax[0].axvspan(-.4, .4, color=COL[5], alpha=.08)
g2 = np.linspace(-.8, .8, 81); ax[0].plot(g2, ml.net(th, 8, g2, np.zeros_like(g2)), color=COL[0], alpha=.0)
ax[0].set_title("Savings rate vs capital", fontsize=9); ax[0].set_xlabel("log capital (deviation)"); ax[0].legend(fontsize=7, frameon=False); ax[0].set_ylim(S0 - .01, S0 + .01)
ax[1].plot(g2, np.abs(ml.net(th, 8, g2, np.zeros_like(g2)) - S0), color=COL[1]); ax[1].axvspan(-.4, .4, color=COL[5], alpha=.12); ax[1].set_yscale("log"); ax[1].set_title("Policy error (shaded: training range)", fontsize=9); ax[1].set_xlabel("log capital (deviation)")
ax[2].plot(np.arange(1, 21), ex, label="exact"); ax[2].plot(np.arange(1, 21), nn, "--", label="network"); ax[2].plot(np.arange(1, 21), dy, ":", label="Dynare (order 1)"); ax[2].set_title("Capital after a TFP shock", fontsize=9); ax[2].set_xlabel("quarters" if False else "periods"); ax[2].legend(fontsize=7, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "nn_fig.pdf")); plt.close(fig)
# ---- seeds: 10 random starting points; simulate each solution with shocks and look at where it goes
def simpath(th, H, T=300, seed=11):
    r = np.random.default_rng(seed); lkk = 0.0; lA = 0.0; P = []
    for t in range(T):
        k = ml.KSS * np.exp(lkk); y = np.exp(lA) * k ** ml.AL; sv = float(ml.net(th, H, np.array([lkk]), np.array([lA]))[0]); lkk = np.log(sv * y / ml.KSS); lA = ml.RHO * lA + ml.SIG * r.standard_normal(); P.append((lkk, lA))
    return np.array(P)
rows = []; nbad = 0; lossb = []; lossg = []
for sd_ in range(1, 11):
    t_, f_, _ = ml.train(8, sd_, lk, la); pe = stats(t_, 8, .4, .14); P = simpath(t_, 8); Rp = np.abs(ml.resid(t_, 8, P[100:, 0], P[100:, 1])).max()
    bad = pe[0] > 0.01; nbad += bad; (lossb if bad else lossg).append(f_)
    rows.append([sd_, f"{f_:.0e}", f"{pe[0]:.4f}", f"{pe[2]:.0e}", f"{np.abs(P[:,0]).max():.2f}", f"{Rp:.0e}"])
N.set("nbad", nbad, 0); N.set("nseed", 10, 0); N.set("lossb_min", f"{min(lossb):.0e}".replace("e-0", "e-")); N.set("lossg_max", f"{max(lossg):.0e}".replace("e-0", "e-")); N.set("lossb_max", f"{max(lossb):.0e}".replace("e-0", "e-"))
table("tab35_seeds", ["Seed", "Final loss", "Largest policy error", "Largest residual in range", "Largest $|\\log k|$ on a simulated path", "Largest residual on that path"], rows, "rrrrrr")
rowsb = [r for r in rows if float(r[2]) > .01]; N.set("bad_path_k", rowsb[0][4], 2); N.set("bad_path_res", rowsb[0][5]); N.set("good_path_k", [r for r in rows if float(r[2]) <= .01][0][4], 2)
# ---- silent errors
tn, _, _ = ml.train(8, 1, *draw(Ntr, .08, .03, 0)); en = stats(tn, 8, .4, .14); N.set("nar_in", stats(tn, 8, .08, .03)[0], 5); N.set("nar_out", en[0], 4); N.set("nar_out_res", en[2], 3); N.set("nar_ratio", en[0] / e_in[0], 0)
t1, f1, _ = ml.train(8, 1, lk, la, nodes=1); e1 = stats(t1, 8, .4, .14); N.set("q1_loss", f"{f1:.0e}".replace("e-0", "e-")); N.set("q1_pol", e1[0], 5); N.set("q1_pol_pct", 100 * e1[0] / S0, 2); N.set("q1_res_true", np.abs(ml.resid(t1, 8, a, b, 7)).max(), 4); N.set("q1_res_own", np.abs(ml.resid(t1, 8, a, b, 1)).max(), 5)
t2, f2, _ = ml.train(2, 1, lk, la); e2 = stats(t2, 2, .4, .14); N.set("h2_loss", f"{f2:.0e}".replace("e-0", "e-")); N.set("h2_pol", e2[0], 5); N.set("h2_res", f"{e2[2]:.0e}".replace("e-0", "e-"))
t3, f3, n3 = ml.train(8, 1, lk, la, maxiter=5); e3 = stats(t3, 8, .4, .14); N.set("it5_loss", f"{f3:.0e}".replace("e-0", "e-")); N.set("it5_pol", e3[0], 4); N.set("it5_res", e3[2], 4)
N.set("ratio_pol_res", e_in[0] / e_in[2], 1)
table("tab35", ["Check", "Result"], [["Largest policy error, training range", f"{e_in[0]:.5f}"], ["Largest policy error, twice the range", f"{e_out[0]:.4f}"], ["Largest Euler residual, training range", f"{e_in[2]:.0e}"], ["Largest IRF error (log capital)", f"{np.abs(nn-ex).max():.5f}"], ["Largest IRF error, Dynare order 1", f"{np.abs(dy-ex).max():.5f}"]], "lr")
# loud
def cap(fn):
    try: fn(); return "(no error)"
    except Exception as e: return f"{type(e).__name__}: {e}"
open(os.path.join(OUT, "break35_a.txt"), "w").write(cap(lambda: ml.net(th[:-1], 8, lk, la)) + "\n")
open(os.path.join(OUT, "break35_b.txt"), "w").write(cap(lambda: ml.resid(th, 8, lk[:10], la)) + "\n")
brk_extract("run_ch35_log.txt", "ch35_a", "break35_c.txt")
N.write(); print(open(os.path.join(OUT, "break35_a.txt")).read(), open(os.path.join(OUT, "break35_b.txt")).read(), open(os.path.join(OUT, "break35_c.txt")).read())
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
