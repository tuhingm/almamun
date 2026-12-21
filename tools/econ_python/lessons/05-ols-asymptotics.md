# Lecture 05 — OLS Asymptotics

## Learning objectives
By the end of this lecture you should be able to:

1. prove consistency of OLS;
2. state its asymptotic distribution;
3. explain why normal errors are not needed in large samples;
4. study both results by Monte Carlo.

## 1. Consistency
\[
\hat\beta=\beta+\Big(\tfrac1n\sum x_ix_i'\Big)^{-1}\tfrac1n\sum x_iu_i .
\]
By the law of large numbers, if \(E[x_iu_i]=0\) and \(Q=E[x_ix_i']\) is invertible, \(\hat\beta\to_p\beta\).

## 2. Asymptotic normality
By the central limit theorem,
\[
\sqrt n(\hat\beta-\beta)\to_d N\big(0,\;Q^{-1}\Omega Q^{-1}\big),\qquad \Omega=E[x_ix_i'u_i^2].
\]

## 3. The LM statistic
Regress the restricted residuals on all regressors. Under \(q\) exclusion restrictions and homoskedasticity, \(nR^2\to_d\chi^2_q\).

```data
n = 500
x = rng.exponential(1, n)
y = 2 + 0.5 * x + (rng.chisquare(2, n) - 2)
df = pd.DataFrame({"x": x, "y": y, "z": rng.normal(0, 1, n)})
```

```lab
from scipy import stats

rng = np.random.default_rng(1)
for n in (10, 50, 500, 5000):
    b = []
    for _ in range(3000):
        x = rng.exponential(1, n)
        u = rng.chisquare(2, n) - 2          # skewed, mean zero
        y = 2 + 0.5 * x + u
        xd = x - x.mean()
        b.append(xd @ y / (xd @ xd))
    z = np.sqrt(n) * (np.array(b) - 0.5)
    print(f"n={n:5d}  mean={np.mean(b):.3f}  sd={np.std(b):.3f}  "
          f"sd*sqrt(n)={z.std():.2f}  skew={stats.skew(z):.2f}")

r = smf.ols("y ~ x", df).fit()
aux = smf.ols("resid ~ x + z", df.assign(resid=r.resid)).fit()
LM = len(df) * aux.rsquared
print(f"\nLM test for z: {LM:.3f}  p = {stats.chi2.sf(LM, 1):.3f}")
```

<!--LAB-->

**Reading the output.** The spread of \(\hat\beta\) shrinks at rate \(1/\sqrt n\) and its skewness fades although the errors are strongly skewed.

## Problem set
1. Which assumption gives consistency but not unbiasedness?
2. What limit does \(\sqrt n\cdot se(\hat\beta_1)\) approach here?
3. Replace the errors by Cauchy draws and explain the result.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(E[x_iu_i]=0\) alone; unbiasedness needs \(E[u_i\mid X]=0\).
2. \(\sigma_u/\sigma_x=2/1=2\).
3. The Cauchy distribution has no mean or variance, so neither the law of large numbers nor the central limit theorem applies.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 5.
- Hayashi, *Econometrics*, chapter 2.
