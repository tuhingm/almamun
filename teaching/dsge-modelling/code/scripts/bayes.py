import numpy as np, scipy.stats as st, json
import est
NAMES = est.NAMES
def gam(m, s): return st.gamma(a=(m / s) ** 2, scale=s ** 2 / m)
def bet(m, s):
    nu = m * (1 - m) / s ** 2 - 1; return st.beta(m * nu, (1 - m) * nu)
PRI = dict(kappa=gam(.2, .1), phipi=st.norm(1.5, .25), phix=gam(.2, .15), rhoi=bet(.6, .2), rhor=bet(.7, .15), rhou=bet(.5, .2), sigr=gam(.3, .2), sigu=gam(.3, .2), sigm=gam(.3, .2))
LB = dict(kappa=1e-3, phipi=1.01, phix=1e-3, rhoi=1e-3, rhor=1e-3, rhou=1e-3, sigr=1e-3, sigu=1e-3, sigm=1e-3)
UB = dict(kappa=2, phipi=5, phix=2, rhoi=.99, rhor=.99, rhou=.99, sigr=3, sigu=3, sigm=3)
def logprior(th):
    lp = 0.0
    for k, v in zip(NAMES, th):
        if not (LB[k] <= v <= UB[k]): return -np.inf
        lp += PRI[k].logpdf(v)
    return lp
def logpost(th, data, obs=("pi", "x", "i"), prior=True):
    lp = logprior(th) if prior else 0.0
    if not np.isfinite(lp): return -np.inf
    ll = est.loglik(np.asarray(th), data, list(obs))
    return lp + ll if ll > -1e9 else -np.inf
