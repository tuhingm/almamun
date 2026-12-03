"""Ch35: a tiny neural-network policy function for the Brock-Mirman model, trained on the Euler-equation residual. numpy only, finite-difference gradients."""
import numpy as np
from scipy.optimize import minimize
AL, BE, RHO, SIG = 0.36, 0.96, 0.9, 0.02
KSS = (AL * BE) ** (1 / (1 - AL))
GH_X, GH_W = np.polynomial.hermite_e.hermegauss(7); GH_W = GH_W / GH_W.sum()
def unpack(th, H):
    W1 = th[:2 * H].reshape(H, 2); b1 = th[2 * H:3 * H]; W2 = th[3 * H:4 * H]; b2 = th[4 * H]; return W1, b1, W2, b2
def net(th, H, lk, la):
    W1, b1, W2, b2 = unpack(th, H); X = np.stack([lk / 0.4, la / 0.14], axis=-1); h = np.tanh(X @ W1.T + b1); z = h @ W2 + b2
    return 1 / (1 + np.exp(-z))
def resid(th, H, lk, la, nodes=7):
    """Euler residual; lk = log k - log kss, la = log A"""
    k = KSS * np.exp(lk); A = np.exp(la); y = A * k ** AL; s = net(th, H, lk, la); c = (1 - s) * y; kp = s * y; lkp = np.log(kp / KSS)
    if nodes == 1: xs, ws = np.array([0.0]), np.array([1.0])
    else:
        xs, ws = np.polynomial.hermite_e.hermegauss(nodes); ws = ws / ws.sum()
    R = np.zeros_like(lk)
    for x, w in zip(xs, ws):
        lap = RHO * la + SIG * x; Ap = np.exp(lap); sp = net(th, H, lkp, lap); cp = (1 - sp) * Ap * kp ** AL
        R += w * BE * AL * Ap * kp ** (AL - 1) * c / cp
    return R - 1
def train(H, seed, lk, la, nodes=7, maxiter=400):
    rng = np.random.default_rng(seed); th0 = np.concatenate([rng.normal(0, .5, 2 * H), np.zeros(H), rng.normal(0, .5, H), [0.0]])
    f = lambda th: np.mean(resid(th, H, lk, la, nodes) ** 2)
    r = minimize(f, th0, method="L-BFGS-B", options=dict(maxiter=maxiter, maxfun=10 ** 6)); return r.x, r.fun, r.nit
def exact_s(): return AL * BE
