# Lecture 15 — Linear Regression: Advanced Treatment

## Learning objectives
By the end of this lecture you should be able to:

1. express OLS as a projection;
2. derive cluster-robust covariance;
3. compare analytic, cluster and bootstrap inference;
4. recognise when the number of clusters is the effective sample size.

## 1. Projection
\(\hat y=Py\) with \(P=X(X'X)^{-1}X'\), and \(\hat u=(I-P)y\). The linear projection \(E^*[y\mid x]\) exists whether or not the conditional mean is linear.

## 2. Clustered errors
With independent clusters \(g\),
\[
\hat V=(X'X)^{-1}\Big(\sum_gX_g'\hat u_g\hat u_g'X_g\Big)(X'X)^{-1},
\]
times a small-sample factor. The Moulton factor for a group-level regressor is about \(1+(m-1)\rho\) in variance terms.

## 3. Wild cluster bootstrap
With few clusters, impose the null, flip the signs of restricted residuals cluster by cluster, and recompute the t statistic.

```data
G, m = 30, 40
g = np.repeat(np.arange(G), m)
policy = (np.arange(G) % 2)[g]
x = rng.normal(0, 1, G * m)
y = 1 + 0.0 * policy + 0.5 * x + rng.normal(0, 0.5, G)[g] + rng.normal(0, 1, G * m)
df = pd.DataFrame({"school": g, "policy": policy, "x": x, "y": y})
```

```lab
f = "y ~ policy + x"
kw = dict(cov_type="cluster", cov_kwds={"groups": df["school"]})
iid = smf.ols(f, df).fit()
cl = smf.ols(f, df).fit(**kw)
print(f"policy estimate {iid.params['policy']:.3f} (truth 0)")
print(f"se iid {iid.bse['policy']:.3f}   se cluster {cl.bse['policy']:.3f}")

rng = np.random.default_rng(7)
r = smf.ols("y ~ x", df).fit()
gid = df["school"].to_numpy()
t = []
for _ in range(999):
    s = rng.choice([-1.0, 1.0], gid.max() + 1)[gid]
    b = smf.ols(f, df.assign(y=r.fittedvalues + s * r.resid)).fit(**kw)
    t.append(b.tvalues["policy"])
p = np.mean(np.abs(t) >= abs(cl.tvalues["policy"]))
print(f"p-values: iid {iid.pvalues['policy']:.3g}  cluster {cl.pvalues['policy']:.3g}  wild bootstrap {p:.3g}")
```

<!--LAB-->

**Reading the output.** The true policy effect is zero. The i.i.d. standard error ignores the school shock and is far too small for a school-level regressor.

## Problem set
1. Show \(P\) is symmetric and idempotent.
2. Derive the Moulton factor for equicorrelated errors.
3. Estimate the size of the three tests with \(G=10\).

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Multiply out \(P'\) and \(PP\).
2. \(\operatorname{Var}(\bar u_g)=\sigma^2[1+(m-1)\rho]/m\).
3. The i.i.d. test over-rejects heavily; the wild bootstrap is closest to nominal size.

</details>

## Reading
- Cameron, Gelbach and Miller (2008), *Review of Economics and Statistics* 90, 414–427.
- Hansen, *Econometrics*, chapters 3–4.
