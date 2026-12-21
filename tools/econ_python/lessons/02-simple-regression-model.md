# Lecture 02 — The Simple Regression Model

## Learning objectives
By the end of this lecture you should be able to:

1. derive the OLS slope and intercept;
2. state the zero conditional mean assumption and what it buys;
3. interpret the slope, the fitted values and \(R^2\);
4. compute OLS by formula and check it against a library.

## 1. Model and estimator
The model is \(y_i=\beta_0+\beta_1x_i+u_i\). OLS minimizes \(\sum_i(y_i-b_0-b_1x_i)^2\). The first-order conditions \(\sum\hat u_i=0\) and \(\sum x_i\hat u_i=0\) give
\[
\hat\beta_1=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}{\sum_i(x_i-\bar x)^2},\qquad \hat\beta_0=\bar y-\hat\beta_1\bar x .
\]

## 2. Unbiasedness
With random sampling, variation in \(x\) and \(E[u\mid x]=0\), \(E[\hat\beta_1\mid x]=\beta_1\). The last assumption carries the causal content. It fails if something in \(u\) moves with \(x\).

## 3. Fit
\(R^2=1-\sum\hat u_i^2/\sum(y_i-\bar y)^2\) is the share of sample variation in \(y\) that the line accounts for. A low \(R^2\) does not make \(\hat\beta_1\) biased, and a high one does not make it causal.

```data
n = 400
ads = rng.uniform(1, 20, n)
sales = 50 + 3.0 * ads + rng.normal(0, 12, n)
df = pd.DataFrame({"ads": ads, "sales": sales})
```

```lab
x, y = df["ads"].to_numpy(), df["sales"].to_numpy()
b1 = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
b0 = y.mean() - b1 * x.mean()
u = y - b0 - b1 * x
print(f"by formula:  b0 = {b0:.3f}  b1 = {b1:.3f}")
print(f"sum u = {u.sum():.1e}   sum x*u = {(x * u).sum():.1e}")

fit = smf.ols("sales ~ ads", df).fit()
print(fit.params.round(3).to_dict(), " R2 =", round(fit.rsquared, 3))
print("95% CI for slope:", fit.conf_int().loc["ads"].round(3).tolist(), "(truth: 3.0)")
```

<!--LAB-->

**Reading the output.** One more unit of advertising goes with about three more units of sales. Because `ads` was drawn independently of the error, the slope is causal here by construction.

## Problem set
1. Show that the fitted line passes through \((\bar x,\bar y)\).
2. What happens to \(\hat\beta_1\) if `ads` is measured in thousandths of its current unit?
3. Make `ads` depend on an unobserved demand shock that also raises sales. Re-run and compare.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. Substitute \(x=\bar x\): \(\hat\beta_0+\hat\beta_1\bar x=\bar y\).
2. The regressor is multiplied by 1000, so the slope is divided by 1000. Fit is unchanged.
3. \(\operatorname{Cov}(x,u)>0\), so the slope is biased upward.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 2.
