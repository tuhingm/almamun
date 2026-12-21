# Lecture 11 — Fixed and Random Effects

## Learning objectives
By the end of this lecture you should be able to:

1. compute the within estimator;
2. write random effects as quasi-demeaning;
3. apply the Mundlak (correlated random effects) test;
4. choose between FE and RE with an argument, not only a p-value.

## 1. Within estimator
\[
y_{it}-\bar y_i=\beta(x_{it}-\bar x_i)+(u_{it}-\bar u_i).
\]
It is consistent for any correlation between \(a_i\) and \(x_{it}\), given strict exogeneity.

## 2. Random effects
Subtract \(\theta\bar y_i\) with \(\theta=1-\sqrt{\sigma_u^2/(\sigma_u^2+T\sigma_a^2)}\). RE requires \(E[a_i\mid x_i]=0\).

## 3. Mundlak device
Add \(\bar x_i\) to the pooled regression. Its coefficient is zero under the RE assumption, and the coefficient on \(x_{it}\) equals the within estimate.

```data
N, T = 300, 8
ids = np.repeat(np.arange(N), T)
year = np.tile(np.arange(T), N)
a = rng.normal(0, 1, N)
x = 0.8 * a[ids] + rng.normal(0, 1, N * T)
y = 1 + 0.5 * x + a[ids] + rng.normal(0, 1, N * T)
df = pd.DataFrame({"id": ids, "year": year, "x": x, "y": y})
```

```lab
g = df.groupby("id")
cl = dict(cov_type="cluster", cov_kwds={"groups": df["id"]})
pooled = smf.ols("y ~ x", df).fit(**cl)
w = df[["x", "y"]] - g[["x", "y"]].transform("mean")
fe = smf.ols("y ~ x - 1", w).fit(**cl)

T = 8
su2 = (fe.resid**2).sum() / (len(df) - df["id"].nunique() - 1)
means = g[["x", "y"]].mean()
between = smf.ols("y ~ x", means).fit()
sa2 = max(between.mse_resid - su2 / T, 0)
theta = 1 - np.sqrt(su2 / (su2 + T * sa2))
q = df[["x", "y"]] - theta * g[["x", "y"]].transform("mean")
re = sm.OLS(q["y"], sm.add_constant(q["x"]) * [1 - theta, 1]).fit()

mund = smf.ols("y ~ x + xbar", df.assign(xbar=g["x"].transform("mean"))).fit(**cl)
print(f"pooled {pooled.params['x']:.3f}   FE {fe.params['x']:.3f} (se {fe.bse['x']:.3f})   "
      f"RE {re.params['x']:.3f}   theta {theta:.2f}   (truth 0.5)")
print(f"Mundlak: coef on x {mund.params['x']:.3f}, on xbar {mund.params['xbar']:.3f}, p = {mund.pvalues['xbar']:.2g}")
```

<!--LAB-->

**Reading the output.** Pooled OLS is badly biased upward. RE is biased less but still biased, and the Mundlak term rejects its assumption.

## Problem set
1. Show that \(\theta=0\) gives pooled OLS and \(\theta=1\) gives FE.
2. Why can FE not estimate the effect of a time-invariant regressor?
3. Set the 0.8 loading to zero and compare the standard errors of FE and RE.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Substitute into the quasi-demeaned equation.
2. Demeaning turns it into a column of zeros.
3. Both become consistent and RE is more precise.

</details>

## Reading
- Wooldridge, *Econometric Analysis of Cross Section and Panel Data*, chapter 10.
- Mundlak (1978), *Econometrica* 46, 69–85.
