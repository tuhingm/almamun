"""Ordered Choice - Econometrics, lecture 16. Data are synthetic (seed 2026020)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec16-ordered-probit-and-logit-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from statsmodels.miscmodels.ordinal_model import OrderedModel

y = pd.Categorical(df["rating"], ordered=True)
X = df[["income", "health"]]
m = OrderedModel(y, X, distr="logit").fit(method="bfgs", disp=False)
cuts = m.model.transform_threshold_params(m.params.iloc[2:].to_numpy())[1:-1]
print("slopes:", m.params.iloc[:2].round(3).to_dict(), " truth {income: 0.9, health: 0.6}")
print("cut-points:", cuts.round(3), " truth [-1.5, 0, 1.8]")

step = 1e-4
me = (m.model.predict(m.params, X.assign(income=X["income"] + step))
      - m.model.predict(m.params, X.assign(income=X["income"] - step))) / (2 * step)
print("marginal effect of income on P(rating=j):", me.mean(axis=0).round(4))

print("\nbinary logit at each cut (proportional-odds check)")
for j in (1, 2, 3):
    b = sm.Logit((df["rating"] >= j).astype(int), sm.add_constant(X)).fit(disp=0)
    print(f"  rating >= {j}: income {b.params['income']:.3f}  health {b.params['health']:.3f}")
