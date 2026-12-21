"""Principal Component Analysis - Econometrics, lecture 21. Data are synthetic (seed 2026027)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec21-principal-component-analysis.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

from sklearn.decomposition import PCA

X = df.filter(like="ind")
Z = (X - X.mean()) / X.std()
pca = PCA().fit(Z)
ev = pca.explained_variance_
print("eigenvalues:", ev.round(2))
print("cumulative share:", pca.explained_variance_ratio_.cumsum()[:4].round(3))
print("eigenvalue-ratio choice:", int(np.argmax(ev[:-1] / ev[1:]) + 1))
print("\nloadings (PC1, PC2):\n", pd.DataFrame(pca.components_[:2].T, index=X.columns).round(2).T.to_string())

F = pca.transform(Z)[:, :2]
pcr = sm.OLS(df["growth"], sm.add_constant(F)).fit()
full = sm.OLS(df["growth"], sm.add_constant(Z)).fit()
print(f"\nR2 with 2 components {pcr.rsquared:.3f}; with all 10 indicators {full.rsquared:.3f}")
