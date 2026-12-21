"""Fixed and Random Effects - Econometrics, lecture 7. Data are synthetic (seed 2026011)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec07-panel-data-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

g = df.groupby("id")
cl = dict(cov_type="cluster", cov_kwds={"groups": df["id"]})
pooled = smf.ols("y ~ x", df).fit(**cl)
w = df[["x", "y"]] - g[["x", "y"]].transform("mean")
fe = smf.ols("y ~ x - 1", w).fit(**cl)

T = 8
su2 = (fe.resid**2).sum() / (len(df) - df["id"].nunique() - 1)
means = g[["x", "y"]].mean()
between = smf.ols("y ~ x", means).fit()
sa2 = max(between.mse_resid - su2 / T, 0)
theta = 1 - np.sqrt(su2 / (su2 + T * sa2))
q = df[["x", "y"]] - theta * g[["x", "y"]].transform("mean")
re = sm.OLS(q["y"], sm.add_constant(q["x"]) * [1 - theta, 1]).fit()

mund = smf.ols("y ~ x + xbar", df.assign(xbar=g["x"].transform("mean"))).fit(**cl)
print(f"pooled {pooled.params['x']:.3f}   FE {fe.params['x']:.3f} (se {fe.bse['x']:.3f})   "
      f"RE {re.params['x']:.3f}   theta {theta:.2f}   (truth 0.5)")
print(f"Mundlak: coef on x {mund.params['x']:.3f}, on xbar {mund.params['xbar']:.3f}, p = {mund.pvalues['xbar']:.2g}")
