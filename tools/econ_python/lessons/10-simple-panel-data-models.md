# Lecture 10 — Simple Panel Data Methods

## Learning objectives
By the end of this lecture you should be able to:

1. distinguish pooled cross-sections from a two-period panel;
2. remove a fixed effect by first differencing;
3. estimate a two-group, two-period difference-in-differences;
4. cluster standard errors by unit.

## 1. Unobserved effects
\(y_{it}=\beta x_{it}+a_i+u_{it}\). Pooled OLS is inconsistent when \(a_i\) is correlated with \(x_{it}\). Differencing gives \(\Delta y_i=\beta\Delta x_i+\Delta u_i\).

## 2. Difference-in-differences
\[
\hat\delta=(\bar y_{T,1}-\bar y_{T,0})-(\bar y_{C,1}-\bar y_{C,0}).
\]
It identifies the effect on the treated if, without treatment, both groups would have followed parallel trends. Two periods cannot test that assumption.

```data
n = 500
a = rng.normal(0, 2, n)
treated = (a + rng.normal(0, 2, n) > 0).astype(int)
ids = np.repeat(np.arange(n), 2)
post = np.tile([0, 1], n)
tr = treated[ids]
y = 10 + a[ids] + 1.0 * post + 2.5 * tr * post + rng.normal(0, 1, 2 * n)
df = pd.DataFrame({"id": ids, "post": post, "treated": tr, "d": tr * post, "y": y})
```

```lab
cells = df.groupby(["treated", "post"])["y"].mean().unstack()
print(cells.round(3), "\n")
print(f"DiD from means: {(cells.loc[1,1] - cells.loc[1,0]) - (cells.loc[0,1] - cells.loc[0,0]):.3f}")

did = smf.ols("y ~ treated * post", df).fit(cov_type="cluster", cov_kwds={"groups": df["id"]})
print(f"DiD regression: {did.params['treated:post']:.3f}  se {did.bse['treated:post']:.3f}  (truth 2.5)")

diff = df.sort_values(["id", "post"]).groupby("id")[["y", "d"]].diff().dropna()
fd = smf.ols("y ~ d", diff).fit()
print(f"first difference: {fd.params['d']:.3f}")
print(f"naive post-period gap: {cells.loc[1,1] - cells.loc[0,1]:.3f}")
```

<!--LAB-->

**Reading the output.** Treated units already had higher outcomes before treatment, so the post-period gap overstates the effect. DiD and first differences remove the permanent gap.

## Problem set
1. Prove that FD and DiD coincide in a balanced two-period panel.
2. What breaks if treated units were on a steeper trend?
3. Add that trend to the data and measure the bias.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The FD slope on a binary \(\Delta d\) is the difference in mean changes between groups.
2. Parallel trends fails and the estimate absorbs the trend difference.
3. The bias equals the extra trend per period.

</details>

## Reading
- Wooldridge, *Introductory Econometrics*, chapter 13.
