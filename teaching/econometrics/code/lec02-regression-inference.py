"""Inference in the Regression Model - Econometrics, lecture 2. Data are synthetic (seed 2026004)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec02-regression-inference.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

ur = smf.ols("ly ~ lk + ll + x1 + x2", df).fit()
print(ur.summary().tables[1])

r = smf.ols("ly ~ lk + ll", df).fit()
F = ((r.ssr - ur.ssr) / 2) / (ur.ssr / ur.df_resid)
print(f"\nH0: x1 = x2 = 0      F = {F:.3f}  p = {ur.compare_f_test(r)[1]:.3f}")
crs = ur.t_test("lk + ll = 1")
print(f"H0: lk + ll = 1      estimate = {crs.effect.item():.3f}  p = {crs.pvalue.item():.3f}")
