"""Independent first-order solver for LINEAR Dynare models (model(linear)).
Parses the .mod file, builds A0 E[y(+1)] + A1 y + A2 y(-1) + B e = 0, solves by generalized eigenvalues
(no Dynare code involved), returns impulse responses. Used as the book's second, independent check."""
import re, math, sys, numpy as np, scipy.linalg as sla, sympy as sp
def _clean(t):
    t = re.sub(r"\blambda\b", "lambda_", t); t = re.sub(r"//.*", "", t); t = re.sub(r"/\*.*?\*/", "", t, flags=re.S); return t
def parse(path, override=None):
    t = _clean(open(path).read())
    var = re.search(r"\bvar\b([^;]*);", t).group(1).split()
    exo = re.search(r"\bvarexo\b([^;]*);", t).group(1).split()
    par = re.search(r"\bparameters\b([^;]*);", t).group(1).split()
    pre = t[:t.index("model")]
    env = {k: getattr(math, k) for k in ("exp", "log", "sqrt")}
    for stmt in pre.split(";"):
        m = re.match(r"\s*(\w+)\s*=\s*(.+)$", stmt, flags=re.S)
        if m and m.group(1) in par: env[m.group(1)] = eval(m.group(2), {}, env)
    if override: env.update(override)  # override must come AFTER; recompute dependent params not supported
    mod = re.search(r"model\s*\(\s*linear\s*\)\s*;(.*?)\bend\s*;", t, flags=re.S).group(1)
    eqs = [e.strip() for e in mod.split(";") if "=" in e]
    sh = re.search(r"\bshocks\s*;(.*?)\bend\s*;", t, flags=re.S).group(1)
    std = {}
    for m in re.finditer(r"var\s+(\w+)\s*;\s*stderr\s+([^;]+);", sh): std[m.group(1)] = eval(m.group(2), {}, env)
    for m in re.finditer(r"var\s+(\w+)\s*=\s*([^;]+);", sh): std[m.group(1)] = math.sqrt(eval(m.group(2), {}, env))
    return var, exo, env, eqs, std
def build(var, exo, env, eqs):
    n = len(var); sy = {v: sp.Symbol(v) for v in var}; sl = {v: sp.Symbol(v + "__m") for v in var}
    sf = {v: sp.Symbol(v + "__p") for v in var}; se = {e: sp.Symbol(e) for e in exo}
    loc = {**sy, **{k + "__m": s for k, s in sl.items()}, **{k + "__p": s for k, s in sf.items()}, **se}
    A0, A1, A2 = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n)); B = np.zeros((n, len(exo)))
    pars = {k: v for k, v in env.items() if k not in ("exp", "log", "sqrt")}
    for i, eq in enumerate(eqs):
        eq = re.sub(r"(\w+)\(\+1\)", r"\1__p", eq); eq = re.sub(r"(\w+)\(-1\)", r"\1__m", eq)
        l, r = eq.split("=", 1)
        ex = sp.sympify(l, locals={**loc, **pars}) - sp.sympify(r, locals={**loc, **pars})
        for j, v in enumerate(var):
            A0[i, j] = float(sp.diff(ex, sf[v])); A1[i, j] = float(sp.diff(ex, sy[v])); A2[i, j] = float(sp.diff(ex, sl[v]))
        for j, e in enumerate(exo): B[i, j] = float(sp.diff(ex, se[e]))
    return A0, A1, A2, B
def solve(A0, A1, A2, B, tol=1e-8):
    n = A0.shape[0]; I = np.eye(n); Z = np.zeros((n, n))
    Aa = np.block([[Z, I], [-A2, -A1]]); Bb = np.block([[I, Z], [Z, A0]])
    w, V = sla.eig(Aa, Bb)
    fin = np.isfinite(w) & (np.abs(w) <= 1 + tol)
    ns = int(fin.sum()); nex = int((np.isfinite(w) & (np.abs(w) > 1 + tol)).sum())
    if ns != n: raise RuntimeError(f"Blanchard-Kahn fails in own solver: {ns} non-explosive roots for {n} variables")
    Vs = V[:n, fin]; P = (Vs @ np.diag(w[fin]) @ np.linalg.inv(Vs)).real
    Q = -np.linalg.solve(A0 @ P + A1, B)
    return P, Q, w
def irfs(path, T=40, override=None):
    var, exo, env, eqs, std = parse(path, override); A0, A1, A2, B = build(var, exo, env, eqs)
    P, Q, w = solve(A0, A1, A2, B); out = {}
    for j, e in enumerate(exo):
        y = Q[:, j] * std.get(e, 1.0); rows = [y]
        for _ in range(T - 1): y = P @ y; rows.append(y)
        out[e] = np.array(rows)
    return var, out
def compare(path, csv_prefix, T=40):
    """max |own - Dynare| over all variables, periods and shocks (Dynare IRFs from results/irf_<tag>_<shock>.csv)"""
    import pandas as pd
    var, own = irfs(path, T); worst = 0.0; per = {}
    for e, M in own.items():
        d = pd.read_csv(f"{csv_prefix}_{e}.csv")
        for v in d.columns:
            k = var.index(v); diff = np.abs(M[:len(d), k] - d[v].values).max(); per[(e, v)] = diff; worst = max(worst, diff)
    return worst, per
if __name__ == "__main__":
    print(compare(sys.argv[1], sys.argv[2])[0])
