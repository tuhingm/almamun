# Lecture 06 — Variable Transformations

## Learning objectives
By the end of this lecture you should be able to:

1. interpret level and log specifications;
2. compute turning points and marginal effects from quadratics;
3. interpret interaction terms;
4. standardize coefficients and predict a level from a log model.

## 1. Logs

| Model | Meaning of \(\beta_1\) |
|---|---|
| \(y\) on \(x\) | unit change in \(x\) moves \(y\) by \(\beta_1\) |
| \(\ln y\) on \(x\) | about \(100\beta_1\)% per unit of \(x\) |
| \(y\) on \(\ln x\) | about \(\beta_1/100\) per 1% of \(x\) |
| \(\ln y\) on \(\ln x\) | elasticity |

## 2. Quadratics and interactions
With \(y=\beta_0+\beta_1x+\beta_2x^2+u\), the marginal effect is \(\beta_1+2\beta_2x\), zero at \(x^*=-\beta_1/(2\beta_2)\). With an interaction \(x z\), the effect of \(x\) depends on \(z\); report it at meaningful values of \(z\).

## 3. Retransformation
\(E[y\mid x]\neq\exp(x'\beta)\). Duan's smearing estimator multiplies \(\exp(x'\hat\beta)\) by the sample mean of \(\exp(\hat u_i)\).

```data
n = 700
price = rng.lognormal(2.5, 0.3, n)
income = rng.lognormal(3.6, 0.4, n)
age = rng.uniform(18, 70, n)
lq = 2 - 1.2 * np.log(price) + 0.8 * np.log(income) + 0.06 * age - 0.0007 * age**2 + rng.normal(0, 0.5, n)
df = pd.DataFrame({"q": np.exp(lq), "price": price, "income": income, "age": age})
```

```lab
m = smf.ols("np.log(q) ~ np.log(price) + np.log(income) + age + I(age**2)", df).fit()
print(m.params.round(4).to_string())
b1, b2 = m.params["age"], m.params["I(age ** 2)"]
print(f"\nturning point in age: {-b1 / (2 * b2):.1f}  (truth {0.06 / 0.0014:.1f})")

naive = np.exp(m.fittedvalues)
smear = np.exp(m.resid).mean()
print(f"smearing factor {smear:.3f}")
print(f"mean q {df['q'].mean():.3f} | naive {naive.mean():.3f} | smeared {(naive * smear).mean():.3f}")

z = df.apply(lambda s: (s - s.mean()) / s.std())
print("\nbeta coefficients:", smf.ols("q ~ price + income + age", z).fit().params.drop("Intercept").round(3).to_dict())
```

<!--LAB-->

**Reading the output.** The log-price coefficient is the price elasticity. The naive back-transformation under-predicts mean demand; smearing corrects most of the gap.

## Problem set
1. What is the exact percentage effect of a dummy with coefficient \(\beta\) in a log model?
2. Add `np.log(price):np.log(income)` and interpret it.
3. Why is \(R^2\) of a log model not comparable with that of a level model?

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(100(e^{\beta}-1)\)%.
2. It lets the price elasticity vary with income. The true value here is zero.
3. The dependent variables differ, so the total sums of squares differ.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 6.
