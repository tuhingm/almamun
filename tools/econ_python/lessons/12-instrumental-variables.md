# Lecture 12 — Instrumental Variables and Two-Stage Least Squares

## Learning objectives
By the end of this lecture you should be able to:

1. state relevance and exogeneity;
2. compute the IV ratio and 2SLS;
3. check first-stage strength;
4. compute correct 2SLS standard errors.

## 1. The idea
In \(y=\beta_0+\beta_1x+u\) with \(\operatorname{Cov}(x,u)\neq0\), an instrument \(z\) with \(\operatorname{Cov}(z,x)\neq0\) and \(\operatorname{Cov}(z,u)=0\) gives \(\beta_1=\operatorname{Cov}(z,y)/\operatorname{Cov}(z,x)\).

## 2. 2SLS
\(\hat\beta=(X'P_ZX)^{-1}X'P_Zy\). Residuals must be computed with the original \(x\), not the first-stage fitted values.

## 3. Strength
A small first-stage F means bias toward OLS and unreliable intervals. The rule of thumb of 10 is a rough screen, not a guarantee.

```data
n = 10000
ability = rng.normal(0, 1, n)
near = rng.integers(0, 2, n)
educ = 12 + 0.8 * near + 1.0 * ability + rng.normal(0, 1.5, n)
lwage = 1 + 0.08 * educ + 0.15 * ability + rng.normal(0, 0.3, n)
df = pd.DataFrame({"lwage": lwage, "educ": educ, "near_college": near})
```

```lab
ols = smf.ols("lwage ~ educ", df).fit()
first = smf.ols("educ ~ near_college", df).fit()
print(f"first stage: {first.params['near_college']:.3f}, F = {first.fvalue:.1f}")

y = df["lwage"].to_numpy()
X = sm.add_constant(df["educ"]).to_numpy()
Z = sm.add_constant(df["near_college"]).to_numpy()
Xhat = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
b = np.linalg.solve(Xhat.T @ X, Xhat.T @ y)
u = y - X @ b
A = np.linalg.inv(Xhat.T @ Xhat)
V = A @ (Xhat.T * u**2) @ Xhat @ A
print(f"OLS  {ols.params['educ']:.4f} (se {ols.bse['educ']:.4f})")
print(f"2SLS {b[1]:.4f} (robust se {np.sqrt(V[1,1]):.4f})   truth 0.08")

# control-function test of exogeneity
cf = smf.ols("lwage ~ educ + v", df.assign(v=first.resid)).fit(cov_type="HC1")
print(f"endogeneity test on first-stage residual: p = {cf.pvalues['v']:.2g}")
```

<!--LAB-->

**Reading the output.** OLS overstates the return to schooling because ability raises both. 2SLS is centred near the truth but has a much larger standard error: that is the price of using only the variation from college proximity.

## Problem set
1. Give one threat to the exclusion restriction for college proximity.
2. Show that with a binary instrument the IV estimator is the Wald ratio.
3. Reduce the first-stage coefficient to 0.05 and repeat 500 times.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Families near colleges may live in cities with higher wages.
2. Both covariances are proportional to differences in group means.
3. The estimates become widely dispersed, with a median pulled toward OLS.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 15.
- Staiger and Stock (1997), *Econometrica* 65, 557–586.
