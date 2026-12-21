# Lecture 25 — Quantile Regression

## Learning objectives
By the end of this lecture you should be able to:

1. define conditional quantiles and the check loss;
2. estimate effects across the distribution;
3. interpret coefficient differences between quantiles;
4. avoid reading them as effects on particular individuals.

## 1. Check loss
\[
\hat\beta(\tau)=\arg\min_b\sum_i\rho_\tau(y_i-x_i'b),\qquad\rho_\tau(u)=u(\tau-1[u<0]).
\]

## 2. Interpretation
\(\beta_j(\tau)\) is the change in the \(\tau\)-th conditional quantile. It describes a person at that quantile before and after only under rank invariance.

## 3. Uses
Location-scale effects, tail risk and robustness to outliers in \(y\).

```data
n = 3000
educ = rng.uniform(8, 18, n)
u = rng.normal(0, 1, n)
lwage = 1.0 + 0.08 * educ + (0.05 + 0.03 * educ) * u
df = pd.DataFrame({"lwage": lwage, "educ": educ})
```

```lab
from scipy import stats

print("tau    slope     95% CI           truth")
for tau in (0.1, 0.25, 0.5, 0.75, 0.9):
    m = smf.quantreg("lwage ~ educ", df).fit(q=tau)
    lo, hi = m.conf_int().loc["educ"]
    print(f"{tau:4.2f}  {m.params['educ']:.4f}  [{lo:.4f}, {hi:.4f}]   {0.08 + 0.03 * stats.norm.ppf(tau):.4f}")
print("OLS slope:", round(smf.ols("lwage ~ educ", df).fit().params["educ"], 4))
```

<!--LAB-->

**Reading the output.** Education shifts and spreads the wage distribution. The return at the 90th percentile is several times that at the 10th, which the single OLS number cannot show.

## Problem set
1. Show that \(\tau=0.5\) gives least absolute deviations.
2. Why are quantiles of \(\ln y\) simple to transform but means are not?
3. Bootstrap the difference between the 0.9 and 0.1 slopes.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(\rho_{0.5}(u)=|u|/2\).
2. Quantiles are preserved under monotone transformations.
3. Resample rows, re-estimate both and take the difference each time.

</details>

## Reading
- Koenker and Bassett (1978), *Econometrica* 46, 33–50.
- Koenker, *Quantile Regression*.
