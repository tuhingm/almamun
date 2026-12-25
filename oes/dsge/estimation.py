# Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
"""OES DSGE solver, third part: maximum likelihood and Bayesian estimation of a linearized DSGE model.

    job = Estimation(text, files)       files: {"name": bytes} of the user's data (csv, xlsx, mat or m)
    while not job.done: job.step(0.5)   does about half a second of work; job.stage and job.share tell how far it is
    job.result()                        the dict of solver.stochastic at the estimate, plus "estimation"

The likelihood comes from the Kalman filter in innovations form, started from the stationary distribution (Dynare's lik_init=1).
Priors follow Dynare's parameterization (mean and standard deviation). The posterior mode is found with a BFGS method that accepts
infinite values. The draws come from random-walk Metropolis-Hastings in unbounded coordinates (log or logit, with the Jacobian); the
proposal starts from the inverse Hessian at the mode, is adapted while the dropped draws are made, and stays fixed afterwards.
tools/test_dsge_methods.py compares log likelihood, log prior, mode, smoothed shocks and Laplace approximation with Dynare 6."""
import io
import math
import re
import time
import zipfile

import numpy as np
from scipy import linalg, optimize, special, stats

S = None            # the solver module, set by solver
SHAPES = {"beta_pdf": "beta", "gamma_pdf": "gamma", "normal_pdf": "normal", "uniform_pdf": "uniform", "inv_gamma_pdf": "inv_gamma", "inv_gamma1_pdf": "inv_gamma", "inv_gamma2_pdf": "inv_gamma2"}
POTRF, TRTRS = linalg.lapack.dpotrf, linalg.lapack.dtrtrs
NO = 1e300          # minus the log posterior where the model has no solution


# ------------------------------------------------------------------ data
def _xlsx(raw):
    """First sheet of an .xlsx file as rows of cells, with the standard library only."""
    from xml.etree import ElementTree as ET
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    z = zipfile.ZipFile(io.BytesIO(raw)); names = z.namelist()
    text = ["".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)] if "xl/sharedStrings.xml" in names else []
    sheet = min((n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)), key=lambda n: int(re.search(r"(\d+)\.xml", n).group(1)))
    rows = []
    for r in ET.fromstring(z.read(sheet)).iter("{%s}row" % ns["m"]):
        row = {}
        for c in r.findall("m:c", ns):
            col = 0
            for ch in re.match(r"[A-Z]+", c.get("r", "A1")).group(0):
                col = col * 26 + ord(ch) - 64
            v, kind = c.find("m:v", ns), c.get("t")
            row[col - 1] = text[int(v.text)] if kind == "s" and v is not None else "".join(t.text or "" for t in c.iter("{%s}t" % ns["m"])) if kind == "inlineStr" else v.text if v is not None else ""
        rows.append([row.get(i, "") for i in range(max(row, default=-1) + 1)])
    return rows


def read_data(name, raw, wanted):
    """Columns with the names in wanted, as an array periods x names; empty cells are NaN."""
    low = name.lower()
    if low.endswith(".mat"):
        from scipy.io import loadmat
        d = {k: np.asarray(v, float).reshape(-1) for k, v in loadmat(io.BytesIO(raw)).items() if not k.startswith("__") and np.issubdtype(np.asarray(v).dtype, np.number)}
    elif low.endswith(".m"):
        d = {k: np.array([float(x) if x.lower() != "nan" else math.nan for x in re.split(r"[\s,;]+", re.sub(r"%[^\n]*|\.\.\.", " ", v).strip()) if x]) for k, v in re.findall(r"([A-Za-z_]\w*)\s*=\s*\[(.*?)\]", raw.decode("utf-8", "replace"), re.S)}
    else:
        if raw[:2] == b"PK":
            rows = _xlsx(raw)
        else:
            text = raw.decode("utf-8-sig", "replace").strip()
            head = text.split("\n", 1)[0]
            sep = max(",;\t", key=head.count) if max(head.count(c) for c in ",;\t") else None
            rows = [[c.strip().strip('"') for c in (r.split(sep) if sep else r.split())] for r in text.splitlines() if r.strip()]
        if not rows:
            raise S.ModError(f"The data file {name} is empty.")
        head, d = [str(c).strip() for c in rows[0]], {}

        def num(x):
            try:
                return float(str(x).replace(",", ".") if sep_is_semicolon else x)
            except ValueError:
                return math.nan
        sep_is_semicolon = raw[:2] != b"PK" and sep == ";"
        for i, h in enumerate(head):
            d[h] = np.array([num(r[i]) if i < len(r) else math.nan for r in rows[1:]])
    missing = [v for v in wanted if v not in d]
    if missing:
        raise S.ModError(f"The data file {name} has no column named {', '.join(missing)}. It has: {', '.join(list(d)[:20])}. The columns must have the names given in varobs.")
    size = {len(d[v]) for v in wanted}
    if len(size) > 1:
        raise S.ModError("The observed series have different lengths.")
    Y = np.column_stack([d[v] for v in wanted])
    good = np.where(np.any(np.isfinite(Y), axis=1))[0]
    if not len(good):
        raise S.ModError(f"The data file {name} has no numbers for {', '.join(wanted)}.")
    return Y[:good[-1] + 1]


# ------------------------------------------------------------------ priors
class Prior:
    """One estimated parameter: where it goes in the model, its prior and its bounds."""

    def __init__(self, kind, names, shape, mean, sd, p3, p4):
        self.kind, self.names, self.shape = kind, names, shape
        self.label = {"param": names[0], "stderr": f"stderr {names[0]}", "corr": f"corr {', '.join(names)}"}[kind]
        self.mean, self.sd, self.p3, self.p4, self.start, self.lb, self.ub, self.scale = mean, sd, p3, p4, None, None, None, None
        self.dist, inf = None, math.inf
        if shape == "uniform":
            if p3 is not None and p4 is not None:
                a, b = p3, p4
            else:
                a, b = mean - math.sqrt(3) * sd, mean + math.sqrt(3) * sd
            self.dist, self.mean, self.sd, self.support = stats.uniform(a, b - a), (a + b) / 2, (b - a) / math.sqrt(12), (a, b)
        elif shape == "normal":
            self.dist, self.support = stats.norm(mean, sd), (-inf if p3 is None else p3, inf if p4 is None else p4)
        elif shape == "beta":
            a, b = 0.0 if p3 is None else p3, 1.0 if p4 is None else p4
            mu, v = (mean - a) / (b - a), (sd / (b - a)) ** 2
            if not 0 < mu < 1 or v >= mu * (1 - mu):
                raise S.ModError(f"The beta prior of {self.label} is not possible: the mean must lie between {a:g} and {b:g}, and the standard deviation is too large for it.")
            k = mu * (1 - mu) / v - 1
            self.dist, self.support = stats.beta(mu * k, (1 - mu) * k, a, b - a), (a, b)
        elif shape == "gamma":
            a = p3 or 0.0
            if mean <= a:
                raise S.ModError(f"The gamma prior of {self.label} needs a mean above {a:g}.")
            th = sd ** 2 / (mean - a)
            self.dist, self.support = stats.gamma((mean - a) / th, a, th), (a, inf)
        elif shape in ("inv_gamma", "inv_gamma2"):
            a = p3 or 0.0; mu = mean - a
            if mu <= 0:
                raise S.ModError(f"The inverse gamma prior of {self.label} needs a positive mean.")
            if shape == "inv_gamma2":
                nu, s = (4.0, 2 * mu) if math.isinf(sd) else (2 * (2 + mu * mu / sd ** 2), 2 * mu * (1 + mu * mu / sd ** 2))
                self.dist = stats.invgamma(nu / 2, a, s / 2)
            else:                                                  # x with 1/x^2 gamma: nu solves the ratio of the moments
                if math.isinf(sd):
                    nu, s = 2.0, 2 * mu * mu / math.pi
                else:
                    ratio = lambda v: math.log(2 / (v - 2)) + 2 * (special.gammaln(v / 2) - special.gammaln((v - 1) / 2)) - math.log1p(sd ** 2 / mu ** 2)
                    hi = 4.0
                    while ratio(hi) > 0 and hi < 1e9:
                        hi *= 2
                    nu = optimize.brentq(ratio, 2 + 1e-12, hi, xtol=1e-13, rtol=1e-14); s = (sd ** 2 + mu ** 2) * (nu - 2)
                self.nu, self.s = nu, s
            self.support = (a, inf)
        else:
            self.support = (0.0, inf) if kind == "stderr" else (-1.0, 1.0) if kind == "corr" else (-inf, inf)
        self.a = self.support[0]
        # constants of the log density, so that one evaluation needs no scipy object
        d = self.dist
        if shape == "beta":
            p, q = d.args[:2]; self.c = (p, q, self.support[0], self.support[1], -special.betaln(p, q) - (p + q - 1) * math.log(self.support[1] - self.support[0]))
        elif shape == "gamma":
            k, _, th = d.args; self.c = (k, th, -special.gammaln(k) - k * math.log(th))
        elif shape == "inv_gamma":
            self.c = (self.nu, self.s, math.log(2) - special.gammaln(self.nu / 2) - self.nu / 2 * math.log(2 / self.s))
        elif shape == "inv_gamma2":
            k, _, th = d.args; self.c = (k, th, k * math.log(th) - special.gammaln(k))

    def logpdf(self, x):
        lo, hi = self.support
        if x < lo or x > hi:
            return -math.inf
        if self.shape is None:
            return 0.0
        if self.shape == "uniform":
            return -math.log(hi - lo)
        if self.shape == "normal":
            return -0.5 * ((x - self.mean) / self.sd) ** 2 - math.log(self.sd) - 0.5 * math.log(2 * math.pi)
        x -= self.a
        if self.shape == "beta":
            p, q, a, b, c = self.c
            return c + (p - 1) * math.log(x) + (q - 1) * math.log(b - a - x) if 0 < x < b - a else -math.inf
        if x <= 0:
            return -math.inf
        if self.shape == "gamma":
            k, th, c = self.c
            return c + (k - 1) * math.log(x) - x / th
        if self.shape == "inv_gamma":
            nu, s, c = self.c
            return c - (nu + 1) * math.log(x) - 0.5 * s / (x * x)
        k, th, c = self.c
        return c - (k + 1) * math.log(x) - th / x

    def bounds(self, trunc=1e-10):
        """Where the search stays: the prior between two far quantiles, as Dynare's prior_trunc, and the bounds of the file."""
        lo, hi = self.support
        if self.shape == "inv_gamma":
            g = stats.gamma(self.nu / 2, 0, 2 / self.s); lo, hi = self.a + g.ppf(1 - trunc) ** -0.5, self.a + g.ppf(trunc) ** -0.5
        elif self.shape and self.shape != "uniform":
            lo, hi = max(lo, self.dist.ppf(trunc)), min(hi, self.dist.ppf(1 - trunc))
        if self.kind == "stderr":
            lo = max(lo, 0.0)
        if self.kind == "corr":
            lo, hi = max(lo, -1.0), min(hi, 1.0)
        return max(lo, -math.inf if self.lb is None else self.lb), min(hi, math.inf if self.ub is None else self.ub)

    def draw(self, rng):
        if self.shape == "inv_gamma":
            return self.a + rng.gamma(self.nu / 2, 2 / self.s) ** -0.5
        return self.dist.rvs(random_state=rng) if self.dist is not None else None

    def curve(self, lo, hi, k=80):
        x = np.linspace(lo, hi, k)
        return x, np.exp([self.logpdf(v) for v in x])


def read_priors(m):
    """estimated_params, estimated_params_init and estimated_params_bounds."""
    def split(s, ln):
        q = re.match(r"(stderr|corr)\s+(.+)$", s, re.S)
        cells = [c.strip() for c in re.split(r",(?![^()]*\))", q.group(2) if q else s)]
        k = q.group(1) if q else "param"
        names = tuple(cells[:2] if k == "corr" else cells[:1]); rest = cells[2 if k == "corr" else 1:]
        for v in names:
            if v not in (m.par if k == "param" else m.exo + m.endo):
                raise S.ModError(f"Line {ln}: {v} is not a {'parameter' if k == 'param' else 'shock or an observed variable'} of the model.")
        return k, names, rest

    def number(c, ln):
        return None if c in ("", "[]") else m.number(c, ln, getattr(m, "par_extra", {}))
    out = {}
    for _, _, body in m.later["estimated_params"]:
        for ln, s in body:
            k, names, cells = split(s, ln)
            at = next((i for i, c in enumerate(cells) if c.lower() in SHAPES or c.lower().endswith("_pdf")), None)
            before, after = (cells, []) if at is None else (cells[:at], cells[at + 1:])
            if at is not None and cells[at].lower() not in SHAPES:
                raise S.NeedsDynare(f"Line {ln}: the prior {cells[at]} needs full Dynare.")
            b, a = [number(c, ln) for c in before], [number(c, ln) for c in after] + [None] * 5
            shape = SHAPES[cells[at].lower()] if at is not None else None
            if shape and shape != "uniform" and (a[0] is None or a[1] is None) or shape == "uniform" and (a[0] is None or a[1] is None) and (a[2] is None or a[3] is None):
                raise S.ModError(f"Line {ln}: the prior of {names[0]} needs a mean and a standard deviation.")
            q = Prior(k, names, shape, a[0], a[1], a[2], a[3]); q.scale = a[4]; q.line = ln
            q.start = b[0] if b else None
            if len(b) > 2:
                q.lb, q.ub = b[1], b[2]
            out[(k, names)] = q
    for _, opt, body in m.later.get("estimated_params_init", []):
        if "use_calibration" in opt:
            for q in out.values():
                if q.kind == "param":
                    q.start = m.par[q.names[0]]
                elif q.kind == "stderr" and ("var", q.names[0], q.names[0]) in m.cov:
                    q.start = math.sqrt(m.cov[("var", q.names[0], q.names[0])])
        for ln, s in body:
            k, names, cells = split(s, ln)
            if (k, names) in out and cells:
                out[(k, names)].start = number(cells[0], ln)
    for _, _, body in m.later.get("estimated_params_bounds", []):
        for ln, s in body:
            k, names, cells = split(s, ln)
            if (k, names) in out and len(cells) > 1:
                out[(k, names)].lb, out[(k, names)].ub = number(cells[0], ln), number(cells[1], ln)
    if not out:
        raise S.ModError("The estimated_params block is empty.")
    shapes = [q.shape is None for q in out.values()]
    if any(shapes) and not all(shapes):
        raise S.ModError("Some parameters in estimated_params have a prior and some have none. Give all of them a prior, or none (maximum likelihood).")
    return list(out.values())


# ------------------------------------------------------------------ the likelihood
class Likelihood:
    def __init__(self, m, priors, Y, opt, presample=0, lik_init=1, demean=False):
        self.m, self.priors, self.presample, self.lik_init = m, priors, presample, lik_init
        self.obs = [m.endo.index(v) for v in m.observed]
        self.demean = demean
        self.Y = Y - np.nanmean(Y, axis=0) if demean else Y
        self.full = np.all(np.isfinite(self.Y))
        self.z = None
        if m.ssm:
            self.block = self.compile_steady()
        self.calls, self.logs = 0, False

    def compile_steady(self):
        """steady_state_model as one Python function: assignments one after another."""
        m, slot, codes = self.m, {}, []
        extra = getattr(m, "par_extra", {})
        plist = list(m.par)

        def resolve(n, k, ln):
            if n in slot:
                return f"v[{slot[n]}]"
            if n in m.par:
                return f"p[{plist.index(n)}]"
            if n in extra:
                return f"complex({float(extra[n])!r})"
            if n in m.exo:
                return "complex(0.0)"
            if n == "pi":
                return f"complex({math.pi!r})"
            raise S.ModError(f"Line {ln}: {n} has no value yet.")
        for ln, name, e in m.ssm:
            codes.append(S.Expr(e, resolve, ln).code)
            slot.setdefault(name, len(slot)); codes[-1] = f" v[{slot[name]}]={codes[-1]}"
        env = {"_f_" + k: v for k, v in S.FUN.items()}; env.update(_pow=S._pow, complex=complex, __builtins__={})
        exec(compile("def g(p,v):\n" + "\n".join(codes) + "\n return v", "<steady>", "exec"), env)
        self.slot = slot
        self.zmap = [(i, slot[self.m.aux.get(n, n) or ""]) for i, n in enumerate(m.names) if (m.aux.get(n, n) or "") in slot]
        self.pmap = [(n, slot[n]) for n in m.par if n in slot]
        return env["g"]

    def put(self, th):
        """Writes the parameters into the model; returns the variances of the measurement errors."""
        m, me = self.m, np.zeros(len(self.obs))
        for q, v in zip(self.priors, th):
            if q.kind == "param":
                m.par[q.names[0]] = float(v)
            elif q.kind == "stderr":
                if q.names[0] in m.exo:
                    m.cov[("var", q.names[0], q.names[0])] = float(v) ** 2
                else:
                    me[m.observed.index(q.names[0])] = float(v) ** 2
            else:
                m.cov[("corr",) + q.names] = float(v)
        return me

    def steady(self):
        m = self.m
        if m.ssm:
            v = self.block([complex(x) for x in m.par.values()], [0j] * len(self.slot))
            for n, k in self.pmap:
                m.par[n] = v[k].real
            z = np.zeros(len(m.names))
            for i, k in self.zmap:
                z[i] = v[k].real
            m.exo0 = [0.0] * len(m.exo)
            c = [complex(x) for x in z]
            r = max(abs(x) for x in m.f(c, c, c, [0j] * len(m.exo), [complex(x) for x in m.par.values()], c))
            if not r < 1e-5:
                raise S.ModError("The steady_state_model block does not solve the model.")
            return z
        if self.z is None:
            z = m.steady()
        else:
            names = {n: v for n, v in zip(m.names, self.z)}
            z = m.steady([], {n: names[n] for n in m.endo})
        self.z = z
        return z

    def solution(self, th):
        me = self.put(th)
        old = self.m.steady
        z = self.steady()
        try:
            self.m.steady = lambda *a, **k: z
            sol = self.m.solve()
        finally:
            del self.m.steady
        if "G" not in sol:
            return None
        if self.logs:                                               # loglinear: every variable in logarithms
            if np.any(z <= 0):
                raise S.ModError("The loglinear option needs a positive steady state for every variable: " + ", ".join(n for n, v in zip(self.m.names, z) if v <= 0) + ".")
            sol = {**sol, "z": np.log(z), "G": sol["G"] / z[:, None] * z[sol["P"]][None, :], "H": sol["H"] / z[:, None]}
        return sol, S._sigma(self.m), me

    def loglik(self, th, keep=False):
        got = self.solution(th)
        if got is None:
            return -math.inf
        sol, Sig, me = got
        if me.any() is False and np.any(np.diag(Sig) < 0):
            return -math.inf
        G, H, P, o = sol["G"], sol["H"], sol["P"], self.obs
        T, R, Z, D = G[P], H[P], G[o], H[o]
        Q, C, F0 = R @ Sig @ R.T, R @ Sig @ D.T, D @ Sig @ D.T + np.diag(me)
        d = np.zeros(len(o)) if self.demean else sol["z"][o]
        if len(P) == 0:
            V = np.zeros((0, 0))
        elif self.lik_init in (2, 3):
            V = np.zeros((len(P), len(P)))                       # set in wide() and diffuse(), as in Dynare
        else:
            V, A = Q.copy(), T
            for _ in range(60):                                  # stationary variance, by doubling
                step = A @ V @ A.T; V = V + step
                if not np.isfinite(step).all() or np.abs(V).max(initial=0) > 1e12:
                    raise S.ModError("unit root")
                if np.abs(step).max(initial=0) <= 1e-14 * np.abs(V).max(initial=0):
                    break
                A = A @ A
        E = self.Y - d
        if self.lik_init == 2 and len(P):
            a, V, first = self.wide(E[0], P, np.diag(me).diagonal())
            value = first + self.filter(E, T, Z, Q, C, F0, V, a, 1)
            if keep:
                self.a1 = a
        elif self.lik_init == 3 and len(P):
            first, a, V, begin, wideV = self.diffuse(E, T, Z, R, D, Sig, me, Q)
            value = first + self.filter(E, T, Z, Q, C, F0, V, a, begin); V = wideV
        else:
            value = self.filter(E, T, Z, Q, C, F0, V)
        if keep:
            self.last = dict(sol=sol, Sig=Sig, me=me, T=T, R=R, Z=Z, D=D, V=V, E=E, d=d)
        return value

    def wide(self, v, P, me):
        """lik_init=2 as in Dynare: in period 1 every variable has variance 10. Returns the state after period 1 and the first term."""
        g, a, V = np.isfinite(v), np.zeros(len(P)), 10.0 * np.eye(len(P))
        F = 10.0 + me[g]
        for i, o in enumerate(self.obs):
            if g[i] and o in P:
                k = list(P).index(o); a[k] = 10 / (10 + me[i]) * v[i]; V[k, k] = 10 - 100 / (10 + me[i])
        return a, V, -0.5 * float(np.log(F).sum() + g.sum() * math.log(2 * math.pi) + (v[g] ** 2 / F).sum()) if self.presample < 1 else 0.0

    def diffuse(self, E, T, Z, R, D, Sig, me, Q):
        """diffuse_filter (lik_init=3): the states with a unit root start with an infinite variance, the others from their stationary distribution.
        The exact filter of Koopman and Durbin, one observation at a time, until the infinite part is gone."""
        n, ne = len(T), R.shape[1]
        S1, U, k = linalg.schur(T, output="real", sort=lambda re, im=0.0: math.hypot(re, im) > 0.999999)
        if k and np.max(np.abs(np.linalg.eigvals(S1[:k, :k]))) > 1 + 1e-6:
            raise S.ModError("unit root")
        U1, U2 = U[:, :k], U[:, k:]; A = S1[k:, k:]; W = U2.T @ Q @ U2
        for _ in range(60):
            step = A @ W @ A.T; W = W + step
            if np.abs(step).max(initial=0) <= 1e-14 * np.abs(W).max(initial=0):
                break
            A = A @ A
        zero = np.zeros((n, ne)); Ps, Pi = np.block([[U2 @ W @ U2.T, zero], [zero.T, Sig]]), np.block([[U1 @ U1.T, zero], [zero.T, np.zeros((ne, ne))]])
        big = Ps[:n, :n] + 10 * max(np.abs(Q).max(initial=0), 1e-12) * Pi[:n, :n]                # for the smoother
        self.free = U1
        ZZ, TT = np.hstack([Z, D]), np.hstack([T, R]); a, out, t, l2 = np.zeros(n + ne), 0.0, 0, math.log(2 * math.pi)
        while t < len(E) and np.abs(Pi).max(initial=0) > 1e-9:
            for i, y in enumerate(E[t]):
                if not math.isfinite(y):
                    continue
                z = ZZ[i]; Ms, Mi = Ps @ z, Pi @ z; Fs, Fi, v = float(z @ Ms) + me[i], float(z @ Mi), y - float(z @ a)
                if Fi > 1e-8:
                    K = Mi / Fi; a = a + K * v; X = np.outer(Ms, K); Ps = Ps + Fs * np.outer(K, K) - X - X.T; Pi = Pi - np.outer(K, Mi); add = math.log(Fi) + l2
                elif Fs > 1e-12 * max(1e-300, np.abs(Q).max(initial=0)):
                    K = Ms / Fs; a = a + K * v; Ps = Ps - np.outer(K, Ms); add = math.log(Fs) + l2 + v * v / Fs
                else:
                    return -math.inf, a[:n], Ps[:n, :n], len(E), big
                if t >= self.presample:
                    out -= 0.5 * add
            s = TT @ a; Ps1, Pi1 = TT @ Ps @ TT.T, T @ Pi[:n, :n] @ T.T; a = np.r_[s, np.zeros(ne)]
            Ps, Pi = np.block([[(Ps1 + Ps1.T) / 2, zero], [zero.T, Sig]]), np.block([[(Pi1 + Pi1.T) / 2, zero], [zero.T, np.zeros((ne, ne))]]); t += 1
        return out, a[:n], Ps[:n, :n], t, big

    def filter(self, E, T, Z, Q, C, F0, P, a0=None, start=0):
        """Log likelihood; the state is the vector of predetermined variables of the period before."""
        n, k = E.shape
        m, a, out, steady = len(T), np.zeros(len(T)) if a0 is None else a0, 0.0, False
        l2 = math.log(2 * math.pi)
        if not m:                                                  # no state variables: independent periods
            T, Z, Q, C, P, a, m = np.zeros((1, 1)), np.zeros((k, 1)), np.zeros((1, 1)), np.zeros((1, k)), np.zeros((1, 1)), np.zeros(1), 1
        if self.full:
            A, W, limit = np.asfortranarray(np.vstack([T, Z])), np.block([[Q, C], [C.T, F0]]), 1e-10 * max(1e-300, np.abs(P).max())
            At = A.T
            for t in range(start, n):
                if not steady:
                    X = A @ P @ At + W
                    L, bad = POTRF(X[m:, m:], 1)
                    if bad:
                        return -math.inf
                    B, bad = TRTRS(L, X[m:, :m], 1); d = math.prod(L.diagonal().tolist())
                    if bad or not d > 0:
                        return -math.inf
                    ld, P2 = 2 * math.log(d) + k * l2, X[:m, :m] - B.T @ B
                    if t % 5 == 4:
                        steady = abs(P2 - P).max() < limit
                    P = P2
                    if steady:
                        Li = TRTRS(L, np.eye(k), 1)[0]
                w = TRTRS(L, E[t] - Z @ a, 1)[0] if not steady else Li @ (E[t] - Z @ a)
                if t >= self.presample:
                    out -= 0.5 * (ld + float(w @ w))
                a = T @ a + B.T @ w
            self.tail = a, P
            return float(out) if math.isfinite(out) else -math.inf
        for t in range(start, n):
            v = E[t] - Z @ a; g = np.isfinite(v)
            if g.any():
                v = v[g]; Zg = Z[g]; PZ = P @ Zg.T; F = Zg @ PZ + F0[np.ix_(g, g)]; F = (F + F.T) / 2
                L, bad = POTRF(F, 1)
                if bad:
                    return -math.inf
                B = TRTRS(L, (T @ PZ + C[:, g]).T, 1)[0]; w = TRTRS(L, v, 1)[0]
                if t >= self.presample:
                    out -= 0.5 * (2 * np.log(np.diag(L)).sum() + g.sum() * l2 + w @ w)
                a = T @ a + B.T @ w; P = T @ P @ T.T + Q - B.T @ B
            else:
                a = T @ a; P = T @ P @ T.T + Q
            P = (P + P.T) / 2
        self.tail = a, P
        return float(out) if math.isfinite(out) else -math.inf

    def logprior(self, th):
        return sum(q.logpdf(float(v)) for q, v in zip(self.priors, th))

    def cost(self, th):
        """Minus the log posterior (or likelihood). NO where there is no unique stable solution."""
        self.calls += 1
        p = self.logprior(th)
        if not math.isfinite(p):
            return NO
        try:
            with np.errstate(all="ignore"):
                v = self.loglik(th)
        except (S.ModError, S.NeedsDynare, np.linalg.LinAlgError, ZeroDivisionError, OverflowError, ValueError):
            return NO
        return -(v + p) if math.isfinite(v) else NO

    def ahead(self, periods):
        """Mean and standard deviation of the observed variables after the last period, at the parameters of the last loglik(keep=True)."""
        q = self.last; (a, P), T, Z = self.tail, q["T"], q["Z"]
        if not len(T):
            return np.tile(q["d"], (periods, 1)), np.tile(np.sqrt(np.diag(q["D"] @ q["Sig"] @ q["D"].T)), (periods, 1))
        Q, F, mean, sd = q["R"] @ q["Sig"] @ q["R"].T, q["D"] @ q["Sig"] @ q["D"].T, [], []
        for _ in range(periods):
            mean.append(q["d"] + Z @ a); sd.append(np.sqrt(np.maximum(np.diag(Z @ P @ Z.T + F), 0))); a, P = T @ a, T @ P @ T.T + Q
        return np.array(mean), np.array(sd)

    def smooth(self):
        """Smoothed shocks and states at the last parameters given to loglik(keep=True)."""
        q = self.last
        T, R, Z, D, E = q["T"], q["R"], q["Z"], q["D"], q["E"]
        nP, ne = len(T), R.shape[1]
        TT, ZZ = np.block([[T, R], [np.zeros((ne, nP + ne))]]), np.hstack([Z, D])
        QQ = np.zeros((nP + ne,) * 2); QQ[nP:, nP:] = q["Sig"]
        P = QQ.copy(); P[:nP, :nP] = q["V"]; a = np.zeros(nP + ne); H = np.diag(q["me"])
        wide = self.lik_init == 2 and nP > 0
        if wide:                                                   # period 1 is the starting point
            a[:nP] = self.a1; first, E = E[0], E[1:]

        def forward(a, P):
            store = []
            for e in E:
                g = np.isfinite(e); Zg = ZZ[g]; v = e[g] - Zg @ a
                F = Zg @ P @ Zg.T + H[np.ix_(g, g)]; Fi = np.linalg.pinv((F + F.T) / 2) if g.any() else F
                K = TT @ P @ Zg.T @ Fi; store.append((a, P, Zg, v, Fi, TT - K @ Zg, g, e[g] - v))
                a, P = TT @ a + K @ v, TT @ P @ (TT - K @ Zg).T + QQ
            return store
        store = forward(a, P)
        if self.lik_init == 3 and nP and self.free.shape[1]:       # the start of the unit roots by generalized least squares: the exact diffuse smoother
            U1 = self.free; move = []
            for j in range(U1.shape[1]):
                b = a.copy(); b[:nP] += U1[:, j]; move.append(forward(b, P))
            V = [np.array([s[3] - q[t][3] for q in move]).T for t, s in enumerate(store)]
            M, c = sum(v.T @ s[4] @ v for v, s in zip(V, store)), sum(v.T @ s[4] @ s[3] for v, s in zip(V, store)); a[:nP] += U1 @ np.linalg.lstsq(M, c, rcond=None)[0]; store = forward(a, P)
        r, out = np.zeros(nP + ne), np.zeros((len(E), nP + ne))
        for t in range(len(E) - 1, -1, -1):
            a, P, Zg, v, Fi, L, g, _ = store[t]
            r = Zg.T @ Fi @ v + L.T @ r; out[t] = a + P @ r
        one = np.full(E.shape, np.nan)
        for t, s in enumerate(store):
            one[t] = ZZ @ s[0]
        if wide:
            idx, g = {v: k for k, v in enumerate(q["sol"]["P"])}, np.isfinite(first); f = 10.0 + q["me"]
            back = np.array([(first[i] - 10 * (r[idx[o]] if o in idx else 0.0)) / f[i] if g[i] else 0.0 for i, o in enumerate(self.obs)])
            out = np.vstack([np.r_[np.full(nP, np.nan), q["Sig"] @ (R.T @ r[:nP] + D.T @ back)], out]); one = np.vstack([np.zeros(len(self.obs)), one])
        return out[:, :nP], out[:, nP:], one


# ------------------------------------------------------------------ the search for the mode
class Free:
    """Unbounded coordinates: the logit between two bounds, the logarithm above or below one."""

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi
        both, low = np.isfinite(lo) & np.isfinite(hi), np.isfinite(lo) & ~np.isfinite(hi)
        up = ~np.isfinite(lo) & np.isfinite(hi)
        self.kind = np.where(both, 0, np.where(low, 1, np.where(up, 2, 3)))

    def slope(self, x):
        """dx/du"""
        with np.errstate(all="ignore"):
            return np.choose(self.kind, [(x - self.lo) * (self.hi - x) / (self.hi - self.lo), x - self.lo, self.hi - x, np.ones(len(x))])

    def back(self, x):
        with np.errstate(all="ignore"):
            t = np.clip((x - self.lo) / (self.hi - self.lo), 1e-12, 1 - 1e-12)
            return np.choose(self.kind, [np.log(t / (1 - t)), np.log(np.maximum(x - self.lo, 1e-300)), np.log(np.maximum(self.hi - x, 1e-300)), x])

    def out(self, u):
        with np.errstate(all="ignore"):
            s = special.expit(u); e = np.exp(np.clip(u, -700, 700))
            return np.choose(self.kind, [self.lo + (np.where(np.isfinite(self.hi), self.hi, 0) - np.where(np.isfinite(self.lo), self.lo, 0)) * s, self.lo + e, self.hi - e, u])


class Search(Free):
    """BFGS on minus the log posterior in unbounded coordinates; infinite values only shorten the step."""

    def __init__(self, f, x0, lo, hi):
        super().__init__(lo, hi)
        self.f = f
        self.u = self.back(np.asarray(x0, float)); self.v = f(x0); self.H = None; self.fails, self.done, self.rounds, self.gain = 0, False, 0, math.inf

    def g(self, u, v):
        """Gradient: one-sided differences while the steps still gain much, central differences near the mode."""
        out = np.zeros(len(u))
        for i in range(len(u)):
            h = 1e-5 * max(1.0, abs(u[i]))
            if self.gain > 0.05:
                a = u.copy(); a[i] += h / 10; fa = self.f(self.out(a))
                if fa < NO:
                    out[i] = (fa - v) / (h / 10)
                    continue
            a, b = u.copy(), u.copy(); a[i] += h; b[i] -= h
            fa, fb = self.f(self.out(a)), self.f(self.out(b))
            out[i] = (fa - fb) / (2 * h) if fa < NO and fb < NO else (fa - v) / h if fa < NO else (v - fb) / h if fb < NO else 0.0
        return out

    def start(self, u, v):
        """Gradient, and a diagonal guess of the inverse curvature from wider steps in every direction."""
        G, H = np.zeros(len(u)), np.zeros(len(u))
        for i in range(len(u)):
            h, c = 3e-3, 0.0
            for _ in range(3):
                a, b = u.copy(), u.copy(); a[i] += h; b[i] -= h; fa, fb = self.f(self.out(a)), self.f(self.out(b))
                if fa < NO and fb < NO:
                    G[i], c = (fa - fb) / (2 * h), (fa + fb - 2 * v) / h ** 2
                    break
                h /= 10
            H[i] = 1 / min(max(c, 0.3), 1e8) if c > 0 else 1 / max(3.0, abs(G[i]))
        return G, np.diag(H)

    def step(self):
        """One iteration."""
        u, v = self.u, self.v
        if self.H is None:
            self.G, self.H = self.start(u, v); self.fresh = True
        d = -self.H @ self.G
        if d @ self.G >= 0:
            self.G, self.H = self.start(u, v); self.fresh = True; d = -self.H @ self.G
        big = np.max(np.abs(d))
        if big > 2:
            d *= 2 / big
        t, slope, w = 1.0, self.G @ d, None
        for _ in range(28):
            w = self.f(self.out(u + t * d))
            if w <= v + 1e-4 * t * slope:
                break
            t /= 2 if w < NO else 3
        else:
            w = None
        self.rounds += 1
        if w is None or v - w < 1e-10 * max(1.0, abs(v)):
            if w is not None and w < v:
                self.u, self.v = u + t * d, w
            if self.fresh and self.fails >= 1 or self.fails >= 3:
                self.done = True
            self.fails += 1; self.H = None; self.gain = 0.0
            return
        if self.gain > 0.05 >= v - w:                               # from here on central differences: start again with them
            self.u, self.v, self.gain, self.H = u + t * d, w, 0.0, self.H; self.G = self.g(self.u, self.v)
            return
        self.gain = v - w if self.gain > 0.05 else 0.0
        new = u + t * d; G2 = self.g(new, w); s, y = new - u, G2 - self.G; sy = s @ y
        if sy > 1e-12:
            Hy = self.H @ y; self.H = self.H + (1 + y @ Hy / sy) * np.outer(s, s) / sy - (np.outer(Hy, s) + np.outer(s, Hy)) / sy
        self.fresh = False
        self.u, self.v, self.G = new, w, G2
        if self.rounds > 400:
            self.done = True


def hessian(f, x, v, lo, hi, scale):
    """Second derivatives of f at x (central differences); the step of each parameter raises f by about 0.1."""
    n = len(x); h = np.maximum(1e-3 * scale, 1e-6 * np.maximum(1e-3, np.abs(x))); I = np.eye(n)
    fp, fm = np.zeros(n), np.zeros(n)
    for i in range(n):
        room = min(x[i] - lo[i], hi[i] - x[i]) * 0.45; h[i] = min(h[i], room) if room > 0 else h[i]
        for q in range(30):
            fp[i], fm[i] = f(x + h[i] * I[i]), f(x - h[i] * I[i]); rise = (fp[i] + fm[i]) / 2 - v
            if rise > 1e6:                                         # one side has no solution: come closer
                h[i] /= 3; room = min(room, h[i]) if room > 0 else h[i]
                continue
            if 0.02 < rise < 0.3 or q > 20:
                break
            k = min(5.0, math.sqrt(0.1 / rise)) if rise > 1e-9 else 5.0
            if h[i] * k > room > 0:
                if h[i] >= room * 0.99:
                    break
                h[i] = room
            else:
                h[i] *= k
    H = np.zeros((n, n))
    for i in range(n):
        H[i, i] = (fp[i] + fm[i] - 2 * v) / h[i] ** 2
        for j in range(i):
            a, b = h[i] * I[i], h[j] * I[j]; same = f(x + a + b) + f(x - a - b)
            if same < 1e6:
                H[i, j] = (same - fp[i] - fm[i] - fp[j] - fm[j] + 2 * v) / (2 * h[i] * h[j])
            else:
                other = f(x + a - b) + f(x - a + b)
                H[i, j] = -(other - fp[i] - fm[i] - fp[j] - fm[j] + 2 * v) / (2 * h[i] * h[j]) if other < 1e6 else 0.0
            H[j, i] = H[i, j]
        yield H, (i + 1) * (i + 2) / (n * (n + 1))


# ------------------------------------------------------------------ the whole estimation, in small pieces of work
def _hpd(x, share):
    x = np.sort(x); k = max(1, int(round(share * len(x)))); w = x[k - 1:] - x[:len(x) - k + 1]; i = int(np.argmin(w))
    return float(x[i]), float(x[i + k - 1])


def _rhat(c):
    """Split R-hat and effective sample size of one parameter; c is chains x draws."""
    n = c.shape[1] // 2
    if n < 4:
        return math.nan, math.nan
    h = np.vstack([c[:, :n], c[:, -n:]]); k = len(h)
    W = h.var(axis=1, ddof=1).mean(); B = n * h.mean(axis=1).var(ddof=1); V = (n - 1) / n * W + B / n
    if W <= 0:
        return math.nan, math.nan
    e = h - h.mean(axis=1, keepdims=True); size = 2 ** int(math.ceil(math.log2(2 * n)))
    f = np.fft.rfft(e, size, axis=1); ac = np.fft.irfft(f * np.conj(f), size, axis=1)[:, :n].mean(axis=0) / n
    rho = 1 - (W - ac * n / (n - 1)) / V
    tau, t = 1.0, 1
    while t + 1 < n and rho[t] + rho[t + 1] > 0:
        tau += 2 * (rho[t] + rho[t + 1]); t += 2
    return math.sqrt(V / W), min(k * n / tau, float(k * n))


def _density(x, lo=None, hi=None, k=100):
    """Kernel density with the rule of thumb; mass beyond the bounds is reflected."""
    sd, iq = x.std(ddof=1), np.subtract(*np.percentile(x, [75, 25])) / 1.349
    s = min(sd, iq) if iq > 0 else sd
    if not s > 0:
        return [float(x[0])], [1.0]
    h = 0.9 * s * len(x) ** -0.2; a, b = x.min() - 3 * h, x.max() + 3 * h
    a, b = max(a, lo) if lo is not None and math.isfinite(lo) else a, min(b, hi) if hi is not None and math.isfinite(hi) else b
    g = np.linspace(a, b, k); y = x[::max(1, len(x) // 4000)]
    kern = lambda q: np.exp(-0.5 * ((g[:, None] - q[None, :]) / h) ** 2).sum(axis=1) / (len(y) * h * math.sqrt(2 * math.pi))
    d = kern(y)
    for w in (lo, hi):
        if w is not None and math.isfinite(w):
            d += kern(2 * w - y)
    return g.tolist(), d.tolist()


def marginal_density(draws, logpost):
    """Modified harmonic mean of Geweke (1999), averaged over the truncation 0.1, 0.2, ..., 0.9."""
    n, k = draws.shape
    mu, C = draws.mean(0), np.atleast_2d(np.cov(draws.T)); L = np.linalg.cholesky(C); w = np.linalg.solve(L, (draws - mu).T); q = (w * w).sum(0)
    ln = -0.5 * k * math.log(2 * math.pi) - np.log(np.diag(L)).sum() - 0.5 * q; out = []
    for p in np.arange(1, 10) / 10:
        inside = q <= stats.chi2.ppf(p, k); v = (ln - math.log(p) - logpost)[inside]
        if len(v):
            top = v.max(); out.append(-(top + math.log(np.exp(v - top).sum() / n)))
    return float(np.mean(out)) if out else math.nan


class Estimation:
    def __init__(self, text, files, settings=None):
        self.m = m = S.Model(text)
        if not m.later.get("estimated_params"):
            raise S.ModError("The file has no estimated_params block.")
        if not m.later.get("varobs"):
            raise S.ModError("Name the observed variables, for example: varobs y pi;")
        m.observed = m.later["varobs"][-1][2]
        for v in m.observed:
            if v not in m.endo:
                raise S.ModError(f"Line {m.later['varobs'][-1][0]}: the observed variable {v} is not declared in var.")
        ln, opt, self.shown = m.later["estimation"][-1] if m.later.get("estimation") else (0, {}, [])
        num = lambda k, d: float(m.number(str(opt[k]), ln, getattr(m, "par_extra", {}))) if k in opt and opt[k] is not True else d
        for k in ("dsge_var", "dsge_varlag", "particle_filter", "heteroskedastic_filter", "analytic_derivation_mode", "endogenous_prior", "bayesian_fevd"):
            if k in opt:
                raise S.NeedsDynare(f"Line {ln}: the estimation option {k} needs full Dynare.")
        if num("order", 1) > 1:
            raise S.NeedsDynare(f"Line {ln}: estimation at order {int(num('order', 1))} (particle filter) needs full Dynare.")
        if m.ramsey is not None:
            raise S.NeedsDynare("Estimation of a model with optimal policy needs full Dynare.")
        if "observation_trends" in m.steps:
            raise S.NeedsDynare("observation_trends needs full Dynare.")
        self.priors = read_priors(m); self.bayes = self.priors[0].shape is not None
        for q in self.priors:
            if q.kind == "stderr" and q.names[0] in m.endo and q.names[0] not in m.observed:
                raise S.ModError(f"{q.label}: a measurement error needs an observed variable (varobs).")
            if q.kind == "corr" and any(v in m.endo for v in q.names):
                raise S.NeedsDynare(f"{q.label}: correlated measurement errors need full Dynare.")
        name = str(opt.get("datafile", "")).strip("'\"")
        if not files:
            raise S.ModError(f"The estimation needs data: choose the file {name or 'with the observed variables'}.")
        base = re.sub(r"\.\w+$", "", name.split("/")[-1])
        pick = next((k for k in files if re.sub(r"\.\w+$", "", k) == base), next(iter(files)))
        Y = read_data(pick, files[pick], m.observed); self.file = pick
        a = int(num("first_obs", 1)); n = int(num("nobs", len(Y) - a + 1)); Y = Y[a - 1:a - 1 + n]
        logs = "loglinear" in opt
        if logs and "logdata" not in opt:
            if np.any(Y[np.isfinite(Y)] <= 0):
                raise S.ModError(f"Line {ln}: loglinear takes the logarithm of the data, but some values are zero or negative. Add the option logdata if the data are in logs already.")
            Y = np.log(Y)
        if len(Y) < 2 or len(m.observed) > int(np.count_nonzero([m.cov.get(("var", v, v), 0) for v in m.exo])) + sum(q.kind == "stderr" for q in self.priors) and not m.cov:
            raise S.ModError("There are too few observations.")
        self.like = Likelihood(m, self.priors, Y, opt, int(num("presample", 0)), 3 if "diffuse_filter" in opt else int(num("lik_init", 1)), num("prefilter", 0) == 1); self.like.logs = logs
        s = settings or {}
        self.chains, self.draws_wanted = max(1, int(s.get("chains") or num("mh_nblocks", 2))), int(s["draws"] if s.get("draws") is not None else num("mh_replic", 20000))
        if not self.bayes:
            self.draws_wanted = 0
        self.drop, self.conf, self.no_search = num("mh_drop", 0.5), num("mh_conf_sig", num("conf_sig", 0.9)), num("mode_compute", 5) == 0
        self.horizon, self.future = min(60, max(0, int(num("forecast", 8)))), None
        self.irf = int(num("irf", 40)); self.first_scale = num("mh_jscale", 0) if s.get("draws") is None else 0
        self.starts = min(20, max(1, int(s.get("starts") or 1)))
        self.seed = int(s.get("seed", 1)); self.rng = np.random.default_rng(self.seed)
        self.done, self.stage, self.share, self.stop, self.t0 = False, "Reading the model and the data", 0.0, False, time.time()
        self.work = self.run()

    def step(self, seconds=0.4):
        end = time.time() + seconds
        while not self.done and time.time() < end:
            try:
                self.stage, self.share = next(self.work)
            except StopIteration:
                self.done = True
        return {"done": self.done, "stage": self.stage, "share": round(float(self.share), 4)}

    # each yield: (what is going on, share done)
    def run(self):
        like, pr = self.like, self.priors
        lo, hi = (np.array(v, float) for v in zip(*[q.bounds() for q in pr]))
        x = np.array([q.start if q.start is not None else q.mean if q.mean is not None else self.current(q) for q in pr], float)
        low, high = np.where(np.isfinite(lo), lo, 0.0), np.where(np.isfinite(hi), hi, 0.0)
        low, high = np.where(np.isfinite(lo), low + 1e-8 * np.maximum(1, np.abs(low)), lo), np.where(np.isfinite(hi), high - 1e-8 * np.maximum(1, np.abs(high)), hi)
        inside = lambda x: np.minimum(np.maximum(x, low), high)
        self.x0 = x.copy(); x = inside(x)
        self.at_start = like.cost(x)
        if self.at_start >= NO and self.bayes:
            for i in range(1000):                               # the prior mean has no solution: start from a draw of the prior
                y = inside(np.array([q.draw(self.rng) for q in pr])); v = like.cost(y)
                if v < NO:
                    x = y
                    break
                if i % 20 == 0:
                    yield "Looking for a starting point with a unique stable solution", i / 1000
        if like.cost(x) >= NO:
            why = "The likelihood cannot be computed at the starting values. "
            try:
                got = like.solution(x)
                why += "The model has no unique stable solution there." if got is None else "Are there at least as many shocks and measurement errors as observed variables?"
                if got is not None:
                    like.loglik(x)
            except (S.ModError, ValueError, ZeroDivisionError, OverflowError) as e:
                why = why.split("values. ")[0] + "values. "
                why += "A state variable has a unit root. Use growth rates or stationary variables, or add the option diffuse_filter to estimation." if str(e) == "unit root" else str(e)
            raise S.ModError(why)
        width = lambda x: np.array([q.sd if q.sd is not None and math.isfinite(q.sd) else max(0.1 * abs(v), 1e-3) for q, v in zip(pr, x)])
        self.steps, self.again, self.modes = 0, 0, []
        def search(x, where=""):
            s = Search(like.cost, x, lo, hi)
            while not s.done:
                s.step(); yield "Searching for the " + ("posterior mode" if self.bayes else "maximum of the likelihood") + f" ({where}step {self.steps + s.rounds}, {'log posterior' if self.bayes else 'log likelihood'} {-s.v:.2f})", min(0.95, s.rounds / (8 * len(x)))
            self.steps += s.rounds
            return s.v, s.out(s.u)
        def others(x, v, count):
            """Searches from other points, the best of ten draws each; returns the highest peak."""
            for k in range(1, count):
                pool = []
                for i in range(200):
                    y = inside(np.array([q.draw(self.rng) if self.bayes else a + 0.5 * max(abs(a), 0.05) * self.rng.standard_normal() for q, a in zip(pr, self.x0)])); f = like.cost(y)
                    if f < NO:
                        pool.append((f, i, y))
                    if len(pool) >= 10:
                        break
                    if i % 20 == 0:
                        yield f"Looking for starting point {k + 1} of {count}", i / 200
                if pool:
                    f, y = yield from search(min(pool)[2], f"start {k + 1} of {count}, "); self.modes.append(f)
                    if f < v:
                        v, x = f, y
            return x
        while True:
            if not self.no_search:
                v, x = yield from search(x, f"start 1 of {self.starts}, " if self.starts > 1 and not self.again else "")
                if self.starts > 1 and not self.again:
                    self.modes = [v]; x = yield from others(x, v, self.starts)
            self.mode, self.fmode, w = x, like.cost(x), width(x)
            for H, sh in hessian(like.cost, x, self.fmode, lo, hi, w):
                yield "Curvature at the mode", sh
            e, U = np.linalg.eigh((H + H.T) / (2 * np.outer(1 / w, 1 / w)))              # in units of the prior standard deviation
            self.weak = bool(e.min() < 0.01); e = np.maximum(e, 1e-3)
            self.cov = (U / e) @ U.T * np.outer(w, w); self.mode_sd = np.sqrt(np.diag(self.cov))
            if self.weak and not self.modes and not self.no_search:       # a flat top or the edge of the region with a unique solution: is there a higher peak elsewhere?
                self.modes = [self.fmode]; y = yield from others(x, self.fmode, 4)
                if like.cost(y) < self.fmode - 1e-6:
                    x = y
                    continue
            better = yield from self.tune(x, lo, hi)
            if better is None or self.no_search or self.again >= 4:
                break
            x = better; self.again += 1                             # a random step found a higher point: search on from there
        k = len(x)
        self.laplace = 0.5 * k * math.log(2 * math.pi) + 0.5 * np.linalg.slogdet(self.cov)[1] - self.fmode
        self.draws = None
        if self.draws_wanted > 0:
            yield from self.sample(x, lo, hi)
        best = self.kept.mean(0) if self.draws is not None else x
        if self.draws is not None and like.cost(best) >= NO:
            best = x
        self.best = best
        if self.draws is not None:
            yield from self.bands()
        yield "Smoothed shocks", 1.0

    def current(self, q):
        """Starting value of a parameter without prior and without a value in estimated_params: its value in the file."""
        v = self.m.par[q.names[0]] if q.kind == "param" else math.sqrt(self.m.cov.get(("var", q.names[0], q.names[0]), 0.01)) if q.kind == "stderr" else 0.0
        return v

    def walk(self, x, lo, hi):
        """What the random walk needs: the coordinates, the log density there (with the Jacobian) and a proposal covariance from the curvature at the mode."""
        T = Free(lo, hi); d = T.slope(x)

        def cost(u):
            y = T.out(u); f = self.like.cost(y); g = T.slope(y)
            return (f, f - float(np.sum(np.log(g)))) if f < NO and np.all(g > 0) else (NO, NO)
        return T.back(x), cost, self.cov / np.outer(d, d), T

    def tune(self, x, lo, hi):
        """Random steps around the mode set the size of the proposals (about 30% are accepted). Returns a point that is clearly better than the mode, or None."""
        rng, k = self.rng, len(x); u, cost, Q, T = self.walk(x, lo, hi)
        L = np.linalg.cholesky(Q); c = self.first_scale or 2.38 / math.sqrt(k)
        y, v, top, n = u.copy(), cost(u)[1], (self.fmode, x), max(200, min(1000, self.draws_wanted // 10)) if self.draws_wanted else 150
        for i in range(n):
            w = y + c * (L @ rng.standard_normal(k)); f, g = cost(w)
            p = math.exp(min(0.0, v - g)) if f < NO else 0.0
            if rng.random() < p:
                y, v = w, g
            if f < top[0]:
                top = (f, T.out(w))
            c *= math.exp((p - 0.3) * 6 / (i + 10) ** 0.6)
            if i % 10 == 0:
                yield "Looking around the mode", i / n
        self.scale = c
        return top[1] if top[0] < self.fmode - 0.02 else None

    def sample(self, x, lo, hi):
        """Random-walk Metropolis-Hastings in unbounded coordinates, from starting points around the mode."""
        rng, k, c = self.rng, len(x), self.scale; u, cost, Q0, T = self.walk(x, lo, hi)
        L = np.linalg.cholesky(Q0); n, C = self.draws_wanted, self.chains
        X, V, U = np.zeros((C, n, k)), np.zeros((C, n)), np.zeros((C, n, k))
        at = []
        for j in range(C):                                       # spread starting points around the mode
            for spread in (2.0, 1.0, 0.5, 0.2, 0.0):
                w = u + spread * c * (L @ rng.standard_normal(k)); f, g = cost(w)
                if f < NO:
                    break
            at.append((w, f, g))
        done, began, drop = 0, time.time(), int(self.drop * n)
        renew = {int(q * drop) for q in (0.2, 0.45, 0.75)} if drop >= 300 else set()
        for i in range(n):
            rate = 0.0
            for j in range(C):
                y, _, v = at[j]; w = y + c * (L @ rng.standard_normal(k)); f, g = cost(w)
                if f < NO and math.log(rng.random()) < v - g:
                    at[j] = (w, f, g)
                rate += math.exp(min(0.0, v - g)) / C if f < NO else 0.0
                U[j, i], V[j, i] = at[j][0], at[j][1]; X[j, i] = T.out(U[j, i])
            done = i + 1
            if i < drop:                                         # the draws that are dropped improve the proposals; afterwards these stay fixed
                c *= math.exp((rate - 0.27) * 4 / (i + 20) ** 0.6)
                if done in renew and done * C > 12 * k:
                    Q = np.cov(U[:, done // 2:done].reshape(-1, k).T).reshape(k, k); share = min(0.9, done * C / 2 / (done * C / 2 + 20 * k))
                    try:
                        L = np.linalg.cholesky(share * Q + (1 - share) * Q0); c = 2.38 / math.sqrt(k)
                    except np.linalg.LinAlgError:
                        pass
            if self.stop and done >= 50:
                break
            if i % 5 == 0:
                left = (time.time() - began) / done * (n - done)
                yield f"Drawing from the posterior: {done:,} of {n:,} draws in each of {C} chain{'s' * (C > 1)}" + (f", about {left / 60:.0f} min left" if left > 90 else f", about {left:.0f} s left" if done > 20 else ""), done / n
        b = min(int(self.drop * done), done - 10); self.burn = b; self.scale = c
        moves = np.any(np.diff(X[:, max(b - 1, 0):done], axis=1) != 0, axis=2)
        self.draws, self.logs, self.accept = X[:, :done], V[:, :done], moves.mean(axis=1)
        self.kept, self.kept_log = X[:, b:done].reshape(-1, k), -V[:, b:done].reshape(-1)

    def bands(self):
        """Impulse responses over draws of the posterior (mean and band)."""
        m, n = self.m, len(self.kept); take = self.kept[np.linspace(0, n - 1, min(200, n)).astype(int)]
        self.names = [v for v in (self.shown or m.observed) if v in m.endo]; keep = [m.endo.index(v) for v in self.names]; paths = []; rng, means, cloud = np.random.default_rng(self.seed + 1), [], []
        for i, th in enumerate(take):
            try:
                got = self.like.solution(th)
                if got is not None and self.horizon and math.isfinite(self.like.loglik(th, keep=True)):
                    mu, sd = self.like.ahead(self.horizon); means.append(mu); cloud.append(mu + sd * rng.standard_normal((50, *mu.shape)))
            except (S.ModError, ValueError, ZeroDivisionError, OverflowError, np.linalg.LinAlgError):
                got = None
            if got is not None:
                sol, Sig, _ = got; x = sol["H"] * np.sqrt(np.diag(Sig)); P = [x[keep]]
                for _ in range(self.irf - 1):
                    x = sol["G"] @ x[sol["P"]]; P.append(x[keep])
                paths.append(P)
            if i % 5 == 0:
                yield "Impulse responses of the draws", i / len(take)
        q = np.array(paths)                                       # draw x horizon x variable x shock
        if means:
            self.future = (np.mean(means, 0), *np.percentile(np.concatenate(cloud), [100 * (1 - self.conf) / 2, 100 * (1 + self.conf) / 2], axis=0))
        self.irfs = (q.mean(0), *np.percentile(q, [100 * (1 - self.conf) / 2, 100 * (1 + self.conf) / 2], axis=0)) if len(paths) else None

    def scenario(self, paths, shocks, periods, conf=None):
        """Conditional forecast from the end of the data at the estimate; paths in the units of the data."""
        m, like = self.m, self.like; like.loglik(self.best, keep=True); q = like.last; sol = q["sol"]; part = S._part("methods"); a, P = like.tail
        n = len(sol["P"]); base = np.array(sol["z"], float); base[like.obs] = q["d"]
        show = list(dict.fromkeys([*m.observed, *paths, *[v for v in self.shown if v in m.endo]]))
        out = part.conditional(m.names, m.exo, sol, q["Sig"], base, a[:n], P[:n, :n], paths, shocks, min(200, max(max((len(p) for p in paths.values()), default=1), periods)), conf or self.conf, show)
        k = min(24, len(like.Y)); out.update(start="the end of the data", data={v: [S._n(x) for x in like.Y[-k:, i]] for i, v in enumerate(m.observed)}, first=len(like.Y) - k + 1)
        return out

    def result(self):
        m, like, n_ = self.m, self.like, S._n
        lst = lambda a: [n_(v) for v in a]
        value = like.loglik(self.best, keep=True); prior = like.logprior(self.best)
        future = self.future
        if future is None and self.horizon and math.isfinite(value):
            mu, sd = like.ahead(self.horizon); w = float(special.ndtri((1 + self.conf) / 2)); future = mu, mu - w * sd, mu + w * sd
        states, shocks, one = like.smooth()
        q = like.last; sol, o = q["sol"], like.obs
        # history: the part of every observed series that comes from each shock
        T, nP = len(shocks), len(sol["P"]); parts = np.zeros((T, len(o), len(m.exo) + 1))
        for j in range(len(m.exo) + 1):
            wide = like.lik_init == 2 and nP > 0
            s = np.zeros(nP) if j < len(m.exo) else states[1 if wide else 0]
            if wide and j == len(m.exo):
                parts[0, :, j] = np.where(np.isfinite(q["E"][0]), q["E"][0] * 10 / (10 + q["me"]), 0)
            for t in range(1 if wide else 0, T):
                u = shocks[t, j] if j < len(m.exo) else 0.0
                parts[t, :, j] = q["Z"] @ s + (q["D"][:, j] * u if j < len(m.exo) else 0); s = q["T"] @ s + (q["R"][:, j] * u if j < len(m.exo) else 0)
        put = like.put(self.best)
        if m.ssm:
            like.steady()
        if m.sim is None:
            m.sim, m.varlist = {"order": "1", "irf": str(self.irf)}, [v for v in self.shown if v in m.endo] or list(m.observed)
        elif not m.linear:
            m.sim["order"] = "1"
        if like.logs:
            m.sim["loglinear"] = True
        res = S.stochastic(m)
        rows = []
        for i, p in enumerate(self.priors):
            r = {"name": p.label, "kind": p.kind, "prior": p.shape, "prior_mean": n_(p.mean) if p.mean is not None else None, "prior_std": n_(p.sd) if p.sd is not None else None, "start": n_(self.x0[i]), "mode": n_(self.mode[i]), "mode_std": n_(self.mode_sd[i])}
            if self.draws is not None:
                d = self.kept[:, i]; lo, hi = _hpd(d, self.conf); rh, ess = _rhat(self.draws[:, self.burn:, i])
                r.update(mean=n_(d.mean()), std=n_(d.std(ddof=1)), median=n_(np.median(d)), low=lo, high=hi, rhat=n_(rh), ess=n_(ess))
                gx, gy = _density(d, *p.support); a, b = gx[0], gx[-1]
                if p.dist is not None:
                    a, b = min(a, float(p.dist.ppf(0.005))), max(b, float(p.dist.ppf(0.98 if p.shape.startswith("inv") else 0.995)))
                px, py = p.curve(max(a, p.support[0]) + 1e-9, min(b, p.support[1]) - 1e-9)
                r.update(density=[lst(gx), lst(gy)], prior_density=[lst(px), lst(py)], trace=[lst(c[::max(1, len(c) // 250), i]) for c in self.draws])
            elif p.dist is not None:
                a, b = float(p.dist.ppf(0.005)), float(p.dist.ppf(0.98 if p.shape.startswith("inv") else 0.995)); px, py = p.curve(a, b); r["prior_density"] = [lst(px), lst(py)]
            rows.append(r)
        E = like.Y - (0 if like.demean else 0)
        err = like.Y - (one + q["d"])
        est = {"method": "Bayesian" if self.bayes else "Maximum likelihood", "file": self.file, "observed": list(m.observed), "periods": len(like.Y), "presample": like.presample, "wide": like.lik_init == 2, "diffuse": like.lik_init == 3, "missing": int(np.sum(~np.isfinite(like.Y))), "rows": rows, "conf": self.conf,
               "at": "posterior mean" if self.draws is not None else "posterior mode" if self.bayes else "maximum of the likelihood", "log_likelihood": n_(value), "log_prior": n_(prior) if self.bayes else None,
               "log_posterior_mode": n_(-self.fmode), "laplace": n_(self.laplace) if self.bayes else None, "weak": self.weak, "seconds": round(time.time() - self.t0, 1), "evaluations": like.calls, "seed": self.seed,
               "data": {v: lst(like.Y[:, i]) for i, v in enumerate(m.observed)}, "fitted": {v: lst(one[:, i] + q["d"][i]) for i, v in enumerate(m.observed)}, "rmse": {v: n_(np.sqrt(np.nanmean(err[:, i] ** 2))) for i, v in enumerate(m.observed)},
               "smoothed_shocks": {v: lst(shocks[:, j]) for j, v in enumerate(m.exo)}, "history": {v: {**{e: lst(parts[:, i, j]) for j, e in enumerate(m.exo)}, "Starting point": lst(parts[:, i, -1])} for i, v in enumerate(m.observed)},
               "constant": {v: n_(q["d"][i]) for i, v in enumerate(m.observed)}}
        if self.draws is not None:
            est.update(draws=int(self.draws.shape[1]), chains=self.chains, burn=self.burn, acceptance=lst(self.accept), scale=n_(self.scale), harmonic_mean=n_(marginal_density(self.kept, self.kept_log)))
            if self.irfs:
                mean, low, high = self.irfs
                est["irfs"] = [{"variable": v, "shock": e, "values": lst(mean[:, i, j]), "low": lst(low[:, i, j]), "high": lst(high[:, i, j])} for j, e in enumerate(m.exo) for i, v in enumerate(self.names)]
        res["estimation"] = est
        if "conditional_forecast" in m.later:
            paths, names, periods, conf = S._part("methods").read_paths(m); res["conditional_forecast"] = self.scenario(paths, names, periods, conf)
        f = lambda v, d=4: f"{v:>12.{d}f}" if v is not None else f"{'':>12}"
        log = ["OES browser solver: " + ("Bayesian estimation" if self.bayes else "maximum likelihood estimation") + f" of a linearized DSGE model", "", f"Data: {self.file}, {len(like.Y)} periods, observed: {', '.join(m.observed)}",
               f"Log likelihood at the {est['at']}: {value:.4f}", *([f"Log posterior at the mode: {-self.fmode:.4f}", f"Log data density (Laplace): {self.laplace:.4f}"] if self.bayes else [])]
        if self.draws is not None:
            log += [f"Log data density (modified harmonic mean): {est['harmonic_mean']:.4f}", f"{self.chains} chains of {est['draws']} draws, the first {self.burn} of each dropped; acceptance " + ", ".join(f"{v:.2f}" for v in self.accept),
                    "", f"{'PARAMETER':<20}{'PRIOR MEAN':>12}{'MODE':>12}{'MEAN':>12}{'STD. DEV.':>12}{'LOW':>12}{'HIGH':>12}{'R-HAT':>12}", *[f"{r['name'][:19]:<20}{f(r['prior_mean'])}{f(r['mode'])}{f(r['mean'])}{f(r['std'])}{f(r['low'])}{f(r['high'])}{f(r['rhat'], 3)}" for r in rows]]
        else:
            log += ["", f"{'PARAMETER':<20}{'START':>12}{'ESTIMATE':>12}{'STD. DEV.':>12}", *[f"{r['name'][:19]:<20}{f(r['start'])}{f(r['mode'])}{f(r['mode_std'])}" for r in rows]]
        res["log"] = "\n".join(log) + "\n\n" + res["log"]
        if future is not None:
            est["forecast"] = {"periods": self.horizon, "variables": [{"name": v, **{k: lst(a[:, i]) for k, a in zip(("mean", "low", "high"), future)}} for i, v in enumerate(m.observed)]}
        if len(self.modes) > 1:
            est["modes"] = [n_(-v) for v in self.modes]; what = "log posterior" if self.bayes else "log likelihood"
            res["notes"].append(f"The searches from {len(self.modes)} starting points ended at a {what} of {', '.join(f'{-v:.2f}' for v in sorted(self.modes))}. The highest point found, {-self.fmode:.2f}, is reported.")
        if self.weak:
            res["notes"].append("The curvature at the mode is close to zero in some direction: the data and the prior hardly pin down one of the parameters.")
        if self.draws is not None:
            bad = [r["name"] for r in rows if r["rhat"] is None or r["rhat"] > 1.1]
            if bad:
                res["notes"].append(f"The chains have not converged for {', '.join(bad[:6])}{' and others' if len(bad) > 6 else ''} (R-hat above 1.1). Use more draws.")
        return res


def run_all(text, files, settings=None):
    job = Estimation(text, files, settings)
    while not job.done:
        job.step(5)
    return job.result()


# ------------------------------------------------------------------ identification
def identification(m):
    """Local identification at one point: the rank of the derivatives of the solution, and the information matrix of the observed
    series from their spectral density (Whittle), so nothing is simulated."""
    ln, opt, _ = m.later["identification"][-1]
    if not m.later.get("varobs"):
        raise S.ModError(f"Line {ln}: identification needs the observed variables, for example: varobs y pi;")
    m.observed = m.later["varobs"][-1][2]; where = str(opt.get("parameter_set", "")).strip("'\"")
    for v in m.observed:
        if v not in m.endo:
            raise S.ModError(f"The observed variable {v} is not declared in var.")
    calibrated = where == "calibration" or "estimated_params" not in m.later
    if "estimated_params" in m.later:
        pr = read_priors(m)
    else:
        pr = [Prior("param", (k,), None, None, None, None, None) for k in m.par] + [Prior("stderr", (v,), None, None, None, None, None) for v in m.exo if m.cov.get(("var", v, v), 0) > 0]
    here = lambda q: m.par[q.names[0]] if q.kind == "param" else math.sqrt(m.cov.get(("var", q.names[0], q.names[0]), 0)) if q.kind == "stderr" else m.cov.get(("corr",) + q.names, 0.0)
    x = np.array([here(q) if calibrated or q.mean is None else q.mean for q in pr], float); T = int(value(m, opt.get("periods", 300)))
    like = Likelihood(m, pr, np.zeros((2, len(m.observed))), {}); o, N = like.obs, 128
    freq = np.pi * (np.arange(N) + 0.5) / N                       # midpoints of the half circle

    def at(th):
        got = like.solution(th)
        if got is None:
            raise S.ModError("The model has no unique stable solution at the point where identification is checked.")
        sol, Sig, me = got; P, G, H = sol["P"], sol["G"], sol["H"]; full = np.zeros((len(G), len(G))); full[:, P] = G
        f = S._filter(G[P], H[P], G[o], H[o]); R = [f(w) for w in freq]
        return np.concatenate([sol["z"], full.ravel(), (H @ Sig @ H.T).ravel()]), np.array([q @ Sig @ q.conj().T + np.diag(me) for q in R]), sol["z"][o]
    tau, spec, _ = at(x); dt, ds, dm = [], [], []
    for i in range(len(x)):
        h = 1e-4 * max(abs(x[i]), 1e-2); out = []
        for k in (1, -1, 0.5, -0.5):
            y = x.copy(); y[i] += k * h
            try:
                out.append(at(y))
            except (S.ModError, ValueError, ZeroDivisionError, OverflowError, np.linalg.LinAlgError):
                raise S.ModError(f"The model cannot be solved close to the point where identification is checked ({pr[i].label} = {y[i]:.5g}).")
        for keep, j in ((dt, 0), (ds, 1), (dm, 2)):
            a, b = (out[0][j] - out[1][j]) / (2 * h), (out[2][j] - out[3][j]) / h
            keep.append((4 * b - a) / 3)
    like.put(x)
    J = np.array(dt).T; size = np.linalg.norm(J, axis=0); has = size > 1e-9
    inv = np.linalg.pinv(spec, rcond=1e-10, hermitian=True); K = [np.matmul(inv, d) for d in ds]; n = len(x); I = np.zeros((n, n))
    S0 = np.real(np.linalg.pinv(spec[0], rcond=1e-10, hermitian=True))
    for i in range(n):
        for j in range(i + 1):
            I[i, j] = I[j, i] = T * (0.5 * np.real(np.einsum("wab,wba->", K[i], K[j])) / N + float(dm[i] @ S0 @ dm[j]))
    d = np.sqrt(np.maximum(np.diag(I), 0)); seen = d > 1e-7 * max(d.max(initial=0), 1e-300)

    def null(M, names, limit):
        """Groups of parameters that only appear in combination: the directions with a zero eigenvalue."""
        e, U = np.linalg.eigh(M); flat = U[:, e < limit]; weight = np.sqrt((flat ** 2).sum(1)); bad = [k for k in range(len(names)) if weight[k] > 1e-3]; sets = []
        if flat.shape[1]:
            Pn = flat @ flat.T; left = set(bad)
            while left:
                grp, new = set(), {min(left)}
                while new:
                    grp |= new; new = {b for a in new for b in left if abs(Pn[a, b]) > 1e-3} - grp
                sets.append([names[k] for k in sorted(grp)]); left -= grp
        return {names[k] for k in bad}, sets
    lab = [q.label for q in pr]; a, b = np.where(has)[0], np.where(seen)[0]
    Jn = J[:, a] / size[a]; bad1, sets1 = null(Jn.T @ Jn, [lab[k] for k in a], 1e-10); bad1 |= {lab[k] for k in range(n) if not has[k]}
    C = I[np.ix_(b, b)] / np.outer(d[b], d[b]); bad2, sets2 = null(C, [lab[k] for k in b], 1e-8); bad2 |= {lab[k] for k in range(n) if not seen[k]}
    good = [k for k in range(n) if lab[k] not in bad2]; se, partner = {}, {}
    if good:
        V = np.linalg.inv(I[np.ix_(good, good)] / np.outer(d[good], d[good])); s = np.sqrt(np.diag(V)); R = V / np.outer(s, s)
        for q, k in enumerate(good):
            se[k] = s[q] / d[k]
            if len(good) > 1:
                w = np.abs(R[q]); w[q] = 0; r = int(np.argmax(w)); partner[k] = (lab[good[r]], float(R[q, r]))
    rows = [{"name": lab[k], "value": S._n(x[k]), "solution": lab[k] not in bad1, "observed": lab[k] not in bad2, "std": S._n(se[k]) if k in se else None, "prior_std": S._n(pr[k].sd) if pr[k].sd is not None else None,
             "partner": partner.get(k, (None, None))[0], "correlation": partner.get(k, (None, None))[1]} for k in range(n)]
    if m.sim is None:
        m.sim, m.varlist = {"order": "1", "irf": "0", "nomoments": True}, []
    z = like.steady()
    res = S._part("methods").basics(m, z)
    res["identification"] = {"at": "calibration" if calibrated else "prior mean", "periods": T, "observed": list(m.observed), "rows": rows, "sets": sets2, "sets_solution": sets1}
    res["log"] = "\n".join([f"OES browser solver: local identification at the {res['identification']['at']}", "", f"{'PARAMETER':<18}{'VALUE':>12}{'SOLUTION':>12}{'OBSERVED':>12}{'STD. ERROR':>14}",
                            *[f"{r['name'][:17]:<18}{r['value']:>12.5g}{'yes' if r['solution'] else 'NO':>12}{'yes' if r['observed'] else 'NO':>12}" + (f"{r['std']:>14.5g}" if r["std"] is not None else f"{'':>14}") for r in rows], "",
                            *[f"Only a combination of these is identified by {', '.join(m.observed)}: {', '.join(q)}" for q in sets2]])
    return res


def value(m, text):
    return m.number(str(text), 0, getattr(m, "par_extra", {}))
