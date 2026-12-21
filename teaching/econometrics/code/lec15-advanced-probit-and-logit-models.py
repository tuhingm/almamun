"""Binary Choice by Maximum Likelihood - Econometrics, lecture 15. Data are synthetic (seed 2026017)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec15-advanced-probit-and-logit-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import optimize, stats

X = np.column_stack([np.ones(len(df)), df["x"], df["d"], df["x"] * df["d"]])
y = df["y"].to_numpy()

def nll(b):
    eta = X @ b
    return np.sum(np.logaddexp(0, eta) - y * eta)

def score(b):
    return X.T @ (1 / (1 + np.exp(-X @ b)) - y)

res = optimize.minimize(nll, np.zeros(4), jac=score, method="BFGS")
p = 1 / (1 + np.exp(-X @ res.x))
Ai = np.linalg.inv((X.T * (p * (1 - p))) @ X)
B = (X.T * (y - p)**2) @ X
print(pd.DataFrame({"coef": res.x, "se": np.sqrt(np.diag(Ai)), "se sandwich": np.sqrt(np.diag(Ai @ B @ Ai))},
                   index=["const", "x", "d", "x:d"]).round(4))

full = smf.logit("y ~ x * d + z", df).fit(disp=0)
base = smf.logit("y ~ x * d", df).fit(disp=0)
lr = 2 * (full.llf - base.llf)
print(f"\nLR test for z: {lr:.3f}, p = {stats.chi2.sf(lr, 1):.3f}")

P = lambda x, d: full.predict(pd.DataFrame({"x": x, "d": d, "z": df["z"]})).to_numpy()
cross = (P(df["x"] + 1, 1) - P(df["x"], 1)) - (P(df["x"] + 1, 0) - P(df["x"], 0))
print(f"average interaction effect on probability: {cross.mean():.4f}")
