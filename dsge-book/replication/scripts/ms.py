"""Ch34: Markov-switching variance of the policy shock in the small NK model of Part VII. Own code throughout."""
import numpy as np, est
SIG = (0.25, 0.75)           # policy-shock std in regime 0 (calm), 1 (turbulent)
PTR = np.array([[0.97, 0.03], [0.10, 0.90]])   # rows = from, columns = to
def check_P(Pm):
    Pm = np.asarray(Pm, float)
    if not np.allclose(Pm.sum(axis=1), 1.0): raise ValueError("transition matrix rows must sum to one: row sums are %s" % Pm.sum(axis=1))
    return Pm
def ergodic(Pm):
    Pm = check_P(Pm); w, v = np.linalg.eig(Pm.T); k = np.argmin(abs(w - 1)); p = np.real(v[:, k]); return p / p.sum()
def mats_reg(p, sig):
    P, Q = est.solve_model(p); out = []
    for s in sig:
        Qj = Q.copy(); Qj[:, 2] = Qj[:, 2] * s / p["sigm"]; out.append(Qj)
    return P, out
def simulate(p, T, seed, sig=SIG, Pm=PTR, burn=200):
    Pm = check_P(Pm); P, Qs = mats_reg(p, sig); rng = np.random.default_rng(seed); st = rng.choice(2, p=ergodic(Pm)); y = np.zeros(P.shape[0]); Y = []; S = []
    for t in range(T + burn):
        st = rng.choice(2, p=Pm[st]); y = P @ y + Qs[st] @ rng.standard_normal(3)
        if t >= burn: Y.append(y.copy()); S.append(st)
    return np.array(Y), np.array(S)
def _step(P, Q, Z, s, Sig, d):
    V = Q @ Q.T; sp = P @ s; Sp = P @ Sig @ P.T + V; F = Z @ Sp @ Z.T; v = d - Z @ sp
    sg, ld = np.linalg.slogdet(F); Fi = np.linalg.inv(F); K = Sp @ Z.T @ Fi
    return sp + K @ v, Sp - K @ F @ K.T, -0.5 * (len(d) * np.log(2 * np.pi) + ld + v @ Fi @ v)
def loglik_known(P, Qs, Z, data, S):
    """oracle: the regime path is known"""
    n = P.shape[0]; V = sum(ergodic(PTR)[j] * Qs[j] @ Qs[j].T for j in range(2)); Sig = est.lyap(P, V); s = np.zeros(n); ll = 0.0
    for t in range(len(data)): s, Sig, l = _step(P, Qs[S[t]], Z, s, Sig, data[t]); ll += l
    return ll
def loglik_const(P, Q, Z, data): return est.kalman_loglik(P, Q, Z, data)
def loglik_ms(P, Qs, Z, data, Pm, return_prob=False):
    """Hamilton/Kim filter with one-step collapsing (GPB1): an APPROXIMATION to the exact likelihood"""
    Pm = check_P(Pm); n = P.shape[0]; pr = ergodic(Pm); V = sum(pr[j] * Qs[j] @ Qs[j].T for j in range(2)); Sig = est.lyap(P, V); s = np.zeros(n)
    ll = 0.0; probs = []
    for t in range(len(data)):
        pp = pr @ Pm; res = []; 
        for j in range(2): res.append(_step(P, Qs[j], Z, s, Sig, data[t]))
        lj = np.array([r[2] for r in res]); m = lj.max(); w = pp * np.exp(lj - m); tot = w.sum(); ll += m + np.log(tot); pr = w / tot
        s = sum(pr[j] * res[j][0] for j in range(2)); Sig = sum(pr[j] * (res[j][1] + np.outer(res[j][0] - s, res[j][0] - s)) for j in range(2)); probs.append(pr.copy())
    return (ll, np.array(probs)) if return_prob else ll
