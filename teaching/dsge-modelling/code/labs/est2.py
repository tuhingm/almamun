"""Chapter 29: baseline + habit h + indexation gam. Reuses est.py machinery."""
import numpy as np, est
from own_solver import solve as _solve
NAMES2 = est.NAMES + ["h", "gam"]
TRUE2 = dict(est.TRUE, h=0.5, gam=0.5)
def mats2(p):
    k, fp, fx, ri, rr, ru, h, g = (p[s] for s in ("kappa", "phipi", "phix", "rhoi", "rhor", "rhou", "h", "gam")); b = p.get("beta", 0.99)
    n = 5; A0 = np.zeros((n, n)); A1 = np.zeros((n, n)); A2 = np.zeros((n, n)); B = np.zeros((n, 3))
    A0[0, 0] = b / (1 + b * g); A1[0, 0] = -1; A2[0, 0] = g / (1 + b * g); A1[0, 1] = k / (1 + b * g); A1[0, 4] = 1
    c = (1 - h) / (1 + h)
    A0[1, 1] = 1 / (1 + h); A0[1, 0] = c; A1[1, 1] = -1; A2[1, 1] = h / (1 + h); A1[1, 2] = -c; A1[1, 3] = c
    A1[2, 2] = -1; A2[2, 2] = ri; A1[2, 0] = (1 - ri) * fp; A1[2, 1] = (1 - ri) * fx; B[2, 2] = 1
    A1[3, 3] = -1; A2[3, 3] = rr; B[3, 0] = 1
    A1[4, 4] = -1; A2[4, 4] = ru; B[4, 1] = 1
    return A0, A1, A2, B
def solve_model2(p):
    P, Q, w = _solve(*mats2(p)); return P, Q @ np.diag([p["sigr"], p["sigu"], p["sigm"]])
def simulate2(p, T, seed, burn=200):
    P, Q = solve_model2(p); rng = np.random.default_rng(seed); y = np.zeros(5); out = []
    for t in range(T + burn):
        y = P @ y + Q @ rng.standard_normal(3)
        if t >= burn: out.append(y.copy())
    return np.array(out)
def loglik2(theta, data, obs=("pi", "x", "i")):
    p = dict(TRUE2); p.update(dict(zip(NAMES2, theta)))
    try: P, Q = solve_model2(p)
    except Exception: return -1e10
    return est.kalman_loglik(P, Q, est.Zmat(list(obs)), data)
