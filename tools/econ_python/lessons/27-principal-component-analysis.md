# Lecture 27 — Principal Component Analysis

## Learning objectives
By the end of this lecture you should be able to:

1. derive components from the eigen-decomposition;
2. choose the number of components;
3. use components as factors in a regression;
4. state the limits of interpretation.

## 1. Construction
For standardised data \(Z\), solve \(\max_{\|v\|=1}\operatorname{Var}(Zv)\). The solutions are eigenvectors of \(Z'Z/(n-1)\), and eigenvalues are the variances.

## 2. How many
Scree plot, the Bai–Ng information criteria, or the eigenvalue-ratio rule.

## 3. Interpretation
Components are identified up to sign, and factors up to rotation. PCA ignores the outcome.

```data
n = 500
f = rng.normal(0, 1, (n, 2))
L = np.column_stack([rng.uniform(0.6, 1.0, 10), np.r_[rng.uniform(0.5, 0.9, 5), -rng.uniform(0.5, 0.9, 5)]])
Xs = f @ L.T + rng.normal(0, 0.6, (n, 10))
df = pd.DataFrame(Xs, columns=[f"ind{i}" for i in range(1, 11)])
df["growth"] = 1 + 0.8 * f[:, 0] + 0.3 * f[:, 1] + rng.normal(0, 0.5, n)
```

```lab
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
```

<!--LAB-->

**Reading the output.** Two components summarise ten indicators with little loss of fit. The first is a common level and the second a contrast between the two blocks.

## Problem set
1. Show that components are uncorrelated.
2. Redo the analysis without standardising after rescaling one indicator by 100.
3. Give a case where the last component predicts best.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Eigenvectors of a symmetric matrix are orthogonal.
2. The rescaled indicator dominates the first component.
3. When the outcome depends on a low-variance contrast among predictors.

</details>

## Reading
- Bai and Ng (2002), *Econometrica* 70, 191–221.
- Stock and Watson (2002), *Journal of the American Statistical Association* 97, 1167–1179.
