title: Quantile VAR and Quantile Local Projections Workflow
short: Quantile VAR
when: You want to know whether a shock moves the tails of a variable's distribution, such as downside risk to GDP growth, and not only its mean
data: U.S. quarterly GDP growth and the credit spread, 1959-2019
tools: Python · OES engine
oes: qvar
lead: Use this guide when the question is about risk: does a financial shock lower the 10th percentile of future growth more than its median? Mean responses from a VAR or a local projection cannot answer it. The OES workflow tests whether the shock's coefficient differs across quantiles, traces quantile VAR and quantile local-projection responses with bootstrap bands, compares them with the mean responses, checks fit and quantile crossing, and repeats the analysis with other lags and quantiles. The guide asks how a credit-spread shock moves the distribution of U.S. GDP growth.
---

## The workflow

In a recursive VAR, each variable depends on its own lags, the lags of the other variables and the current values of the variables ordered before it. The quantile VAR estimates each equation by quantile regression,

\[
Q_\tau(y_{jt}\mid \mathcal F_{t-1}, y_{1t},\dots,y_{j-1,t}) = c_j(\tau) + \sum_{i<j} a_{ji}(\tau)y_{it} + \sum_{l=1}^p A_{l,j}(\tau)y_{t-l}.
\]

The workflow evaluates the equation of the response variable at quantile \(\tau\) and the other equations at the median, and propagates a one-unit innovation in the shock variable through the system. The quantile local projection regresses \(y_{t+h}\) on the shock at \(t\), the variables ordered before it and the lags, by quantile regression at each horizon. The Koenker and Bassett (1982) test asks whether the shock's coefficient is the same at every quantile.

| Symbol | Variable | Definition |
|---|---|---|
| shock | `spread` | corporate bond credit spread, % |
| response | `growth` | real GDP growth, annualised % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots |
| 2. Specification | Lag-order selection; Koenker-Bassett test across quantiles |
| 3. Estimation | Quantile VAR and quantile LP responses; comparison with the mean |
| 4. Diagnostics | Quantile crossing; pseudo R-squared |
| 5. Robustness | Other lags, extreme quantiles |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("growth_risk.csv").read()
spec = dict(vars=["spread", "growth"], shock="spread", response="growth", time="date",
            quantiles="0.1, 0.5, 0.9", lags=2, horizon=12, boot=100)
r = oes.run("qvar", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Both series are stationary by ADF and Phillips-Perron. KPSS rejects for the spread, a persistent series, but it is bounded and enters in levels. Growth has fat tails (kurtosis 4.7), the reason to look beyond the mean.
</div>

## Step 2: lag order and the quantile slope test

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

Every criterion chooses 2 lags. In the growth equation, the coefficient on the current spread is -3.5 at the 10th percentile and the median and -4.6 at the 90th. The Koenker-Bassett test does not reject equality (p = 0.34), so on impact the spread shifts the whole distribution of growth by a similar amount.
</div>

## Step 3: tail and mean responses

```python
oes.show(r, "Step 3")
oes.plot(r, "Quantile and mean", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

A 1-point rise in the spread lowers growth by about 3.5 points on impact at every quantile, matching the mean response of -3.6. The paths then differ. At the 10th percentile the effect fades within a year and then turns positive. At the 90th percentile it persists: growth is still 1.8 points lower after a year and 0.9 points lower after three years, while the mean response is gone after a year. The moving-block bootstrap bands exclude zero at horizons 0 to 2 for every quantile. The quantile local projections give the same impact effect and noisier paths. In this sample the spread shock does not mainly raise downside risk; it caps the upper tail of growth for longer.
</div>

## Step 4: fit and crossing

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The fitted 10th and 90th percentiles never cross, so the quantile models are coherent. The pseudo R-squared is 0.27 at the 10th percentile and about 0.15 at the median and the 90th: the predictors explain more of the lower tail.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

With 4 lags the 90th-percentile response is still -1.4 after a year and the 10th-percentile response small and positive after two years (0.6). At the 5th and 95th percentiles the pattern repeats: the effect on the upper tail lasts, the effect on the lower tail fades.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate a recursive quantile VAR of the credit spread and GDP growth (1959Q2-2019Q4, two lags) and trace the response of growth at its 10th, 50th and 90th percentiles to a one-point spread innovation, with moving-block bootstrap bands. On impact the spread lowers growth by about 3.5 points at every quantile; a Koenker-Bassett test does not reject equal coefficients across quantiles (p = 0.34). The effect fades within a year at the 10th percentile but persists at the 90th percentile, where growth is 1.8 points lower after a year, against a mean response close to zero. Quantile local projections, other lag orders and more extreme quantiles give the same pattern.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, tails | Step 1 |
| Specification | Lags, Koenker-Bassett test | Step 2 |
| Main result | Quantile VAR and LP responses against the mean | Step 3 |
| Diagnostics | Crossing, pseudo R-squared | Step 4 |
| Robustness | Lags, quantiles | Step 5 |

**References.** Adrian, T., Boyarchenko, N. and Giannone, D. (2019), "Vulnerable Growth," *American Economic Review* 109. Chavleishvili, S. and Manganelli, S. (2024), "Forecasting and Stress Testing with Quantile Vector Autoregression," *Journal of Applied Econometrics* 39. Koenker, R. and Bassett, G. (1982), "Tests of Linear Hypotheses and l1 Estimation," *Econometrica* 50. Koenker, R. and Machado, J. A. F. (1999), "Goodness of Fit and Related Inference Processes for Quantile Regression," *Journal of the American Statistical Association* 94. White, H., Kim, T.-H. and Manganelli, S. (2015), "VAR for VaR: Measuring Tail Dependence Using Multivariate Regression Quantiles," *Journal of Econometrics* 187.
