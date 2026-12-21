# Lecture 14 — Introduction to Probit and Logit

## Learning objectives
By the end of this lecture you should be able to:

1. explain why binary outcomes call for a nonlinear model;
2. write the probit and logit likelihoods;
3. convert coefficients to average marginal effects;
4. assess classification and fit.

## 1. Latent index
\(y=1[x'\beta+e>0]\). Then \(P(y=1\mid x)=G(x'\beta)\), with \(G=\Phi\) (probit) or the logistic function (logit).

## 2. Likelihood
\[
\ell(\beta)=\sum_i\{y_i\ln G(x_i'\beta)+(1-y_i)\ln[1-G(x_i'\beta)]\}.
\]

## 3. Interpretation
Coefficients are identified only up to the error scale. Report \(\partial P/\partial x_j=g(x'\beta)\beta_j\), averaged over the sample.

```data
n = 2000
educ = rng.integers(8, 19, n)
kids = rng.poisson(1.2, n)
index = -2.6 + 0.24 * educ - 0.55 * kids
work = (index + rng.logistic(0, 1, n) > 0).astype(int)
df = pd.DataFrame({"work": work, "educ": educ, "kids": kids})
```

```lab
lpm = smf.ols("work ~ educ + kids", df).fit(cov_type="HC1")
logit = smf.logit("work ~ educ + kids", df).fit(disp=0)
probit = smf.probit("work ~ educ + kids", df).fit(disp=0)
print(pd.DataFrame({"LPM": lpm.params, "logit": logit.params, "probit": probit.params}).round(4))
print("\nAverage marginal effects")
print(pd.DataFrame({"LPM": lpm.params.drop("Intercept"),
                    "logit": logit.get_margeff().margeff,
                    "probit": probit.get_margeff().margeff}).round(4))
acc = ((logit.predict(df) > 0.5) == df["work"]).mean()
print(f"\naccuracy {acc:.3f} vs majority class {max(df['work'].mean(), 1 - df['work'].mean()):.3f}"
      f"   McFadden R2 {logit.prsquared:.3f}")
```

<!--LAB-->

**Reading the output.** The three models give very different coefficients and very similar average marginal effects. Compare accuracy with the majority-class benchmark, not with zero.

## Problem set
1. Why are logit coefficients roughly 1.6 to 1.8 times the probit ones?
2. Interpret \(e^{\beta}\) for `kids` in the logit.
3. Compute the marginal effect of one more child at `educ` = 12 as a discrete change.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The standard logistic error has standard deviation \(\pi/\sqrt3\approx1.81\).
2. It is the factor by which the odds of working change per child.
3. Difference the predicted probabilities at consecutive values of `kids`.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 17.
