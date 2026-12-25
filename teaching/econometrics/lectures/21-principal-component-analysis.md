# Lecture 21 — Principal Component Analysis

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

## Problem set

1. Show that components are uncorrelated.
2. Redo the analysis without standardising after rescaling one indicator by 100.
3. Give a case where the last component predicts best.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Eigenvectors of a symmetric matrix are orthogonal.
2. The rescaled indicator dominates the first component.
3. When the outcome depends on a low-variance contrast among predictors.

</details>

## Computational lab

**Files:** [dataset (CSV)](../data/lec21-principal-component-analysis.csv){: download } · [Python script](../code/lec21-principal-component-analysis.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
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

**Output**

```text
eigenvalues: [4.31 3.69 0.33 0.29 0.27 0.26 0.23 0.23 0.21 0.18]
cumulative share: [0.431 0.8   0.833 0.861]
eigenvalue-ratio choice: 2

loadings (PC1, PC2):
    ind1  ind2  ind3  ind4  ind5  ind6  ind7  ind8  ind9  ind10
0  0.36  0.29  0.36  0.32  0.27  0.30  0.34  0.29  0.30   0.32
1  0.28  0.34  0.26  0.30  0.37 -0.34 -0.28 -0.36 -0.34  -0.28

R2 with 2 components 0.709; with all 10 indicators 0.712
```

**Reading the output.** Two components summarise ten indicators with little loss of fit. The first is a common level and the second a contrast between the two blocks.

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Method guides and online tools:</strong> <a href="../../../time-series-guide/factor-models.html">Factor model (principal components, Bai-Ng number of factors)</a> (<a href="../../../oes/index.html#factors">run online</a>)</p><p><strong>Statistics Division guides:</strong> <a href="../../../stat-guide/pca.html">Principal component analysis (PCA)</a> · <a href="../../../stat-guide/efa.html">Exploratory factor analysis (EFA)</a></p><p><strong>Related lectures:</strong> <a href="../../statistics/lectures/13-multivariate.html">Statistics, Lecture 13: Multivariate Analysis: PCA, Covariance, and Dimension Reduction</a></p></div>

<!--/course-links-->

## Reading
- Bai and Ng (2002), *Econometrica* 70, 191–221.
- Stock and Watson (2002), *Journal of the American Statistical Association* 97, 1167–1179.
