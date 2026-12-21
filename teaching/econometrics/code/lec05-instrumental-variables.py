"""Instrumental Variables and Two-Stage Least Squares - Econometrics, lecture 5. Data are synthetic (seed 2026012)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec05-instrumental-variables.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

ols = smf.ols("lwage ~ educ", df).fit()
first = smf.ols("educ ~ near_college", df).fit()
print(f"first stage: {first.params['near_college']:.3f}, F = {first.fvalue:.1f}")

y = df["lwage"].to_numpy()
X = sm.add_constant(df["educ"]).to_numpy()
Z = sm.add_constant(df["near_college"]).to_numpy()
Xhat = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
b = np.linalg.solve(Xhat.T @ X, Xhat.T @ y)
u = y - X @ b
A = np.linalg.inv(Xhat.T @ Xhat)
V = A @ (Xhat.T * u**2) @ Xhat @ A
print(f"OLS  {ols.params['educ']:.4f} (se {ols.bse['educ']:.4f})")
print(f"2SLS {b[1]:.4f} (robust se {np.sqrt(V[1,1]):.4f})   truth 0.08")

# control-function test of exogeneity
cf = smf.ols("lwage ~ educ + v", df.assign(v=first.resid)).fit(cov_type="HC1")
print(f"endogeneity test on first-stage residual: p = {cf.pvalues['v']:.2g}")
