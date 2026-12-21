"""Variable Transformations - Econometrics, lecture 3. Data are synthetic (seed 2026006)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec03-regression-variable-transformations.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

m = smf.ols("np.log(q) ~ np.log(price) + np.log(income) + age + I(age**2)", df).fit()
print(m.params.round(4).to_string())
b1, b2 = m.params["age"], m.params["I(age ** 2)"]
print(f"\nturning point in age: {-b1 / (2 * b2):.1f}  (truth {0.06 / 0.0014:.1f})")

naive = np.exp(m.fittedvalues)
smear = np.exp(m.resid).mean()
print(f"smearing factor {smear:.3f}")
print(f"mean q {df['q'].mean():.3f} | naive {naive.mean():.3f} | smeared {(naive * smear).mean():.3f}")

z = df.apply(lambda s: (s - s.mean()) / s.std())
print("\nbeta coefficients:", smf.ols("q ~ price + income + age", z).fit().params.drop("Intercept").round(3).to_dict())
