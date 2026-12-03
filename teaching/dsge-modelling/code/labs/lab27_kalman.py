# Lab 27: the Kalman filter turns the solved model into a likelihood (simulated data, observables pi, x, i, 200 quarters)
import numpy as np, est
d = np.loadtxt('../data/est_data.csv', delimiter=',', skiprows=1)      # simulated data of Part VII (200 quarters: pi, x, i)
P, Q = est.solve_model(est.TRUE); Z = est.Zmat(["pi", "x", "i"])
ll, filt, innov = est.kalman_loglik(P, Q, Z, d, return_all=True)
print("log-likelihood at the true parameters: %.4f" % ll)
# a wrong parameter: phi_pi = 0.9 would make the model indeterminate; try a stable alternative and a large change
for name, val in (("phipi", 1.2), ("phipi", 1.8), ("kappa", 0.10), ("kappa", 0.30), ("rhoi", 0.5)):
    p = dict(est.TRUE); p[name] = val; P2, Q2 = est.solve_model(p)
    print("  %-6s = %.2f : log-likelihood change %+8.3f" % (name, val, est.kalman_loglik(P2, Q2, Z, d) - ll))
# standardised one-step-ahead forecast errors should look like noise
S = np.linalg.cholesky(Z @ est.lyap(P, Q @ Q.T) @ Z.T)
print("mean of the innovations (pi, x, i):", np.round(innov.mean(0), 3))
