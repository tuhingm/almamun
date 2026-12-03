import numpy as np, json, os
from scipy.optimize import minimize
import scipy.stats as st
from booklib import *
import bayes2
N = Nums("30s")
M = json.load(open(os.path.join(RES, "mode30.json")))
dat = {"A": np.loadtxt(os.path.join(RES, "est_data.csv"), delimiter=",", skiprows=1), "B": np.loadtxt(os.path.join(RES, "hab_data.csv"), delimiter=",", skiprows=1)}
def hess(f, x, h=1e-4):
    n = len(x); H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            hi = h * max(abs(x[i]), .1); hj = h * max(abs(x[j]), .1); z = []
            for si, sj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                a = x.copy(); a[i] += si * hi; a[j] += sj * hj; z.append(f(a))
            H[i, j] = H[j, i] = (z[0] - z[1] - z[2] + z[3]) / (4 * hi * hj)
    return H
def lap(f, x0):
    r = minimize(lambda z: -f(np.exp(z)) if np.isfinite(f(np.exp(z))) else 1e10, np.log(x0), method="Nelder-Mead", options=dict(maxiter=6000, xatol=1e-7, fatol=1e-9))
    mode = np.exp(r.x); H = -hess(f, mode); return f(mode) + .5 * len(mode) * np.log(2 * np.pi) - .5 * np.linalg.slogdet(H)[1]
from bayes import bet
orig = dict(h=bayes2.PRI["h"], gam=bayes2.PRI["gam"])
alts = {"uni": (st.beta(1, 1), st.beta(1, 1)), "tight": (bet(.5, .1), bet(.5, .1))}
for tag in "AB":
    base = M["0" + tag]["lp"] + 0  # model 0 Laplace from an_ch30 (own), recomputed here for self-containedness
    d = dat[tag]; f0 = lambda th: bayes2.logpost(th, d, 0)
    l0 = lap(f0, np.array(M["0" + tag]["mode"]))
    for nm, (ph, pg) in alts.items():
        bayes2.PRI["h"], bayes2.PRI["gam"] = ph, pg
        l1 = lap(lambda th: bayes2.logpost(th, d, 1), np.array(M["1" + tag]["mode"])); N.set(f"bf_{nm}_{tag}", l1 - l0, 2, True)
    bayes2.PRI["h"], bayes2.PRI["gam"] = orig["h"], orig["gam"]
N.write(); print(N.d)
