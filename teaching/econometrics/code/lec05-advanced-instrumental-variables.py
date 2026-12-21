"""Instrumental Variables: GMM and Weak Instruments - Econometrics, lecture 5. Data are synthetic (seed 2026028)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec05-advanced-instrumental-variables.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import stats, linalg

n = len(df)
y = df["y"].to_numpy()
X = sm.add_constant(df["x"]).to_numpy()
Z = sm.add_constant(df[["z1", "z2", "z3"]]).to_numpy()

def gmm(W):
    A = X.T @ Z @ W
    return np.linalg.solve(A @ Z.T @ X, A @ Z.T @ y)

b1 = gmm(np.linalg.inv(Z.T @ Z / n))
u = y - X @ b1
Wopt = np.linalg.inv((Z.T * u**2) @ Z / n)
b2 = gmm(Wopt)
g = Z.T @ (y - X @ b2) / n
J = n * g @ Wopt @ g
F = smf.ols("x ~ z1 + z2 + z3", df).fit().fvalue

P = Z @ np.linalg.pinv(Z)
Y = np.column_stack([y, df["x"]])
M1 = np.eye(n) - 1 / n
k = linalg.eigh(Y.T @ M1 @ Y, Y.T @ (np.eye(n) - P) @ Y, eigvals_only=True)[0]
Mz = np.eye(n) - P
liml = np.linalg.solve(X.T @ (np.eye(n) - k * Mz) @ X, X.T @ (np.eye(n) - k * Mz) @ y)

grid = np.linspace(-1, 2, 601)
keep = [b for b in grid
        if smf.ols("e ~ z1 + z2 + z3", df.assign(e=y - b * df["x"])).fit(cov_type="HC1")
              .wald_test("z1 = 0, z2 = 0, z3 = 0", use_f=False, scalar=True).pvalue > 0.05]

print(f"first-stage F {F:.1f}")
print(f"OLS  {np.linalg.lstsq(X, y, rcond=None)[0][1]:.3f}")
print(f"2SLS {b1[1]:.3f}   efficient GMM {b2[1]:.3f}   LIML {liml[1]:.3f}   truth 0.5")
print(f"J = {J:.2f}, p = {stats.chi2.sf(J, 2):.3f}")
print(f"robust Anderson-Rubin 95% set: [{min(keep):.3f}, {max(keep):.3f}]")
