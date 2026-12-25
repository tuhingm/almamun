title: Quantile ARDL (QARDL)
short: Quantile ARDL
when: You want the long-run relation and the speed of adjustment at different quantiles of the outcome, not only at the mean
data: U.S. real dividends and real earnings per share, annual, 1871-2022 (Shiller)
tools: Python · OES engine
oes: qardl
lead: Use this guide when an ARDL or error-correction model is the right tool but you suspect that the adjustment back to equilibrium, or the long-run coefficient itself, differs between periods of unusually weak and unusually strong growth in the outcome. The quantile ARDL of Cho, Kim and Shin (2015) estimates the ARDL by quantile regression. The guide selects the lags, estimates the error-correction form at five quantiles, reads the speed of adjustment and the long-run elasticity at each quantile, tests whether they really differ, and writes up the results.
---

## The model

The ARDL(\(p,q\)) in error-correction form, estimated at quantile \(\tau\), is

\[
Q_\tau(\Delta y_t \mid \mathcal F_{t-1}, \Delta x_t) = c(\tau) + \rho(\tau)\,y_{t-1} + \theta(\tau)'x_{t-1} + \sum_{j=1}^{p-1}\phi_j(\tau)\Delta y_{t-j} + \sum_{j=0}^{q-1}\omega_j(\tau)'\Delta x_{t-j}.
\]

\(\rho(\tau)<0\) means that \(y\) returns to its long-run relation with \(x\) at that quantile, and the long-run coefficient is \(\beta(\tau) = -\theta(\tau)/\rho(\tau)\). The error-correction form is a linear reparametrisation of the ARDL in levels, so the quantile regression estimates are the same. The question here is the classic one of Lintner (1956): do firms smooth dividends toward a target share of earnings, and is the adjustment faster when dividend growth is unusually high or low?

| Symbol | Variable | Definition |
|---|---|---|
| \(y_t\) | `log_real_dividend` | log real dividends per share, S&P composite |
| \(x_t\) | `log_real_earnings` | log real earnings per share |

<div class="read" markdown="1">
**Three checks before you trust a quantile ARDL**

1. **Is there a long-run relation?** As with any ARDL, check cointegration first, for example with the bounds test or the Fourier cointegration test.
2. **Is \(\rho(\tau)\) negative at every quantile?** A long-run coefficient is only meaningful where the model error-corrects.
3. **Are the differences across quantiles real?** Report a Wald test of equality across quantiles before you interpret differences.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We estimate the quantile ARDL model of Cho, Kim and Shin (2015) for U.S. real dividends and earnings per share, 1871-2022. The model is written in error-correction form and estimated by quantile regression at the 10th, 25th, 50th, 75th and 90th percentiles of dividend growth. The lag orders are chosen by BIC from the OLS ARDL. Standard errors and intervals come from a moving-block bootstrap of the regression rows, which keeps the serial dependence; the long-run elasticity at each quantile is \(-\theta(\tau)/\rho(\tau)\).
</div>

## Estimates

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("dividends_earnings.csv").read()
spec = dict(y="log_real_dividend", x=["log_real_earnings"], time="year", p="auto", boot=200)
r = oes.run("qardl", data, spec)
oes.summary(r)
oes.show(r, "Long-run coefficients")
```

<div class="read" markdown="1">
**How to read it**

BIC chooses an ARDL(3, 1). The speed of adjustment is negative and significant at every quantile, between -0.17 and -0.22, close to the OLS value of -0.22: about a fifth of a gap between dividends and their long-run level with earnings closes each year. The long-run elasticity of dividends with respect to earnings is 0.83 at the median and 0.70 at the 75th and 90th percentiles, against 0.76 by OLS. At the 10th percentile the point estimate is 0.88 but the bootstrap interval is wide and skewed upward, because a ratio with a small denominator is unstable in the tails.
</div>

## Are the quantiles different?

```python
oes.show(r, "Wald tests")
oes.plot(r, "Long-run effect", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

The Wald test does not reject equal speeds of adjustment across quantiles (p = 0.95), nor equal long-run elasticities (p = 0.18). The pattern of a lower elasticity in the upper quantiles is suggestive but not significant with 149 years of data. This is a useful result in its own right: the Lintner-type partial adjustment of dividends looks the same in years of unusually fast and unusually slow dividend growth.
</div>

## Short-run dynamics

```python
oes.show(r, "Quantile ARDL(3, 1) in error-correction form")
```

<div class="read" markdown="1">
**How to read it**

The first lag of dividend growth has a coefficient of about 0.5 at every quantile, so dividend changes persist. The second lag is -0.39 at the 10th percentile and -0.27 at the 25th, and small and insignificant from the median up: in years of weak dividend growth, part of a change two years earlier is reversed. Current earnings growth passes through more at low quantiles (0.15) than at the 90th percentile (0.10). The constant rises with the quantile, as it must, because it shifts the whole conditional distribution.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The quantile ARDL(3, 1) shows error correction at every quantile of dividend growth, with speeds of adjustment between -0.17 and -0.22 (OLS -0.22). The long-run elasticity of real dividends with respect to real earnings is 0.83 at the median and about 0.70 at the 75th and 90th percentiles. Wald tests do not reject equality across quantiles of the speed of adjustment (p = 0.95) or of the long-run elasticity (p = 0.18), so the evidence of asymmetric adjustment is weak. Bootstrap intervals are wide at the 10th percentile, where the long-run ratio is poorly determined.
</div>

| Report | What | Where |
|---|---|---|
| Model | Error-correction form, lag selection, quantiles, bootstrap | Step 1 |
| Long run | \(\rho(\tau)\) and \(\beta(\tau)\) with bootstrap intervals | Step 2 |
| Asymmetry | Wald tests of equality across quantiles | Step 3 |
| Short run | Lagged differences by quantile | Step 4 |

**References.** Cho, J. S., Kim, T.-H. and Shin, Y. (2015), "Quantile Cointegration in the Autoregressive Distributed-Lag Modeling Framework," *Journal of Econometrics* 188. Koenker, R. and Xiao, Z. (2006), "Quantile Autoregression," *Journal of the American Statistical Association* 101. Lintner, J. (1956), "Distribution of Incomes of Corporations Among Dividends, Retained Earnings, and Taxes," *American Economic Review* 46. Pesaran, M. H., Shin, Y. and Smith, R. J. (2001), "Bounds Testing Approaches to the Analysis of Level Relationships," *Journal of Applied Econometrics* 16.
