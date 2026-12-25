#!/usr/bin/env python3
"""Designed and implemented by Dr Tuhin Al Mamun.
Compares the HANK Lab (oes/hank/hank.py) with sequence-jacobian, the package of Auclert, Bardoczy, Rognlie and Straub:
the steady state of the household, the Jacobians of consumption and savings, the responses of the whole economy, and the likelihood of data.

    pip install sequence-jacobian
    python3 tools/test_hank.py"""
import pathlib
import sys

import numpy as np
import sequence_jacobian as sj
from sequence_jacobian.hetblocks import hh_sim

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "oes/hank"))
sys.path.insert(1, str(pathlib.Path(__file__).resolve().parents[1] / "oes/dsge"))
import estimation  # noqa: E402
import hank as K  # noqa: E402
import hank_data as D  # noqa: E402
from sequence_jacobian import estimation as sj_est  # noqa: E402

bad = 0


def say(name, gaps, limit):
    global bad
    worst = max(gaps.values()); ok = worst <= limit; bad += not ok
    print(f"{'ok' if ok else 'XX'} {name:44}" + " ".join(f"{k}={v:.1e}" for k, v in gaps.items()), flush=True)


GRID = {}


def grids():
    return GRID["e"], GRID["Pi"], GRID["a_grid"]


def inputs(Z, Tr, e_grid):
    y = Z * e_grid + Tr
    return y


hh = hh_sim.hh.add_hetinputs([inputs])


@sj.simple
def supply(Y, a):
    N = Y / a
    return N


@sj.simple
def prices(pi, w, a, up, kappa_p, rss, sticky_p):
    nkpc = sticky_p * (pi - kappa_p * (w / a - 1 + up) - pi(+1) / (1 + rss)) + (1 - sticky_p) * (w / a - 1 + up)
    return nkpc


@sj.simple
def monetary(pi, Y, m, phi_pi, phi_y, rho_i, rss, i):
    taylor = i - rho_i * i(-1) - (1 - rho_i) * (rss + phi_pi * pi + phi_y * (Y - 1)) - m
    return taylor


@sj.simple
def fisher(i, pi):
    r = (1 + i(-1)) / (1 + pi) - 1
    return r


@sj.simple
def fiscal(B, r, G, TRg, Bss, Gss, TRss, taxss, phi_b, now, Y):
    tax = taxss + phi_b * (B(-1) - Bss) + now * (G - Gss + TRg - TRss)
    Bgap = B - (1 + r) * B(-1) - G - TRg + tax
    tau = tax / Y
    Z = Y - tax
    Tr = TRg
    return tax, Bgap, tau, Z, Tr


@sj.simple
def unions(pi, w, N, C, tau, tauss, uw, nu, sigma, Css, kappa_w, rss):
    piw = pi + w / w(-1) - 1
    wedge = nu * (N - 1) + sigma * (C / Css - 1) - (w - 1) + (tau - tauss) / (1 - tauss) + uw
    wnkpc = piw - kappa_w * wedge - piw(+1) / (1 + rss)
    return wnkpc


@sj.simple
def clearing(Y, C, G, A, B):
    goods = Y - C - G
    assets = A - B
    return goods, assets


def case(name, changes, shocks=("m", "g", "tr", "a", "b", "up", "uw")):
    p = {**K.P0, **changes}; q = K.run({"parameters": changes, "shocks": [{"name": s, "size": 1.0, "rho": 0.7} for s in shocks], "horizon": 40, "compare": False}); ss = K.prepare(p); H = ss["H"]
    GRID.update(e=H.e, Pi=H.M, a_grid=H.a); h = hh
    cal = dict(e_grid=H.e, Pi=H.M, a_grid=H.a, Z=H.Z, Tr=H.Tr, r=H.r, beta=H.beta, eis=1 / p["sigma"]); s = h.steady_state(cal, backward_tol=1e-11, forward_tol=1e-13)
    say(name + ": household", {"consumption": abs(s["C"] - ss["C"]), "assets": abs(s["A"] - ss["B"]) / ss["B"], "policy": float(np.max(np.abs(s.internals[h.name]["c"] - H.c)))}, 1e-6)
    J = h.jacobian(s, inputs=["r", "Z", "Tr", "beta"], outputs=["C"], T=K.T)["C"]; mine = ss["J"]
    say(name + ": Jacobians of consumption", {k: float(np.max(np.abs(J[o] * (H.beta if k == "b" else 1) - mine[k])) / np.max(np.abs(mine[k]))) for k, o in (("r", "r"), ("Z", "Z"), ("Tr", "Tr"), ("b", "beta"))}, 2e-3)
    model = sj.create_model([h, supply, prices, monetary, fisher, fiscal, unions, clearing], name="hank")
    base = {**cal, "Y": 1.0, "a": 1.0, "w": 1.0, "pi": 0.0, "i": ss["r"], "B": ss["B"], "G": ss["G"], "TRg": ss["Tr"], "Bss": ss["B"], "Gss": ss["G"], "TRss": ss["Tr"], "taxss": ss["tax"], "tauss": ss["tax"], "Css": ss["C"], "m": 0.0, "up": 0.0, "uw": 0.0, "rss": ss["r"],
            **{k: p[k] for k in ("kappa_p", "kappa_w", "phi_pi", "phi_y", "rho_i", "phi_b", "now", "nu", "sigma")}, "sticky_p": float(p["price"] == "sticky")}
    steady = model.steady_state(base, backward_tol=1e-11, forward_tol=1e-13); say(name + ": steady state of the economy", {k: abs(steady[k]) for k in ("goods", "assets", "nkpc", "wnkpc", "taylor", "Bgap")}, 1e-6); gaps = {}
    for j, x in enumerate(shocks):
        path = K.shock_path({"name": x, "size": 1.0, "rho": 0.7})[1]; key = {"m": "m", "g": "G", "tr": "TRg", "a": "a", "b": "beta", "up": "up", "uw": "uw"}[x]
        z = model.solve_impulse_linear(steady, ["Y", "pi", "w", "i", "B"], ["goods", "nkpc", "wnkpc", "taylor", "Bgap"], {key: path * (H.beta if x == "b" else 1)})
        irf = q["shocks"][j]["irf"]; big = max(abs(v) for v in irf["y"]["hank"])
        gaps[x] = max(max(abs(K.UNIT[k] * z[o][:41] - np.array(irf[k]["hank"]))) / max(big, max(abs(v) for v in irf[k]["hank"])) for k, o in (("y", "Y"), ("c", "C"), ("pi", "pi"), ("i", "i"), ("debt", "B"), ("w", "w"), ("n", "N"), ("tax", "tax")))
    say(name + ": responses to each shock", gaps, 5e-3); say(name + ": markets clear", {"goods": max(d["check"] for d in q["shocks"])}, 1e-9)


case("standard values", {})
case("sticky prices and wages, smoothing", {"price": "sticky", "rho_i": 0.7, "phi_y": 0.1, "now": 0.5})
case("high debt, risk aversion 2", {"debt": 140.0, "sigma": 2.0, "phi_b": 0.05, "r": 3.0})
# a household without risk: the closed form against the Euler equation and the budget
r, A, s, C = 0.005, 3.0, 1.5, 0.8; S = K.saver(r, None, A, s, C); g = {}
for k in ("r", "Z", "b"):
    X = np.zeros((K.T, 3)); X[:, 0] = 1e-3 * 0.8 ** np.arange(K.T); X[7, 1] = 1e-3; X[0, 2] = 1e-3; c = S[k] @ X; dr, dz, db = (X if k == q else X * 0 for q in ("r", "Z", "b")); a = np.zeros(3); euler = 0.0
    for t in range(K.T):
        if t < K.T - 1:
            euler = max(euler, np.max(np.abs(c[t] - c[t + 1] + C / s * (dr[t + 1] / (1 + r) + db[t]))))
        a = (1 + r) * a + A * dr[t] + dz[t] - c[t]
    g[k] = max(euler, float(np.max(np.abs(a - c[-1] / r)))) / 1e-3                            # what is left finances the consumption after the horizon
say("household without risk", g, 1e-6)

# the estimation: likelihood against the package, shocks and forecasts against the formula for normal variables, and the way back from simulated data
D.link(K, estimation); rng = np.random.default_rng(4); n, N = 180, D.N; true = {"kappa_w": 0.05, "phi_pi": 1.6, "rho_i": 0.6}
for model in ("hank", "rank", "tank"):
    q = {"model": model, "parameters": true, "estimate": ["kappa_w", "phi_pi", "rho_i"], "shocks": ["m", "b", "up"], "draws": 0, "series": [{"name": v, "measure": v, "values": [0.0] * n} for v in ("dy", "pi4", "i4")]}
    j = D.Job(q); th = np.array([true[k] for k in q["estimate"]] + [0.5, 0.4, 0.8, 0.3, 0.6, 0.5]); M = j.like.responses(th); e = rng.standard_normal((n + N, 3)); y = np.array([[sum(M[o, :, h] @ e[t + N - h] for h in range(N)) for o in range(3)] for t in range(n)]); y[5, 1] = y[60, 0] = np.nan
    for i, x in enumerate(q["series"]):
        x["values"] = [None if np.isnan(v) else float(v) for v in y[:, i]]
    j = D.Job(q); L = j.like; full = np.where(np.isfinite(L.Y), L.Y, 0.0); L2 = D.Likelihood(L.p, L.ss, L.J, L.priors, L.shocks, [{"measure": x["measure"], "values": list(full[:, i])} for i, x in enumerate(q["series"])], L.sym)
    S = sj_est.all_covariances(M.transpose(2, 0, 1).copy(), np.ones(3)); VI = np.linalg.inv(sj_est.build_full_covariance_matrix(S, np.zeros(3), n)); X1 = np.tile(np.eye(3), (n, 1)); G = X1.T @ VI @ X1; mu = np.linalg.solve(G, X1.T @ VI @ L2.Y.ravel())                 # the means are integrated out
    theirs = sj_est.log_likelihood(L2.Y - mu, S) - 0.5 * (L2.Y.size - 3) * np.log(2 * np.pi) - 0.5 * np.linalg.slogdet(G)[1]; gaps = {"likelihood": abs(theirs - L2.loglik(th)) / abs(theirs)}
    # by hand: observations, shocks and the unknown means (with a very wide prior) as one long normal vector
    P = n + 8; X = np.zeros((P * 3, (P + N) * 3))
    for t in range(P):
        for h in range(N):
            X[t * 3:t * 3 + 3, (t + N - h) * 3:(t + N - h) * 3 + 3] = M[:, :, h]
    see = np.r_[np.isfinite(L.Y).ravel(), np.zeros(24, bool)]; U = np.tile(np.eye(3), (P, 1)); V = X @ X.T + 1e5 * U @ U.T; w = np.linalg.solve(V[np.ix_(see, see)], L.Y.ravel()[see[:n * 3]]); shocks, parts, mean, sd, mu = L.smooth(th); by = (X[see].T @ w).reshape(P + N, 3)[N:N + n]
    var = V[n * 3:, n * 3:] - V[n * 3:][:, see] @ np.linalg.solve(V[np.ix_(see, see)], V[see][:, n * 3:]); gaps.update(shocks=float(np.abs(shocks - by).max()), forecast=float(np.abs(mean.ravel() - V[n * 3:][:, see] @ w).max()), band=float(np.abs(sd.ravel() - np.sqrt(np.diag(var))).max())); say(f"estimation, {model}: likelihood and shocks", gaps, 1e-4)
    while not j.done:
        j.step(5)
    r = j.result(); off = {x["key"]: abs(x["mode"] - v) / x["mode_std"] for x, v in zip(r["rows"], th)}; say(f"estimation, {model}: std. errors from the truth", off, 3.5)
print(f"{bad} differ"); sys.exit(bool(bad))
