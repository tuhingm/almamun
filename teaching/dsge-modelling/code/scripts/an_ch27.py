import numpy as np, scipy.linalg as sla
from booklib import *
import est
N = Nums("27"); obs = ["pi", "x", "i"]; Z = est.Zmat(obs)
brk_extract("run_ch27b_log.txt", "ch27_a", "break27_a.txt")
d = np.loadtxt(os.path.join(RES, "est_data.csv"), delimiter=",", skiprows=1); th = [est.TRUE[k] for k in est.NAMES]
P, Q = est.solve_model(est.TRUE)
ll0 = est.kalman_loglik(P, Q, Z, d); N.set("ll_true", ll0, 4, True); N.set("dyn_post", -358.3932, 4, True); N.set("prior_const", -4.2996, 4, True)
N.set("ll_minus_prior", ll0 - 4.2996, 4, True)
# a stationary-initial-state versus a zero-variance initial state
def kal(P, Q, Z, data, S0):
    n = P.shape[0]; V = Q @ Q.T; s = np.zeros(n); Sig = S0; ll = 0
    for t in range(len(data)):
        sp_ = P @ s; Sp = P @ Sig @ P.T + V; F = Z @ Sp @ Z.T; v = data[t] - Z @ sp_
        ll += -.5 * (len(v) * np.log(2 * np.pi) + np.linalg.slogdet(F)[1] + v @ np.linalg.solve(F, v)); K = Sp @ Z.T @ np.linalg.inv(F); s = sp_ + K @ v; Sig = Sp - K @ F @ K.T
    return ll
N.set("ll_zero0", kal(P, Q, Z, d, np.zeros((5, 5))) - ll0, 3, True)
N.set("ll_diffuse", kal(P, Q, Z, d, 1e3 * np.eye(5)) - ll0, 2, True)
# units: data in decimals (percent/100), model still in percent
N.set("ll_units", est.kalman_loglik(P, Q, Z, d / 100) - ll0, 0, True)
# demeaning: add a constant 0.5 to inflation
d2 = d.copy(); d2[:, 0] += 0.5; N.set("ll_mean", est.kalman_loglik(P, Q, Z, d2) - ll0, 1, True)
# timing: rate observed one quarter late
d3 = d.copy(); d3[1:, 2] = d[:-1, 2]; N.set("ll_lag", est.kalman_loglik(P, Q, Z, d3) - ll0, 1, True)
# perturbed parameters
for k, f in (("kappa", 2.0), ("phipi", 1.2), ("rhor", 1.0 / .8 * .9)):
    p = dict(est.TRUE); p[k] = p[k] * f if k != "rhor" else .9; P2, Q2 = est.solve_model(p); N.set(f"ll_{k}", est.kalman_loglik(P2, Q2, Z, d) - ll0, 1, True)
# two shocks, three observables: the F matrix is singular
Q2 = Q[:, :2]; V = Q2 @ Q2.T; S0 = est.lyap(P, V); Sp = P @ S0 @ P.T + V; F = Z @ Sp @ Z.T
N.set("sing_eig", np.linalg.eigvalsh(F).min(), 0); N.d["sing_eig"] = f"{np.linalg.eigvalsh(F).min():.0e}"; N.d["m:sing_eig"] = N.d["sing_eig"]
sgn, ld = np.linalg.slogdet(F); N.set("sing_sgn", sgn, 0)
N.write(); print({k: v for k, v in N.d.items() if not k.startswith("m:")})
