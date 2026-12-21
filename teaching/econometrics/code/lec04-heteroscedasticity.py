"""Heteroscedasticity - Econometrics, lecture 4. Data are synthetic (seed 2026008)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec04-heteroscedasticity.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from statsmodels.stats.diagnostic import het_breuschpagan, het_white

ols = smf.ols("food ~ income + size", df).fit()
X = ols.model.exog
print(f"Breusch-Pagan p = {het_breuschpagan(ols.resid, X)[1]:.2g}")
print(f"White p         = {het_white(ols.resid, X)[1]:.2g}")

h = np.exp(smf.ols("np.log(r2) ~ income + size", df.assign(r2=ols.resid**2)).fit().fittedvalues)
fgls = smf.wls("food ~ income + size", df, weights=1 / h).fit()
hc3 = ols.get_robustcov_results("HC3")
print(pd.DataFrame({"OLS": ols.params, "se usual": ols.bse, "se HC3": hc3.bse,
                    "FGLS": fgls.params, "se FGLS": fgls.bse}).round(4))
