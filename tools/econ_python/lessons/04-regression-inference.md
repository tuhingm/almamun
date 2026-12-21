# Lecture 04 — Inference in the Regression Model

## Learning objectives
By the end of this lecture you should be able to:

1. construct t statistics and confidence intervals;
2. test joint linear restrictions with an F test;
3. test a linear combination of coefficients;
4. separate statistical from economic significance.

## 1. The t statistic
Under the classical assumptions with normal errors,
\[
t=\frac{\hat\beta_j-\beta_{j0}}{se(\hat\beta_j)}\sim t_{n-k}.
\]

## 2. Joint restrictions
For \(q\) restrictions \(R\beta=r\), with restricted and unrestricted sums of squared residuals,
\[
F=\frac{(SSR_r-SSR_{ur})/q}{SSR_{ur}/(n-k)}\sim F_{q,\,n-k}.
\]

## 3. What a p-value is
It is the probability, if the null and the model hold, of a statistic at least as extreme as the one observed. It is not the probability that the null is true.

```data
n = 250
lk = rng.normal(4, 0.8, n)
ll = 0.5 * lk + rng.normal(3, 0.6, n)
x1, x2 = rng.normal(0, 1, n), rng.normal(0, 1, n)
ly = 1.0 + 0.35 * lk + 0.65 * ll + rng.normal(0, 0.3, n)
df = pd.DataFrame({"ly": ly, "lk": lk, "ll": ll, "x1": x1, "x2": x2})
```

```lab
ur = smf.ols("ly ~ lk + ll + x1 + x2", df).fit()
print(ur.summary().tables[1])

r = smf.ols("ly ~ lk + ll", df).fit()
F = ((r.ssr - ur.ssr) / 2) / (ur.ssr / ur.df_resid)
print(f"\nH0: x1 = x2 = 0      F = {F:.3f}  p = {ur.compare_f_test(r)[1]:.3f}")
crs = ur.t_test("lk + ll = 1")
print(f"H0: lk + ll = 1      estimate = {crs.effect.item():.3f}  p = {crs.pvalue.item():.3f}")
```

<!--LAB-->

**Reading the output.** The data were generated with constant returns to scale and irrelevant `x1`, `x2`. Compare each test with that truth, and remember that a 5% test rejects a true null one time in twenty.

## Problem set
1. Rewrite the regression so that one coefficient equals \(\beta_K+\beta_L-1\).
2. Show \(F=t^2\) when \(q=1\).
3. Repeat the data generation 1000 times and record how often the F test rejects at 5%.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Regress \(\ln y-\ln L\) on \(\ln K-\ln L\) and \(\ln L\); the coefficient on \(\ln L\) is \(\beta_K+\beta_L-1\).
2. For one restriction the F statistic is the squared standardized estimate.
3. The rejection rate should be close to 0.05.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 4.
