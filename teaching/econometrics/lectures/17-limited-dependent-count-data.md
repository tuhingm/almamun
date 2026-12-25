# Lecture 17 — Censoring, Selection and Count Data

## Learning objectives
By the end of this lecture you should be able to:

1. distinguish censoring from truncation;
2. estimate a Tobit model by maximum likelihood;
3. apply the Heckman two-step correction;
4. state the role of an exclusion restriction;
5. estimate Poisson regression and read rate ratios;
6. use Poisson quasi-likelihood with robust errors;
7. test for overdispersion;
8. compare negative binomial and zero-inflated models.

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

## 4. Poisson
\(E[y\mid x]=\exp(x'\beta)\) and \(\operatorname{Var}(y\mid x)=E[y\mid x]\). The estimator of \(\beta\) stays consistent if only the mean is correct; use robust standard errors then.

## 5. Overdispersion
NB2 has \(\operatorname{Var}=\mu+\alpha\mu^2\).

## 6. Excess zeros
A zero-inflated model mixes a structural-zero process with a count process.

## Problem set

### Censoring, Truncation and Selection
1. When does Tobit impose an implausible restriction?
2. Bootstrap the two-step standard errors.
3. Remove `z` from the selection equation and compare the variability of the estimates.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. It forces the same coefficients on participation and on intensity; a two-part model relaxes this.
2. Resample rows and repeat probit and OLS together.
3. Estimates become much more variable.

</details>

### Count Data Models
1. Add an exposure variable and explain the offset.
2. Derive the Poisson first-order condition.
3. Why can Poisson be used for non-integer non-negative outcomes such as trade flows?

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(\ln\) exposure enters with coefficient fixed at one.
2. \(\sum(y_i-\exp(x_i'\beta))x_i=0\).
3. Consistency needs only the exponential mean, the basis of PPML gravity estimation.

</details>

## Computational lab

### Censoring, Truncation and Selection
**Files:** [dataset (CSV)](../data/lec17-limited-dependent-variable-models.csv){: download } · [Python script](../code/lec17-limited-dependent-variable-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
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

**Output**

```text
censored share 0.39
OLS all rows:    {'Intercept': 1.058, 'x': 0.713}
OLS positives:   {'Intercept': 1.485, 'x': 0.621}
Tobit: const 0.521, x 1.179, sigma 1.517   truth 0.5, 1.2, 1.5

wage, naive:    {'Intercept': 2.341, 'x': 0.516}
wage, two-step: {'Intercept': 1.987, 'x': 0.623, 'mills': 0.725}   truth 2, 0.6, rho*sigma 0.7
```

**Reading the output.** Both OLS regressions attenuate the hours slope; Tobit recovers it. Selection also biases the wage equation, and the Mills term corrects it. The second-step OLS standard errors are not valid; bootstrap both steps.

### Count Data Models
**Files:** [dataset (CSV)](../data/lec17-count-data-models.csv){: download } · [Python script](../code/lec17-count-data-models.py){: download }. The data are synthetic, so the true parameters are known. The listing omits the imports and data load.

```python
from statsmodels.discrete.count_model import ZeroInflatedPoisson

pois = smf.poisson("visits ~ x", df).fit(disp=0)
rob = smf.poisson("visits ~ x", df).fit(disp=0, cov_type="HC1")
nb = smf.negativebinomial("visits ~ x", df).fit(disp=0)
zip_ = ZeroInflatedPoisson(df["visits"], sm.add_constant(df["x"])).fit(method="bfgs", maxiter=300, disp=0)

mu = pois.predict(df)
aux = sm.OLS(((df["visits"] - mu)**2 - df["visits"]) / mu, mu).fit()
print(f"overdispersion test: alpha = {aux.params.iloc[0]:.3f}, t = {aux.tvalues.iloc[0]:.1f}")
print(f"Poisson slope {pois.params['x']:.3f}: se ML {pois.bse['x']:.4f}, robust {rob.bse['x']:.4f}")
print(f"NB slope {nb.params['x']:.3f}, alpha {nb.params['alpha']:.3f}   truth 0.4, 0.8")
print(f"rate ratio per unit x: {np.exp(nb.params['x']):.3f}")
print(f"AIC  Poisson {pois.aic:.0f}  ZIP {zip_.aic:.0f}  NB {nb.aic:.0f}")
print(f"share of zeros: data {(df['visits'] == 0).mean():.3f}, Poisson {np.exp(-mu).mean():.3f}")
```

**Output**

```text
overdispersion test: alpha = 0.819, t = 13.6
Poisson slope 0.385: se ML 0.0140, robust 0.0232
NB slope 0.386, alpha 0.812   truth 0.4, 0.8
rate ratio per unit x: 1.471
AIC  Poisson 11801  ZIP 11081  NB 10434
share of zeros: data 0.363, Poisson 0.217
```

**Reading the output.** Zero inflation beats Poisson although the data contain no structural zeros: it is picking up overdispersion. Negative binomial fits best. Many zeros alone do not justify a zero-inflated model.

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Method guides and online tools:</strong> <a href="../../../microeconometrics-guide/count-models.html">Poisson and negative-binomial regression (counts)</a> (<a href="../../../oes/index.html#count">run online</a>) · <a href="../../../microeconometrics-guide/zero-inflated-hurdle.html">Zero-inflated and hurdle count models</a> (<a href="../../../oes/index.html#zero_count">run online</a>) · <a href="../../../microeconometrics-guide/tobit.html">Tobit (censored outcome)</a> (<a href="../../../oes/index.html#tobit">run online</a>) · <a href="../../../microeconometrics-guide/heckman.html">Heckman sample-selection model</a> (<a href="../../../oes/index.html#heckman">run online</a>)</p><p><strong>Related lectures:</strong> <a href="../../statistics/lectures/09-regression-glm.html">Statistics, Lecture 9: Linear Regression and Generalized Linear Models</a></p></div>

<!--/course-links-->

## Reading
- Heckman (1979), *Econometrica* 47, 153–161.
- Wooldridge, *Econometric Analysis of Cross Section and Panel Data*, chapters 17 and 19.
- Cameron and Trivedi, *Regression Analysis of Count Data*.
- Santos Silva and Tenreyro (2006), *Review of Economics and Statistics* 88, 641–658.
