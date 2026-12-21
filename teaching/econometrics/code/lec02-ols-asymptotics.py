"""OLS Asymptotics - Econometrics, lecture 2. Data are synthetic (seed 2026005)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec02-ols-asymptotics.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import stats

rng = np.random.default_rng(1)
for n in (10, 50, 500, 5000):
    b = []
    for _ in range(3000):
        x = rng.exponential(1, n)
        u = rng.chisquare(2, n) - 2          # skewed, mean zero
        y = 2 + 0.5 * x + u
        xd = x - x.mean()
        b.append(xd @ y / (xd @ xd))
    z = np.sqrt(n) * (np.array(b) - 0.5)
    print(f"n={n:5d}  mean={np.mean(b):.3f}  sd={np.std(b):.3f}  "
          f"sd*sqrt(n)={z.std():.2f}  skew={stats.skew(z):.2f}")

r = smf.ols("y ~ x", df).fit()
aux = smf.ols("resid ~ x + z", df.assign(resid=r.resid)).fit()
LM = len(df) * aux.rsquared
print(f"\nLM test for z: {LM:.3f}  p = {stats.chi2.sf(LM, 1):.3f}")
