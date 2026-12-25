# Lecture 20 — Quantile Regression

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

## Problem set

1. Show that \(\tau=0.5\) gives least absolute deviations.
2. Why are quantiles of \(\ln y\) simple to transform but means are not?
3. Bootstrap the difference between the 0.9 and 0.1 slopes.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(\rho_{0.5}(u)=|u|/2\).
2. Quantiles are preserved under monotone transformations.
3. Resample rows, re-estimate both and take the difference each time.

</details>

## Computational lab

**Files:** [dataset (CSV)](../data/lec20-quantile-regression.csv){: download } · [Python script](../code/lec20-quantile-regression.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
from scipy import stats

print("tau    slope     95% CI           truth")
for tau in (0.1, 0.25, 0.5, 0.75, 0.9):
    m = smf.quantreg("lwage ~ educ", df).fit(q=tau)
    lo, hi = m.conf_int().loc["educ"]
    print(f"{tau:4.2f}  {m.params['educ']:.4f}  [{lo:.4f}, {hi:.4f}]   {0.08 + 0.03 * stats.norm.ppf(tau):.4f}")
print("OLS slope:", round(smf.ols("lwage ~ educ", df).fit().params["educ"], 4))
```

**Output**

```text
tau    slope     95% CI           truth
0.10  0.0403  [0.0317, 0.0488]   0.0416
0.25  0.0583  [0.0511, 0.0655]   0.0598
0.50  0.0793  [0.0726, 0.0859]   0.0800
0.75  0.1046  [0.0973, 0.1119]   0.1002
0.90  0.1170  [0.1076, 0.1265]   0.1184
OLS slope: 0.0819
```

**Reading the output.** Education shifts and spreads the wage distribution. The return at the 90th percentile is several times that at the 10th, which the single OLS number cannot show.

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Method guides and online tools:</strong> <a href="../../../time-series-guide/quantile.html">Quantile regression (growth at risk)</a> (<a href="../../../oes/index.html#quantile">run online</a>) · <a href="../../../panel-data-guide/pquant.html">Panel quantile regression (pooled, Canay, MM-QR)</a> (<a href="../../../oes/index.html#pquant">run online</a>)</p><p><strong>Related lectures:</strong> <a href="../../econometrics/lectures/02-ols-inference.html">Econometrics, Lecture 2: OLS Inference: Sampling Distributions, Hypothesis Tests, and Confidence Intervals</a></p></div>

<!--/course-links-->

## Reading
- Koenker and Bassett (1978), *Econometrica* 46, 33–50.
- Koenker, *Quantile Regression*.
