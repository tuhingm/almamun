"""The Multiple Regression Model - Econometrics, lecture 1. Data are synthetic (seed 2026003)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec01-multiple-regression-model.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from statsmodels.stats.outliers_influence import variance_inflation_factor as vif

short = smf.ols("lwage ~ educ + exper", df).fit()
long = smf.ols("lwage ~ educ + exper + ability", df).fit()
print(f"educ, ability omitted:  {short.params['educ']:.4f}")
print(f"educ, ability included: {long.params['educ']:.4f}   (truth 0.07)")

resid = smf.ols("educ ~ exper + ability", df).fit().resid
print(f"FWL slope:              {(resid @ df['lwage']) / (resid @ resid):.4f}")

aux = smf.ols("ability ~ educ + exper", df).fit()
implied = long.params["educ"] + long.params["ability"] * aux.params["educ"]
print(f"long + bias formula:    {implied:.4f}")

X = sm.add_constant(df[["educ", "exper", "ability"]])
print({c: round(float(vif(X.to_numpy(), i)), 2) for i, c in enumerate(X.columns) if c != "const"})
