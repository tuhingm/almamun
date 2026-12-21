# Lecture 08 — Heteroscedasticity

## Learning objectives
By the end of this lecture you should be able to:

1. say what heteroscedasticity does and does not break;
2. run Breusch–Pagan and White tests;
3. use heteroscedasticity-consistent standard errors;
4. estimate by feasible generalized least squares.

## 1. Consequences
If \(\operatorname{Var}(u_i\mid x_i)=\sigma_i^2\), OLS remains unbiased and consistent, but the usual covariance formula is wrong and OLS is no longer efficient.

## 2. Robust covariance
\[
\hat V=(X'X)^{-1}\Big(\sum_i\hat u_i^2x_ix_i'\Big)(X'X)^{-1}.
\]
HC1 to HC3 adjust for small samples.

## 3. Tests and FGLS
Breusch–Pagan regresses \(\hat u_i^2\) on the regressors; White adds squares and cross products. If \(\operatorname{Var}(u\mid x)=\exp(x'\gamma)\), regress \(\ln\hat u_i^2\) on \(x\), then run weighted least squares with weights \(1/\hat h_i\).

```data
n = 1000
inc = rng.uniform(1, 10, n)
size = rng.integers(1, 7, n)
food = 2 + 0.6 * inc + 0.4 * size + rng.normal(0, 1, n) * np.exp(-0.9 + 0.22 * inc)
df = pd.DataFrame({"food": food, "income": inc, "size": size})
```

```lab
from statsmodels.stats.diagnostic import het_breuschpagan, het_white

ols = smf.ols("food ~ income + size", df).fit()
X = ols.model.exog
print(f"Breusch-Pagan p = {het_breuschpagan(ols.resid, X)[1]:.2g}")
print(f"White p         = {het_white(ols.resid, X)[1]:.2g}")

h = np.exp(smf.ols("np.log(r2) ~ income + size", df.assign(r2=ols.resid**2)).fit().fittedvalues)
fgls = smf.wls("food ~ income + size", df, weights=1 / h).fit()
hc3 = ols.get_robustcov_results("HC3")
print(pd.DataFrame({"OLS": ols.params, "se usual": ols.bse, "se HC3": hc3.bse,
                    "FGLS": fgls.params, "se FGLS": fgls.bse}).round(4))
```

<!--LAB-->

**Reading the output.** Both tests reject constant variance. OLS and FGLS agree on the coefficients within sampling error, while FGLS is more precise because it down-weights noisy high-income households.

## Problem set
1. Show that OLS remains unbiased under heteroscedasticity.
2. When is WLS with the wrong weights still consistent?
3. Simulate the coverage of the usual and HC3 95% intervals.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(E[\hat\beta\mid X]=\beta+(X'X)^{-1}X'E[u\mid X]=\beta\).
2. Whenever weights depend only on \(x\) and \(E[u\mid x]=0\); use robust standard errors.
3. The usual interval under-covers for the income slope; HC3 is close to 95%.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 8.
- White (1980), *Econometrica* 48, 817–838.
