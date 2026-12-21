# Lecture 22 — Count Data Models

## Learning objectives
By the end of this lecture you should be able to:

1. estimate Poisson regression and read rate ratios;
2. use Poisson quasi-likelihood with robust errors;
3. test for overdispersion;
4. compare negative binomial and zero-inflated models.

## 1. Poisson
\(E[y\mid x]=\exp(x'\beta)\) and \(\operatorname{Var}(y\mid x)=E[y\mid x]\). The estimator of \(\beta\) stays consistent if only the mean is correct; use robust standard errors then.

## 2. Overdispersion
NB2 has \(\operatorname{Var}=\mu+\alpha\mu^2\).

## 3. Excess zeros
A zero-inflated model mixes a structural-zero process with a count process.

```data
n = 3000
x = rng.normal(0, 1, n)
mu = np.exp(0.5 + 0.4 * x)
heter = rng.gamma(1 / 0.8, 0.8, n)          # mean 1, variance 0.8
visits = rng.poisson(mu * heter)
df = pd.DataFrame({"visits": visits, "x": x})
```

```lab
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

<!--LAB-->

**Reading the output.** Zero inflation beats Poisson although the data contain no structural zeros: it is picking up overdispersion. Negative binomial fits best. Many zeros alone do not justify a zero-inflated model.

## Problem set
1. Add an exposure variable and explain the offset.
2. Derive the Poisson first-order condition.
3. Why can Poisson be used for non-integer non-negative outcomes such as trade flows?

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(\ln\) exposure enters with coefficient fixed at one.
2. \(\sum(y_i-\exp(x_i'\beta))x_i=0\).
3. Consistency needs only the exponential mean, the basis of PPML gravity estimation.

</details>

## Reading
- Cameron and Trivedi, *Regression Analysis of Count Data*.
- Santos Silva and Tenreyro (2006), *Review of Economics and Statistics* 88, 641–658.
