"""Global solution of the Brock-Mirman model  (log utility, full depreciation): two methods, numpy only.
State (k, lA); policy k'(k, lA); exact: k' = alpha*beta*exp(lA)*k^alpha for any shock distribution."""
import numpy as np, time
from numpy.polynomial import chebyshev as C
al, be, rho, sig = 0.33, 0.99, 0.9, 0.01
kss = (al * be) ** (1 / (1 - al))
def exact(k, lA): return al * be * np.exp(lA) * k ** al
def gh(n):
    x, w = np.polynomial.hermite_e.hermegauss(n); return x, w / w.sum()
def scalar_solve(resid, lo, hi, it=60):
    """vectorised bisection on resid(kp)=0, resid decreasing in kp (marginal utility of c today rises with kp)."""
    lo = lo.copy(); hi = hi.copy()
    for _ in range(it):
        mid = .5 * (lo + hi); r = resid(mid)
        pos = r > 0                     # resid>0 : kp too high? (defined by caller: positive means consumption too small)
        hi = np.where(pos, mid, hi); lo = np.where(pos, lo, mid)
    return .5 * (lo + hi)
def euler_resid_factory(polyfun, k, lA, nq=7, beta=be, alpha=al, rho_=rho, sigma=sig):
    x, w = gh(nq); y = np.exp(lA) * k ** alpha
    def resid(kp):
        c = y - kp
        lAp = rho_ * lA[:, None] + sigma * x[None, :]
        Ap = np.exp(lAp); kpp = polyfun(np.repeat(kp[:, None], nq, 1), lAp)
        cp = Ap * kp[:, None] ** alpha - kpp
        rhs = beta * (w[None, :] * alpha * Ap * kp[:, None] ** (alpha - 1) / cp).sum(1)
        return rhs - 1 / c       # >0 : future marginal utility high relative to today's -> save less?  see sign note
    return resid
# ---------- method B: Chebyshev time iteration (levels or logs)
class Cheb:
    def __init__(self, deg, kb, ab, logs=False): self.deg, self.kb, self.ab, self.logs = deg, kb, ab, logs
    def tr(self, k, a):
        kk = np.log(k) if self.logs else k; lo, hi = (np.log(self.kb[0]), np.log(self.kb[1])) if self.logs else self.kb
        return 2 * (kk - lo) / (hi - lo) - 1, 2 * (a - self.ab[0]) / (self.ab[1] - self.ab[0]) - 1
    def nodes(self):
        n = self.deg + 1; z = np.cos(np.pi * (2 * np.arange(n) + 1) / (2 * n)); return z
    def grid(self):
        z = self.nodes(); lo, hi = (np.log(self.kb[0]), np.log(self.kb[1])) if self.logs else self.kb
        kk = lo + (z + 1) * (hi - lo) / 2; k = np.exp(kk) if self.logs else kk
        a = self.ab[0] + (z + 1) * (self.ab[1] - self.ab[0]) / 2
        K, A = np.meshgrid(k, a, indexing="ij"); return K.ravel(), A.ravel(), z
    def fit(self, vals, z):
        V = C.chebvander(z, self.deg); Vi = np.linalg.inv(V)
        Z = vals.reshape(len(z), len(z)); return Vi @ Z @ Vi.T
    def ev(self, coef, k, a):
        sh = k.shape; x, y = self.tr(k.ravel(), a.ravel()); out = C.chebval2d(x, y, coef); out = np.exp(out) if self.logs else out
        return out.reshape(sh)
def solve_cheb(deg, kb, ab, logs=False, tol=1e-12, maxit=500, nq=7, loose=None, beta=be):
    M = Cheb(deg, kb, ab, logs); K, A, z = M.grid(); y = np.exp(A) * K ** al
    kp = 0.3 * y; tol_ = loose if loose else tol
    vals = np.log(kp) if logs else kp; coef = M.fit(vals, z)
    t0 = time.time()
    for it in range(1, maxit + 1):
        pol = lambda kq, aq: M.ev(coef, kq, aq)
        res = euler_resid_factory(pol, K, A, nq, beta=beta)
        lo = np.full_like(K, kb[0]); hi = np.minimum(kb[1], y - 1e-9)
        new = scalar_solve(lambda kp_: -res(kp_), lo, hi)      # root of  1/c - E[...] : decreasing/increasing handled by sign
        nv = np.log(new) if logs else new; ncoef = M.fit(nv, z)
        d = np.abs(new - kp).max() / kss; kp = new; coef = ncoef
        if d < tol_: break
    return M, coef, it, time.time() - t0, d
# ---------- method A: grid + bilinear interpolation
def bilin(kg, ag, Z, kq, aq):
    kq = np.clip(kq, kg[0], kg[-1]); aq = np.clip(aq, ag[0], ag[-1])
    i = np.clip(np.searchsorted(kg, kq) - 1, 0, len(kg) - 2); j = np.clip(np.searchsorted(ag, aq) - 1, 0, len(ag) - 2)
    tk = (kq - kg[i]) / (kg[i + 1] - kg[i]); ta = (aq - ag[j]) / (ag[j + 1] - ag[j])
    return (1 - tk) * (1 - ta) * Z[i, j] + tk * (1 - ta) * Z[i + 1, j] + (1 - tk) * ta * Z[i, j + 1] + tk * ta * Z[i + 1, j + 1]
def solve_grid(nk, na, kb, ab, tol=1e-10, maxit=2000, nq=7, loose=None):
    kg = np.linspace(kb[0], kb[1], nk); ag = np.linspace(ab[0], ab[1], na)
    K, A = np.meshgrid(kg, ag, indexing="ij"); K = K.ravel(); A = A.ravel(); y = np.exp(A) * K ** al
    Z = (0.3 * y).reshape(nk, na); t0 = time.time(); tol_ = loose if loose else tol
    for it in range(1, maxit + 1):
        pol = lambda kq, aq: bilin(kg, ag, Z, kq, aq)
        res = euler_resid_factory(pol, K, A, nq)
        new = scalar_solve(lambda kp_: -res(kp_), np.full_like(K, kb[0]), np.minimum(kb[1], y - 1e-9))
        d = np.abs(new - Z.ravel()).max() / kss; Z = new.reshape(nk, na)
        if d < tol_: break
    return (kg, ag, Z), it, time.time() - t0, d
def ev_grid(S, k, a): kg, ag, Z = S; return bilin(kg, ag, Z, k, a)
def test_errors(pol, kr=(0.5, 2.2), ar=(-0.5, 0.5), n=61):
    k = np.linspace(kr[0], kr[1], n) * kss; a = np.linspace(ar[0], ar[1], n); K, A = np.meshgrid(k, a, indexing="ij")
    p = pol(K, A); e = exact(K, A); rel = np.abs(p / e - 1).max()
    # Euler error: c implied by the Euler equation with the computed policy, relative to c from the budget constraint
    x, w = gh(9); y = np.exp(A) * K ** al; c = y - p; Ap = np.exp(rho * A[..., None] + sig * x)
    kpp = pol(np.repeat(p[..., None], len(x), -1), rho * A[..., None] + sig * x); cp = Ap * p[..., None] ** al - kpp
    rhs = be * (w * al * Ap * p[..., None] ** (al - 1) / cp).sum(-1); ee = np.abs(1 - 1 / (rhs * c))
    return rel, np.log10(ee.max() + 1e-18)
def irf_error(pol, sz, T=41):
    """k path after a one-time shock lA_1 = sz (then decaying at rho, no further shocks) minus exact path, in % of kss (max over 40 quarters)"""
    k = kss; kp = [kss]; lA = sz
    for t in range(T - 1):
        k = float(pol(np.array([k]), np.array([lA]))[0]); kp.append(k); lA = rho * lA
    ex = [kss]; lA = sz
    for t in range(T - 1):
        ex.append(al * be * np.exp(lA) * ex[-1] ** al); lA *= rho
    return 100 * np.abs(np.array(kp) - np.array(ex))[1:41].max() / kss
if __name__ == "__main__":
    kb = (0.3 * kss, 3.2 * kss); ab = (-0.7, 0.7)
    for deg in (4, 6, 8, 10, 12):
        M, coef, it, tt, d = solve_cheb(deg, kb, ab); pol = lambda k, a: M.ev(coef, k, a)
        print("cheb levels deg", deg, "it", it, "time %.2f" % tt, "conv", d, test_errors(pol), [round(irf_error(pol, s), 4) for s in (.05, .2, .5)])
    M, coef, it, tt, d = solve_cheb(4, kb, ab, logs=True); pol = lambda k, a: M.ev(coef, k, a); print("cheb logs deg 4", it, test_errors(pol))
    for nk, na in ((20, 15), (50, 31), (100, 61)):
        S, it, tt, d = solve_grid(nk, na, kb, ab); pol = lambda k, a: ev_grid(S, k, a)
        print("grid", nk, na, "it", it, "time %.1f" % tt, "conv", d, test_errors(pol), [round(irf_error(pol, s), 4) for s in (.05, .2, .5)])
