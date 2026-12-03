# Lab 29: habit and indexation. Simulated data (hab_data.csv, 200 quarters from the extended model). Own solver and Kalman filter.
import numpy as np, est, est2
from scipy.optimize import minimize
d = np.loadtxt('../data/hab_data.csv', delimiter=',', skiprows=1)
n2 = est2.NAMES2; tr = np.array([est2.TRUE2[k] for k in n2])
print("log-likelihood of the extended model at the true parameters: %.4f" % est2.loglik2(tr, d))
# baseline: h = gamma = 0, other nine parameters re-optimised (in logs) -- 'ignoring the inertia'
def nb(lt):
    th = np.concatenate([np.exp(lt), [0.0, 0.0]]); return -est2.loglik2(th, d)
r = minimize(nb, np.log(tr[:9]), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-5, fatol=1e-7))
r = minimize(nb, r.x, method="BFGS")
print("baseline (h = gamma = 0) maximised log-likelihood: %.2f" % -r.fun)
print("baseline estimates: kappa %.3f (true 0.17), rho_u %.3f (true 0.5)" % (np.exp(r.x[0]), np.exp(r.x[5])))
# extended: all eleven parameters, started at the truth
def ne(lt): return -est2.loglik2(np.exp(lt), d)
r2 = minimize(ne, np.log(tr), method="Nelder-Mead", options=dict(maxiter=8000, xatol=1e-5, fatol=1e-7))
r2 = minimize(ne, r2.x, method="BFGS")
print("extended maximised log-likelihood: %.4f; h = %.3f, gamma = %.3f" % (-r2.fun, np.exp(r2.x[9]), np.exp(r2.x[10])))
print("likelihood-ratio statistic for two extra parameters: %.1f" % (2 * (-r2.fun + r.fun)))
