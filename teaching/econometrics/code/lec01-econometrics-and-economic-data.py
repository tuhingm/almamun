"""Econometrics and Economic Data - Econometrics, lecture 1. Data are synthetic (seed 2026001)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec01-econometrics-and-economic-data.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

print(df.dtypes, "\n")
print("duplicate ids:", df["id"].duplicated().sum())
print("missing:", df.isna().sum()[lambda s: s > 0].to_dict())
print(df[["age", "educ", "wage"]].describe().round(2), "\n")

# 99 is a missing-value code, not 99 years of schooling
clean = df.assign(educ=df["educ"].where(df["educ"] != 99)).dropna()
print("rows kept:", len(clean), "of", len(df))
print("corr(educ, wage) raw:  ", round(df["educ"].corr(df["wage"]), 3))
print("corr(educ, wage) clean:", round(clean["educ"].corr(clean["wage"]), 3))
