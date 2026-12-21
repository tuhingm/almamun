"""Regression with Indicator Variables - Econometrics, lecture 3. Data are synthetic (seed 2026007)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec03-regression-with-indicator-variables.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

m = smf.ols("lwage ~ C(sector) + union * exper", df).fit()
print(m.params.round(4).to_string())
for x in (0, 10, 25):
    print(f"union gap at exper={x:2d}: {m.params['union'] + x * m.params['union:exper']:.3f}")

pooled = smf.ols("lwage ~ C(sector) + exper", df).fit()
F, p, q = m.compare_f_test(pooled)
print(f"\nChow test (union intercept and slope): F = {F:.2f}, p = {p:.2g}")

lpm = smf.ols("train ~ union + exper", df).fit(cov_type="HC1")
print("\nLPM:", lpm.params.round(4).to_dict())
print("fitted range:", round(lpm.fittedvalues.min(), 3), "to", round(lpm.fittedvalues.max(), 3))
