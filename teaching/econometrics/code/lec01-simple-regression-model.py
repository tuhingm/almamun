"""The Simple Regression Model - Econometrics, lecture 1. Data are synthetic (seed 2026002)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec01-simple-regression-model.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

x, y = df["ads"].to_numpy(), df["sales"].to_numpy()
b1 = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
b0 = y.mean() - b1 * x.mean()
u = y - b0 - b1 * x
print(f"by formula:  b0 = {b0:.3f}  b1 = {b1:.3f}")
print(f"sum u = {u.sum():.1e}   sum x*u = {(x * u).sum():.1e}")

fit = smf.ols("sales ~ ads", df).fit()
print(fit.params.round(3).to_dict(), " R2 =", round(fit.rsquared, 3))
print("95% CI for slope:", fit.conf_int().loc["ads"].round(3).tolist(), "(truth: 3.0)")
