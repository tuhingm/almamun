"""Specification and Data Problems - Econometrics, lecture 3. Data are synthetic (seed 2026009)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec03-regression-specification.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from statsmodels.stats.diagnostic import linear_reset

lin = smf.ols("y ~ x", df).fit()
quad = smf.ols("y ~ x + I(x**2)", df).fit()
for name, m in (("linear", lin), ("quadratic", quad)):
    p = linear_reset(m, power=3, use_f=True).pvalue
    print(f"{name:9s} RESET p = {float(p):.3g}  AIC = {m.aic:.1f}  BIC = {m.bic:.1f}")

folds = np.random.default_rng(0).integers(0, 5, len(df))
for f in ("y ~ x", "y ~ x + I(x**2)"):
    e = [((df[folds == k]["y"] - smf.ols(f, df[folds != k]).fit().predict(df[folds == k]))**2).mean()
         for k in range(5)]
    print(f"5-fold MSE  {f:18s} {np.mean(e):.3f}")

print("largest Cook's distance:", round(quad.get_influence().cooks_distance[0].max(), 3))
a = smf.ols("y ~ x", df).fit().params["x"]
b = smf.ols("y ~ x_noisy", df).fit().params["x_noisy"]
print(f"slope with true x {a:.3f}, with noisy x {b:.3f}, predicted ratio {(100/12) / (100/12 + 4):.2f}")
