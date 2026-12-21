"""Propensity Score Methods - Econometrics, lecture 13. Data are synthetic (seed 2026026)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec13-propensity-score-matching.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

ps = smf.logit("train ~ x1 + x2", df).fit(disp=0).predict(df).to_numpy()
d, y = df["train"].to_numpy(), df["y"].to_numpy()
t, c = np.where(d == 1)[0], np.where(d == 0)[0]
order = c[np.argsort(ps[c])]
pos = np.clip(np.searchsorted(ps[order], ps[t]), 1, len(order) - 1)
left, right = order[pos - 1], order[pos]
match = np.where(ps[t] - ps[left] <= ps[right] - ps[t], left, right)   # with replacement

for v in ("x1", "x2"):
    x = df[v].to_numpy()
    s = np.sqrt((x[t].var() + x[c].var()) / 2)
    print(f"std. diff {v}: before {(x[t].mean() - x[c].mean()) / s:.3f}, after {(x[t].mean() - x[match].mean()) / s:.3f}")

w = ps[c] / (1 - ps[c])
mu0 = smf.ols("y ~ x1 + x2", df[df["train"] == 0]).fit().predict(df).to_numpy()
aipw = (y[t] - mu0[t]).mean() - np.average(y[c] - mu0[c], weights=w)
print(f"\nraw difference {y[t].mean() - y[c].mean():.3f}")
print(f"matching ATT   {(y[t] - y[match]).mean():.3f}")
print(f"IPW ATT        {y[t].mean() - np.average(y[c], weights=w):.3f}")
print(f"AIPW ATT       {aipw:.3f}      truth 1.5")
