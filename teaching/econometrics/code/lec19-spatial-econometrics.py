"""Spatial Econometrics - Econometrics, lecture 19. Data are synthetic (seed 2026024)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec19-spatial-econometrics.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import optimize

n = len(df)
xy = df[["lon", "lat"]].to_numpy()
D = np.linalg.norm(xy[:, None] - xy[None], axis=2)
np.fill_diagonal(D, np.inf)
W = np.zeros((n, n))
W[np.arange(n)[:, None], np.argsort(D, axis=1)[:, :5]] = 1 / 5

X = sm.add_constant(df["x"]).to_numpy()
y = df["y"].to_numpy()
M = np.eye(n) - X @ np.linalg.pinv(X)

def moran(e):
    return n / W.sum() * (e @ W @ e) / (e @ e)

ols = sm.OLS(y, X).fit()
rng = np.random.default_rng(3)
sims = [moran(M @ rng.permutation(ols.resid)) for _ in range(999)]
print(f"Moran's I of OLS residuals {moran(ols.resid):.3f}, permutation p = {(1 + sum(s >= moran(ols.resid) for s in sims)) / 1000:.3f}")

eig = np.linalg.eigvals(W)
def nll(r):
    e = M @ (y - r * (W @ y))
    return -(np.log(1 - r * eig).sum().real - n / 2 * np.log(e @ e / n))

rho = optimize.minimize_scalar(nll, bounds=(-0.99, 0.99), method="bounded").x
beta = np.linalg.lstsq(X, y - rho * (W @ y), rcond=None)[0]
S = np.linalg.inv(np.eye(n) - rho * W) * beta[1]
direct, total = np.trace(S) / n, S.sum() / n
print(f"OLS slope {ols.params[1]:.3f}")
print(f"SAR: rho {rho:.3f}, const {beta[0]:.3f}, slope {beta[1]:.3f}   truth 0.5, 1, 2")
print(f"direct {direct:.3f}  indirect {total - direct:.3f}  total {total:.3f}")
