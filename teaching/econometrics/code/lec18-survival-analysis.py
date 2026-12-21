"""Survival Analysis - Econometrics, lecture 18. Data are synthetic (seed 2026023)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec18-survival-analysis.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from scipy import optimize

print(f"censored share: {1 - df['found_job'].mean():.2f}")
for g, s in df.groupby("program"):
    km = sm.SurvfuncRight(s["weeks"], s["found_job"])
    S = lambda t: km.surv_prob[km.surv_times <= t][-1]
    print(f"program={g}: S(4) = {S(4):.3f}  S(8) = {S(8):.3f}  median = {km.quantile(0.5):.2f}")

X = df[["program", "age"]].to_numpy()
cox = sm.PHReg(df["weeks"], X, status=df["found_job"], ties="efron").fit()
print("\nCox log hazard ratios [program, age]:", cox.params.round(3), " truth [0.5, -0.3]")
print("hazard ratios:", np.exp(cox.params).round(2))

t, d = df["weeks"].to_numpy(), df["found_job"].to_numpy()
Z = np.column_stack([np.ones(len(df)), X])
def nll(th):
    xb, p = Z @ th[:3], np.exp(th[3])
    return -np.sum(d * (xb + np.log(p) + (p - 1) * np.log(t)) - np.exp(xb) * t**p)
w = optimize.minimize(nll, [-2, 0, 0, 0], method="BFGS").x
print(f"Weibull: program {w[1]:.3f}, age {w[2]:.3f}, shape p = {np.exp(w[3]):.3f}  truth 1.4")
print(f"mean duration if censoring is ignored: {t[d == 1].mean():.2f}; all spells: {t.mean():.2f}")
