# Lab 31: recover the shocks from the data (simulated, true shocks known). Own Kalman filter; no measurement error, 3 shocks, 3 series.
import numpy as np, est
d = np.loadtxt('../data/est_data.csv', delimiter=',', skiprows=1)
tru = np.loadtxt('../data/est_true_shocks.csv', delimiter=',', skiprows=1)      # standardised true shocks
P, Q = est.solve_model(est.TRUE); Z = est.Zmat(["pi", "x", "i"])
def shocks(P, Q, Z, data):
    ll, s, v = est.kalman_loglik(P, Q, Z, data, return_all=True)       # filtered states
    S = np.vstack([np.zeros(5), s]); e = np.array([np.linalg.lstsq(Q, S[t + 1] - P @ S[t], rcond=None)[0] for t in range(len(s))])
    return e                                                             # standardised shocks (Q includes the standard deviations)
def report(label, e, skip=3):
    print("%-44s" % label, "  ".join("RMSE %.3f corr %.3f" % (np.sqrt(np.mean((e[skip:, j] - tru[skip:, j]) ** 2)), np.corrcoef(e[skip:, j], tru[skip:, j])[0, 1]) for j in range(3)))
print("columns: natural-rate shock | cost-push shock | policy shock")
report("true parameters, pi x i observed", shocks(P, Q, Z, d))
e2 = shocks(P, Q, est.Zmat(["pi", "i"]), d[:, [0, 2]]); report("pi and i only (fewer series than shocks)", e2)
p = dict(est.TRUE); p["kappa"] = 2 * p["kappa"]; P2, Q2 = est.solve_model(p); report("kappa doubled", shocks(P2, Q2, Z, d))
d2 = d.copy(); d2[:, 0] += 0.5; e3 = shocks(P, Q, Z, d2); report("0.5 left in inflation", e3)
print("mean error of the cost-push shock when 0.5 is left in inflation: %+.2f standard deviations" % np.mean(e3[3:, 1] - tru[3:, 1]))
