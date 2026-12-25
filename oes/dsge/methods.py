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
    if any(k in m.later for k in ("simul", "perfect_foresight_setup", "perfect_foresight_solver")):
        return perfect_foresight(m)
    for k in ("endval", "occbin_constraints", "osr", "discretionary_policy"):
        if k in m.later:
            raise S.NeedsDynare(f"Line {m.later[k][0][0]}: {k} needs full Dynare.")
    return S.stochastic(m)


def value(m, text, line=0):
    return m.number(str(text), line, getattr(m, "par_extra", {}))


def basics(m, z):
    """The parts of a result that every method shows."""
    return {"ok": True, "solver": "browser", "notes": list(m.notes), "steady_state": [{"name": v, "value": S._n(z[i])} for i, v in enumerate(m.endo)],
            "parameters": [{"name": k, "value": S._n(v)} for k, v in m.par.items()], "shocks": list(m.exo), "irfs": []}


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

    def newton(self, Y, X, most=60, tol=1e-9):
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
            except RuntimeError:
                return None
            if not np.all(np.isfinite(d)):
                return None
            t, old = 1.0, np.sum(R * R)
            while True:
                Z = Y.copy(); Z[1:-1] += t * d
                R2 = self.residual(Z, X)
                if np.all(np.isfinite(R2)) and (np.sum(R2 * R2) < old or np.max(np.abs(R2)) < tol):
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
        res["notes"].append(f"In the last period the economy is still {100 * far:.2g}% away from its steady state. Use more periods.")
    shown = [i for i, v in enumerate(m.endo)]
    res["simulation"] = {"kind": "perfect_foresight", "periods": T, "variables": [{"name": m.endo[i], "values": [float(v) for v in Y[:, i]], "start": float(first[i]), "end": float(last[i])} for i in shown],
                         "shocks": [{"name": v, "values": [float(x0[j])] + [float(q) for q in X[:, j]] + [float(x1[j])]} for j, v in enumerate(m.exo)]}
    res["log"] = "\n".join(["OES browser solver: perfect-foresight simulation (Newton steps for all periods together)", "", f"Periods: {T}", f"Largest residual of the equations: {np.max(np.abs(R)):.3g}", "",
                            f"{'VARIABLE':<16}{'START':>14}{'PERIOD 1':>14}{'PERIOD ' + str(min(10, T)):>14}{'STEADY STATE':>14}", *[f"{m.endo[i]:<16}{Y[0, i]:>14.6f}{Y[1, i]:>14.6f}{Y[min(10, T), i]:>14.6f}{last[i]:>14.6f}" for i in shown]])
    return res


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
