# Lecture 19 — Spatial Econometrics

## Learning objectives
By the end of this lecture you should be able to:

1. build a spatial weights matrix;
2. test residuals with Moran's I;
3. estimate the spatial lag model by maximum likelihood;
4. report direct and indirect effects.

## 1. Weights
\(W\) records who is a neighbour of whom, usually row-standardised with a zero diagonal. It is an assumption; check sensitivity to it.

## 2. Models
Spatial lag (SAR): \(y=\rho Wy+X\beta+e\). Spatial error: \(y=X\beta+u\), \(u=\lambda Wu+e\). OLS is inconsistent for SAR because \(Wy\) depends on \(e\).

## 3. Likelihood
\[
\ell=\ln|I-\rho W|-\frac n2\ln\hat\sigma^2(\rho)+\text{const}.
\]
Effects are read from \((I-\rho W)^{-1}\beta_k\): the mean diagonal is the direct effect and the mean row sum is the total.

## Problem set

1. Why must \(\rho\) lie inside the range set by the eigenvalues of \(W\)?
2. Repeat with 10 neighbours.
3. Simulate a spatial error model and compare OLS and SAR.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(I-\rho W\) must be invertible with a positive determinant.
2. Estimates change somewhat, since \(W\) is part of the model.
3. OLS slopes remain consistent but their standard errors are wrong.

</details>

## Computational lab

**Files:** [dataset (CSV)](../data/lec19-spatial-econometrics.csv){: download } · [Python script](../code/lec19-spatial-econometrics.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
from scipy import optimize

n = len(df)
xy = df[["lon", "lat"]].to_numpy()
D = np.linalg.norm(xy[:, None] - xy[None], axis=2)
np.fill_diagonal(D, np.inf)
W = np.zeros((n, n))
W[np.arange(n)[:, None], np.argsort(D, axis=1)[:, :5]] = 1 / 5

X = sm.add_constant(df["x"]).to_numpy()
y = df["y"].to_numpy()
M = np.eye(n) - X @ np.linalg.pinv(X)

def moran(e):
    return n / W.sum() * (e @ W @ e) / (e @ e)

ols = sm.OLS(y, X).fit()
rng = np.random.default_rng(3)
sims = [moran(M @ rng.permutation(ols.resid)) for _ in range(999)]
print(f"Moran's I of OLS residuals {moran(ols.resid):.3f}, permutation p = {(1 + sum(s >= moran(ols.resid) for s in sims)) / 1000:.3f}")

eig = np.linalg.eigvals(W)
def nll(r):
    e = M @ (y - r * (W @ y))
    return -(np.log(1 - r * eig).sum().real - n / 2 * np.log(e @ e / n))

rho = optimize.minimize_scalar(nll, bounds=(-0.99, 0.99), method="bounded").x
beta = np.linalg.lstsq(X, y - rho * (W @ y), rcond=None)[0]
S = np.linalg.inv(np.eye(n) - rho * W) * beta[1]
direct, total = np.trace(S) / n, S.sum() / n
print(f"OLS slope {ols.params[1]:.3f}")
print(f"SAR: rho {rho:.3f}, const {beta[0]:.3f}, slope {beta[1]:.3f}   truth 0.5, 1, 2")
print(f"direct {direct:.3f}  indirect {total - direct:.3f}  total {total:.3f}")
```

**Output**

```text
Moran's I of OLS residuals 0.387, permutation p = 0.001
OLS slope 2.210
SAR: rho 0.526, const 0.961, slope 2.037   truth 0.5, 1, 2
direct 2.179  indirect 2.121  total 4.300
```

**Reading the output.** The slope coefficient is not the whole effect. A change in one region spills over to its neighbours and back, so the total effect is near \(\beta/(1-\rho)\).

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Method guides and online tools:</strong> <a href="../../../panel-data-guide/spatial.html">Spatial panel models (SAR, SEM, SDM)</a> (<a href="../../../oes/index.html#spatial">run online</a>) · <a href="../../../productivity-guide/spatial-regression.html">Spatial regression: Moran&#x27;s I, spatial lag and spatial error</a> (<a href="../../../oes/index.html#spatial_cs">run online</a>)</p><p><strong>Related lectures:</strong> <a href="../../econometrics/lectures/07-panel-data.html">Econometrics, Lecture 7: Panel Data: Fixed Effects, Random Effects, and Correlated Effects</a></p></div>

<!--/course-links-->

## Reading
- LeSage and Pace, *Introduction to Spatial Econometrics*.
- Anselin, *Spatial Econometrics: Methods and Models*.
