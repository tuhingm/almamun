"""Simultaneous Equations - Econometrics, lecture 6. Data are synthetic (seed 2026013)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec06-simultaneous-equations.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

def tsls(y, X, Z):
    Xh = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
    return np.linalg.solve(Xh.T @ X, Xh.T @ df[y].to_numpy())

c = np.ones(len(df))
Z = np.column_stack([c, df["inc"], df["cost"]])
demand = tsls("q", np.column_stack([c, df["p"], df["inc"]]), Z)
supply = tsls("q", np.column_stack([c, df["p"], df["cost"]]), Z)
print("OLS demand:", smf.ols("q ~ p + inc", df).fit().params.round(3).to_dict())
print("OLS supply:", smf.ols("q ~ p + cost", df).fit().params.round(3).to_dict())
print(f"2SLS demand [const, p, inc]:  {demand.round(3)}   truth [20, -1.5, 0.8]")
print(f"2SLS supply [const, p, cost]: {supply.round(3)}   truth [2, 1.0, -1.2]")
