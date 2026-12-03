# Appendix C: templates for simulated-data experiments. Self-contained (numpy + scipy).
import numpy as np
from scipy.optimize import minimize

# 1. Simulate from a model whose parameters you know
def simulate_ar1(rho, sigma, T, seed, burn=200):
    rng = np.random.default_rng(seed); y = 0.0; out = []
    for t in range(T + burn):
        y = rho * y + sigma * rng.standard_normal()
        if t >= burn: out.append(y)
    return np.array(out)

# 2. Write the likelihood yourself (Kalman filter for a state x_t = rho x_{t-1} + e_t observed with noise)
def loglik(theta, data):
    rho, sig_e, sig_m = np.tanh(theta[0]), np.exp(theta[1]), np.exp(theta[2])
    x, P, ll = 0.0, sig_e ** 2 / (1 - rho ** 2), 0.0
    for d in data:
        xp, Pp = rho * x, rho ** 2 * P + sig_e ** 2          # predict
        F = Pp + sig_m ** 2; v = d - xp                        # innovation and its variance
        ll += -0.5 * (np.log(2 * np.pi * F) + v * v / F)
        K = Pp / F; x, P = xp + K * v, (1 - K) * Pp            # update
    return ll

# 3. Check that the estimator recovers the truth, and look at the spread, not one run
true = (0.8, 0.5, 0.3); est = []
for seed in range(20):
    y = simulate_ar1(true[0], true[1], 300, seed); data = y + true[2] * np.random.default_rng(1000 + seed).standard_normal(300)
    r = minimize(lambda th: -loglik(th, data), [0.0, 0.0, 0.0], method="Nelder-Mead", options=dict(maxiter=2000, xatol=1e-6, fatol=1e-8))
    est.append([np.tanh(r.x[0]), np.exp(r.x[1]), np.exp(r.x[2])])
est = np.array(est)
print("truth      ", true)
print("mean       ", est.mean(axis=0).round(3))
print("std. dev.  ", est.std(axis=0, ddof=1).round(3))
# 4. A check that does not use the filter: with (almost) no measurement noise the likelihood must equal the exact AR(1) likelihood
y = simulate_ar1(0.8, 0.5, 200, 1); th = [np.arctanh(0.8), np.log(0.5), np.log(1e-7)]
exact = -0.5 * (np.log(2 * np.pi * 0.25 / (1 - 0.64)) + y[0] ** 2 / (0.25 / (1 - 0.64))) \
        - 0.5 * np.sum(np.log(2 * np.pi * 0.25) + (y[1:] - 0.8 * y[:-1]) ** 2 / 0.25)
print("filter minus exact AR(1) log likelihood: %.1e" % abs(loglik(th, y) - exact))
