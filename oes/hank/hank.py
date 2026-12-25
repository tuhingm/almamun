# Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
"""Designed and implemented by Dr Tuhin Al Mamun.
OES HANK Lab: a heterogeneous-agent New Keynesian model, solved in the sequence space.

    run({"parameters": {...}, "shocks": [{"name": "m", "size": 0.25, "rho": 0.6}], "horizon": 40}) -> dict

Households face uninsurable income risk and a borrowing limit. The steady state comes from the endogenous grid method and the
stationary distribution (Young 2010); the Jacobians of consumption from the fake-news algorithm of Auclert, Bardoczy, Rognlie and
Straub (2021); the aggregate paths from one linear system for output, inflation and the real wage over T quarters.
The same economy with a representative household (RANK), or with savers and hand-to-mouth households (TANK), is solved next to it.
GDP is 1 in the steady state, one period is a quarter. tools/test_hank.py compares everything with the authors' package sequence-jacobian."""
import json
import math

import numpy as np
from scipy import linalg, optimize

T = 300                                                  # length of the sequence space, quarters
P0 = dict(r=2.0, debt=60.0, gov=20.0, transfers=5.0, sigma=1.0, nu=1.0, rho_e=0.966, sd_e=0.5, n_e=7, n_a=200, a_min=0.0, htm=0.0, mpc=None,
          price="flexible", kappa_p=0.1, wage="sticky", kappa_w=0.03, profits="labor",
          rule="taylor", phi_pi=1.5, phi_y=0.0, rho_i=0.0, bonds="nominal", phi_b=0.1, now=0.0, tax="income")
SHOCKS = {"m": "Monetary policy", "g": "Government purchases", "tr": "Transfers to households", "a": "Productivity", "b": "Patience (less demand)", "up": "Price markup", "uw": "Wage markup"}


class HankError(Exception):
    """A message for the user."""


# ------------------------------------------------------------------ the household
def income(rho, sd, n):
    """Rouwenhorst chain for log productivity with this autocorrelation and cross-section standard deviation; the mean level is 1."""
    p = (1 + rho) / 2; M = np.array([[p, 1 - p], [1 - p, p]])
    for k in range(3, n + 1):
        A = np.zeros((k, k)); A[:-1, :-1] += p * M; A[:-1, 1:] += (1 - p) * M; A[1:, :-1] += (1 - p) * M; A[1:, 1:] += p * M; A[1:-1] /= 2; M = A
    pi = np.array([math.comb(n - 1, k) for k in range(n)]) / 2.0 ** (n - 1)
    s = np.linspace(-1, 1, n); s = s * sd / math.sqrt(pi @ s ** 2) if n > 1 else s * 0; e = np.exp(s)
    return e / (pi @ e), pi, M


class Household:
    """The savings problem: a' + c = (1 + r) a + Z e + Tr, a' >= a_min."""

    def __init__(self, p, r, Z, Tr):
        self.sigma, self.r, self.Z, self.Tr = p["sigma"], r, Z, Tr
        self.e, self.pi, self.M = income(p["rho_e"], p["sd_e"], int(p["n_e"])); target = 4 * p["debt"] / 100; self.target = target
        top = max(60.0, 30 * target); x = np.linspace(0, math.log1p(math.log1p(top - p["a_min"])), int(p["n_a"])); self.a = p["a_min"] + np.expm1(np.expm1(x))
        if (Z * self.e.min() + Tr) + r * p["a_min"] <= 0:
            raise HankError("Households with the lowest income cannot pay the interest at the borrowing limit. Raise the limit or the transfers.")

    def step(self, Va, r, Z, Tr, beta):
        """One period back: Va is the marginal value of savings next period. Returns the new marginal value, savings and consumption."""
        W = beta * (self.M @ Va); c = W ** (-1 / self.sigma); a = self.a; cash = (1 + r) * a[None, :] + (Z * self.e + Tr)[:, None]
        s = np.array([np.interp(cash[k], c[k] + a, a) for k in range(len(self.e))]); s = np.maximum(s, a[0]); c = cash - s
        return (1 + r) * c ** (-self.sigma), s, c

    def policy(self, beta, Va=None):
        if Va is None:
            Va = (1 + self.r) * (0.2 * ((1 + self.r) * self.a[None, :] + (self.Z * self.e + self.Tr)[:, None])) ** (-self.sigma)
        s0 = None
        for it in range(20000):
            Va, s, c = self.step(Va, self.r, self.Z, self.Tr, beta)
            if it % 10 == 9:
                if s0 is not None and np.max(np.abs(s - s0)) < 1e-10 * max(1.0, self.a[-1] / 100):
                    return Va, s, c
                s0 = s
        raise HankError("The savings decision did not converge. The interest rate may be too close to the discount rate.")

    def lottery(self, s):
        i = np.clip(np.searchsorted(self.a, s, side="right") - 1, 0, len(self.a) - 2); w = (self.a[i + 1] - s) / (self.a[i + 1] - self.a[i])
        return i, np.clip(w, 0, 1)

    def forward(self, D, i, w):
        n = len(self.a); k = (np.arange(len(self.e))[:, None] * n + i).ravel()
        return self.M.T @ np.bincount(np.concatenate([k, k + 1]), np.concatenate([(D * w).ravel(), (D * (1 - w)).ravel()]), len(self.e) * n).reshape(len(self.e), n)

    def back(self, X, i, w):
        """Expected value next period of X, for the states of this period."""
        Y = self.M @ X; k = np.arange(len(self.e))[:, None]
        return w * Y[k, i] + (1 - w) * Y[k, i + 1]

    def stationary(self, s, D=None):
        i, w = self.lottery(s); D = D if D is not None else np.repeat(self.pi[:, None], len(self.a), 1) / len(self.a)
        for it in range(200000):
            N = self.forward(D, i, w)
            if it % 25 == 24 and np.max(np.abs(N - D)) < 1e-13:
                return N
            D = N
        return D

    def solve(self):
        """The discount factor at which households hold the public debt."""
        keep = {}

        def gap(b):
            Va, s, c = self.policy(b, keep.get("Va")); D = self.stationary(s, keep.get("D")); keep.update(Va=Va, D=D, s=s, c=c, b=b)
            return float(np.sum(D * s)) - self.target
        hi = 1 / (1 + self.r) - 1e-7; b, lo = hi - 0.002, None
        g = gap(b)
        while g > 0:
            hi, b = b, b - 2 * (hi - b) - 0.002; g = gap(b)
            if b < 0.3:
                raise HankError("No discount factor makes households hold so few assets. Raise public debt or lower income risk.")
        lo = b; up = hi; f = gap(up - (up - lo) * 1e-3)
        if f < 0:
            raise HankError("Households do not want to hold this much public debt at this interest rate. Lower the debt or raise the interest rate or income risk.")
        self.beta = optimize.brentq(gap, lo, up - (up - lo) * 1e-3, xtol=1e-13, rtol=1e-14); gap(self.beta)
        self.Va, self.s, self.c, self.D = keep["Va"], keep["s"], keep["c"], keep["D"]
        return self

    def jacobians(self):
        """d C(t) / d x(s) for x = interest rate, income, transfers, patience (relative): the fake-news algorithm."""
        i, w = self.lottery(self.s); n = len(self.a); width = self.a[i + 1] - self.a[i]; row = np.arange(len(self.e))[:, None] * n
        E = np.empty((T - 1, len(self.e) * n)); X = self.c.copy()
        for t in range(T - 1):
            E[t] = X.ravel(); X = self.back(X, i, w)
        base, h, out = (self.r, self.Z, self.Tr, self.beta), 1e-4, {}
        for k, name in enumerate(("r", "Z", "Tr", "b")):
            Y, dD = np.zeros(T), np.empty((len(self.e) * n, T)); up, dn = list(base), list(base); d = h * (self.beta if name == "b" else 1.0); up[k] += d; dn[k] -= d; U = V = self.Va
            for s in range(T):
                U, su, cu = self.step(U, *(up if s == 0 else base)); V, sv, cv = self.step(V, *(dn if s == 0 else base))
                dc, ds = (cu - cv) / (2 * h), (su - sv) / (2 * h); Y[s] = np.sum(self.D * dc); m = (self.D * ds / width).ravel(); q = (row + i).ravel()      # mass that moves to the next point of the grid
                dD[:, s] = (self.M.T @ np.bincount(np.concatenate([q, q + 1]), np.concatenate([-m, m]), len(self.e) * n).reshape(len(self.e), n)).ravel()
            J = np.vstack([Y, E @ dD])
            for t in range(1, T):
                J[t, 1:] += J[t - 1, :-1]
            out[name] = J
        return out

    def impact(self, r, Z, Tr, b, groups=5):
        """Consumption in the first quarter by wealth group, percent, when households learn these paths (levels)."""
        Va = self.Va
        for t in range(len(r) - 1, -1, -1):
            Va, s, c = self.step(Va, r[t], Z[t], Tr[t], self.beta * (1 + b[t]))
        return self.by_wealth(c, groups) / self.by_wealth(self.c, groups) - 1

    def by_wealth(self, X, groups=5):
        """Means of X over equal groups of households, ordered by wealth."""
        m, x = self.D.sum(0), (self.D * X).sum(0); F, G = np.r_[0, np.cumsum(m)], np.r_[0, np.cumsum(x)]; g = np.interp(np.linspace(0, 1, groups + 1), F / F[-1], G)
        return np.diff(g) * groups


def saver(r, beta_r, A, sigma, C):
    """Jacobians of the consumption C of a household without risk that owns A, in closed form up to the horizon and constant after it."""
    q = 1 / (1 + r); w = q ** np.arange(T); w[-1] = q ** (T - 1) / (1 - q)                # present value; after the horizon consumption stays
    U = np.triu(np.ones((T, T)), 1)                                                        # c(t) = c(T-1) - sum of later rates / sigma
    out = {"Z": np.outer(np.ones(T), q ** np.arange(T)) / w.sum()}; out["Tr"] = out["Z"]
    R = -C / sigma * q * U; out["r"] = R + np.outer(np.ones(T), (A * q ** np.arange(T) - w @ R) / w.sum())
    B = -C / sigma * np.triu(np.ones((T, T))); B[:, -1] = 0; out["b"] = B - np.outer(np.ones(T), w @ B / w.sum())
    return out


# ------------------------------------------------------------------ the aggregate economy: linear in y and w (or pi) over T quarters
class Lin:
    """A path that is linear in the unknown paths and in the shocks."""

    def __init__(self, U, K):
        self.U, self.K = U, K

    def __add__(self, o):
        return Lin([a + b for a, b in zip(self.U, o.U)], self.K + o.K)

    def __sub__(self, o):
        return self + o * -1.0

    def __mul__(self, k):
        return Lin([a * k for a in self.U], self.K * k)
    __rmul__ = __mul__

    def map(self, A):
        return Lin([A @ a for a in self.U], A @ self.K)

    def lead(self):
        return self.shift(1)

    def lag(self):
        return self.shift(-1)

    def shift(self, k):
        f = lambda a: np.vstack([a[1:], np.zeros((1, a.shape[1]))]) if k > 0 else np.vstack([np.zeros((1, a.shape[1])), a[:-1]])
        return Lin([f(a) for a in self.U], f(self.K))


def economy(p, ss, J, shocks, n=T):
    """Solves the linear system. J: Jacobians of consumption; shocks: name -> path. Returns the paths of all aggregates (deviations, GDP = 1)."""
    I, O, k = np.eye(n), np.zeros((n, n)), len(shocks); r = ss["r"]; fwd = 1 / (1 + r)
    y, v = (Lin([I if j == q else O for q in range(2)], np.zeros((n, k))) for j in range(2))                          # v: the wage, or inflation when prices are flexible

    def path(name):
        K = np.zeros((n, k))
        for j, (s, x) in enumerate(shocks):
            if s == name:
                K[:, j] = x[:n]
        return Lin([O, O], K)
    a, g, tr, b, m, up, uw = (path(s) for s in ("a", "g", "tr", "b", "m", "up", "uw")); lab = y - a; J = {q: x[:n, :n] for q, x in J.items()}
    if p["price"] == "flexible":
        w, pi = a - up, v
    else:                                                                                     # pi(t) = kappa (w - a + up) + pi(t+1) / (1 + r), solved forward
        w = v; pi = (w - a + up).map(p["kappa_p"] * np.triu(fwd ** np.maximum(np.arange(n)[None, :] - np.arange(n)[:, None], 0)))
    if p["rule"] == "taylor":
        i = ((pi * p["phi_pi"] + y * p["phi_y"]) * (1 - p["rho_i"]) + m); i = i.map(linalg.toeplitz(p["rho_i"] ** np.arange(n), np.zeros(n))) if p["rho_i"] else i
    else:
        i = pi.lead() * (1 + r) + m                                                           # the central bank sets the real interest rate
    rate = i.lag() - pi * (1 + r) if p["bonds"] == "nominal" else (i - pi.lead() * (1 + r)).lag()
    # the government: debt(t) = (1 + r) debt(t-1) + B r(t) + g + tr - tax; tax = phi_b debt(t-1) + the share paid now
    need = rate * ss["B"] + (g + tr) * (1 - p["now"]); debt = need.map(linalg.toeplitz((1 + r - p["phi_b"]) ** np.arange(n), np.zeros(n))); tax = debt.lag() * p["phi_b"] + (g + tr) * p["now"]
    pay = w + lab if p["profits"] == "equal" else y; Z = pay - tax if p["tax"] == "income" else pay; Tr = tr + (y - pay) if p["profits"] == "equal" else tr
    Tr = Tr - tax if p["tax"] == "lump" else Tr
    C = rate.map(J["r"]) + Z.map(J["Z"]) + Tr.map(J["Tr"]) + b.map(J["b"])
    keep = (tax - y * ss["tau"]) * (1 / (1 - ss["tau"])) if p["tax"] == "income" else tax * 0.0                  # the change of the tax rate, relative to what is left
    wedge = lab * p["nu"] + C * (p["sigma"] / ss["C"]) - w + keep + uw; wpi = pi + w - w.lag()
    wage = wedge if p["wage"] == "flexible" else wpi - wedge * p["kappa_w"] - wpi.lead() * fwd
    if p["price"] == "flexible" and p["wage"] == "flexible" and p["rule"] != "taylor":
        raise HankError("With flexible prices and wages the central bank cannot set the real interest rate. Choose the Taylor rule, or sticky wages.")
    eqs = [y - C - g, wage]; M = np.block([q.U for q in eqs]); K = -np.vstack([q.K for q in eqs])
    try:
        U = np.linalg.solve(M, K)
    except np.linalg.LinAlgError:
        raise HankError("The model has no unique solution with these policy rules.")
    U = [U[:n], U[n:]]; get = lambda x: sum(A @ u for A, u in zip(x.U, U)) + x.K
    names = dict(y=y, c=C, g=g, n=lab, pi=pi, i=i, r=(i - pi.lead() * (1 + r)), w=w, debt=debt, tax=tax, wpi=wpi, rate=rate, Z=Z, Tr=Tr, b=b, tr=tr)
    return {q: get(x) for q, x in names.items()}


OMEGA = np.r_[0.0, np.geomspace(1e-4, math.pi, 600)]                                       # half of the unit circle; the other half is its mirror image
Z_ = np.exp(1j * OMEGA)


def symbols(J):
    """Far from the start a Jacobian repeats along its diagonals; this is the generating function of the repeating column on the unit circle."""
    s = T // 2; E = Z_[:, None] ** (np.arange(T) - s)
    return {**{k: E @ v[:, s] for k, v in J.items()}, "extra": 1}


def winding(p, ss, sym):
    """Winding number of the determinant of the system on the unit circle: 0 for exactly one stable solution, below 0 for many, above 0 for none
    (Auclert, Rognlie and Straub 2023). The goods market is used instead of the asset market, which adds one root inside the circle for households with assets."""
    z, r = Z_, ss["r"]; f = np.conj(z); fwd = 1 / (1 + r); one, no = np.ones_like(z), np.zeros_like(z); y, pi, w = np.array([one, no, no]), np.array([no, one, no]), np.array([no, no, one])
    i = (pi * p["phi_pi"] + y * p["phi_y"]) * (1 - p["rho_i"]) / (1 - p["rho_i"] * z) if p["rule"] == "taylor" else pi * f * (1 + r)
    rate = i * z - pi * (1 + r) if p["bonds"] == "nominal" else (i - pi * f * (1 + r)) * z
    debt = rate * ss["B"] / (1 - (1 + r - p["phi_b"]) * z); tax = debt * z * p["phi_b"]; pay = w + y if p["profits"] == "equal" else y; Z = pay - tax if p["tax"] == "income" else pay
    Tr = (y - pay if p["profits"] == "equal" else y * 0) - (tax if p["tax"] == "lump" else 0); C = rate * sym["r"] + Z * sym["Z"] + Tr * sym["Tr"]
    price = w if p["price"] == "flexible" else pi - w * p["kappa_p"] - pi * f * fwd; keep = (tax - y * ss["tau"]) / (1 - ss["tau"]) if p["tax"] == "income" else y * 0
    wedge = y * p["nu"] + C * (p["sigma"] / ss["C"]) - w + keep; wpi = pi + w * (1 - z); wage = wedge if p["wage"] == "flexible" else wpi - wedge * p["kappa_w"] - wpi * f * fwd
    d = np.linalg.det(np.array([y - C, price, wage]).transpose(2, 0, 1)); turn = np.angle(d[1:] / d[:-1])
    return int(round(float(turn.sum()) / math.pi)) - sym["extra"] if np.all(np.isfinite(d)) and np.all(np.abs(d) > 0) else 0


def symbols_saver(p, ss, lam):
    """The same for the RANK economy (lam = 0) and the TANK economy."""
    f = np.conj(Z_); g = lam + 0 * f
    return {"r": -(ss["C"] - lam * (ss["C"] - ss["r"] * ss["B"])) / (p["sigma"] * (1 + ss["r"])) * f / (1 - 0.99999 * f), "Z": g, "Tr": g, "extra": 0}


def smallest_reaction(p, ss, sym):
    """The smallest reaction of the interest rate to inflation with exactly one stable solution."""
    ok = lambda x: winding({**p, "phi_pi": x}, ss, sym) == 0
    if p["rule"] != "taylor" or ok(0.0) or not ok(20.0):
        return 0.0 if p["rule"] == "taylor" and ok(0.0) else None
    lo, hi = 0.0, 20.0
    for _ in range(14):
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if ok(mid) else (mid, hi)
    return hi


SS = {}


def prepare(p):
    """Steady state and Jacobians; kept for the next call when only policy or price setting changes."""
    key = json.dumps([p[k] for k in ("r", "debt", "gov", "transfers", "sigma", "rho_e", "sd_e", "n_e", "n_a", "a_min", "htm", "mpc", "tax")])
    if key in SS:
        return SS[key]
    r = p["r"] / 400; B, G, Tr = 4 * p["debt"] / 100, p["gov"] / 100, p["transfers"] / 100; tax = G + Tr + r * B; Z, L = (1 - tax, Tr) if p["tax"] == "income" else (1.0, Tr - tax)
    if Z <= 0.05 or 1 - G <= 0.05:
        raise HankError("Taxes take almost all income. Lower government purchases, transfers or debt.")
    if p["debt"] <= 0:
        raise HankError("Households need some assets to save in: choose public debt above zero.")
    ss = dict(r=r, B=B, G=G, Tr=Tr, tax=tax, tau=tax, C=1 - G); lam = p["htm"] / 100
    for _ in range(2 if p["mpc"] else 1):                                                    # hand-to-mouth households: a share given by the user, or the one that gives the average propensity to consume
        q = {**p, "debt": p["debt"] / (1 - lam)}; H = Household(q, r, Z, L).solve(); J = H.jacobians(); m0 = J["Tr"][0, 0]
        if not p["mpc"]:
            break
        new = (p["mpc"] / 100 - m0) / (1 - m0)
        if new < 0:
            raise HankError(f"The average marginal propensity to consume is already {100 * m0:.0f}% a quarter without hand-to-mouth households. Choose a higher target, or more public debt (assets lower it).")
        if abs(new - lam) < 1e-4:
            break
        for _ in range(30):
            lam = new; H = Household({**p, "debt": p["debt"] / (1 - lam)}, r, Z, L).solve(); J = H.jacobians(); m0 = J["Tr"][0, 0]; new = max(0.0, (p["mpc"] / 100 - m0) / (1 - m0))
            if abs(new - lam) < 1e-4:
                break
        break
    I = np.eye(T); full = {"r": (1 - lam) * J["r"], "Z": (1 - lam) * J["Z"] + lam * I, "Tr": (1 - lam) * J["Tr"] + lam * I, "b": (1 - lam) * J["b"]}
    ss.update(H=H, J=full, lam=lam); SS.clear(); SS[key] = ss
    return ss


def describe(p, ss):
    """The steady state in numbers."""
    H, lam = ss["H"], ss["lam"]; m, a = H.D.sum(0) * (1 - lam), H.a; m = m.copy(); share = m[0] + lam
    M, W = np.r_[lam, m], np.r_[0.0, m * a]; o = np.argsort(np.r_[0.0, a], kind="stable"); M, W = M[o], W[o]; F, S = np.r_[0, np.cumsum(M)], np.r_[0, np.cumsum(W)] / max(W.sum(), 1e-300)
    gini = 1 - float(np.sum(np.diff(F) * (S[1:] + S[:-1]))); top = lambda x: 1 - float(np.interp(1 - x, F, S)); J = ss["J"]["Tr"]; pct = np.linspace(0, 1, 101)
    dc = np.gradient(H.c, H.a, axis=1) / (1 + H.r); dc[:, 0] = (H.c[:, 1] - H.c[:, 0]) / (H.a[1] - H.a[0]) / (1 + H.r); by = H.by_wealth(np.minimum(dc, 1.0), 10)
    return {"beta": H.beta ** 4, "beta_quarter": H.beta, "rate": 400 * ss["r"], "consumption": 100 * ss["C"], "tax": 100 * ss["tax"], "assets": 100 * float(np.sum(H.D * H.s)) * (1 - lam) / 4, "htm": 100 * lam,
            "limit": 100 * share, "mpc": 100 * J[0, 0], "mpc_year": 100 * float(J[:4, 0].sum()), "gini": gini, "top10": 100 * top(0.1), "top1": 100 * top(0.01), "bottom50": 100 * float(np.interp(0.5, F, S)),
            "impc": [float(v) for v in 100 * J[:21, 0]], "impc_income": [[float(v) for v in 100 * ss["J"]["Z"][:25, s]] for s in (0, 4, 8, 16)], "lorenz": [float(v) for v in np.interp(pct, F, S)], "mpc_by_wealth": [float(v) for v in 100 * by], "top_mass": float(H.D[:, -1].sum())}


def shock_path(s):
    name, size, rho = s["name"], float(s["size"]), float(s.get("rho", 0.8))
    if name not in SHOCKS:
        raise HankError(f"Unknown shock: {name}.")
    if not 0 <= rho < 0.999:
        raise HankError("The persistence of a shock must lie between 0 and 0.99.")
    return name, size * (0.0025 if name == "m" else 0.01) * rho ** np.arange(T)


def compare(p, ss, what):
    """Jacobians of the RANK or TANK economy with the same aggregates."""
    lam = 0.0 if what == "rank" else min(0.95, ss["J"]["Tr"][0, 0]); r = ss["r"]; S = saver(r, None, ss["B"] / (1 - lam), p["sigma"], (ss["C"] - lam * (ss["C"] - r * ss["B"])) / (1 - lam)); I = np.eye(T)
    return {"r": (1 - lam) * S["r"], "Z": (1 - lam) * S["Z"] + lam * I, "Tr": (1 - lam) * S["Tr"] + lam * I, "b": (1 - lam) * S["b"]}, lam


UNIT = dict(y=100, c=100, g=100, n=100, pi=400, i=400, r=400, w=100, debt=25, tax=100, wpi=400, Z=100, Tr=100)


def run(q):
    p = {**P0, **{k: v for k, v in (q.get("parameters") or {}).items() if v is not None or k == "mpc"}}; H_ = int(q.get("horizon") or 40)
    for k, lo, hi, what in (("sigma", 0.1, 20, "The curvature of utility"), ("nu", 0, 20, "The inverse Frisch elasticity"), ("sd_e", 0.01, 2, "Income risk"), ("rho_e", 0, 0.999, "The persistence of income"), ("r", 0.05, 12, "The interest rate"),
                            ("phi_b", 0, 1.5, "The reaction of taxes to debt"), ("now", 0, 1, "The share of spending paid with taxes at once"), ("rho_i", 0, 0.99, "Interest-rate smoothing"), ("kappa_p", 1e-6, 100, "The slope of the price Phillips curve"), ("kappa_w", 1e-6, 100, "The slope of the wage Phillips curve"), ("htm", 0, 90, "The share of hand-to-mouth households")):
        if not isinstance(p[k], (int, float)) or not lo <= p[k] <= hi:
            raise HankError(f"{what} must lie between {lo:g} and {hi:g}.")
    if p["phi_b"] <= p["r"] / 400:
        raise HankError(f"Public debt explodes: taxes must react to debt by more than the interest rate ({p['r'] / 400:.4f} a quarter).")
    ss = prepare(p); shocks = [shock_path(s) for s in q.get("shocks") or []]; out = {"ok": True, "steady_state": describe(p, ss), "parameters": {k: v for k, v in p.items()}, "notes": [], "shocks": []}
    if not shocks:
        return out
    sym = symbols(ss["J"]); many, least = winding(p, ss, sym), smallest_reaction(p, ss, sym); out["steady_state"]["least_phi_pi"] = least
    if many:
        raise HankError(("With these policy rules the model has many stable solutions." if many < 0 else "With these policy rules the model has no stable solution.") + (f" Let the interest rate react to inflation by more than {least:.3f}." if many < 0 and least else ""))
    models = {"hank": ss["J"]}
    if q.get("compare", True):
        models["rank"], _ = compare(p, ss, "rank"); models["tank"], lam = compare(p, ss, "tank"); out["steady_state"]["tank_share"] = 100 * lam
    sol = {k: economy(p, ss, J, shocks) for k, J in models.items()}; test = economy(p, ss, ss["J"], shocks, 220); big = max(np.max(np.abs(sol["hank"]["y"][:60])), 1e-12)
    if not np.all(np.isfinite(sol["hank"]["y"])) or np.max(np.abs(sol["hank"]["y"][:60] - test["y"][:60])) > 0.02 * big or big > 5:
        out["notes"].append("The paths depend on the length of the simulation: the economy returns to its steady state very slowly with these values. Let the interest rate react more to inflation, or taxes more to debt.")
    H, J, lam = ss["H"], ss["J"], ss["lam"]
    for j, (name, x) in enumerate(shocks):
        s = {k: v[:, j] for k, v in sol["hank"].items()}; irf = {k: {m: [float(v) for v in UNIT[k] * z[k][:H_ + 1, j]] for m, z in sol.items()} for k in UNIT}
        parts = {"Real interest rate": J["r"] @ s["rate"], "Income after tax": J["Z"] @ s["Z"], "Transfers": J["Tr"] @ s["Tr"], "Patience": J["b"] @ s["b"]}
        d = {"name": name, "label": SHOCKS[name], "size": q["shocks"][j]["size"], "rho": q["shocks"][j].get("rho", 0.8), "irf": irf, "decomposition": {k: [float(v) for v in 100 * z[:H_ + 1]] for k, z in parts.items() if np.max(np.abs(z)) > 1e-12}}
        level = lambda base, z: base + z; sc = min(1.0, 0.1 / max(np.max(np.abs(s["Z"])), np.max(np.abs(s["rate"])) * 5, 1e-12)) * 0.1                                        # a small step keeps the response linear, as the aggregates
        d["by_wealth"] = [float(v) for v in 100 / sc * H.impact(level(H.r, sc * s["rate"]), level(H.Z, sc * s["Z"]), level(H.Tr, sc * s["Tr"]), sc * s["b"])]
        if name in ("g", "tr"):
            disc = (1 + ss["r"]) ** -np.arange(T); d["multiplier"] = {m: {"impact": float(z["y"][0, j] / x[0]), "year": float(z["y"][:4, j].sum() / x[:4].sum()), "total": float(disc @ z["y"][:, j] / (disc @ x))} for m, z in sol.items()}
        d["check"] = float(np.max(np.abs(s["y"] - s["c"] - s["g"]))); out["shocks"].append(d)
    if out["steady_state"]["top_mass"] > 1e-5:
        out["notes"].append("Some households are at the end of the asset grid. The wealth of the richest is cut off.")
    return out


def run_json(text):
    clean = lambda x: {k: clean(v) for k, v in x.items()} if isinstance(x, dict) else [clean(v) for v in x] if isinstance(x, (list, tuple)) else (None if not math.isfinite(x) else float(x)) if isinstance(x, (float, np.floating)) else x
    try:
        return json.dumps(clean(run(json.loads(text))))
    except HankError as e:
        return json.dumps({"ok": False, "error": str(e)})
    except (np.linalg.LinAlgError, ValueError, OverflowError, ZeroDivisionError, FloatingPointError):
        return json.dumps({"ok": False, "error": "The solution did not converge with these values. Go back to the standard values and change one at a time."})


if __name__ == "__main__":                                 # python hank.py: a monetary shock of 25 basis points
    z = run({"shocks": [{"name": "m", "size": 1.0, "rho": 0.6}]}); print(json.dumps(z["steady_state"], indent=1)[:900]); print([round(v, 3) for v in z["shocks"][0]["irf"]["y"]["hank"][:8]])
