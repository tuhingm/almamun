title: Panel FMOLS and CCR (Pedroni group mean)
short: Panel FMOLS
when: You have a cointegrated macro panel and want the long-run coefficients with valid inference, letting the short-run dynamics differ by country
data: Gasoline demand in 18 OECD countries, 1960-78 (Baltagi and Griffin 1983)
tools: Python · OES engine · arch
oes: pfmols
lead: Use this guide after panel cointegration tests have told you that the variables share a long-run relationship and you need its coefficients. OLS on cointegrated series is consistent but biased in finite samples, and its t statistics are not valid when the regressors are endogenous and the errors are serially correlated. Fully modified OLS (Phillips and Hansen 1990) and canonical cointegrating regression (Park 1992) correct both problems; Pedroni's (2000, 2001) group-mean versions estimate them country by country and average. The guide checks the integration order and cointegration, estimates FMOLS and CCR, reads the country estimates and the group-mean t statistic, and checks the deterministic terms.
---

## The model

For country \(i\), the long-run relationship and the regressors' dynamics are

\[
y_{it} = \alpha_i + \beta_i' x_{it} + u_{it}, \qquad x_{it} = x_{i,t-1} + v_{it},
\]

with \(u_{it}\) stationary (cointegration) but possibly correlated with \(v_{it}\) at all leads and lags. FMOLS removes the endogeneity by correcting \(y\) with the long-run covariance between \(u\) and \(v\) and removes the serial-correlation bias with the one-sided long-run covariance \(\Delta_{vu}\):

\[
\hat\beta_i^{FM} = \Big(\sum_t \tilde x_{it}\tilde x_{it}'\Big)^{-1}\Big(\sum_t \tilde x_{it}\, y^{+}_{it} - T\hat\Delta^{+}_{vu}\Big), \qquad y^{+}_{it} = y_{it} - \hat\Omega_{uv}\hat\Omega_{vv}^{-1}\Delta x_{it}.
\]

CCR transforms both \(y\) and \(x\) so that OLS on the transformed data has the same limit distribution. The group-mean estimator is \(\bar\beta = N^{-1}\sum_i \hat\beta_i\), and Pedroni's group-mean t statistic is \(N^{-1/2}\sum_i t_i\), standard normal under the null for large N and T.

<div class="read" markdown="1">
**Three checks before you trust panel FMOLS**

1. **Are the variables I(1)?** FMOLS is for integrated regressors. Stationary regressors need a different estimator.
2. **Are they cointegrated?** Without cointegration the regression is spurious and FMOLS does not fix it.
3. **Is T long enough for long-run covariances?** The kernel estimates need a reasonable number of periods per country. With T below about 20 the bandwidth choice matters; report it.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We estimate the long-run gasoline demand equation for 18 OECD countries over 1960-78 with Pedroni's (2000, 2001) group-mean fully modified OLS. Gasoline consumption per car depends on real income per capita, the real gasoline price and the number of cars per capita, with country-specific intercepts and long-run coefficients. Long-run covariances are estimated with a Bartlett kernel and the Newey-West (1994) automatic bandwidth. We report the average of the country estimates, the group-mean t statistic, and canonical cointegrating regression as a check.
</div>

## Integration order and cointegration

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("gasoline.csv").read()
spec = dict(y="lgaspcar", x=["lincomep", "lrpmg", "lcarpcap"], unit="country", time="year")
co = oes.run("pcoint", data, spec)
oes.show(co, "Panel unit-root tests")
oes.summary(co)
```

<div class="read" markdown="1">
**How to read it**

The CIPS test, which allows for common shocks, does not reject a unit root in levels for any of the four variables (p-values from 0.17 to 0.80) and rejects it in first differences for all four (p-values from 0.0005 to 0.028), so they are treated as I(1). The Fisher-ADF test, which assumes independent countries, rejects in levels for three of them; with the strong common trends in these data CIPS is the test to trust. The cointegration tests reject no cointegration: the Westerlund group-mean statistic has p = 0.005 and the Kao test p = 0.045.
</div>

## Group-mean FMOLS and CCR

```python
r = oes.run("pfmols", data, dict(spec, method="fmols", trend="c"))
oes.summary(r)
oes.show(r, "Group-mean panel FMOLS")
oes.show(r, "Group-mean panel CCR")
```

<div class="read" markdown="1">
**How to read it**

The group-mean FMOLS long-run elasticities are 0.35 for income, -0.28 for the gasoline price and -0.43 for cars per capita. The group-mean t statistics are large (15.9, -17.5 and -31.9) because they add up the country t statistics, which are themselves large with tight long-run fits. A more conservative measure of uncertainty is the spread of the country estimates, s.d./\(\sqrt N\), which gives standard errors of 0.12, 0.05 and 0.06: all three coefficients remain significant. CCR gives almost the same numbers (0.33, -0.28, -0.42), which is reassuring because the two corrections work differently.
</div>

## Country by country

```python
oes.show(r, "Unit-by-unit FMOLS")
u = pd.DataFrame(r["tables"][2]["rows"], columns=r["tables"][2]["columns"]).set_index("Unit")
print("countries with a negative income elasticity:", u.index[u["lincomep"] < 0].tolist())
print("countries with a positive price elasticity:", u.index[u["lrpmg"] > 0].tolist())
```

<div class="read" markdown="1">
**How to read it**

The country estimates differ widely. Income elasticities range from -0.79 (Sweden) to 1.11 (France), and Spain and Sweden have negative income elasticities. Every country has a negative price elasticity, from -0.03 in Belgium to -0.83 in Austria. Each country regression has 18 observations and a bandwidth of 2 to 5 lags, so individual estimates are noisy; the group mean is the quantity this design estimates well. The country table is useful to see whether one or two countries drive the average.
</div>

## Deterministic terms

```python
rt = oes.run("pfmols", data, dict(spec, trend="ct"))
cmp = pd.DataFrame({"constant": [x[1] for x in r["tables"][0]["rows"]], "constant and trend": [x[1] for x in rt["tables"][0]["rows"]]},
                   index=spec["x"])
print(cmp.round(3))
```

<div class="read" markdown="1">
**How to read it**

Adding a country-specific linear trend lowers the income elasticity from 0.35 to 0.29 and changes the price and car-ownership elasticities only slightly (-0.26 and -0.46). The trend absorbs part of the smooth growth that income shares with gasoline use. Choose the deterministic terms that match the cointegration test you relied on, and report the other version as a robustness check.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

All four series are I(1) by the CIPS test, and the Westerlund (p = 0.005) and Kao (p = 0.045) tests reject the null of no cointegration. The group-mean FMOLS long-run elasticities are 0.35 for income, -0.28 for the gasoline price and -0.43 for car ownership, with group-mean t statistics of 15.9, -17.5 and -31.9; standard errors from the cross-country spread (0.12, 0.05 and 0.06) lead to the same conclusions. Group-mean CCR gives 0.33, -0.28 and -0.42. The price elasticity is negative in all 18 countries, while income elasticities vary from -0.79 to 1.11. With country-specific trends the income elasticity falls to 0.29.
</div>

| Report | What | Where |
|---|---|---|
| Model | Long-run equation, deterministic terms, kernel and bandwidth | Step 1 |
| Pre-tests | Unit-root tests and cointegration tests | Step 2 |
| Estimates | Group-mean FMOLS and CCR with group-mean t and spread-based errors | Step 3 |
| Heterogeneity | Country estimates | Step 4 |
| Robustness | Constant versus constant and trend | Step 5 |

**References.** Pedroni, P. (2000), "Fully Modified OLS for Heterogeneous Cointegrated Panels," *Advances in Econometrics* 15. Pedroni, P. (2001), "Purchasing Power Parity Tests in Cointegrated Panels," *Review of Economics and Statistics* 83. Phillips, P. C. B. and Hansen, B. E. (1990), "Statistical Inference in Instrumental Variables Regression with I(1) Processes," *Review of Economic Studies* 57. Park, J. Y. (1992), "Canonical Cointegrating Regressions," *Econometrica* 60. Newey, W. and West, K. (1994), "Automatic Lag Selection in Covariance Matrix Estimation," *Review of Economic Studies* 61. Baltagi, B. and Griffin, J. (1983), "Gasoline Demand in the OECD," *European Economic Review* 22.
