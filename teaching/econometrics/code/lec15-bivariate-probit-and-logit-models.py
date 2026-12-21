"""Bivariate Probit - Econometrics, lecture 15. Data are synthetic (seed 2026018)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec15-bivariate-probit-and-logit-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import optimize, stats
from scipy.special import owens_t, ndtr

def bvn_cdf(h, k, r):
    """P(Z1<=h, Z2<=k) with correlation r, using Owen's T function."""
    h = np.where(np.abs(h) < 1e-10, 1e-10, h)
    k = np.where(np.abs(k) < 1e-10, 1e-10, k)
    s = np.sqrt(1 - r**2)
    delta = np.where(h * k > 0, 0.0, 0.5)
    return 0.5 * (ndtr(h) + ndtr(k)) - owens_t(h, (k / h - r) / s) - owens_t(k, (h / k - r) / s) - delta

X = np.column_stack([np.ones(len(df)), df["income"]])
q1, q2 = 2 * df["internet"].to_numpy() - 1, 2 * df["ebank"].to_numpy() - 1

def nll(t):
    b1, b2, r = t[:2], t[2:4], np.tanh(t[4])
    total = 0.0
    for s in (-1, 1):                       # the correlation sign is +r or -r
        m = q1 * q2 == s
        total += np.log(np.clip(bvn_cdf(q1[m] * (X[m] @ b1), q2[m] * (X[m] @ b2), s * r), 1e-12, 1)).sum()
    return -total

res = optimize.minimize(nll, np.zeros(5), method="BFGS")
b1, b2, rho = res.x[:2], res.x[2:4], np.tanh(res.x[4])
print("eq1 [const, income]:", b1.round(3), " truth [0.3, 0.8]")
print("eq2 [const, income]:", b2.round(3), " truth [-0.4, 0.5]")
print(f"rho = {rho:.3f}  truth 0.6")

null = sum(smf.probit(f"{v} ~ income", df).fit(disp=0).llf for v in ("internet", "ebank"))
lr = 2 * (-res.fun - null)
print(f"LR test rho=0: {lr:.1f}, p = {stats.chi2.sf(lr, 1):.2g}")

a, b = b1[0], b2[0]                        # at income = 0
both = bvn_cdf(np.array(a), np.array(b), rho)
print(f"P(both) {both:.3f}   P(ebank | internet) {both / ndtr(a):.3f}   P(ebank) {ndtr(b):.3f}")
