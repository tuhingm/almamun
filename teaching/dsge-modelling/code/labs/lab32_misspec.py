# Lab 32: fit the baseline (no habit, no indexation) to data from the extended model, then compare impulse responses. Simulated data, T = 200.
import numpy as np, est, est2
from scipy.optimize import minimize
d = np.loadtxt('../data/hab_data.csv', delimiter=',', skiprows=1)
n2 = est2.NAMES2; tr = np.array([est2.TRUE2[k] for k in n2])
nb = lambda lt: -est2.loglik2(np.concatenate([np.exp(lt), [0.0, 0.0]]), d)
r = minimize(nb, np.log(tr[:9]), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-5, fatol=1e-7)); r = minimize(nb, r.x, method="BFGS")
fit = dict(zip(est.NAMES, np.exp(r.x)))
print("baseline fitted to data from the extended model (T=200):")
for k in est.NAMES: print("  %-6s true %.3f fitted %.3f" % (k, est2.TRUE2[k], fit[k]))
def irf(P, Q, j, H=20):
    y = Q[:, j].copy(); out = []
    for h in range(H): out.append(y[0]); y = P @ y
    return np.array(out)
Pt, Qt = est2.solve_model2(est2.TRUE2); Pf, Qf = est2.solve_model2(dict(est2.TRUE2, **fit, h=0.0, gam=0.0))
print("%-44s %9s %9s" % ("response of inflation to a one-s.d. shock", "true", "fitted"))
for j, nm in ((2, "policy shock"), (1, "cost-push shock")):
    a, b = irf(Pt, Qt, j), irf(Pf, Qf, j)
    print("%-44s %9.3f %9.3f" % (nm + ": impact", a[0], b[0])); print("%-44s %9.3f %9.3f" % (nm + ": sum over 20 quarters", a.sum(), b.sum()))
