"""Simple Panel Data Methods - Econometrics, lecture 7. Data are synthetic (seed 2026010)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec07-simple-panel-data-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

cells = df.groupby(["treated", "post"])["y"].mean().unstack()
print(cells.round(3), "\n")
print(f"DiD from means: {(cells.loc[1,1] - cells.loc[1,0]) - (cells.loc[0,1] - cells.loc[0,0]):.3f}")

did = smf.ols("y ~ treated * post", df).fit(cov_type="cluster", cov_kwds={"groups": df["id"]})
print(f"DiD regression: {did.params['treated:post']:.3f}  se {did.bse['treated:post']:.3f}  (truth 2.5)")

diff = df.sort_values(["id", "post"]).groupby("id")[["y", "d"]].diff().dropna()
fd = smf.ols("y ~ d", diff).fit()
print(f"first difference: {fd.params['d']:.3f}")
print(f"naive post-period gap: {cells.loc[1,1] - cells.loc[0,1]:.3f}")
