import itertools, numpy as np
from booklib import *
import est, ms
N = Nums("34"); p0 = dict(est.TRUE); Z = est.Zmat(["pi", "x", "i"])
P, Qs = ms.mats_reg(p0, ms.SIG); P0, Q0 = est.solve_model(p0)
Y, S = ms.simulate(p0, 300, 1); d = Y[:, :3]
erg = ms.ergodic(ms.PTR); N.set("erg_high", 100 * erg[1], 1); N.set("sig_lo", ms.SIG[0], 2); N.set("sig_hi", ms.SIG[1], 2)
N.set("p_ll", ms.PTR[0, 0], 2); N.set("p_hh", ms.PTR[1, 1], 2); N.set("dur_hi", 1 / ms.PTR[1, 0] if False else 1 / (1 - ms.PTR[1, 1]), 0)
# checks
N.set("chk_equal", abs(est.kalman_loglik(P0, Q0, Z, d) - ms.loglik_ms(P0, [Q0, Q0], Z, d, ms.PTR)), 12) if False else None
ce = abs(est.kalman_loglik(P0, Q0, Z, d) - ms.loglik_ms(P0, [Q0, Q0], Z, d, ms.PTR)); N.set("chk_equal", f"{ce:.0e}".replace("e-0", "e-"))
llo = ms.loglik_known(P, Qs, Z, d, S); llm = ms.loglik_ms(P, Qs, Z, d, ms.PTR); llc = est.kalman_loglik(P0, Q0, Z, d)
llc_t = est.kalman_loglik(*est.solve_model(dict(p0, sigm=0.25)), Z, d)
N.set("ll_oracle", llo, 1); N.set("ll_ms", llm, 1); N.set("ll_const", llc_t, 1)
# brute-force exact mixture likelihood for a short sample (2^T paths)
Tb = 10; db = d[:Tb]; P_, Q_ = P, Qs; pr0 = ms.ergodic(ms.PTR); tot = []
V = sum(pr0[j] * Qs[j] @ Qs[j].T for j in range(2)); Sig0 = est.lyap(P, V)
for path in itertools.product([0, 1], repeat=Tb):
    s = np.zeros(P.shape[0]); Sg = Sig0; l = 0.0
    for t in range(Tb): s, Sg, lt = ms._step(P, Qs[path[t]], Z, s, Sg, db[t]); l += lt
    pp = 1.0; prev = None
    for t in range(Tb): pp *= (pr0[path[t]] @ np.ones(1) if False else ((pr0 @ ms.PTR)[path[t]] if t == 0 else ms.PTR[path[t - 1], path[t]]))
    tot.append(np.log(pp) + l)
tot = np.array(tot); exact = tot.max() + np.log(np.exp(tot - tot.max()).sum()); apx = ms.loglik_ms(P, Qs, Z, db, ms.PTR)
N.set("brute_exact", exact, 3); N.set("brute_apx", apx, 3); N.set("brute_gap", f"{abs(exact-apx):.0e}".replace("e-0","e-").replace("e-1","e-1")); N.set("Tb", Tb, 0)
# long simulation: frequency of the turbulent regime, and hit rate of the filter
Yl, Sl = ms.simulate(p0, 20000, 7); N.set("freq_hi", 100 * Sl.mean(), 1)
ll, pr = ms.loglik_ms(P, Qs, Z, d, ms.PTR, return_prob=True); hit = np.mean((pr[:, 1] > .5) == (S == 1)); N.set("hit", 100 * hit, 0)
hi = S == 1; N.set("hit_hi", 100 * np.mean(pr[hi, 1] > .5), 0); N.set("n_hi", hi.sum(), 0)
N.set("pr_hi_mean_hi", pr[hi, 1].mean(), 2); N.set("pr_hi_mean_lo", pr[~hi, 1].mean(), 2)
# theoretical constant-variance sd
sd_mix = np.sqrt(erg[0] * ms.SIG[0] ** 2 + erg[1] * ms.SIG[1] ** 2); N.set("sd_mix", sd_mix, 2)
# Monte Carlo results
a = np.load(os.path.join(RES, "ms_mc.npy")); nmc = len(a); N.set("nmc", nmc, 0); N.set("Tmc", 300, 0)
cov = lambda b, se: np.mean(abs(b - 1.5) < 1.96 * se)
N.set("c_mean", a[:, 2].mean(), 3); N.set("c_sd", a[:, 2].std(ddof=1), 3); N.set("c_se", a[:, 4].mean(), 3); N.set("c_cov", 100 * cov(a[:, 2], a[:, 4]), 0); N.set("c_sig", a[:, 3].mean(), 2)
N.set("m_mean", a[:, 6].mean(), 3); N.set("m_sd", a[:, 6].std(ddof=1), 3); N.set("m_se", a[:, 9].mean(), 3); N.set("m_cov", 100 * cov(a[:, 6], a[:, 9]), 0)
N.set("m_sig0", a[:, 7].mean(), 2); N.set("m_sig1", a[:, 8].mean(), 2)
N.set("c_k", a[:, 1].mean(), 3); N.set("m_k", a[:, 5].mean(), 3)
N.set("mc_se_bias", a[:, 2].std(ddof=1) / np.sqrt(nmc), 3); N.set("dll", (a[:, 11] - a[:, 10]).mean(), 1)
table("tab34_mc", ["", "Constant variance", "Markov switching"],
      [["Mean estimate of $\\phi_\\pi$ (truth 1.5)", f"{a[:,2].mean():.3f}", f"{a[:,6].mean():.3f}"],
       ["Std.\\ dev.\\ across samples", f"{a[:,2].std(ddof=1):.3f}", f"{a[:,6].std(ddof=1):.3f}"],
       ["Mean reported standard error", f"{a[:,4].mean():.3f}", f"{a[:,9].mean():.3f}"],
       ["Share of 95\\% intervals containing 1.5", f"{100*cov(a[:,2],a[:,4]):.0f}\\%", f"{100*cov(a[:,6],a[:,9]):.0f}\\%"],
       ["Mean estimate of shock std.\\ (true 0.25 / 0.75)", f"{a[:,3].mean():.2f}", f"{a[:,7].mean():.2f} / {a[:,8].mean():.2f}"]], "lrr")
# figure
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.4)); t = np.arange(1, 301)
ax[0].fill_between(t, 0, S, color=COL[5], alpha=.25, step="mid", label="true regime"); ax[0].plot(t, pr[:, 1], color=COL[0], lw=1, label="filtered probability")
ax[0].set_title("Turbulent regime: truth and filter", fontsize=9); ax[0].set_xlabel("quarter"); ax[0].legend(fontsize=7, frameon=False, loc="upper right")
ax[1].hist(a[:, 2], bins=10, alpha=.55, color=COL[1], label="constant variance"); ax[1].hist(a[:, 6], bins=10, alpha=.55, color=COL[0], label="Markov switching")
ax[1].axvline(1.5, color="k", lw=.8); ax[1].set_title("Estimates of $\\phi_\\pi$ (truth 1.5)", fontsize=9); ax[1].legend(fontsize=7, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "ms_fig.pdf")); plt.close(fig)
# ---- breaks
def cap(f):
    try: f(); return "(no error)"
    except Exception as e: return f"{type(e).__name__}: {e}"
bad = np.array([[0.97, 0.03], [0.10, 0.80]])
open(os.path.join(OUT, "break34_a.txt"), "w").write(cap(lambda: ms.loglik_ms(P, Qs, Z, d, bad)) + "\n")
Qneg = [Qs[0], Qs[0][:, :2]]
open(os.path.join(OUT, "break34_b.txt"), "w").write(cap(lambda: ms.loglik_ms(P, Qneg, Z, d, ms.PTR)) + "\n")
# silent 1: transposed matrix (rows are still... make it a valid stochastic matrix by using columns normalised)
Pt = ms.PTR.T / ms.PTR.T.sum(axis=1, keepdims=True); l1 = ms.loglik_ms(P, Qs, Z, d, Pt); N.set("tr_ll", l1, 1); N.set("tr_dll", l1 - llm, 1, signed=True)
# silent 2: regimes labelled the other way round, matrix swapped to match: same likelihood
Pw = ms.PTR[::-1, ::-1]; l2 = ms.loglik_ms(P, Qs[::-1], Z, d, Pw); N.set("lab_diff", f"{abs(l2-llm):.0e}".replace("e-0", "e-"))
# silent 3: equal variances: regime probability stays at its prior; the "estimate" of the transition matrix is meaningless
ll_eq, pr_eq = ms.loglik_ms(P0, [Q0, Q0], Z, d, ms.PTR, return_prob=True); N.set("eq_pmin", pr_eq[:, 1].min(), 2); N.set("eq_pmax", pr_eq[:, 1].max(), 2)
# silent 4: collapsing: drop the regime uncertainty (use the most likely regime) -> hard classification
ll_h = 0.0; Sig = est.lyap(P, sum(erg[j] * Qs[j] @ Qs[j].T for j in range(2))); s = np.zeros(P.shape[0]); hard = (pr[:, 1] > .5).astype(int)
for t in range(300): s, Sig, l = ms._step(P, Qs[hard[t]], Z, s, Sig, d[t]); ll_h += l
N.set("hard_ll", ll_h, 1); N.set("hard_dll", ll_h - llm, 1, signed=True)
# silent 5: wrong persistence of the turbulent regime (0.5 instead of 0.9)
l5 = ms.loglik_ms(P, Qs, Z, d, np.array([[0.97, 0.03], [0.5, 0.5]])); N.set("wp_dll", l5 - llm, 1, signed=True)
# silent 6: initial state at the mean of the unconditional distribution vs a regime-specific one: skip
N.write(); print(open(os.path.join(OUT, "break34_a.txt")).read(), open(os.path.join(OUT, "break34_b.txt")).read())
print({k: v for k, v in N.d.items() if not k.startswith("m:")})
