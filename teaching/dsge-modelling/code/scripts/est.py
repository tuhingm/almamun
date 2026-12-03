"""Part VII toolkit: small New Keynesian model, own solution (generalised eigenvalues), own Kalman filter, simulated data."""
import numpy as np, scipy.linalg as sla
from own_solver import solve as _solve
BETA = 0.99
NAMES = ["kappa", "phipi", "phix", "rhoi", "rhor", "rhou", "sigr", "sigu", "sigm"]
TRUE = dict(kappa=0.17, phipi=1.5, phix=0.125, rhoi=0.7, rhor=0.8, rhou=0.5, sigr=0.40, sigu=0.20, sigm=0.25)
VARS = ["pi", "x", "i", "rn", "u"]          # states/endogenous; shocks e_r, e_u, e_m
def mats(p):
    k, fp, fx, ri, rr, ru = p["kappa"], p["phipi"], p["phix"], p["rhoi"], p["rhor"], p["rhou"]; BETA = p.get("beta", 0.99)
    n = 5; A0 = np.zeros((n, n)); A1 = np.zeros((n, n)); A2 = np.zeros((n, n)); B = np.zeros((n, 3))
    # 0: pi = beta pi(+1) + kappa x + u
    A0[0, 0] = BETA; A1[0, 0] = -1; A1[0, 1] = k; A1[0, 4] = 1
    # 1: x = x(+1) - (i - pi(+1) - rn)
    A0[1, 1] = 1; A0[1, 0] = 1; A1[1, 1] = -1; A1[1, 2] = -1; A1[1, 3] = 1
    # 2: i = ri i(-1) + (1-ri)(fp pi + fx x) + e_m
    A1[2, 2] = -1; A2[2, 2] = ri; A1[2, 0] = (1 - ri) * fp; A1[2, 1] = (1 - ri) * fx; B[2, 2] = 1
    # 3: rn = rr rn(-1) + e_r ; 4: u = ru u(-1) + e_u
    A1[3, 3] = -1; A2[3, 3] = rr; B[3, 0] = 1
    A1[4, 4] = -1; A2[4, 4] = ru; B[4, 1] = 1
    return A0, A1, A2, B
def solve_model(p):
    P, Q, w = _solve(*mats(p)); S = np.diag([p["sigr"], p["sigu"], p["sigm"]])
    return P, Q @ S
def simulate(p, T, seed, burn=200):
    P, Q = solve_model(p); rng = np.random.default_rng(seed); n = P.shape[0]; y = np.zeros(n); out = []; shocks = []
    for t in range(T + burn):
        e = rng.standard_normal(3); y = P @ y + Q @ e
        if t >= burn: out.append(y.copy()); shocks.append(e)
    return np.array(out), np.array(shocks)
def lyap(P, V):
    return sla.solve_discrete_lyapunov(P, V)
def kalman_loglik(P, Q, Z, data, return_all=False):
    """state y_t = P y_{t-1} + Q e_t, observation d_t = Z y_t (no measurement error). Stationary initial state. Standard errors in decimals."""
    n = P.shape[0]; V = Q @ Q.T; S0 = lyap(P, V); s = np.zeros(n); Sig = S0; ll = 0.0; T = data.shape[0]; m = data.shape[1]
    sm = []; innov = []
    for t in range(T):
        sp_ = P @ s; Sp = P @ Sig @ P.T + V
        F = Z @ Sp @ Z.T; v = data[t] - Z @ sp_
        sgn, ld = np.linalg.slogdet(F)
        if sgn <= 0: return -1e10
        Fi = np.linalg.inv(F); ll += -0.5 * (m * np.log(2 * np.pi) + ld + v @ Fi @ v)
        K = Sp @ Z.T @ Fi; s = sp_ + K @ v; Sig = Sp - K @ F @ K.T
        if return_all: sm.append(s.copy()); innov.append(v)
    return (ll, np.array(sm), np.array(innov)) if return_all else ll
def Zmat(obs):
    Z = np.zeros((len(obs), 5))
    for r, v in enumerate(obs): Z[r, VARS.index(v)] = 1
    return Z
def loglik(theta, data, obs, fixed=None):
    p = dict(TRUE if fixed is None else fixed); p.update(dict(zip(NAMES, theta)))
    try: P, Q = solve_model(p)
    except Exception: return -1e10
    return kalman_loglik(P, Q, Zmat(obs), data)
