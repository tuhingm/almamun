# Lab 34: two-regime variance of the policy shock. Own Hamilton/Kim filter (collapsing); simulated data. Checks and silent errors.
import numpy as np, est, ms
p = dict(est.TRUE); Z = est.Zmat(["pi", "x", "i"])
P, Qs = ms.mats_reg(p, ms.SIG); Y, S = ms.simulate(p, 300, 100); d = Y[:, :3]
print("long-run share of turbulent quarters from the transition matrix: %.1f%%; in this sample: %.1f%%" % (100 * ms.ergodic(ms.PTR)[1], 100 * S.mean()))
# check 1: equal standard deviations must give the ordinary Kalman likelihood
Pe, Qe = ms.mats_reg(p, (0.25, 0.25)); P0, Q0 = est.solve_model(p)
print("equal regimes: regime filter %.4f, Kalman %.4f" % (ms.loglik_ms(Pe, Qe, Z, d, ms.PTR), est.kalman_loglik(P0, Q0, Z, d)))
# ordering at the truth
print("log-likelihood: regime known %.1f | filtered %.1f | constant variance %.1f" % (ms.loglik_known(P, Qs, Z, d, S), ms.loglik_ms(P, Qs, Z, d, ms.PTR), est.kalman_loglik(P0, Q0, Z, d)))
ll, pr = ms.loglik_ms(P, Qs, Z, d, ms.PTR, return_prob=True)
print("filtered probability of turbulence: %.2f in turbulent quarters, %.2f in calm ones; %.0f%% classified correctly" % (pr[S == 1, 1].mean(), pr[S == 0, 1].mean(), 100 * np.mean((pr[:, 1] > .5) == (S == 1))))
# silent error 1: transposed transition matrix, renormalised; silent error 5: wrong persistence
Pt = ms.PTR.T / ms.PTR.T.sum(1, keepdims=True); print("transposed matrix: change %+.1f" % (ms.loglik_ms(P, Qs, Z, d, Pt) - ll))
print("turbulence lasting two quarters (stay prob 0.5): change %+.1f" % (ms.loglik_ms(P, Qs, Z, d, np.array([[0.97, 0.03], [0.5, 0.5]])) - ll))
