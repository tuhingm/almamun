"""Quantile Regression - Econometrics, lecture 20. Data are synthetic (seed 2026025)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec20-quantile-regression.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import stats

print("tau    slope     95% CI           truth")
for tau in (0.1, 0.25, 0.5, 0.75, 0.9):
    m = smf.quantreg("lwage ~ educ", df).fit(q=tau)
    lo, hi = m.conf_int().loc["educ"]
    print(f"{tau:4.2f}  {m.params['educ']:.4f}  [{lo:.4f}, {hi:.4f}]   {0.08 + 0.03 * stats.norm.ppf(tau):.4f}")
print("OLS slope:", round(smf.ols("lwage ~ educ", df).fit().params["educ"], 4))
