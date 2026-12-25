# Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
"""OES DSGE solver, second part: what a Dynare file can ask for beyond a first-order solution.

    solve(model, text) -> the dict of solver.stochastic plus "simulation", "estimation", "policy" or "second_order"

solver.py reads the file and calls this module only when the file needs it. S is the solver module itself.
tools/test_dsge_methods.py compares every method here with Dynare 6 on GNU Octave."""
import math
import re

import numpy as np
from scipy import linalg, sparse
from scipy.sparse import linalg as splinalg

S = None            # set by solver.solve


def solve(m, text):
    if m.ramsey is not None and any(k in m.later for k in ("occbin_solver", "osr", "discretionary_policy")):
        raise S.NeedsDynare("Optimal policy (ramsey_model) together with OccBin, osr or discretionary_policy needs full Dynare.")
    if m.ramsey is not None and any(k in m.later for k in ("simul", "perfect_foresight_setup", "perfect_foresight_solver")):
        planner_equations(m)
    if any(k in m.later for k in ("simul", "perfect_foresight_setup", "perfect_foresight_solver")):
        return perfect_foresight(m)
    if "occbin_solver" in m.later:
        return occbin(m)
    if "conditional_forecast" in m.later:
        return from_steady_state(m)
    if "osr" in m.later:
        return simple_rule(m)
    if "discretionary_policy" in m.later:
        return discretion(m)
    if "endval" in m.later:
        m.notes.append("The endval block has no effect without perfect_foresight_setup and perfect_foresight_solver.")
    return S.stochastic(m)


def value(m, text, line=0):
    return m.number(str(text), line, getattr(m, "par_extra", {}))


def basics(m, z):
    """The parts of a result that every method shows."""
    return {"ok": True, "solver": "browser", "notes": list(m.notes), "steady_state": [{"name": v, "value": S._n(z[i])} for i, v in enumerate(m.endo)],
            "parameters": [{"name": k, "value": S._n(v)} for k, v in m.par.items()], "shocks": list(m.exo), "irfs": []}


def with_stochastic(m, res):
    """A file that also asks for stoch_simul gets both results."""
    if m.sim is None:
        return res
    both = S.stochastic(m)
    both["simulation"] = res["simulation"]; both["notes"] = res["notes"] + [n for n in both["notes"] if n not in res["notes"]]; both["log"] = res["log"] + "\n\n" + both["log"]
    return both


# ------------------------------------------------------------------ the equations for many periods at once
def _vlog(a):
    a = np.asarray(a, dtype=complex)
    return np.log(np.where(a.real > 0, a, np.nan))


def _vpow(a, b):
    a, b = np.asarray(a, dtype=complex), np.asarray(b, dtype=complex)
    if b.ndim == 0 and b.imag == 0 and b.real == int(b.real) and abs(b.real) <= 100:
        return a ** int(b.real)
    return np.where(a == 0, np.where(b.real > 0, 0, np.nan), np.exp(b * _vlog(np.where(a == 0, 1, a))))


def vector_function(m):
    """The residuals of all equations; every argument may be an array over time."""
    c = lambda f: (lambda a: f(np.asarray(a, dtype=complex)))
    log = _vlog
    env = {"exp": c(np.exp), "log": log, "ln": log, "log10": lambda a: log(a) / math.log(10), "log2": lambda a: log(a) / math.log(2), "sqrt": lambda a: _vpow(a, 0.5), "cbrt": lambda a: _vpow(a, 1 / 3),
           "abs": lambda a: np.where(np.real(a) >= 0, a, -np.asarray(a)), "sign": lambda a: np.sign(np.real(a)) + 0j,
           **{k: c(getattr(np, v)) for k, v in dict(sin="sin", cos="cos", tan="tan", asin="arcsin", acos="arccos", atan="arctan", sinh="sinh", cosh="cosh", tanh="tanh", asinh="arcsinh", acosh="arccosh", atanh="arctanh").items()},
           "max": lambda a, b: np.where(np.real(a) >= np.real(b), a, b), "min": lambda a, b: np.where(np.real(a) <= np.real(b), a, b),
           "normcdf": lambda x, mu=0, s=1: S._ndtr(np.asarray((x - mu) / s, dtype=complex)), "normpdf": lambda x, mu=0, s=1: np.exp(-((x - mu) / s) ** 2 / 2) / (s * math.sqrt(2 * math.pi)), "erf": c(S._erf)}
    env = {"_f_" + k: v for k, v in env.items()}
    env.update(_pow=_vpow, complex=complex, __builtins__={})
    exec(compile("def f(l,y,f,e,p,s):\n return [" + ",".join(m.codes) + "]", "<model>", "exec"), env)          # codes are written by solver.Expr only
    f = env["f"]
    return lambda l, y, x, e, p, s, size: np.array([np.broadcast_to(v, (size,)) for v in f(l, y, x, e, p, s)])


# ------------------------------------------------------------------ perfect foresight
class Path:
    """Solves the equations for all periods together by Newton steps (sparse LU), with the first and last period given."""

    def __init__(self, m, terminal):
        self.m, self.f, self.p, self.s = m, vector_function(m), [complex(v) for v in m.par.values()], [complex(v) for v in terminal]
        self.n = len(m.names)
        self.g = {k: m.groups(k, self.n) for k in "lyf"}

    def args(self, Y, X):
        c = lambda A: [A[:, j].astype(complex) for j in range(A.shape[1])]
        return c(Y[:-2]), c(Y[1:-1]), c(Y[2:]), c(X)

    def residual(self, Y, X):
        with np.errstate(all="ignore"):
            return np.real(self.f(*self.args(Y, X), self.p, self.s, len(X)))          # equations x periods

    def jacobian(self, Y, X):
        T, n, rows, cols, vals = len(X), self.n, [], [], []
        base = dict(zip("lyfe", self.args(Y, X)))
        t = np.arange(T)
        for k, shift in (("l", -1), ("y", 0), ("f", 1)):
            for g in self.g[k]:
                a = {q: list(v) for q, v in base.items()}
                for j, _ in g:
                    a[k][j] = a[k][j] + 1e-20j
                with np.errstate(all="ignore"):
                    d = self.f(a["l"], a["y"], a["f"], a["e"], self.p, self.s, T).imag / 1e-20
                ok = (t + shift >= 0) & (t + shift < T)
                for j, rr in g:
                    for r in rr:
                        rows.append(t[ok] * n + r); cols.append((t[ok] + shift) * n + j); vals.append(d[r][ok])
        return sparse.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(T * n, T * n))

    def newton(self, Y, X, most=60, tol=1e-9, whole=False):
        """The path, or None when the steps do not converge."""
        R = self.residual(Y, X)
        if not np.all(np.isfinite(R)):
            return None
        for _ in range(most):
            big = np.max(np.abs(R))
            if big < tol:
                return Y
            J = self.jacobian(Y, X)
            if not np.all(np.isfinite(J.data)):
                return None
            try:
                d = splinalg.splu(J).solve(-R.T.reshape(-1)).reshape(-1, self.n)
                if not np.all(np.isfinite(d)):
                    raise RuntimeError
            except RuntimeError:                               # a variable that no equation determines in some period: the smallest step (Levenberg-Marquardt)
                try:
                    N = (J.T @ J).tocsc(); size = N.diagonal().max()
                    d = splinalg.splu(N + 1e-10 * size * sparse.identity(N.shape[0], format="csc")).solve(-(J.T @ R.T.reshape(-1))).reshape(-1, self.n)
                except RuntimeError:
                    return None
            if not np.all(np.isfinite(d)):
                return None
            t, old = 1.0, np.sum(R * R)
            while True:
                Z = Y.copy(); Z[1:-1] += t * d
                R2 = self.residual(Z, X)
                if np.all(np.isfinite(R2)) and (whole or np.sum(R2 * R2) < old or np.max(np.abs(R2)) < tol):
                    break
                t /= 2
                if t < 1e-6:
                    return Y if big < 1e-7 else None              # rounding is all that is left
            Y, R = Z, R2
        return Y if np.max(np.abs(R)) < 1e-7 else None

    def solve(self, first, last, X, rest):
        """first and last: states before and after the simulation. rest: the shocks at the terminal steady state."""
        T = len(X)

        def start(a):
            Y = np.repeat(last[None, :], T + 2, axis=0); Y[0] = last + a * (first - last)
            return Y
        Y = self.newton(start(1.0), X)
        if Y is None and any(c.startswith(("_f_min(", "_f_max(")) for c in self.m.codes):
            Y = self.newton(start(1.0), X, whole=True)                                 # a bound can switch on and off between two steps
        if Y is not None:
            return Y, 1
        at, step, Y, runs = 0.0, 0.25, start(0.0), 0           # homotopy: the shocks and the starting point come in step by step
        while at < 1 and step > 1e-3:
            to = min(1.0, at + step); Z = Y.copy(); Z[0] = last + to * (first - last); runs += 1
            Z = self.newton(Z, rest + to * (X - rest), 25)
            if Z is None:
                step /= 2
            else:
                Y, at, step = Z, to, step * 1.5
        if at < 1:
            raise S.ModError(f"The simulation did not converge. It can be solved for {100 * at:.0f}% of the shocks and of the distance between the starting point and the steady state. Use smaller shocks, more periods, or check the steady state.")
        return Y, runs


def perfect_foresight(m):
    later, ln = m.later, 0
    setup = {}
    for k in ("perfect_foresight_setup", "simul", "perfect_foresight_solver"):
        for ln, opt, _ in later.get(k, []):
            setup.update(opt)
    for k in ("linear_approximation", "datafile", "expectation_errors", "endogenous_terminal_period"):
        if k in setup:
            raise S.NeedsDynare(f"Line {ln}: the option {k} needs full Dynare.")
    if "periods" not in setup:
        raise S.ModError(f"Line {ln}: give the length of the simulation, for example perfect_foresight_setup(periods=200);")
    T = int(value(m, setup["periods"], ln))
    if not 1 <= T <= 5000:
        raise S.ModError(f"Line {ln}: the number of periods must lie between 1 and 5000.")
    end = later.get("endval", [])
    cut = m.steps.index("endval") if end else len(m.steps)
    first = m.steady(search="steady" in m.steps[:cut]); x0 = np.array(m.exo0, float)
    last, x1 = first, x0
    if end:
        entries = []
        for l2, s in end[-1][2]:
            a, eq, b = s.partition("=")
            if not eq or a.strip() not in m.endo + m.exo:
                raise S.ModError(f"Line {l2}: cannot read '{s[:40]}' in the endval block.")
            entries.append((l2, a.strip(), b))
        before = {**{v: first[i] for i, v in enumerate(m.endo)}, **dict(zip(m.exo, x0))}
        last = m.steady(entries, before, search="steady" in m.steps[cut:]); x1 = np.array(m.exo0, float)
    start = first.copy()
    vals = {**getattr(m, "par_extra", {}), **{v: first[i] for i, v in enumerate(m.endo)}, **dict(zip(m.exo, x0))}
    for _, _, body in later.get("histval", []):
        for l2, s in body:
            h = re.match(r"([A-Za-z_]\w*)\s*\(\s*(-?\s*\d+)\s*\)\s*=\s*(.+)$", s, re.S)
            if not h:
                raise S.ModError(f"Line {l2}: in histval write the date, for example k(0) = 10;")
            name, k, v = h.group(1), int(h.group(2).replace(" ", "")), m.number(h.group(3), l2, vals)
            if name in m.predetermined:
                raise S.NeedsDynare(f"Line {l2}: histval for a predetermined variable needs full Dynare.")
            at = name if k == 0 and name in m.endo else f"AUX_{name}_{-k}" if name in m.exo else f"AUX_{name}_lag_{-k}"
            if at in m.names:
                start[m.names.index(at)] = v
            elif name not in m.endo + m.exo or k > 0:
                raise S.ModError(f"Line {l2}: {name}({k}) cannot be set in histval.")
    k0 = len(m.timed)
    for _, _, body in later.get("mshocks", []):
        m.shocks(body)
    X = np.repeat(x1[None, :], T, axis=0)
    for i, (name, periods, given, _) in enumerate(m.timed):
        j = m.exo.index(name)
        for (a, b), v in zip(periods, given):
            if b > T:
                raise S.ModError(f"The shock {name} is given for period {b}, but the simulation has only {T} periods.")
            X[max(a, 1) - 1:b, j] = v * x1[j] if i >= k0 else v
    path = Path(m, last)
    Y, runs = path.solve(start, last, X, x1)
    R = path.residual(Y, X)
    res = basics(m, last)
    if m.check:
        m.init = [(0, v, repr(float(last[i]))) for i, v in enumerate(m.endo)] if not m.ssm else m.init
        try:
            sol = m.solve()
            res["blanchard_kahn"] = {"eigenvalue_moduli": [S._n(v) for v in sol["moduli"]], "n_unstable": sol["unstable"], "n_forward": sol["forward"], "satisfied": "G" in sol}
        except S.ModError:
            pass
    if runs > 1:
        res["notes"].append(f"The simulation was solved in {runs} steps, with the shocks coming in little by little.")
    far = float(np.max(np.abs(Y[-2] - Y[-1]) / np.maximum(1, np.abs(Y[-1]))))
    if far > 1e-3:
        res["notes"].append(f"In the last period the economy is still {f'{100 * far:.0f}' if far >= 0.1 else f'{100 * far:.2g}'}% away from its steady state. Use more periods, unless a variable has no fixed level.")
    shown = [i for i, v in enumerate(m.endo)]
    res["simulation"] = {"kind": "perfect_foresight", "periods": T, "variables": [{"name": m.endo[i], "values": [float(v) for v in Y[:, i]], "start": float(first[i]), "end": float(last[i])} for i in shown],
                         "shocks": [{"name": v, "values": [float(x0[j])] + [float(q) for q in X[:, j]] + [float(x1[j])]} for j, v in enumerate(m.exo)]}
    res["log"] = "\n".join(["OES browser solver: perfect-foresight simulation (Newton steps for all periods together)", "", f"Periods: {T}", f"Largest residual of the equations: {np.max(np.abs(R)):.3g}", "",
                            f"{'VARIABLE':<16}{'START':>14}{'PERIOD 1':>14}{'PERIOD ' + str(min(10, T)):>14}{'STEADY STATE':>14}", *[f"{m.endo[i]:<16}{Y[0, i]:>14.6f}{Y[1, i]:>14.6f}{Y[min(10, T), i]:>14.6f}{last[i]:>14.6f}" for i in shown]])
    return with_stochastic(m, res)


# ------------------------------------------------------------------ second-order approximation
def hessian(m, z):
    """Second derivatives of all equations at the steady state: central differences (Richardson) of complex-step derivatives, many columns at once.
    Returns rows (equation, column a, column b, value); the columns are numbered l, y, f, e one after another."""
    n, ne = len(m.names), len(m.exo)
    at = {"l": 0, "y": n, "f": 2 * n, "e": 3 * n}
    x0 = np.concatenate([z, z, z, np.array(m.exo0, float)])
    uses = [sorted({at[w] + j for w, j in u if w in at}) for u in m.uses]
    rows = {}
    for r, u in enumerate(uses):
        for j in u:
            rows.setdefault(j, set()).add(r)
    groups = []
    for j in sorted(rows, key=lambda k: -len(rows[k])):
        for g in groups:
            if not g[1] & rows[j]:
                g[0].append(j); g[1] |= rows[j]
                break
        else:
            groups.append([[j], set(rows[j])])
    owner = [{r: j for j in g for r in rows[j]} for g, _ in groups]                   # group, equation -> the one column of that group in it
    h = np.where(np.abs(x0) > 1e-6, 1e-3 * np.abs(x0), 1e-3)
    f, p, s, G = vector_function(m), [complex(v) for v in m.par.values()], [complex(v) for v in z], len(groups)
    hess = {}
    for a, (ga, _) in enumerate(groups):
        size = 4 * G
        X = np.repeat(x0[:, None], size, axis=1).astype(complex)
        for q, step in enumerate((1.0, -1.0, 0.5, -0.5)):
            for j in ga:
                X[j, q * G:(q + 1) * G] += step * h[j]
        for b, (gb, _) in enumerate(groups):
            for j in gb:
                X[j, b::G] += 1e-20j
        with np.errstate(all="ignore"):
            d = f(X[:n], X[n:2 * n], X[2 * n:3 * n], X[3 * n:], p, s, size).imag / 1e-20
        d1, d2 = (d[:, :G] - d[:, G:2 * G]) / 2, d[:, 2 * G:3 * G] - d[:, 3 * G:]
        d = (4 * d2 - d1) / 3
        for r, ja in owner[a].items():
            for b in range(G):
                jb = owner[b].get(r)
                if jb is not None:
                    v = d[r, b] / h[ja]
                    if not math.isfinite(v):
                        raise S.ModError("The second derivatives are not finite at the steady state. Solve the model with order=1.")
                    if v != 0:
                        hess[(r, ja, jb)] = v
    big = max((abs(v) for v in hess.values()), default=0)
    out = [(r, a, b, (v + hess.get((r, b, a), v)) / 2) for (r, a, b), v in hess.items() if abs(v) > 1e-11 * big]
    if not out:
        return np.zeros((0, 3), int), np.zeros(0)
    return np.array([q[:3] for q in out], int), np.array([q[3] for q in out])


def second_order(m, sol, Sigma):
    """y = ys + ghs2/2 + G s + H u + ghxx(s,s)/2 + ghuu(u,u)/2 + ghxu(s,u): the coefficients as in Dynare, states in the order sol["P"]."""
    z, G, H, P = sol["z"], sol["G"], sol["H"], sol["P"]
    n, nP, ne = len(z), len(P), H.shape[1]
    A, B, _, _ = m.jacobian(z)
    at, val = hessian(m, z)
    if not len(val):
        return None                                                                    # a linear model: nothing to add, as in Dynare
    T, Hs = G[P], H[P]
    I = np.zeros((n, nP)); I[P, range(nP)] = 1
    Vx, Vu = np.vstack([I, G, G @ T, np.zeros((ne, nP))]), np.vstack([np.zeros((n, ne)), H, G @ Hs, np.eye(ne)])
    Vn = np.vstack([np.zeros((2 * n, ne)), H, np.zeros((ne, ne))])                    # the shocks of the next period

    def F2(a, b):
        out = np.zeros((n, a.shape[1], b.shape[1]))
        if len(val):
            np.add.at(out, at[:, 0], (val[:, None] * a[at[:, 1]])[:, :, None] * b[at[:, 2]][:, None, :])
        return out
    M = B.copy(); M[:, P] += A @ G
    lu = linalg.lu_factor(M)
    solve_ = lambda R: linalg.lu_solve(lu, R.reshape(n, -1)).reshape(R.shape)
    Y, K, L = -solve_(F2(Vx, Vx)), -linalg.lu_solve(lu, A), T
    for _ in range(60):                                                                # Y = C + K Y (T x T), by doubling
        step = np.einsum("ia,abc,bj,ck->ijk", K, Y, L, L, optimize=True)
        Y = Y + step
        if not np.all(np.isfinite(Y)):
            raise S.ModError("The second-order terms were not found. Solve the model with order=1.")
        if np.max(np.abs(step), initial=0) <= 1e-15 * max(1, np.max(np.abs(Y), initial=0)):
            break
        K, L = K @ K, L @ L
    ahead = lambda a, b: np.einsum("ia,abc,bj,ck->ijk", A, Y, a, b, optimize=True)
    gxu = -solve_(F2(Vx, Vu) + ahead(T, Hs))
    guu = -solve_(F2(Vu, Vu) + ahead(Hs, Hs))
    N = M + A
    gss = -np.linalg.solve(N, np.einsum("ijk,jk->i", F2(Vn, Vn) + np.einsum("ia,ajk->ijk", A, guu), Sigma))
    return {"xx": Y, "xu": gxu, "uu": guu, "ss": gss}


def second_order_mean(sol, two, Sigma):
    """Mean of all variables minus the steady state (the pruned process, as in Dynare); NaN with a unit root."""
    G, H, P = sol["G"], sol["H"], sol["P"]
    T, Hs = G[P], H[P]
    if len(P) and np.max(np.abs(np.linalg.eigvals(T))) > 1 - 1e-6:
        return np.full(len(G), np.nan)
    V = linalg.solve_discrete_lyapunov(T, Hs @ Sigma @ Hs.T) if len(P) else np.zeros((0, 0))
    c = (two["ss"] + np.einsum("ijk,jk->i", two["xx"], V) + np.einsum("ijk,jk->i", two["uu"], Sigma)) / 2
    return G @ np.linalg.solve(np.eye(len(P)) - T, c[P]) + c if len(P) else c


def second_order_response(sol, two, u, periods):
    """Expected change of the path after the shock u in the first period, for an economy at its mean (pruned; no simulation error)."""
    G, H, P = sol["G"], sol["H"], sol["P"]
    d1 = H @ u; d2 = np.einsum("ijk,j,k->i", two["uu"], u, u) / 2
    out = [d1 + d2]
    for _ in range(periods - 1):
        a, b = d1[P], d2[P]
        d1, d2 = G @ a, G @ b + np.einsum("ijk,j,k->i", two["xx"], a, a) / 2
        out.append(d1 + d2)
    return np.array(out)


def pruned_moments(sol, two, Sigma, keep, lags):
    """Autocovariances of the pruned second-order process with normal shocks (Andreasen, Fernandez-Villaverde and Rubio-Ramirez 2018); Dynare: option pruning."""
    G, H, P = sol["G"], sol["H"], sol["P"]
    T, Hs, nP, ne = G[P], H[P], len(P), H.shape[1]
    flat = lambda a: a.reshape(a.shape[0], -1)
    V, K, O = linalg.solve_discrete_lyapunov(T, Hs @ Sigma @ Hs.T), np.kron, np.zeros
    A = np.block([[T, O((nP, nP)), O((nP, nP ** 2))], [O((nP, nP)), T, flat(two["xx"][P]) / 2], [O((nP ** 2, 2 * nP)), K(T, T)]])
    # innovations: u, u x u - Sigma, s x u, u x s
    B = np.block([[Hs, O((nP, ne ** 2 + 2 * nP * ne))], [O((nP, ne)), flat(two["uu"][P]) / 2, flat(two["xu"][P]), O((nP, nP * ne))], [O((nP ** 2, ne)), K(Hs, Hs), K(T, Hs), K(Hs, T)]])
    C = np.hstack([G[keep], G[keep], flat(two["xx"][keep]) / 2])
    D = np.hstack([H[keep], flat(two["uu"][keep]) / 2, flat(two["xu"][keep]), O((len(keep), nP * ne))])
    S4 = np.einsum("ac,bd->abcd", Sigma, Sigma) + np.einsum("ad,bc->abcd", Sigma, Sigma)
    su, cross = np.einsum("ac,bd->abcd", V, Sigma), np.einsum("ad,bc->abcd", V, Sigma)          # E (s x u)(s x u)', E (s x u)(u x s)'
    us = np.einsum("ac,bd->abcd", Sigma, V)
    su, cross, us, S4 = su.reshape(nP * ne, -1), cross.reshape(nP * ne, -1), us.reshape(nP * ne, -1), S4.reshape(ne ** 2, -1)
    W = linalg.block_diag(Sigma, S4, np.block([[su, cross], [cross.T, us]]))
    X, Q = B @ W @ B.T, A                                                                          # Lyapunov equation by doubling
    for _ in range(60):
        step = Q @ X @ Q.T; X = X + step
        if np.max(np.abs(step), initial=0) <= 1e-15 * np.max(np.abs(X), initial=0):
            break
        Q = Q @ Q
    out, cov = [C @ X @ C.T + D @ W @ D.T], A @ X @ C.T + B @ W @ D.T
    for _ in range(lags):
        out.append(C @ cov); cov = A @ cov
    return out


# ------------------------------------------------------------------ occasionally binding constraints
def _conditions(m, constraints):
    """bind and relax of every constraint as functions of the levels (periods x variables)."""
    idx, plist = {v: i for i, v in enumerate(m.endo)}, list(m.par)

    def resolve(v, k, ln):
        if v in idx and k in (0, "ss"):
            return f"{'y' if k == 0 else 's'}[{idx[v]}]"
        if v in m.par:
            return f"p[{plist.index(v)}]"
        raise S.ModError(f"Line {ln}: {v} cannot be used in an OccBin condition. Use variables of the same period and parameters.")

    def build(text, ln):
        parts = re.match(r"(.*?)(<=|>=|<|>)(.*)$", text, re.S)
        if not parts or re.search(r"[<>]|==|\||&", parts.group(3)):
            raise S.NeedsDynare(f"Line {ln}: the condition '{' '.join(text.split())[:60]}' needs full Dynare. One comparison such as i <= 0 works here.")
        a, op, b = parts.groups()
        env = {"_pow": _vpow, "complex": complex, "__builtins__": {}, **{"_f_" + k: v for k, v in {"exp": np.exp, "log": _vlog, "ln": _vlog, "sqrt": lambda x: _vpow(x, 0.5), "abs": np.abs, "max": np.maximum, "min": np.minimum}.items()}}
        exec(compile(f"def g(y,s,p):\n return ({S.Expr(a, resolve, ln).code})-({S.Expr(b, resolve, ln).code})", "<occbin>", "exec"), env)
        test = {"<": np.less, ">": np.greater, "<=": np.less_equal, ">=": np.greater_equal}[op]
        return lambda Y, z: test(np.broadcast_to(np.real(env["g"](list(Y.T), list(z), [complex(v) for v in m.par.values()])), (len(Y),)), 0)
    out = []
    for name, bind, relax, ln in constraints:
        b = build(bind, ln); r = build(relax, ln) if relax else (lambda Y, z, b=b: ~b(Y, z))
        out.append((b, r))
    return out


def occbin(m):
    """Piecewise-linear solution of Guerrieri and Iacoviello (2015): guess when each constraint binds, solve backwards, check, repeat."""
    if "occbin_constraints" not in m.later:
        raise S.ModError("occbin_solver needs an occbin_constraints block.")
    ln, _, body = m.later["occbin_constraints"][-1]; constraints, cur = [], None
    for l2, s in body:
        k, _, v = s.partition(" ")
        if k == "name":
            cur = [v.strip().strip("'\""), None, None, l2]; constraints.append(cur)
        elif k in ("bind", "relax") and cur:
            cur[1 if k == "bind" else 2] = v
        elif not k.startswith("error_"):
            raise S.ModError(f"Line {l2}: cannot read '{s[:40]}' in the occbin_constraints block.")
    if not constraints or len(constraints) > 2 or any(c[1] is None for c in constraints):
        raise S.ModError(f"Line {ln}: occbin_constraints needs one or two constraints, each with name and bind.")
    opt = {}
    for k in ("occbin_setup", "occbin_solver"):
        for _, o, _ in m.later.get(k, []):
            opt.update(o)
    num = lambda k, d: int(value(m, opt[k])) if k in opt and opt[k] is not True else d
    if not m.surprise:
        raise S.ModError("OccBin needs the shocks of the simulation: shocks(surprise); var e; periods 1; values -0.01; end;")
    ahead, rounds = num("simul_check_ahead_periods", 200), num("simul_maxit", 30)
    sol = m.solve(); z = sol["z"]
    if "G" not in sol:
        return S.stochastic(m)
    names, n = list(m.names), len(m.names)
    G = np.zeros((n, n)); G[:, sol["P"]] = sol["G"]; H = sol["H"]
    given = [c[0] for c in constraints]
    if any(w.strip() not in given for t in m.tags for k in ("bind", "relax") for w in t.get(k, "").split(",") if w.strip()):
        raise S.ModError("An equation has a bind or relax tag with a name that is not in occbin_constraints.")
    system, base = {}, [complex(v) for v in z]
    for k in range(2 ** len(given)):
        on = tuple(bool(k >> i & 1) for i in range(len(given)))
        m.regime = {g for g, b in zip(given, on) if b}; m.parse_equations()
        if m.names != names:
            raise S.NeedsDynare("The regimes use different leads or lags longer than one period, which needs full Dynare.")
        A, B, C, D = m.jacobian(z); J = np.real(m.f(base, base, base, [complex(v) for v in m.exo0], m.params(), base))
        system[on] = (A, B, C, D, J)
    m.regime = set(); m.parse_equations()
    test = _conditions(m, constraints); q = len(given)

    def rules(regimes):
        """Decision rules y(t) = P(t) y(t-1) + d(t) + E e(1) for the guess (periods x constraints), backwards from the last binding period."""
        on = np.where(regimes.any(axis=1))[0]; last = on[-1] + 1 if len(on) else 0
        P, d, out, E = G, np.zeros(n), [], H
        for t in range(last - 1, -1, -1):
            A, B, C, D, J = system[tuple(bool(v) for v in regimes[t])]
            lu = linalg.lu_factor(A @ P + B); d = -linalg.lu_solve(lu, A @ d + J); P = -linalg.lu_solve(lu, C)
            out.append((P, d))
            if t == 0:
                E = -linalg.lu_solve(lu, D)
        return out[::-1], E

    def path(start, e, guess, length):
        g, seen, careful = guess.copy(), set(), False
        for _ in range(4 * rounds):
            R, E = rules(g); Y = np.zeros((length, n)); y = start
            for t in range(length):
                y = (R[t][0] @ y + R[t][1] if t < len(R) else G @ y) + (E @ e if t == 0 else 0); Y[t] = y
            L = (Y + z)[:, :len(m.endo)]
            bind = np.column_stack([b(L, z) for b, _ in test]); relax = np.column_stack([r(L, z) for _, r in test])
            if not ((bind & ~g).any() or (relax & g).any()):
                return Y, g
            new = (g | bind) & ~(relax & g)
            if careful:                                          # shorten a spell by one period at a time
                new = g | bind
                for i in range(q):
                    k = np.where(g[:, i] & relax[:, i])[0]
                    if len(k):
                        new[k[-1], i] = False
            key = new.tobytes()
            if key in seen:
                if careful:
                    break
                careful, seen = True, set()
            seen.add(key); g = new
        raise S.ModError("OccBin did not find a consistent sequence of regimes. The shock may be too large, or the constraint binds for ever.")
    shocks = {}
    for name, periods, vals, _ in m.surprise:
        for (a, b), v in zip(periods, vals):
            for t in range(a, b + 1):
                shocks.setdefault(t, np.zeros(len(m.exo)))[m.exo.index(name)] = v
    final = max(shocks); T = max(num("simul_periods", 100), final)
    X = np.zeros((T + 1, len(m.exo)))
    for t, e in shocks.items():
        X[t] = e
    Y, Z, on = np.zeros((T + 1, n)), np.zeros((T + 1, n)), np.zeros((T + 1, q), bool)
    guess = np.zeros((ahead, q), bool)
    for t in range(1, final + 1):
        W, guess = path(Y[t - 1], X[t], guess, ahead)
        if guess[-1].any():
            raise S.ModError("The constraint still binds at the end of the horizon. Use simul_check_ahead_periods with a larger number, or a smaller shock.")
        k = min(len(W), T + 1 - t); Y[t:t + k], on[t:t + k] = W[:k], guess[:k]; Y[t + k:] = 0
        guess = np.vstack([guess[1:], np.zeros((1, q), bool)])
    for t in range(1, T + 1):
        Z[t] = G @ Z[t - 1] + H @ X[t]
    res = basics(m, z); mod = sol["moduli"]
    res["blanchard_kahn"] = {"eigenvalue_moduli": [S._n(v) for v in mod], "n_unstable": sol["unstable"], "n_forward": sol["forward"], "satisfied": True}
    res["simulation"] = {"kind": "occbin", "periods": T, "variables": [{"name": v, "values": [float(q) for q in Y[:, i] + z[i]], "linear": [float(q) for q in Z[:, i] + z[i]], "start": float(z[i]), "end": float(z[i])} for i, v in enumerate(m.endo)],
                         "shocks": [{"name": v, "values": [float(q) for q in X[:, j]]} for j, v in enumerate(m.exo)], "binding": {g: [int(b) for b in on[:, i]] for i, g in enumerate(given)}}
    spell = lambda i: ", ".join(f"{a}" if a == b else f"{a} to {b}" for a, b in _spells(on[:, i])) or "never"
    res["log"] = "\n".join(["OES browser solver: occasionally binding constraints, piecewise-linear solution (OccBin)", "", *[f"Constraint {g} binds in periods: {spell(i)}" for i, g in enumerate(given)], "",
                            f"{'VARIABLE':<16}{'STEADY STATE':>14}{'PERIOD 1':>14}{'PERIOD 1, LINEAR':>18}", *[f"{v:<16}{z[i]:>14.6f}{Y[1, i] + z[i]:>14.6f}{Z[1, i] + z[i]:>18.6f}" for i, v in enumerate(m.endo)]])
    if len(m.later["occbin_solver"]) > 1:
        res["notes"].append(f"The file has {len(m.later['occbin_solver'])} OccBin simulations. The last one is shown.")
    if not on.any():
        res["notes"].append("The constraint never binds in this simulation, so the piecewise and the linear paths are the same.")
    return with_stochastic(m, res)


def _spells(b):
    out, a = [], None
    for t, v in enumerate(list(b) + [False]):
        if v and a is None:
            a = t
        elif not v and a is not None:
            out.append((a, t - 1)); a = None
    return out


# ------------------------------------------------------------------ optimal simple rules and discretion
def simple_rule(m):
    """osr: the parameters in osr_params that minimize the weighted variances in optim_weights."""
    search = S._part("estimation"); ln, opt, shown = m.later["osr"][-1]
    names = [v for _, _, l in m.later.get("osr_params", []) for v in l]
    if not names or "optim_weights" not in m.later:
        raise S.ModError(f"Line {ln}: osr needs osr_params and an optim_weights block.")
    for v in names:
        if v not in m.par:
            raise S.ModError(f"{v} in osr_params is not a parameter of the model.")
    n = len(m.endo); W = np.zeros((n, n))
    for l2, s in m.later["optim_weights"][-1][2]:
        q = re.match(r"(\w+)\s*(?:,\s*(\w+)\s*)?(.+)$", s, re.S)
        if not q or q.group(1) not in m.endo or q.group(2) and q.group(2) not in m.endo:
            raise S.ModError(f"Line {l2}: cannot read '{s[:40]}' in the optim_weights block.")
        a, b = m.endo.index(q.group(1)), m.endo.index(q.group(2) or q.group(1)); w = value(m, q.group(3), l2)
        if a == b:
            W[a, a] = w
        else:
            W[a, b] = W[b, a] = w / 2                          # the covariance counts once, as in Dynare
    keep = [i for i in range(n) if W[i].any()]; w = W[np.ix_(keep, keep)]
    lo, hi = np.full(len(names), -np.inf), np.full(len(names), np.inf)
    for _, _, body in m.later.get("osr_params_bounds", []):
        for l2, s in body:
            c = [x.strip() for x in s.split(",")]
            if len(c) == 3 and c[0] in names:
                lo[names.index(c[0])], hi[names.index(c[0])] = value(m, c[1], l2), value(m, c[2], l2)

    def loss(x):
        m.par.update(zip(names, map(float, x)))
        try:
            with np.errstate(all="ignore"):
                sol = m.solve()
                if "G" not in sol:
                    return search.NO
                v = float(np.sum(w * S._moments(sol["G"], sol["H"], sol["P"], S._sigma(m), keep, 0, 0)[0]))
        except (S.ModError, np.linalg.LinAlgError, ValueError, ZeroDivisionError, OverflowError):
            return search.NO
        return v if math.isfinite(v) else search.NO
    x0 = np.array([m.par[v] for v in names]); f0 = loss(x0)
    if f0 >= search.NO:
        raise S.ModError("The model has no unique stable solution at the starting values of osr_params, so the search cannot start. Change them.")
    unit = 1 / f0 if f0 > 0 else 1.0
    s = search.Search(lambda x: loss(x) * unit if loss(x) < search.NO else search.NO, x0, lo, hi)
    while not s.done:
        s.step()
    x = s.out(s.u); f1 = loss(x)
    if m.sim is None:
        m.sim, m.varlist = {"order": "1", **{k: v for k, v in opt.items() if k in ("irf", "hp_filter", "ar", "nomoments")}}, shown
    m.sim["order"] = "1"
    res = S.stochastic(m)
    res["policy"] = {"kind": "osr", "parameters": [{"name": v, "start": float(a), "value": float(b)} for v, a, b in zip(names, x0, x)], "loss_start": f0, "loss": f1,
                     "weights": [{"name": m.endo[a] if a == b else f"{m.endo[a]}, {m.endo[b]}", "value": float(W[a, b] * (1 if a == b else 2))} for a in range(n) for b in range(a, n) if W[a, b]]}
    edge = [v for v, q, a, b in zip(names, x, lo, hi) if min(q - a, b - q) < 1e-4 * max(1, abs(q))]
    if edge:
        res["notes"].append(f"{', '.join(edge)}: the optimum lies at the bound given in osr_params_bounds.")
    if np.max(np.abs(x)) > 1e3:
        res["notes"].append("A coefficient of the rule grows without limit: the loss keeps falling. Add a weight on the variance of the instrument, or bounds in osr_params_bounds.")
    res["log"] = "\n".join(["OES browser solver: optimal simple rule", "", f"{'PARAMETER':<16}{'START':>14}{'OPTIMUM':>14}", *[f"{v:<16}{a:>14.6f}{b:>14.6f}" for v, a, b in zip(names, x0, x)], "", f"Loss at the start {f0:.8g}, at the optimum {f1:.8g}", "", res["log"]])
    return res


def discretion(m):
    """Markov-perfect optimal policy without commitment in a linear model (Dennis 2007): iterate on the rule of the next period."""
    ln, opt, shown = m.later["discretionary_policy"][-1]
    if m.objective is None:
        raise S.ModError(f"Line {ln}: discretionary_policy needs a planner_objective.")
    m.ramsey = {"planner_discount": opt.get("planner_discount", "1")}
    z = m.steady(); A, B, C, D = m.jacobian(z); A2, B2, C2, D2 = m.planner(A, B, C, D); m.ramsey = None
    n, k = len(m.names), A.shape[0]; W = B2[k:, :n]; beta = value(m, opt.get("planner_discount", "1"), ln)
    inst = re.findall(r"\w+", str(opt.get("instruments", "")))
    if n - k < 1 or inst and len(inst) != n - k:
        raise S.ModError(f"The model has {k} equations for {n} variables, so there must be {n - k} instrument{'s' * (n - k != 1)}.")
    R, V = np.zeros((n, n)), W.copy()
    for i in range(20000):
        M = B + A @ R; big = np.block([[W + beta * R.T @ V @ R, M.T], [M, np.zeros((k, k))]])
        try:
            new = -np.linalg.solve(big, np.vstack([np.zeros((n, n)), C]))[:n]
        except np.linalg.LinAlgError:
            raise S.ModError("The policy problem has no unique solution. Is every instrument in the equations or in the objective?")
        V2 = W + beta * new.T @ V @ new; gap = max(np.max(np.abs(new - R)), np.max(np.abs(V2 - V)) / max(1, np.max(np.abs(V2)))); R, V = new, V2
        if not math.isfinite(gap):
            break
        if gap < 1e-13:
            break
    if not gap < 1e-8:
        raise S.ModError("The policy without commitment was not found.")
    M = B + A @ R; big = np.block([[W + beta * R.T @ V @ R, M.T], [M, np.zeros((k, k))]])
    H = -np.linalg.solve(big, np.vstack([np.zeros((n, D.shape[1])), D]))[:n]
    P = [j for j in range(n) if np.any(np.abs(R[:, j]) > 1e-14) or j in m.lagged]
    e = np.linalg.eigvals(R[np.ix_(P, P)]) if P else np.zeros(0)
    m.solve = lambda: {"z": z, "G": R[:, P], "H": H, "P": P, "moduli": np.sort(np.abs(e)), "unstable": int(np.sum(np.abs(e) > S.QZ)), "forward": 0}
    m.multipliers = 0
    if m.sim is None:
        m.sim, m.varlist = {**{a: v for a, v in opt.items() if a in ("irf", "hp_filter", "ar", "nomoments")}}, shown
    m.sim["order"] = "1"
    res = S.stochastic(m)
    res["policy"] = {"kind": "discretion", "instruments": inst}
    res["notes"].append("Optimal policy without commitment: the eigenvalues are those of the solved economy.")
    return res


# ------------------------------------------------------------------ optimal policy under commitment, any model
def tree(m, text, line, date=0, seen=()):
    """One expression of the model as a tree: (operation, parts ...), where ("v", name, date) is a variable or a shock. Local variables are written out."""
    def build(name, k, ln):
        if name in m.locals:
            if k not in (0, "ss") or name in seen:
                raise S.ModError(f"Line {ln}: the local variable {name} cannot be used like this.")
            l2, e = m.locals[name]
            return ("k", tree(m, e, l2, "ss" if k == "ss" else date, seen + (name,)))
        k = "ss" if date == "ss" and name not in m.par else k
        if name in m.endo or name in m.exo:
            return ("k", ("s", name) if k == "ss" else ("v", name, k - (name in m.predetermined)))
        if name in m.par:
            return ("k", ("p", name))
        if name == "pi":
            return ("k", ("n", math.pi))
        raise S.ModError(f"Line {ln}: {name} is not declared as a variable, shock or parameter.")

    class T(S.Expr):
        def compare(self):
            a = self.sum()
            while self.peek() in ("==", "!=", "<=", ">=", "<", ">"):
                o = self.take()[1]; a = ("c", o, a, self.sum())
            return a

        def sum(self):
            a = self.term()
            while self.peek() in ("+", "-"):
                o = self.take()[1]; a = (o, a, self.term())
            return a

        def term(self):
            a = self.unary()
            while self.peek() in ("*", "/"):
                o = self.take()[1]; a = (o, a, self.unary())
            return a

        def unary(self):
            if self.peek() in ("+", "-"):
                o = self.take()[1]; a = self.unary()
                return minus(a) if o == "-" else a
            return self.power()

        def power(self):
            a = self.atom()
            while self.peek() == "^":
                self.take(); neg = False
                while self.peek() in ("+", "-"):
                    neg ^= self.take()[1] == "-"
                b = self.atom(); a = ("^", a, minus(b) if neg else b)
            return a

        def atom(self):
            t = self.toks[self.i] if self.i < len(self.toks) else ("", "")
            if t[0] == "n":
                self.take()
                return ("n", float(re.sub("[dD]", "e", t[1])))
            if t[0] == "id" and t[1] in S.FUN and self.i + 1 < len(self.toks) and self.toks[self.i + 1][1] == "(":
                self.take(); self.take(); args = [self.compare()]
                while self.peek() == ",":
                    self.take(); args.append(self.compare())
                if self.take()[1] != ")":
                    self.fail("missing )")
                return ("f", t[1], *args)
            a = super().atom()
            return a[1] if isinstance(a, tuple) and a[0] == "k" else a
    return T(text, build, line).code


def minus(a):
    return ("n", -a[1]) if a[0] == "n" else a[2] if a[0] == "-" and a[1] == ("n", 0.0) else ("-", ("n", 0.0), a)


def add(a, b):
    return b if a == ("n", 0.0) else a if b == ("n", 0.0) else ("+", a, b)


def sub(a, b):
    return a if b == ("n", 0.0) else minus(b) if a == ("n", 0.0) else ("-", a, b)


def mul(a, b):
    if ("n", 0.0) in (a, b):
        return ("n", 0.0)
    return b if a == ("n", 1.0) else a if b == ("n", 1.0) else ("n", a[1] * b[1]) if a[0] == b[0] == "n" else ("*", a, b)


def div(a, b):
    return a if a == ("n", 0.0) or b == ("n", 1.0) else ("/", a, b)


def over(t, v):
    """The derivative of a tree with respect to one dated variable."""
    zero, one, o = ("n", 0.0), ("n", 1.0), t[0]
    if t == v:
        return one
    if o in "nvsp" or o == "c":
        return zero
    if o in "+-*/^":
        a, b = t[1], t[2]; da, db = over(a, v), over(b, v)
        if o == "+":
            return add(da, db)
        if o == "-":
            return sub(da, db)
        if o == "*":
            return add(mul(da, b), mul(a, db))
        if o == "/":
            return sub(div(da, b), div(mul(a, db), ("^", b, ("n", 2.0))) if db != zero else zero)
        first = mul(mul(b, ("^", a, ("n", b[1] - 1) if b[0] == "n" else ("-", b, one))), da) if da != zero else zero
        return add(first, mul(mul(t, ("f", "log", a)), db)) if db != zero else first
    name, a = t[1], t[2]; d = [over(x, v) for x in t[2:]]
    if all(x == zero for x in d):
        return zero
    f, n = lambda k, *x: ("f", k, *x), lambda x: ("n", float(x))
    if name in ("max", "min"):
        c = ("c", ">=" if name == "max" else "<=", a, t[3])
        return add(mul(c, d[0]), mul(("-", one, c), d[1]))
    if name in ("normcdf", "normpdf"):
        mu, sd = (t[3] if len(t) > 3 else zero), (t[4] if len(t) > 4 else one)
        if any(x != zero for x in d[1:]):
            raise S.NeedsDynare("Optimal policy with a changing mean or variance inside normcdf needs full Dynare.")
        z = div(sub(a, mu), sd)
        return mul(div(f("normpdf", z), sd) if name == "normcdf" else minus(div(mul(z, t), sd)), d[0])
    sq = ("^", a, n(2))
    rule = {"exp": lambda: t, "log": lambda: ("/", one, a), "ln": lambda: ("/", one, a), "log10": lambda: ("/", one, mul(a, n(math.log(10)))), "log2": lambda: ("/", one, mul(a, n(math.log(2)))),
            "sqrt": lambda: ("/", n(0.5), t), "cbrt": lambda: ("/", t, mul(n(3), a)), "abs": lambda: f("sign", a), "sign": lambda: zero, "sin": lambda: f("cos", a), "cos": lambda: minus(f("sin", a)), "tan": lambda: add(one, ("^", t, n(2))),
            "asin": lambda: ("/", one, f("sqrt", sub(one, sq))), "acos": lambda: ("/", n(-1), f("sqrt", sub(one, sq))), "atan": lambda: ("/", one, add(one, sq)), "sinh": lambda: f("cosh", a), "cosh": lambda: f("sinh", a), "tanh": lambda: sub(one, ("^", t, n(2))),
            "asinh": lambda: ("/", one, f("sqrt", add(sq, one))), "acosh": lambda: ("/", one, f("sqrt", sub(sq, one))), "atanh": lambda: ("/", one, sub(one, sq)), "erf": lambda: mul(n(2 / math.sqrt(math.pi)), f("exp", minus(sq)))}
    return mul(rule[name](), d[0])


def written(t, shift=0):
    """A tree as Dynare text, all dates moved by shift."""
    o, w = t[0], lambda x: written(x, shift)
    if o == "n":
        return repr(t[1]) if t[1] >= 0 else f"(-{-t[1]!r})"
    if o == "p":
        return t[1]
    if o == "s":
        return f"steady_state({t[1]})"
    if o == "v":
        k = t[2] + shift
        return t[1] if k == 0 else f"{t[1]}({k:+d})"
    if o == "c":
        return f"(({w(t[2])}){t[1]}({w(t[3])}))"
    if o == "f":
        return f"{t[1]}({','.join(w(x) for x in t[2:])})"
    return f"({w(t[1])}{o}{w(t[2])})" if t[1] != ("n", 0.0) or o != "-" else f"(-{w(t[2])})"


def dated(t, out):
    if t[0] == "v":
        out.add(t)
    elif t[0] not in "nsp":
        for x in t[1:]:
            if isinstance(x, tuple):
                dated(x, out)
    return out


def planner_equations(m):
    """Turns the problem of the planner into an ordinary model: the equations of the file, their multipliers, and one first-order condition for each variable."""
    if m.objective is None:
        raise S.ModError("ramsey_model needs a planner_objective.")
    if any(set(t) & {"mcp", "bind", "relax"} for t in m.tags):
        raise S.NeedsDynare("Optimal policy with occasionally binding constraints needs full Dynare.")
    line, text = m.objective; beta = f"({str(m.ramsey.get('planner_discount', '1'))})"; goal = tree(m, text, line); own = []
    if any(v[2] for v in dated(goal, set())):
        raise S.ModError(f"Line {line}: leads and lags are not allowed in planner_objective. Add a variable to the model that equals the expression.")
    for ln, s in m.eqs:
        side = re.split(r"(?<![=<>!])=(?!=)", s)
        if len(side) > 2:
            raise S.ModError(f"Line {ln}: this equation has two '=' signs. Is a semicolon missing?")
        a = [tree(m, x, ln) for x in side]; own.append(sub(a[0], a[1]) if len(a) == 2 else a[0])
    if len(own) >= len(m.endo):
        raise S.ModError(f"The planner has nothing to choose: the model has {len(own)} equations for {len(m.endo)} variables. Remove the policy rule, for example the Taylor rule.")
    mult = [f"MULT_{i + 1}" for i in range(len(own))]; parts = {v: [] for v in m.endo}
    for i, t in enumerate([goal, *own]):
        for v in sorted(dated(t, set())):
            if v[1] in parts:
                k = v[2]; d = over(t, v)
                if d != ("n", 0.0):
                    w = "" if k == 0 else f"{beta}^({-k})*"
                    lam = "" if i == 0 else mult[i - 1] + (f"({-k:+d})" if k else "") + "*"
                    parts[v[1]].append(f"{w}{lam}({written(d, -k)})")
    none = [v for v, p in parts.items() if not p]
    if none:
        raise S.ModError(f"{', '.join(none)} is in no equation and not in the planner_objective.")
    m.instruments = len(m.endo) - len(own); m.first = list(m.eqs)
    m.eqs = [(ln, written(t)) for (ln, _), t in zip(m.first, own)] + [(line, "+".join(p)) for p in parts.values()]
    m.tags = m.tags + [{} for _ in parts]; m.locals, m.predetermined, m.mults, m.ramsey, m.linear = {}, set(), mult, None, False
    if m.welfare:                                                # the discounted sum of the objective as one more variable
        m.mults = mult + ["PLANNER"]; m.eqs.append((line, f"PLANNER-({written(goal)})-{beta}*PLANNER(+1)")); m.tags.append({})
    m.parse_equations(); m.steady = lambda *a, **k: planner_steady(m, *a, **k)


def planner_welfare(m, sol, two, mean):
    """The discounted objective of the planner: its mean, and its expected value from the steady state, with the multipliers there or at zero (no past commitments)."""
    i = m.names.index("PLANNER"); z, P = sol["z"], sol["P"]; own = lambda v: (m.aux.get(v) or v).startswith("MULT_") and (m.aux.get(v) or v) in m.mults
    x = np.array([-z[j] if own(m.names[j]) else 0.0 for j in P]); at = z[i] + (two["ss"][i] / 2 if two else 0.0)
    return {"steady": S._n(z[i]), "mean": S._n(z[i] + (mean[i] if two else 0.0)), "from_steady": S._n(at), "from_zero": S._n(at + sol["G"][i] @ x + (np.einsum("jk,j,k", two["xx"][i], x, x) / 2 if two else 0.0)), "order": 2 if two else 1}


def planner_steady(m, entries=None, before=None, search=True):
    """The steady state of the problem of the planner. For given variables the first-order conditions are linear in the multipliers: least squares gives them, then Newton steps move everything."""
    raw = type(m).steady
    if not search:
        return raw(m, entries, before, False)
    known = getattr(m, "found", None)
    key = (tuple(m.par.values()), str(entries), str(before))
    if known and known[0] == key:
        m.exo0 = list(known[2])
        return known[1].copy()
    n, q = len(m.endo), len([v for v in m.mults if v != "PLANNER"]); vals = dict(getattr(m, "par_extra", {})); vals.update({v: 0.0 for v in m.exo}); vals.update(before or {})
    for ln, name, e in (m.init if entries is None else entries):
        vals[name] = m.number(e, ln, vals)
    set_by_block = {name for _, name, _ in m.ssm}; free = [v for v in m.endo if v not in set_by_block] if m.ssm else []

    def fill(x):
        """Start values of all variables, from the block for given instruments."""
        w = dict(vals); w.update(zip(free, x))
        for ln, name, e in m.ssm:
            w[name] = m.number(e, ln, w)
            if name in m.par:
                m.par[name] = w[name]
        return w
    m.exo0 = [vals[v] for v in m.exo]; e0 = [complex(v) for v in m.exo0]; idx = {v: i for i, v in enumerate(m.names)}
    together = m.groups("lyfs", len(m.names))

    def F(z):
        c = [complex(v) for v in z]
        try:
            return np.array([v.real for v in m.f(c, c, c, e0, m.params(), c)])
        except (OverflowError, ZeroDivisionError):
            return np.full(len(m.uses), np.nan)

    def J(z):
        out, p = np.zeros((len(m.uses), len(m.names))), m.params()
        for g in together:
            c = [complex(v) for v in z]
            for j, _ in g:
                c[j] += 1e-20j
            v = m.f(c, c, c, e0, p, c)
            for j, rows in g:
                for r in rows:
                    out[r, j] = v[r].imag / 1e-20
        return out

    def start(w):
        z = np.array([w.get(m.aux.get(v, v) or m.aux_exo.get(v, ""), 0.0) for v in m.names], float); lam = [idx[v] for v in m.mults[:q]]
        for v in m.mults:
            z[idx[v]] = 0.0
        rows = np.arange(q, q + n); g = F(z)[rows]
        if not np.all(np.isfinite(g)):
            return z, None
        A = np.zeros((n, q))
        for j, k in enumerate(lam):
            y = z.copy(); y[k] = 1.0; A[:, j] = F(y)[rows] - g
        if not np.all(np.isfinite(A)):
            return z, None
        x = np.linalg.lstsq(A, -g, rcond=None)[0]; z[lam] = x
        for v, b in m.aux.items():                              # leads and lags of the multipliers
            if b in idx:
                z[idx[v]] = z[idx[b]]
        return z, A @ x + g
    good = lambda r: np.all(np.isfinite(r)) and np.max(np.abs(r)) < 1e-9
    missing = [k for k, v in m.par.items() if math.isnan(v) and k not in set_by_block and any(re.search(rf"\bp\[{list(m.par).index(k)}\]", c) for c in m.codes)]
    if missing:
        raise S.ModError("These parameters have no value: " + ", ".join(missing) + ".")
    x0 = np.array([vals.get(v, 0.0) for v in free])
    if m.ssm and free:                                          # the block solves the model for given instruments: search over them alone
        def gap(x):
            try:
                r = start(fill(x))[1]
            except (S.ModError, OverflowError, ZeroDivisionError, ValueError):
                r = None
            return np.full(n, 1e6) if r is None or not np.all(np.isfinite(r)) else r
        from scipy.optimize import least_squares
        best = None
        for shift in (0.0, 1e-2, -1e-2, 0.1):
            s = least_squares(gap, x0 + shift * np.maximum(1, np.abs(x0)) * (shift != 0), x_scale=np.maximum(np.abs(x0), 1e-2), xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=200)
            if best is None or s.cost < best.cost:
                best = s
            if best.cost < 1e-16:
                break
        x0 = best.x
    z, _ = start(fill(x0))
    if not good(F(z)):
        try:
            z = m.newton(F, J, z, good)
        except S.ModError:
            raise S.ModError("The steady state of optimal policy was not found. Give start values for all variables in initval, or a steady_state_model block that solves the model for a given policy instrument.")
    for _ in range(3):                                          # the least-squares search stops early: a few more Newton steps
        y = z + np.linalg.lstsq(J(z), -F(z), rcond=None)[0]
        if not np.all(np.isfinite(F(y))) or np.max(np.abs(F(y))) > np.max(np.abs(F(z))):
            break
        z = y
    z[np.abs(z) < 1e-15] = 0.0
    m.found = ((tuple(m.par.values()), str(entries), str(before)), z.copy(), list(m.exo0))
    return z


# ------------------------------------------------------------------ conditional forecasts
def read_paths(m):
    """conditional_forecast_paths and the options of conditional_forecast: (paths, shocks, periods, confidence)."""
    ln, opt, _ = m.later["conditional_forecast"][-1]; blocks = m.later.get("conditional_forecast_paths")
    if not blocks:
        raise S.ModError(f"Line {ln}: conditional_forecast needs a conditional_forecast_paths block with the variables that you fix.")
    line, _, body = blocks[-1]; paths, name, when = {}, None, []
    for l2, s in body:
        w, _, rest = s.strip().partition(" "); w = w.lower()
        if w == "var":
            name = rest.strip()
            if name not in m.endo:
                raise S.ModError(f"Line {l2}: {name} is not an endogenous variable.")
        elif w == "periods":
            when = [range(int(a), int(b or a) + 1) for a, b in re.findall(r"(\d+)\s*(?::\s*(\d+))?", rest)]
        elif w == "values" and name:
            v = m.value_list(rest, l2)
            if len(v) != len(when):
                raise S.ModError(f"Line {l2}: periods and values of {name} do not have the same length.")
            path = {t: x for r, x in zip(when, v) for t in r}; last = max(path)
            if sorted(path) != list(range(1, last + 1)):
                raise S.ModError(f"Line {l2}: the path of {name} must start in period 1 and have no gaps.")
            paths[name] = [path[t] for t in range(1, last + 1)]
    shocks = re.findall(r"[A-Za-z_]\w*", str(opt.get("controlled_varexo", "")))
    if not shocks:
        raise S.ModError(f"Line {ln}: name the shocks that bring the variables on their paths, for example conditional_forecast(controlled_varexo=(e));")
    return paths, shocks, int(value(m, opt.get("periods", 40), ln)), value(m, opt.get("conf_sig", 0.8), ln)


def conditional(names, exo, sol, Sigma, base, start, V, paths, shocks, periods, conf, show):
    """Forecast from the state start (deviations, variance V) when the shocks in shocks bring the variables in paths on their paths, period by period and unexpected, as in Dynare.
    base: the level around which every variable moves. The other shocks stay random and give the band."""
    from scipy.special import ndtri
    G, H, P = sol["G"], sol["H"], sol["P"]
    bad = [v for v in shocks if v not in exo] + [v for v in paths if v not in names]
    if bad:
        raise S.ModError(f"{bad[0]} is not a {'shock' if bad[0] in shocks else 'variable'} of the model.")
    if len(paths) > len(shocks):
        raise S.ModError(f"{len(paths)} variables are fixed, but only {len(shocks)} shock{'s' * (len(shocks) != 1)} can move them. Name at least one shock for each variable.")
    c, free, sd = [exo.index(v) for v in shocks], [j for j, v in enumerate(exo) if v not in shocks], np.sqrt(np.diag(Sigma))
    size = np.where(sd[c] > 0, sd[c], 1.0); w = float(ndtri((1 + conf) / 2)); s, W, plain, Vp = start.copy(), V.copy(), start.copy(), V.copy()
    X, sds, E, U, sdu = [], [], np.zeros((periods, len(exo))), [], []; Hf, Sf = H[:, free], Sigma[np.ix_(free, free)]
    for t in range(periods):
        fix = [names.index(v) for v, p in paths.items() if t < len(p)]
        if fix:
            goal = np.array([p[t] for p in paths.values() if t < len(p)]) - base[fix]; A = H[np.ix_(fix, c)] * size
            if np.linalg.matrix_rank(A, 1e-10 * max(1e-300, np.abs(H).max() * size.max())) < len(fix):
                raise S.ModError(f"The shock{'s' * (len(c) != 1)} {', '.join(shocks)} cannot move {', '.join(names[i] for i in fix)} in the same period. Choose another shock.")
            M = size[:, None] * np.linalg.pinv(A); K = H[:, c] @ M; T, B, k = G - K @ G[fix], Hf - K @ Hf[fix], K @ goal
            E[t, c] = M @ (goal - G[fix] @ s)
        else:
            T, B, k = G, H, 0.0
        x = T @ s + k; Q = T @ W @ T.T + (B @ Sf @ B.T if fix else H @ Sigma @ H.T); X.append(x); sds.append(np.sqrt(np.maximum(np.diag(Q), 0))); s, W = x[P], Q[np.ix_(P, P)]
        u = G @ plain; q = G @ Vp @ G.T + H @ Sigma @ H.T; U.append(u); sdu.append(np.sqrt(np.maximum(np.diag(q), 0))); plain, Vp = u[P], q[np.ix_(P, P)]
    X, sds, U, sdu = np.array(X) + base, np.array(sds), np.array(U) + base, np.array(sdu); lst = lambda a: [S._n(v) for v in a]
    return {"periods": periods, "conf": conf, "paths": {k: [float(v) for v in p] for k, p in paths.items()}, "shocks": shocks,
            "variables": [{"name": v, "mean": lst(X[:, i]), "low": lst(X[:, i] - w * sds[:, i]), "high": lst(X[:, i] + w * sds[:, i]), "without": lst(U[:, i]), "without_low": lst(U[:, i] - w * sdu[:, i]), "without_high": lst(U[:, i] + w * sdu[:, i])} for v in show for i in [names.index(v)]],
            "implied": [{"name": v, "values": lst(E[:, exo.index(v)]), "std": S._n(sd[exo.index(v)])} for v in shocks]}


def from_steady_state(m):
    """conditional_forecast without an estimation: the economy starts in the steady state."""
    paths, shocks, periods, conf = read_paths(m); sol = m.solve()
    if "G" not in sol:
        raise S.ModError("The model has no unique stable solution, so there is no forecast.")
    shown = [v for v in (m.later.get("plot_conditional_forecast") or m.later["conditional_forecast"])[-1][2] if v in m.endo] or [v for v in m.varlist if v in m.endo] or (m.endo if len(m.endo) <= 24 else list(paths))
    nP = len(sol["P"]); out = conditional(m.names, m.exo, sol, S._sigma(m), sol["z"], np.zeros(nP), np.zeros((nP, nP)), paths, shocks, periods, conf, list(dict.fromkeys([*paths, *shown])))
    if m.sim is None:
        m.sim, m.varlist = {"order": "1", "irf": "20"}, shown
    res = S.stochastic(m); res["conditional_forecast"] = {**out, "start": "the steady state"}
    return res
