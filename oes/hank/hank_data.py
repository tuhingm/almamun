# Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved. Not open source: see oes/dsge/LICENSE.
"""Designed and implemented by Dr Tuhin Al Mamun.
OES HANK Lab, second part: Bayesian estimation of the shocks, the policy rules and the Phillips curves of the model in hank.py.

    job = begin({"parameters": {...}, "model": "hank", "series": [{"name", "measure", "values"}], "estimate": ["phi_pi"], "shocks": ["m", "b", "up"], "draws": 1500})
    while not job.done: job.step(0.5)
    job.result()

The responses over the sequence space are the moving-average form of the economy, so the covariances of the series, and with them the
Gaussian likelihood, follow without a filter (Auclert, Bardoczy, Rognlie and Straub 2021, section 5). The household block stays at its
steady state, so one evaluation takes milliseconds. The search for the mode and the Metropolis-Hastings draws are those of the DSGE Lab
(oes/dsge/estimation.py). tools/test_hank.py compares the likelihood with the authors' package."""
import json
import math
import time

import numpy as np
from scipy import linalg, special

K = E = None                                             # hank.py and estimation.py, set by link()
N = 160                                                  # quarters of the sequence space that the likelihood uses
MEASURES = {"y": ("GDP, percent from its mean or trend", "y", 100, 0), "dy": ("GDP growth, percent a quarter", "y", 100, 1), "dy4": ("GDP growth, percent a year", "y", 400, 1), "c": ("Consumption, percent from its mean or trend", "c", 100, 0), "dc": ("Consumption growth, percent a quarter", "c", 100, 1),
            "pi4": ("Inflation, percent a year", "pi", 400, 0), "pi": ("Inflation, percent a quarter", "pi", 100, 0), "i4": ("Nominal interest rate, percent a year", "i", 400, 0), "i": ("Nominal interest rate, percent a quarter", "i", 100, 0),
            "n": ("Hours, percent from the mean", "n", 100, 0), "dw": ("Real wage growth, percent a quarter", "w", 100, 1), "debt": ("Public debt, percent of annual GDP", "debt", 25, 0), "g": ("Government purchases, percent of GDP", "g", 100, 0)}
SIZE = {"m": 0.5, "g": 0.5, "tr": 0.5, "a": 0.7, "b": 0.3, "up": 0.5, "uw": 0.5}                     # prior means of the standard deviations, in the units of the page


class Settings:
    """What estimation.py expects of its solver module."""


def link(hank, estimation):
    global K, E
    K, E = hank, estimation; Settings.ModError = K.HankError; Settings.NeedsDynare = K.HankError
    Settings._n = staticmethod(lambda v: None if v is None or not math.isfinite(v) else float(v)); E.S = Settings


def prior(name, v, r):
    P = E.Prior
    if name == "rho_i":
        q = P("param", (name,), "beta", v if 0.05 < v < 0.95 else 0.7, 0.1, None, None)
    elif name == "phi_pi":
        m = max(v, 1.1); q = P("param", (name,), "gamma", m, 0.5 * (m - 1) if m < 1.5 else 0.25, 1 + 2 * r, None)                       # above 1: the Taylor principle
    elif name == "phi_y":
        q = P("param", (name,), "gamma", v if v > 0 else 0.1, 0.5 * v if v > 0 else 0.05, None, None)
    elif name == "phi_b":
        q = P("param", (name,), "gamma", max(v, 1.5 * r + 0.01), 0.5 * max(v, 1.5 * r + 0.01) - r, r + 1e-4, None)
    else:
        q = P("param", (name,), "gamma", v, 0.5 * v, None, None)
    q.start = min(max(v, 1e-3), 0.95) if name == "rho_i" and v > 0.05 else q.mean
    return q


class Likelihood:
    """Log density of the series for a vector of parameters."""

    def __init__(self, p, ss, J, priors, shocks, series, sym):
        self.sym = sym; self.p, self.ss, self.J, self.priors, self.shocks, self.calls = p, ss, {k: v[:N, :N] for k, v in J.items()}, priors, shocks, 0
        self.measures = [s["measure"] for s in series]; Y = np.array([[np.nan if v is None else float(v) for v in s["values"]] for s in series]).T; self.mean = np.nanmean(Y, 0); self.Y = Y - self.mean        # a first centering; the means themselves are unknown
        self.T, self.k = self.Y.shape; self.see = np.isfinite(self.Y).ravel(); self.y = self.Y.ravel()[self.see]; self.X = np.tile(np.eye(self.k), (self.T, 1))[self.see]; self.powers = np.arange(N)
        t = np.arange(self.T); self.gap = np.minimum(np.abs(t[:, None] - t[None, :]), N); self.after = t[:, None] <= t[None, :]                     # row before column

    def put(self, th):
        q, rho, sd = dict(self.p), [], []
        for pr, v in zip(self.priors, th):
            if pr.kind == "param":
                q[pr.names[0]] = float(v)
            else:
                (rho if pr.kind == "rho" else sd).append(float(v))
        return q, rho, sd

    def paths(self, th, n=N):
        """Responses of all aggregates to a shock of one standard deviation."""
        q, rho, sd = self.put(th); unit = lambda s: 0.0025 if s == "m" else 0.01
        return K.economy(q, self.ss, self.J, [(s, d * unit(s) * r ** self.powers) for s, r, d in zip(self.shocks, rho, sd)], n)

    def responses(self, th):
        """The series: response of measure o to shock j after h quarters, [o, j, h]."""
        z = self.paths(th); out = np.empty((self.k, len(self.shocks), N))
        for o, m in enumerate(self.measures):
            _, v, scale, diff = MEASURES[m]; x = z[v] * scale / (self.ss["C"] if v == "c" else 1.0)
            out[o] = (x - np.vstack([np.zeros((1, x.shape[1])), x[:-1]]) if diff else x).T
        return out

    def autocov(self, R, ahead=0):
        """Cov(x_o(t), x_p(t + l)) for l = 0 ... from the moving average; [o, p, l]."""
        F = np.fft.rfft(R, 2 * N, axis=2); G = np.einsum("ojw,pjw->opw", F.conj(), F); return np.concatenate([np.fft.irfft(G, 2 * N, axis=2)[:, :, :N], np.zeros((self.k, self.k, 1))], 2)

    def covariance(self, A, T=None):
        """Covariance matrix of all observations, ordered by period, then series."""
        gap, after = (self.gap, self.after) if T is None else (np.minimum(np.abs(np.arange(T)[:, None] - np.arange(T)[None, :]), N), np.arange(T)[:, None] <= np.arange(T)[None, :]); T = len(gap); V = np.empty((T, self.k, T, self.k))
        for o in range(self.k):
            for p in range(self.k):
                V[:, o, :, p] = np.where(after, A[o, p][gap], A[p, o][gap])
        return V.reshape(T * self.k, T * self.k)

    def loglik(self, th):
        if K.winding(self.put(th)[0], self.ss, self.sym):                                                                                # not exactly one stable solution
            return -math.inf
        V = self.covariance(self.autocov(self.responses(th))); V = V if self.see.all() else V[np.ix_(self.see, self.see)]
        L, bad = linalg.lapack.dpotrf(V, lower=1)
        if bad:
            return -math.inf
        # the means of the series have a flat prior and are integrated out: the sample mean of a growth rate would pin down the level at both ends
        w = linalg.solve_triangular(L, np.column_stack([self.y, self.X]), lower=True, check_finite=False); r, Z = w[:, 0], w[:, 1:]; G = Z.T @ Z; b = Z.T @ r
        return -0.5 * (float(r @ r - b @ np.linalg.solve(G, b)) + 2 * float(np.log(np.diag(L)).sum()) + float(np.linalg.slogdet(G)[1]) + (len(r) - self.k) * math.log(2 * math.pi))

    def logprior(self, th):
        return sum(q.logpdf(float(v)) for q, v in zip(self.priors, th))

    def cost(self, th):
        self.calls += 1; p = self.logprior(th)
        if not math.isfinite(p):
            return E.NO
        try:
            with np.errstate(all="ignore"):
                v = self.loglik(th)
        except (K.HankError, np.linalg.LinAlgError, ValueError, OverflowError, ZeroDivisionError):
            return E.NO
        return -(v + p) if math.isfinite(v) and v < 1e6 else E.NO

    def smooth(self, th, ahead=8):
        """Expected shocks given all data, the part of every series that each shock explains, and a forecast."""
        R = self.responses(th); A = self.autocov(R); T, k, m = self.T, self.k, len(self.shocks); V = self.covariance(A, T + ahead); see = np.r_[self.see, np.zeros(ahead * k, bool)]
        c = linalg.cho_factor(V[np.ix_(see, see)], lower=True); VX = linalg.cho_solve(c, self.X); G = np.linalg.inv(self.X.T @ VX); mu = G @ (VX.T @ self.y); w = np.zeros((T + ahead) * k); w[see] = linalg.cho_solve(c, self.y - self.X @ mu)
        B = V[T * k:][:, see]; Xf = np.tile(np.eye(k), (ahead, 1)); mean = Xf @ mu + B @ w[see]; A = Xf - B @ VX; var = np.diag(V)[T * k:] - np.einsum("ij,ji->i", B, linalg.cho_solve(c, B.T)) + np.einsum("ij,jk,ik->i", A, G, A)
        W = w[:T * k].reshape(T, k); shocks = np.zeros((T, m)); Rk = R[:, :, :min(T, N)]                                                  # E[e_j(t) | y] = sum over s >= t of R(s - t) w(s)
        for t in range(T):
            h = min(T - t, N); shocks[t] = np.einsum("ojh,ho->j", Rk[:, :, :h], W[t:t + h])
        parts = np.zeros((T, k, m + 1))
        for t in range(T):
            h = min(t + 1, N); parts[t, :, :m] = np.einsum("ojh,hj->oj", Rk[:, :, :h], shocks[t::-1][:h])
        parts[:, :, m] = np.where(np.isfinite(self.Y), self.Y - mu - parts[:, :, :m].sum(2), 0.0)
        return shocks, parts, mean.reshape(ahead, k), np.sqrt(np.maximum(var, 0)).reshape(ahead, k), mu


class Job:
    """The search and the draws of the DSGE Lab, with this likelihood."""

    def __new__(cls, q):
        class HankEstimation(E.Estimation):
            def __init__(self, q):
                self.q = q; p = {**K.P0, **{k: v for k, v in (q.get("parameters") or {}).items() if v is not None or k == "mpc"}}; K.run({"parameters": p, "shocks": []}); ss = K.prepare(p); self.model = q.get("model", "hank"); (J, lam) = (ss["J"], 0) if self.model == "hank" else K.compare(p, ss, self.model); sym = K.symbols(J) if self.model == "hank" else K.symbols_saver(p, ss, lam)
                series, shocks = q["series"], q["shocks"]; free = [k for k in q.get("estimate") or [] if not (k == "kappa_p" and p["price"] != "sticky" or k == "kappa_w" and p["wage"] != "sticky" or k in ("phi_pi", "phi_y", "rho_i") and p["rule"] != "taylor")]
                if not series:
                    raise K.HankError("Choose at least one series.")
                if len(shocks) < len(series):
                    raise K.HankError(f"{len(series)} series need at least {len(series)} shocks; you chose {len(shocks)}.")
                if len({MEASURES[s['measure']][1] for s in series}) < len(series):
                    raise K.HankError("Two series measure the same variable of the model. Use one of them.")
                if len(series[0]["values"]) < 20:
                    raise K.HankError("There are fewer than 20 periods.")
                if any(MEASURES[s["measure"]][1] == "g" for s in series) and "g" not in shocks:
                    raise K.HankError("Government purchases move only with their own shock: choose it, or leave the series out.")
                P = [prior(k, float(p[k]), ss["r"]) for k in free]
                for s in shocks:
                    a = E.Prior("param", ("rho_" + s,), "beta", 0.6, 0.2, 0.0, 0.98); a.kind = "rho"; a.start = 0.6; P.append(a)
                    b = E.Prior("stderr", (s,), "inv_gamma", SIZE[s], math.inf, None, None); b.start = SIZE[s]; P.append(b)
                self.priors, self.bayes, self.p, self.ss, self.free = P, True, p, ss, free; self.like = Likelihood(p, ss, J, P, shocks, series, sym); self.series, self.shocks = series, shocks
                self.chains, self.draws_wanted = 2, int(q.get("draws") if q.get("draws") is not None else 1500); self.drop, self.conf, self.no_search, self.first_scale, self.starts = 0.5, 0.9, False, 0, 1; self.seed = int(q.get("seed", 1)); self.rng = np.random.default_rng(self.seed)
                self.done, self.stage, self.share, self.stop, self.t0 = False, "Reading the data", 0.0, False, time.time(); self.work = self.run()

            def bands(self):
                n = len(self.kept); take = self.kept[np.linspace(0, n - 1, min(100, n)).astype(int)]; paths = []
                for i, th in enumerate(take):
                    try:
                        z = self.like.paths(th); paths.append([[K.UNIT[v] * z[v][:41, j] for j in range(len(self.shocks))] for v in SHOW])
                    except (K.HankError, np.linalg.LinAlgError):
                        pass
                    if i % 5 == 0:
                        yield "Impulse responses of the draws", i / len(take)
                x = np.array(paths); self.irfs = (x.mean(0), *np.percentile(x, [5, 95], axis=0)) if len(paths) else None

            def result(self):
                n_, lst, like = Settings._n, lambda a: [Settings._n(v) for v in a], self.like; value, prior_ = like.loglik(self.best), like.logprior(self.best); shocks, parts, mean, sd, mu = like.smooth(self.best); rows = []
                for i, p in enumerate(self.priors):
                    label = LABEL.get(p.names[0]) or (f"Persistence: {K.SHOCKS[p.names[0][4:]].lower()}" if p.kind == "rho" else f"Std. deviation: {K.SHOCKS[p.names[0]].lower()}")
                    r = {"name": label, "key": p.names[0], "kind": p.kind, "prior": p.shape, "prior_mean": n_(p.mean), "prior_std": n_(p.sd), "mode": n_(self.mode[i]), "mode_std": n_(self.mode_sd[i])}; a, b = (float(p.dist.ppf(0.005)), float(p.dist.ppf(0.995))) if p.dist is not None else (0.1 * p.mean, 3 * p.mean)
                    if self.draws is not None:
                        d = self.kept[:, i]; lo, hi = E._hpd(d, self.conf); rh, ess = E._rhat(self.draws[:, self.burn:, i]); r.update(mean=n_(d.mean()), std=n_(d.std(ddof=1)), low=lo, high=hi, rhat=n_(rh), ess=n_(ess)); gx, gy = E._density(d, *p.support); r["density"] = [lst(gx), lst(gy)]; a, b = min(a, gx[0]), max(b, gx[-1])
                    px, py = p.curve(max(a, p.support[0]) + 1e-9, min(b, p.support[1]) - 1e-9); r["prior_density"] = [lst(px), lst(py)]; rows.append(r)
                z = like.paths(self.best); names = [s["name"] for s in self.series]; R = like.responses(self.best); share = (R ** 2).sum(2); w = 1.6448536269514722
                out = {"model": self.model, "rows": rows, "periods": like.T, "series": names, "measures": [MEASURES[m][0] for m in like.measures], "missing": int((~like.see).sum()), "log_likelihood": n_(value), "log_prior": n_(prior_), "log_posterior_mode": n_(-self.fmode), "laplace": n_(self.laplace), "weak": self.weak,
                       "at": "posterior mean" if self.draws is not None else "posterior mode", "conf": self.conf, "evaluations": like.calls, "seconds": round(time.time() - self.t0, 1), "shocks": {K.SHOCKS[s]: lst(shocks[:, j]) for j, s in enumerate(self.shocks)}, "data": {v: lst(like.Y[:, i] - mu[i]) for i, v in enumerate(names)}, "mean": lst(like.mean + mu),
                       "history": {v: {**{K.SHOCKS[s]: lst(parts[:, i, j]) for j, s in enumerate(self.shocks)}, "Before the data": lst(parts[:, i, -1])} for i, v in enumerate(names)}, "variance": {v: [n_(100 * q) for q in share[i] / share[i].sum()] for i, v in enumerate(names)}, "shock_names": [K.SHOCKS[s] for s in self.shocks],
                       "forecast": [{"name": v, "mean": lst(mean[:, i] + like.mean[i]), "low": lst(mean[:, i] + like.mean[i] - w * sd[:, i]), "high": lst(mean[:, i] + like.mean[i] + w * sd[:, i])} for i, v in enumerate(names)],
                       "irfs": [{"shock": K.SHOCKS[s], "variable": v, **({"values": lst(self.irfs[0][a, j]), "low": lst(self.irfs[1][a, j]), "high": lst(self.irfs[2][a, j])} if self.draws is not None and self.irfs else {"values": lst(K.UNIT[v] * z[v][:41, j])})} for j, s in enumerate(self.shocks) for a, v in enumerate(SHOW)]}
                if self.draws is not None:
                    out.update(draws=int(self.draws.shape[1]), chains=self.chains, burn=self.burn, acceptance=lst(self.accept), harmonic_mean=n_(E.marginal_density(self.kept, self.kept_log)))
                out["estimates"] = {p.names[0]: n_(v) for p, v in zip(self.priors, self.best) if p.kind == "param"}; out["found"] = [{"name": s, "rho": n_(self.best[[p.names[0] for p in self.priors].index("rho_" + s)]), "size": n_(self.best[[p.names[0] for p in self.priors].index(s)])} for s in self.shocks]
                return out
        return HankEstimation(q)


SHOW = ["y", "c", "pi", "i", "r", "debt"]
LABEL = {"kappa_w": "Slope of the wage Phillips curve", "kappa_p": "Slope of the price Phillips curve", "phi_pi": "Reaction to inflation", "phi_y": "Reaction to output", "rho_i": "Interest-rate smoothing", "phi_b": "Reaction of taxes to debt"}
JOB = None


def begin(text):
    global JOB
    try:
        JOB = Job(json.loads(text))
        return '{"running": true}'
    except K.HankError as e:
        return json.dumps({"ok": False, "error": str(e)})


def go_on(seconds, stop=False):
    try:
        if stop:
            JOB.stop = True
        s = JOB.step(seconds)
        return json.dumps({"running": not s["done"], **s, **({"result": {"ok": True, **JOB.result()}} if s["done"] else {})})
    except K.HankError as e:
        return json.dumps({"running": False, "result": {"ok": False, "error": str(e)}})
    except (np.linalg.LinAlgError, ValueError, OverflowError, ZeroDivisionError):
        return json.dumps({"running": False, "result": {"ok": False, "error": "The estimation did not converge with these series and shocks. Use other shocks, or fewer parameters."}})
