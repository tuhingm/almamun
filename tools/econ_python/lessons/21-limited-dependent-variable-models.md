# Lecture 21 — Censoring, Truncation and Selection

## Learning objectives
By the end of this lecture you should be able to:

1. distinguish censoring from truncation;
2. estimate a Tobit model by maximum likelihood;
3. apply the Heckman two-step correction;
4. state the role of an exclusion restriction.

## 1. Tobit
\(y=\max(0,x'\beta+u)\), \(u\sim N(0,\sigma^2)\):
\[
\ell=\sum_{y_i=0}\ln\Phi\Big(-\frac{x_i'\beta}{\sigma}\Big)+\sum_{y_i>0}\ln\Big[\frac1\sigma\phi\Big(\frac{y_i-x_i'\beta}{\sigma}\Big)\Big].
\]

## 2. Selection
The wage is observed only if \(s=1[z'\gamma+v>0]\). With joint normality,
\(E[y\mid x,s=1]=x'\beta+\rho\sigma\,\lambda(z'\gamma)\), where \(\lambda=\phi/\Phi\) is the inverse Mills ratio.

## 3. Identification
Without a variable in \(z\) that is excluded from \(x\), \(\lambda\) is nearly collinear with \(x\).

```data
n = 4000
x = rng.normal(0, 1, n)
z = rng.normal(0, 1, n)
hours = np.maximum(0, 0.5 + 1.2 * x + rng.normal(0, 1.5, n))
e = rng.multivariate_normal([0, 0], [[1, 0.7], [0.7, 1]], n)
works = (0.3 + 0.5 * x + 1.0 * z + e[:, 0] > 0).astype(int)
wage = np.where(works == 1, 2 + 0.6 * x + e[:, 1], np.nan)
df = pd.DataFrame({"x": x, "z": z, "hours": hours, "works": works, "wage": wage})
```

```lab
from scipy import optimize, stats

X = sm.add_constant(df["x"]).to_numpy()
y = df["hours"].to_numpy()
pos = y > 0

def nll(t):
    b, s = t[:2], np.exp(t[2])
    xb = X @ b
    return -(stats.norm.logcdf(-xb[~pos] / s).sum() + stats.norm.logpdf(y[pos], xb[pos], s).sum())

res = optimize.minimize(nll, [0, 0, 0], method="BFGS")
print(f"censored share {1 - pos.mean():.2f}")
print("OLS all rows:   ", smf.ols("hours ~ x", df).fit().params.round(3).to_dict())
print("OLS positives:  ", smf.ols("hours ~ x", df[pos]).fit().params.round(3).to_dict())
print(f"Tobit: const {res.x[0]:.3f}, x {res.x[1]:.3f}, sigma {np.exp(res.x[2]):.3f}   truth 0.5, 1.2, 1.5")

sel = smf.probit("works ~ x + z", df).fit(disp=0)
xb = sel.fittedvalues
df["mills"] = stats.norm.pdf(xb) / stats.norm.cdf(xb)
s = df[df["works"] == 1]
naive = smf.ols("wage ~ x", s).fit()
heck = smf.ols("wage ~ x + mills", s).fit()
print("\nwage, naive:   ", naive.params.round(3).to_dict())
print("wage, two-step:", heck.params.round(3).to_dict(), "  truth 2, 0.6, rho*sigma 0.7")
```

<!--LAB-->

**Reading the output.** Both OLS regressions attenuate the hours slope; Tobit recovers it. Selection also biases the wage equation, and the Mills term corrects it. The second-step OLS standard errors are not valid; bootstrap both steps.

## Problem set
1. When does Tobit impose an implausible restriction?
2. Bootstrap the two-step standard errors.
3. Remove `z` from the selection equation and compare the variability of the estimates.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. It forces the same coefficients on participation and on intensity; a two-part model relaxes this.
2. Resample rows and repeat probit and OLS together.
3. Estimates become much more variable.

</details>

## Reading
- Heckman (1979), *Econometrica* 47, 153–161.
- Wooldridge, *Econometric Analysis of Cross Section and Panel Data*, chapters 17 and 19.
