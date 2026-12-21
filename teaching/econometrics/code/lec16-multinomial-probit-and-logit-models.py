"""Multinomial Choice - Econometrics, lecture 16. Data are synthetic (seed 2026019)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec16-multinomial-probit-and-logit-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

m = smf.mnlogit("mode ~ income", df).fit(disp=0)
print("0 = bus, 1 = car, 2 = walk  (base: bus)")
print(m.params.round(3).rename(columns={0: "car", 1: "walk"}))
print("truth: car [0.5, 1.0], walk [-0.2, -0.8]")
print("\nrelative-risk ratios:\n", np.exp(m.params).round(2).rename(columns={0: "car", 1: "walk"}))
me = m.get_margeff()
print("\naverage marginal effects of income (bus, car, walk):", me.margeff.round(4).ravel(),
      " sum =", round(float(me.margeff.sum()), 6))

# IIA in action: drop 'walk' and re-estimate the car-vs-bus odds
sub = df[df["mode"] != 2]
b = smf.logit("mode ~ income", sub).fit(disp=0)
print("\ncar vs bus without walk:", b.params.round(3).to_dict())
