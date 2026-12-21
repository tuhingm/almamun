"""Linear Regression: Advanced Treatment - Econometrics, lecture 4. Data are synthetic (seed 2026015)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec04-linear-regression.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

f = "y ~ policy + x"
kw = dict(cov_type="cluster", cov_kwds={"groups": df["school"]})
iid = smf.ols(f, df).fit()
cl = smf.ols(f, df).fit(**kw)
print(f"policy estimate {iid.params['policy']:.3f} (truth 0)")
print(f"se iid {iid.bse['policy']:.3f}   se cluster {cl.bse['policy']:.3f}")

rng = np.random.default_rng(7)
r = smf.ols("y ~ x", df).fit()
gid = df["school"].to_numpy()
t = []
for _ in range(999):
    s = rng.choice([-1.0, 1.0], gid.max() + 1)[gid]
    b = smf.ols(f, df.assign(y=r.fittedvalues + s * r.resid)).fit(**kw)
    t.append(b.tvalues["policy"])
p = np.mean(np.abs(t) >= abs(cl.tvalues["policy"]))
print(f"p-values: iid {iid.pvalues['policy']:.3g}  cluster {cl.pvalues['policy']:.3g}  wild bootstrap {p:.3g}")
