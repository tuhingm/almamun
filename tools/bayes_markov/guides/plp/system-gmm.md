title: System GMM (Blundell-Bond)
short: System GMM
when: You estimate a dynamic panel with a persistent dependent variable, many units and few periods, such as firm employment over a handful of years
data: UK company employment, 140 firms, 1976-84 (Arellano and Bond 1991)
tools: Python · OES engine · NumPy
oes: sys_gmm
lead: Use this guide when the lagged dependent variable is close to a random walk and difference GMM loses its instruments. System GMM (Arellano and Bover 1995; Blundell and Bond 1998) adds equations in levels, instrumented with lagged differences, to the usual differenced equations. The guide compares it with OLS, fixed effects and difference GMM on the Arellano-Bond employment data, reads the AR(2), Hansen and difference-in-Hansen tests, controls the instrument count, and turns the estimates into long-run effects.
---

## The model and the problem it solves

The dynamic labour-demand equation for firm \(i\) in year \(t\) is

\[
n_{it} = \rho\, n_{i,t-1} + \beta_w w_{it} + \beta_k k_{it} + \tau_t + \eta_i + v_{it},
\]

with log employment \(n\), the log wage \(w\), log capital \(k\), year effects \(\tau_t\) and a firm effect \(\eta_i\). OLS ignores \(\eta_i\), which is positively correlated with \(n_{i,t-1}\), so it overstates \(\rho\). Fixed effects (within) understates \(\rho\) when \(T\) is short (Nickell bias). Difference GMM removes \(\eta_i\) by first-differencing and instruments \(\Delta n_{i,t-1}\) with \(n_{i,t-2}, n_{i,t-3},\dots\). When \(\rho\) is near one those lagged levels say little about later changes, the instruments are weak and the estimate falls toward the fixed-effects value or below it.

System GMM adds the equation in levels, instrumented with lagged differences such as \(\Delta n_{i,t-1}\). That is valid if changes in the instrumenting variables are uncorrelated with the firm effect, which holds when the series are in mean-stationary deviation from their firm-specific means. Under that assumption the level equations carry information that the differenced equations lose.

<div class="read" markdown="1">
**Three checks before you trust system GMM**

1. **Is the estimate of \(\rho\) between fixed effects and OLS?** Those two are biased in known directions, so a credible estimate lies between them (Bond 2002).
2. **Is there no second-order serial correlation in the differenced errors?** The AR(2) test must not reject, otherwise the lag-2 instruments are invalid.
3. **Are the extra level instruments valid and not too many?** Read the Hansen test and the difference-in-Hansen test for the level instruments, and keep the number of instruments well below the number of firms.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We estimate a dynamic labour-demand equation for 140 UK firms over 1976-84 by two-step system GMM (Arellano and Bover 1995; Blundell and Bond 1998) with Windmeijer (2005) corrected standard errors. Employment depends on its own lag, the wage and the capital stock, with year effects and firm effects. The lagged dependent variable, the wage and capital are all treated as endogenous: in the differenced equations they are instrumented with their own levels lagged two and three periods, and in the level equations with their first differences lagged one period.
</div>

## Load the data and look at the bounds

```python
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("employment.csv").read()
df = pd.read_csv("employment.csv").sort_values(["firm", "year"])
print(f"{df.firm.nunique()} firms, {df.year.min()}-{df.year.max()}, years per firm: {sorted(df.groupby('firm').size().unique())}")
df["n_l1"] = df.groupby("firm")["log_emp"].shift()
d = df.dropna()
ols = smf.ols("log_emp ~ n_l1 + log_wage + log_capital + C(year)", d).fit().params["n_l1"]
fe = smf.ols("log_emp ~ n_l1 + log_wage + log_capital + C(year) + C(firm)", d).fit().params["n_l1"]
print(f"coefficient on lagged employment: OLS {ols:.3f} (biased up), fixed effects {fe:.3f} (biased down)")
```

<div class="read" markdown="1">
**How to read it**

The panel is unbalanced: 140 firms with 7 to 9 annual observations. OLS puts the coefficient on lagged employment at 0.934 and fixed effects at 0.537. The true value should lie between these bounds, and the gap is wide because employment is very persistent and T is short. Any GMM estimate outside the interval from about 0.54 to 0.93 is a warning sign.
</div>

## Difference GMM and system GMM side by side

```python
spec = dict(y="log_emp", x=[], endog=["log_wage", "log_capital"], unit="firm", time="year",
            lags_y=1, gmm_first=2, gmm_last=3, collapse="no", steps="two")
dif = oes.run("sys_gmm", data, dict(spec, equations="difference"))
sys_ = oes.run("sys_gmm", data, spec)
oes.show(dif, "Difference GMM estimates")
oes.summary(sys_)
oes.show(sys_, "System GMM estimates")
```

<div class="read" markdown="1">
**How to read it**

With the same lag-2 and lag-3 instruments, difference GMM puts the coefficient on lagged employment at 0.565, on the fixed-effects bound, with a standard error of 0.20. That is the pattern Blundell and Bond (1998) describe for persistent series: the lagged levels are weak instruments for later changes, so the estimate is imprecise and drifts toward the within estimate. System GMM gives 0.919 (Windmeijer s.e. 0.042), inside the OLS-FE interval and close to the OLS bound, which says that employment is close to a unit root but adjusts slowly. A 10% higher wage lowers employment by about 2.0% on impact (coefficient -0.200, p = 0.052) and 10% more capital raises it by about 1.1% (0.109, p < 0.001). The estimates use 751 differenced observations from 140 firms and 68 instruments.
</div>

## Specification tests

```python
oes.show(sys_, "Specification tests")
```

<div class="read" markdown="1">
**How to read it**

The AR(1) test rejects (z = -2.51, p = 0.012), as it should when the errors in levels are not serially correlated, because differencing induces first-order correlation. The AR(2) test does not reject (z = -0.96, p = 0.34), so instruments dated t-2 are valid. The Hansen test of all 57 overidentifying restrictions rejects at 5% (J = 79.5, p = 0.026). The difference-in-Hansen test of the level-equation instruments does not reject (p = 0.11), so the extra assumption of system GMM is not the source of the problem. The Sargan statistic is not robust to heteroskedasticity and is not informative here.
</div>

## How many instruments?

```python
rows = {}
for name, s in [("lags 2-3", spec), ("lags 2-4", dict(spec, gmm_last=4)),
                ("lags 2-3, collapsed", dict(spec, collapse="yes")), ("all lags, collapsed", dict(spec, collapse="yes", gmm_last=""))]:
    r = oes.run("sys_gmm", data, s)
    est, tests = r["tables"][0]["rows"][0], r["tables"][1]["rows"]
    n_iv = dict((x["label"], x["value"]) for x in r["summary"])["Instruments"]
    rows[name] = [est[1], est[2], n_iv, tests[1][2], tests[2][2]]
print(pd.DataFrame(rows, index=["rho", "s.e.", "instruments", "AR(2) p", "Hansen p"]).T)
```

<div class="read" markdown="1">
**How to read it**

Collapsing the instrument matrix (Roodman 2009) cuts the count from 68 to 17 and moves the persistence estimate from 0.919 to 0.949, with a standard error twice as large because less information is used. Using all available lags with collapsing gives 0.969 and a Hansen p-value of 0.064. Across the four instrument sets the coefficient stays between 0.91 and 0.97, inside the OLS-FE interval in every case. The Hansen test rejects at 5% in two of the four sets, so report this sensitivity and do not choose the instrument set that happens to pass.
</div>

## Long-run effects

```python
oes.show(sys_, "Implied long-run effects")
```

<div class="read" markdown="1">
**How to read it**

A long-run effect divides the impact coefficient by \(1-\rho\). With \(\rho = 0.919\) the divisor is 0.081, so the long-run capital elasticity is 1.35 (s.e. 0.39), a constant-returns value in a labour-demand equation. The long-run wage elasticity is -2.47 but its standard error is 1.91, because small errors in \(\rho\) near one produce large errors in \(1/(1-\rho)\). Report long-run effects with their delta-method intervals, and say that they are imprecise when persistence is high.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

Two-step system GMM gives a coefficient on lagged employment of 0.919 (Windmeijer s.e. 0.042), between the fixed-effects estimate of 0.537 and the OLS estimate of 0.934, while difference GMM with the same instruments gives 0.565 (s.e. 0.20), on the fixed-effects bound, as expected with weak instruments for a persistent series. The short-run wage elasticity is -0.20 (p = 0.052) and the capital elasticity is 0.11 (p < 0.001); the long-run capital elasticity is 1.35 (s.e. 0.39). The AR(2) test does not reject (p = 0.34). The Hansen test rejects at 5% with 68 instruments (p = 0.026), but the difference-in-Hansen test of the level instruments does not (p = 0.11), and the persistence estimate stays between 0.91 and 0.97 when the instruments are collapsed or extended.
</div>

| Report | What | Where |
|---|---|---|
| Model | Equation, which variables are endogenous, instrument lags, one- or two-step | Step 1 |
| Bounds | OLS and fixed-effects estimates of the lag | Step 2 |
| Estimates | System GMM with corrected standard errors; difference GMM for comparison | Step 3 |
| Tests | AR(1), AR(2), Hansen, difference-in-Hansen, number of instruments | Step 4 |
| Robustness | Collapsed and longer instrument sets | Step 5 |
| Long run | Long-run effects with delta-method errors | Step 6 |

**References.** Arellano, M. and Bond, S. (1991), "Some Tests of Specification for Panel Data," *Review of Economic Studies* 58. Arellano, M. and Bover, O. (1995), "Another Look at the Instrumental Variable Estimation of Error-Components Models," *Journal of Econometrics* 68. Blundell, R. and Bond, S. (1998), "Initial Conditions and Moment Restrictions in Dynamic Panel Data Models," *Journal of Econometrics* 87. Bond, S. (2002), "Dynamic Panel Data Models: A Guide to Micro Data Methods and Practice," *Portuguese Economic Journal* 1. Roodman, D. (2009), "A Note on the Theme of Too Many Instruments," *Oxford Bulletin of Economics and Statistics* 71. Windmeijer, F. (2005), "A Finite Sample Correction for the Efficiency of Linear Two-Step GMM Estimators," *Journal of Econometrics* 126.
