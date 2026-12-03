# Lab 26: can the data tell the parameters apart?  Simulated data (seed 7, 200 quarters), own solver and Kalman filter.
import numpy as np, est
from scipy.optimize import minimize
names = est.NAMES; true = np.array([est.TRUE[k] for k in names])
def autocov(p, Z, L=8):
    P, Q = est.solve_model(p); S = est.lyap(P, Q @ Q.T); out = []; Sh = S
    for h in range(L + 1):
        G = Z @ Sh @ Z.T; out.append(G.ravel() if h else G[np.triu_indices(Z.shape[0])]); Sh = P @ Sh
    return np.concatenate(out)
def jac(names_, base, obs, L=8):
    Z = est.Zmat(obs); th0 = np.log([base[k] for k in names_]); J = []
    for j in range(len(names_)):
        e = 1e-5; f = []
        for sgn in (1, -1):
            th = th0.copy(); th[j] += sgn * e; p = dict(base); p.update({k: np.exp(v) for k, v in zip(names_, th)}); f.append(autocov(p, Z, L))
        J.append((f[0] - f[1]) / (2 * e))
    return np.array(J).T
def report(label, J):
    sv = np.linalg.svd(J / np.linalg.norm(J, axis=0), compute_uv=False)
    print("%-28s rank %2d of %d  smallest singular value %.4f  condition number %.0f" % (label, int((sv > 1e-6 * sv.max()).sum()), J.shape[1], sv.min(), sv.max() / sv.min()))
report("observables pi, x, i", jac(names, est.TRUE, ["pi", "x", "i"]))
report("observables pi, i", jac(names, est.TRUE, ["pi", "i"]))
b = dict(est.TRUE); b["beta"] = 0.99
report("pi, x, i with beta free", jac(names + ["beta"], b, ["pi", "x", "i"]))
