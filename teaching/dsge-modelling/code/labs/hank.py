"""Chapter 33: a small HANK in the sequence space (own code). Households: CRRA, idiosyncratic income (Rouwenhorst), borrowing limit 0, bonds in fixed supply B.
Aggregates: Y = C, ex-post real rate r_t = i_{t-1} - pi_t, taxes T_t = r_t B, income of household e: e*(Y_t - T_t), NKPC pi_t = beta_nk pi_{t+1} + kappa x_t, x_t = Y_t/Y_ss - 1, Taylor rule with shock nu_t."""
import numpy as np, scipy.optimize as so
def rouwenhorst(N, rho, sd):
    p = (1 + rho) / 2; P = np.array([[p, 1 - p], [1 - p, p]])
    for n in range(3, N + 1):
        Pn = np.zeros((n, n)); Pn[:-1, :-1] += p * P; Pn[:-1, 1:] += (1 - p) * P; Pn[1:, :-1] += (1 - p) * P; Pn[1:, 1:] += p * P; Pn[1:-1] /= 2; P = Pn
    s = sd * np.sqrt(N - 1); g = np.linspace(-s, s, N) if N > 1 else np.zeros(1)
    w = np.ones(N) / N if N == 1 else None
    if N > 1:
        ev, evec = np.linalg.eig(P.T); pi = np.real(evec[:, np.argmax(np.real(ev))]); pi /= pi.sum()
    else: pi = np.ones(1); P = np.ones((1, 1))
    e = np.exp(g); e /= pi @ e
    return e, P, pi
class Household:
    def __init__(self, sigma=2.0, ne=5, rho=0.95, sd=0.5, na=100, amax=60.0, r=0.005):
        self.sig = sigma; self.r = r; self.e, self.Pi, self.pe = rouwenhorst(ne, rho, sd); self.ne = ne
        self.a = amax * (np.linspace(0, 1, na) ** 2.5) if False else amax * (np.exp(np.linspace(0, np.log(1 + 1), na)) - 1) ** 1.0 * 1.0
        # nonlinear grid: dense near the constraint
        u = np.linspace(0, 1, na); self.a = amax * (np.exp(4 * u) - 1) / (np.exp(4) - 1); self.na = na
    def step_back(self, cnext, r_next, r, Z, beta):
        """one backward step by endogenous grid: returns consumption and next-asset policy on the beginning-of-period asset grid (shape ne x na)"""
        s = self.sig; a = self.a; e = self.e
        Emu = self.Pi @ (cnext ** (-s))                    # E[u'(c')] for each current e, at each a'
        cend = (beta * (1 + r_next) * Emu) ** (-1 / s)       # consumption today, by a' on grid
        c = np.empty_like(cend)
        for i in range(self.ne):
            aend = (cend[i] + a - e[i] * Z) / (1 + r)         # beginning assets that make a' optimal
            ci = np.interp(a, aend, cend[i])
            bind = a < aend[0]; ci[bind] = (1 + r) * a[bind] + e[i] * Z   # constrained: a' = 0
            c[i] = ci
        ap = (1 + r) * a[None, :] + e[:, None] * Z - c
        return c, np.maximum(ap, 0.0)
    def lottery(self, ap):
        a = self.a; idx = np.clip(np.searchsorted(a, ap, side="right") - 1, 0, self.na - 2); w = (a[idx + 1] - ap) / (a[idx + 1] - a[idx]); w = np.clip(w, 0, 1)
        return idx, w
    def step_fwd(self, D, ap):
        idx, w = self.lottery(ap); ne, na = self.ne, self.na; Dn = np.zeros((ne, na))
        for i in range(ne):
            Dn[i] = np.bincount(idx[i], weights=D[i] * w[i], minlength=na) + np.bincount(idx[i] + 1, weights=D[i] * (1 - w[i]), minlength=na)
        return self.Pi.T @ Dn
    def steady(self, beta, Z, tol=1e-12):
        c = (self.r * self.a[None, :] + self.e[:, None] * Z) + 0.1; r = self.r
        for it in range(5000):
            cn, ap = self.step_back(c, r, r, Z, beta)
            if np.abs(cn - c).max() < tol: break
            c = cn
        D = np.ones((self.ne, self.na)) * self.pe[:, None] / self.na
        for it in range(20000):
            Dn = self.step_fwd(D, ap)
            if np.abs(Dn - D).max() < 1e-14: break
            D = Dn
        return c, ap, D
def calibrate(hh, B, Y=1.0, bracket=(0.90, None)):
    """find beta so that end-of-period assets equal B at r = hh.r"""
    r = hh.r; Z = Y - r * B; hi = 1 / (1 + r) - 1e-6
    f = lambda b: (lambda c, ap, D: (D * ap).sum() - B)(*hh.steady(b, Z))
    beta = so.brentq(f, bracket[0], hi, xtol=1e-12)
    c, ap, D = hh.steady(beta, Z); return beta, c, ap, D, Z
def path(hh, rp, Zp, beta, ss, T):
    """nonlinear household response to paths r_0..r_{T-1}, Z_0..Z_{T-1}; returns C_t, A_t (end-of-period). policies after T are steady state"""
    c_ss, ap_ss, D0 = ss; r_ss = hh.r
    cn = c_ss; pol = [None] * T
    for t in range(T - 1, -1, -1):
        r_next = rp[t + 1] if t + 1 < T else r_ss
        c, ap = hh.step_back(cn, r_next, rp[t], Zp[t], beta); pol[t] = (c, ap); cn = c
    D = D0; C = np.zeros(T); A = np.zeros(T)
    for t in range(T):
        c, ap = pol[t]; C[t] = (D * c).sum(); A[t] = (D * ap).sum(); D = hh.step_fwd(D, ap)
    return C, A
def jacobians(hh, beta, ss, Z_ss, T, h=1e-4):
    """direct (finite-difference) sequence-space Jacobians of C and A (end of period) with respect to the path of r and of Z. shape T x T. Perturbation at date s changes policies only for t<=s."""
    c_ss, ap_ss, D0 = ss; r_ss = hh.r
    def run(s, kind):
        pol = {}; cn = c_ss
        for t in range(s, -1, -1):
            r_t = r_ss + (h if (kind == "r" and t == s) else 0.0); r_next = r_ss + (h if (kind == "r" and t + 1 == s) else 0.0)
            Z_t = Z_ss + (h if (kind == "Z" and t == s) else 0.0)
            c, ap = hh.step_back(cn, r_next, r_t, Z_t, beta); pol[t] = ap; cn = c
            # r_next for t = s uses steady state (t+1 > s) as set above
        D = D0; C = np.zeros(T); A = np.zeros(T)
        for t in range(T):
            ap = pol.get(t, ap_ss); A[t] = (D * ap).sum()
            # consumption from budget: c = (1+r) a + e Z - a'
            r_t = r_ss + (h if (kind == "r" and t == s) else 0.0); Z_t = Z_ss + (h if (kind == "Z" and t == s) else 0.0)
            res = (1 + r_t) * hh.a[None, :] + hh.e[:, None] * Z_t; C[t] = (D * (res - ap)).sum(); D = hh.step_fwd(D, ap)
        return C, A
    base = None; out = {}
    JC = {"r": np.zeros((T, T)), "Z": np.zeros((T, T))}; JA = {"r": np.zeros((T, T)), "Z": np.zeros((T, T))}
    # baseline: no perturbation (s = -1)
    D = D0; Cb = (D * ((1 + r_ss) * hh.a[None, :] + hh.e[:, None] * Z_ss - ap_ss)).sum(); Ab = (D * ap_ss).sum()
    for kind in ("r", "Z"):
        for s in range(T):
            C, A = run(s, kind); JC[kind][:, s] = (C - Cb) / h; JA[kind][:, s] = (A - Ab) / h
    return JC, JA
