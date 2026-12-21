"""Introduction to Probit and Logit - Econometrics, lecture 15. Data are synthetic (seed 2026014)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec15-probit-and-logit-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

lpm = smf.ols("work ~ educ + kids", df).fit(cov_type="HC1")
logit = smf.logit("work ~ educ + kids", df).fit(disp=0)
probit = smf.probit("work ~ educ + kids", df).fit(disp=0)
print(pd.DataFrame({"LPM": lpm.params, "logit": logit.params, "probit": probit.params}).round(4))
print("\nAverage marginal effects")
print(pd.DataFrame({"LPM": lpm.params.drop("Intercept"),
                    "logit": logit.get_margeff().margeff,
                    "probit": probit.get_margeff().margeff}).round(4))
acc = ((logit.predict(df) > 0.5) == df["work"]).mean()
print(f"\naccuracy {acc:.3f} vs majority class {max(df['work'].mean(), 1 - df['work'].mean()):.3f}"
      f"   McFadden R2 {logit.prsquared:.3f}")
