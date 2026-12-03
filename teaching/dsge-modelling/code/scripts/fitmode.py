"""posterior modes for 4 (model, data) pairs; writes results/mode30.json and the Dynare mod files for the Laplace check"""
import numpy as np, json, sys
from scipy.optimize import minimize
import est, est2, bayes2
dA = np.loadtxt('../results/est_data.csv', delimiter=',', skiprows=1); dB = np.loadtxt('../results/hab_data.csv', delimiter=',', skiprows=1)
out = {}
for m in (0, 1):
    for tag, d in (("A", dA), ("B", dB)):
        names = bayes2.NAMES[m]; x0 = np.log([ (est.TRUE if m == 0 else est2.TRUE2)[k] for k in names])
        f = lambda z: -bayes2.logpost(np.exp(z), d, m) if np.isfinite(bayes2.logpost(np.exp(z), d, m)) else 1e10
        r = minimize(f, x0, method="Nelder-Mead", options=dict(maxiter=8000, xatol=1e-7, fatol=1e-9)); r = minimize(f, r.x, method="BFGS"); r = minimize(f, r.x, method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-8, fatol=1e-10))
        out[f"{m}{tag}"] = dict(mode=list(np.exp(r.x)), lp=-r.fun, names=names); print(m, tag, -r.fun, np.exp(r.x).round(4))
json.dump(out, open('../results/mode30.json', 'w'))
