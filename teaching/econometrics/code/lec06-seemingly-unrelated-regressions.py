"""Seemingly Unrelated Regressions - Econometrics, lecture 6. Data are synthetic (seed 2026029)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec06-seemingly-unrelated-regressions.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import linalg, stats

n = len(df)
Xs = [sm.add_constant(df[v]).to_numpy() for v in ("q_a", "q_b")]
ys = [df[v].to_numpy() for v in ("inv_a", "inv_b")]
ols = [sm.OLS(y, X).fit() for y, X in zip(ys, Xs)]
E = np.column_stack([m.resid for m in ols])
S = E.T @ E / n
X, y = linalg.block_diag(*Xs), np.concatenate(ys)
Om = np.kron(np.linalg.inv(S), np.eye(n))
V = np.linalg.inv(X.T @ Om @ X)
b = V @ X.T @ Om @ y

print(f"residual correlation {S[0,1] / np.sqrt(S[0,0] * S[1,1]):.3f}")
print(pd.DataFrame({"OLS": np.r_[ols[0].params, ols[1].params], "se OLS": np.r_[ols[0].bse, ols[1].bse],
                    "SUR": b, "se SUR": np.sqrt(np.diag(V))},
                   index=["a: const", "a: q", "b: const", "b: q"]).round(3))
R = np.array([0, 1, 0, -1.0])
W = (R @ b)**2 / (R @ V @ R)
print(f"\nH0: equal q slopes  Wald = {W:.3f}, p = {stats.chi2.sf(W, 1):.3f}")
