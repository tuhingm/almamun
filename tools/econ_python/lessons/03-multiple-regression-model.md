# Lecture 03 — The Multiple Regression Model

## Learning objectives
By the end of this lecture you should be able to:

1. write OLS in matrix form;
2. use the Frisch–Waugh–Lovell theorem to interpret a coefficient;
3. derive omitted-variable bias;
4. measure multicollinearity with the variance inflation factor.

## 1. Matrix form
\(y=X\beta+u\), with \(X\) an \(n\times k\) matrix of full column rank. Then \(\hat\beta=(X'X)^{-1}X'y\).

## 2. Partialling out
**Frisch–Waugh–Lovell.** The coefficient on \(x_1\) in the multiple regression equals the slope from regressing \(y\) on the residual of \(x_1\) after regressing it on all other regressors. "Holding other variables fixed" means exactly this.

## 3. Omitted variables
If the true model includes \(x_2\) but you regress \(y\) on \(x_1\) alone,
\[
\tilde\beta_1 \xrightarrow{p} \beta_1+\beta_2\frac{\operatorname{Cov}(x_1,x_2)}{\operatorname{Var}(x_1)} .
\]

## 4. Multicollinearity
\(\operatorname{VIF}_j=1/(1-R_j^2)\), where \(R_j^2\) comes from regressing \(x_j\) on the other regressors. High VIF widens intervals. It does not bias OLS.

```data
n = 3000
ability = rng.normal(0, 1, n)
educ = 13 + 1.5 * ability + rng.normal(0, 1.5, n)
exper = rng.uniform(0, 30, n)
lwage = 0.8 + 0.07 * educ + 0.02 * exper + 0.12 * ability + rng.normal(0, 0.35, n)
df = pd.DataFrame({"lwage": lwage, "educ": educ, "exper": exper, "ability": ability})
```

```lab
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif

short = smf.ols("lwage ~ educ + exper", df).fit()
long = smf.ols("lwage ~ educ + exper + ability", df).fit()
print(f"educ, ability omitted:  {short.params['educ']:.4f}")
print(f"educ, ability included: {long.params['educ']:.4f}   (truth 0.07)")

resid = smf.ols("educ ~ exper + ability", df).fit().resid
print(f"FWL slope:              {(resid @ df['lwage']) / (resid @ resid):.4f}")

aux = smf.ols("ability ~ educ + exper", df).fit()
implied = long.params["educ"] + long.params["ability"] * aux.params["educ"]
print(f"long + bias formula:    {implied:.4f}")

X = sm.add_constant(df[["educ", "exper", "ability"]])
print({c: round(float(vif(X.to_numpy(), i)), 2) for i, c in enumerate(X.columns) if c != "const"})
```

<!--LAB-->

**Reading the output.** Leaving out ability raises the return to education. The bias formula reproduces the short regression exactly, and FWL reproduces the long one.

## Problem set
1. Prove the FWL theorem using the residual-maker matrix \(M_2=I-X_2(X_2'X_2)^{-1}X_2'\).
2. Sign the bias when \(\beta_2<0\) and \(\operatorname{Cov}(x_1,x_2)>0\).
3. Set the ability loading in `educ` to zero and explain the new results.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Pre-multiply \(y=X_1\hat\beta_1+X_2\hat\beta_2+\hat u\) by \(M_2\), then by \(X_1'\); \(M_2X_2=0\) and \(X_1'\hat u=0\).
2. Negative.
3. Education and ability become uncorrelated, so omitting ability no longer biases the slope. It only raises the error variance.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 3.
- Hayashi, *Econometrics*, chapter 1.
