# Lecture 09 — Specification and Data Problems

## Learning objectives
By the end of this lecture you should be able to:

1. run a RESET test for functional form;
2. choose between models with information criteria and cross-validation;
3. diagnose influential observations;
4. show the effect of measurement error.

## 1. RESET
Add \(\hat y^2\) and \(\hat y^3\) to the model and test them jointly. Rejection signals neglected nonlinearity, not which term is missing.

## 2. Model choice
AIC and BIC trade fit against parameters. Out-of-sample error from cross-validation answers the prediction question directly.

## 3. Influence
Cook's distance measures how far all fitted values move when one observation is deleted. Investigate influential points; do not delete them automatically.

## 4. Measurement error
With classical error in \(x\), \(\operatorname{plim}\hat\beta_1=\beta_1\dfrac{\sigma_{x^*}^2}{\sigma_{x^*}^2+\sigma_e^2}\): attenuation toward zero.

```data
n = 600
x = rng.uniform(0, 10, n)
y = 3 + 2.0 * x - 0.12 * x**2 + rng.normal(0, 1.5, n)
x_noisy = x + rng.normal(0, 2.0, n)
df = pd.DataFrame({"y": y, "x": x, "x_noisy": x_noisy})
```

```lab
from statsmodels.stats.diagnostic import linear_reset

lin = smf.ols("y ~ x", df).fit()
quad = smf.ols("y ~ x + I(x**2)", df).fit()
for name, m in (("linear", lin), ("quadratic", quad)):
    p = linear_reset(m, power=3, use_f=True).pvalue
    print(f"{name:9s} RESET p = {float(p):.3g}  AIC = {m.aic:.1f}  BIC = {m.bic:.1f}")

folds = np.random.default_rng(0).integers(0, 5, len(df))
for f in ("y ~ x", "y ~ x + I(x**2)"):
    e = [((df[folds == k]["y"] - smf.ols(f, df[folds != k]).fit().predict(df[folds == k]))**2).mean()
         for k in range(5)]
    print(f"5-fold MSE  {f:18s} {np.mean(e):.3f}")

print("largest Cook's distance:", round(quad.get_influence().cooks_distance[0].max(), 3))
a = smf.ols("y ~ x", df).fit().params["x"]
b = smf.ols("y ~ x_noisy", df).fit().params["x_noisy"]
print(f"slope with true x {a:.3f}, with noisy x {b:.3f}, predicted ratio {(100/12) / (100/12 + 4):.2f}")
```

<!--LAB-->

**Reading the output.** RESET, the information criteria and cross-validation all favour the quadratic. Noise in the regressor shrinks the slope by roughly the reliability ratio.

## Problem set
1. Why can RESET not detect an omitted variable that is independent of \(x\)?
2. Derive the attenuation formula.
3. Add one extreme point and recompute Cook's distance.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Such a variable enters the error without creating nonlinearity in \(E[y\mid x]\).
2. \(\operatorname{Cov}(x^*+e,y)=\beta_1\sigma_{x^*}^2\) and \(\operatorname{Var}(x^*+e)=\sigma_{x^*}^2+\sigma_e^2\).
3. A high-leverage point with a large residual dominates the statistic.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 9.
