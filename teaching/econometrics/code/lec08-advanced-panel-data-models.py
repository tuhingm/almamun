"""Advanced Panel Data Models - Econometrics, lecture 8. Data are synthetic (seed 2026016)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec08-advanced-panel-data-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

df["ly"] = df.groupby("id")["y"].shift(1)
df["ly2"] = df.groupby("id")["y"].shift(2)
d = df.dropna(subset=["ly"]).copy()

def twoway(z):
    return z - z.groupby(d["id"]).transform("mean") - z.groupby(d["t"]).transform("mean") + z.mean()

w = twoway(d[["y", "ly", "x"]])
pooled = smf.ols("y ~ ly + x", d).fit()
fe = smf.ols("y ~ ly + x - 1", w).fit(cov_type="cluster", cov_kwds={"groups": d["id"]})

diff = df.groupby("id")[["y", "ly", "x"]].diff()
ah = df[["id", "t", "ly2"]].join(diff).dropna()
X = np.column_stack([ah["ly"], ah["x"]])
Z = np.column_stack([ah["ly2"], ah["x"]])
b = np.linalg.solve(Z.T @ X, Z.T @ ah["y"].to_numpy())
print(pd.DataFrame({"pooled": pooled.params[["ly", "x"]], "two-way FE": fe.params,
                    "Anderson-Hsiao": b}, index=["ly", "x"]).round(3))
print("truth: rho = 0.5, beta = 1.0")
