"""Chapters 30-31: posterior kernel for model 0 (baseline, 9 par.) and model 1 (habit+indexation, 11 par.)."""
import numpy as np, scipy.stats as st
import est, est2, bayes
NAMES = {0: est.NAMES, 1: est2.NAMES2}
PRI = dict(bayes.PRI); PRI["h"] = bayes.bet(.5, .2); PRI["gam"] = bayes.bet(.5, .25)
LB = dict(bayes.LB, h=1e-3, gam=1e-3); UB = dict(bayes.UB, h=.95, gam=.99)
def logprior(th, m):
    lp = 0.0
    for k, v in zip(NAMES[m], th):
        if not (LB[k] <= v <= UB[k]): return -np.inf
        lp += PRI[k].logpdf(v)
    return lp
def loglik(th, data, m):
    return est.loglik(np.asarray(th), data, ["pi", "x", "i"]) if m == 0 else est2.loglik2(np.asarray(th), data)
def logpost(th, data, m):
    lp = logprior(th, m)
    if not np.isfinite(lp): return -np.inf
    ll = loglik(th, data, m); return lp + ll if ll > -1e9 else -np.inf
