"""Count Data Models - Econometrics, lecture 17. Data are synthetic (seed 2026022)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec17-count-data-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from statsmodels.discrete.count_model import ZeroInflatedPoisson

pois = smf.poisson("visits ~ x", df).fit(disp=0)
rob = smf.poisson("visits ~ x", df).fit(disp=0, cov_type="HC1")
nb = smf.negativebinomial("visits ~ x", df).fit(disp=0)
zip_ = ZeroInflatedPoisson(df["visits"], sm.add_constant(df["x"])).fit(method="bfgs", maxiter=300, disp=0)

mu = pois.predict(df)
aux = sm.OLS(((df["visits"] - mu)**2 - df["visits"]) / mu, mu).fit()
print(f"overdispersion test: alpha = {aux.params.iloc[0]:.3f}, t = {aux.tvalues.iloc[0]:.1f}")
print(f"Poisson slope {pois.params['x']:.3f}: se ML {pois.bse['x']:.4f}, robust {rob.bse['x']:.4f}")
print(f"NB slope {nb.params['x']:.3f}, alpha {nb.params['alpha']:.3f}   truth 0.4, 0.8")
print(f"rate ratio per unit x: {np.exp(nb.params['x']):.3f}")
print(f"AIC  Poisson {pois.aic:.0f}  ZIP {zip_.aic:.0f}  NB {nb.aic:.0f}")
print(f"share of zeros: data {(df['visits'] == 0).mean():.3f}, Poisson {np.exp(-mu).mean():.3f}")
