"""Censoring, Truncation and Selection - Econometrics, lecture 17. Data are synthetic (seed 2026021)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec17-limited-dependent-variable-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import optimize, stats

X = sm.add_constant(df["x"]).to_numpy()
y = df["hours"].to_numpy()
pos = y > 0

def nll(t):
    b, s = t[:2], np.exp(t[2])
    xb = X @ b
    return -(stats.norm.logcdf(-xb[~pos] / s).sum() + stats.norm.logpdf(y[pos], xb[pos], s).sum())

res = optimize.minimize(nll, [0, 0, 0], method="BFGS")
print(f"censored share {1 - pos.mean():.2f}")
print("OLS all rows:   ", smf.ols("hours ~ x", df).fit().params.round(3).to_dict())
print("OLS positives:  ", smf.ols("hours ~ x", df[pos]).fit().params.round(3).to_dict())
print(f"Tobit: const {res.x[0]:.3f}, x {res.x[1]:.3f}, sigma {np.exp(res.x[2]):.3f}   truth 0.5, 1.2, 1.5")

sel = smf.probit("works ~ x + z", df).fit(disp=0)
xb = sel.fittedvalues
df["mills"] = stats.norm.pdf(xb) / stats.norm.cdf(xb)
s = df[df["works"] == 1]
naive = smf.ols("wage ~ x", s).fit()
heck = smf.ols("wage ~ x + mills", s).fit()
print("\nwage, naive:   ", naive.params.round(3).to_dict())
print("wage, two-step:", heck.params.round(3).to_dict(), "  truth 2, 0.6, rho*sigma 0.7")
