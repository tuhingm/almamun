title: Frequency-Domain and Time-Varying Granger Causality Workflow
short: Frequency and rolling causality
when: You want to know at which cycle lengths, and in which periods, one variable helps predict another
data: U.S. quarterly GDP growth and the term spread, 1959-2019
tools: Python · OES engine
oes: freq_causality
lead: Use this guide when a single full-sample Granger test hides the answer: the link may hold for business-cycle fluctuations but not for long-run movements, or in some decades but not others. The OES workflow runs unit-root tests that decide the transformation, the lag choice, full-sample tests, the frequency-domain test of Breitung and Candelon (2006), and the forward, rolling and recursive evolving tests of Shi, Phillips and Hurn (2018) with simulated critical values, followed by diagnostics and robustness to the lags and the window. The guide asks when and at what frequencies the term spread predicts U.S. growth.
---

## The workflow

In the bivariate VAR equation \(y_t = c + \sum_{j=1}^p \alpha_j y_{t-j} + \sum_{j=1}^p \beta_j x_{t-j} + e_t\), \(x\) does not cause \(y\) at frequency \(\omega\) if

\[
\sum_{j=1}^p \beta_j\cos(j\omega) = 0 \quad\text{and}\quad \sum_{j=1}^p \beta_j\sin(j\omega) = 0,
\]

two linear restrictions tested with an F test (Breitung and Candelon 2006). Frequency \(\omega\) corresponds to cycles of \(2\pi/\omega\) periods. The time-varying tests compute heteroskedasticity-consistent, lag-augmented Wald statistics on forward-expanding, rolling and recursive evolving windows; the recursive evolving statistic at each date is the largest Wald over all windows ending there. Critical values are the 95th percentiles of the supremum of the limiting Wald process over the sample, simulated from Brownian motions, so they control the size of the whole path.

| Symbol | Variable | Definition |
|---|---|---|
| \(y\) | `growth` | real GDP growth, annualised % |
| \(x\) | `term` | 10-year minus 3-month Treasury yield, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots, which decide differencing |
| 2. Specification | Lag criteria; full-sample Granger tests |
| 3. Estimation | Breitung-Candelon tests by frequency; forward, rolling and recursive evolving tests |
| 4. Diagnostics | VAR residual tests; stability |
| 5. Robustness | Other lags; other minimum windows |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("growth_risk.csv").read()
spec = dict(y="growth", x="term", time="date", max_lags=8)
r = oes.run("freq_causality", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Both series are stationary, so the workflow keeps them in levels. With `transform="auto"` an I(1) series would be first-differenced, because the frequency-domain test needs stationary data.
</div>

## Step 2: lags and full-sample tests

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

AIC chooses 5 lags. Over the full sample the conventional F test rejects non-causality from the term spread to growth at 5 per cent (p = 0.04), but the heteroskedasticity-robust lag-augmented Wald test does not (p = 0.09). Growth predicts the term spread very strongly (p < 0.001), because the Federal Reserve responds to activity.
</div>

## Step 3: frequencies and periods

```python
oes.show(r, "Step 3")
oes.plot(r, "Frequency-domain", ncols=2, size=(4.6, 2.8))
oes.plot(r, "Time-varying causality, recursive", ncols=2, size=(4.6, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The frequency-domain test locates the term spread's predictive content: it is significant at 5 per cent only at frequencies 0.23 to 0.48, cycles of 13 to 27 quarters, the business-cycle band. At long-run and short-run frequencies the p-values stay above 0.05. Growth predicts the spread at all but the highest frequencies. The time-varying tests date the link: the recursive evolving statistic exceeds its critical value from 1979 to 2003 and again in 2006-2008, before the Great Recession, and not after 2008. The rolling statistic, which uses fixed 12-year windows, finds significance in the 1980s and early 1990s. The term spread was a good predictor of growth during the Volcker and Greenspan years and has lost that power since.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The VAR residuals have no significant autocorrelation (portmanteau p = 0.09) and the VAR is stable (largest root 0.80). The term spread equation has ARCH effects, one reason the time-varying tests use heteroskedasticity-consistent Wald statistics.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

With 2 lags the full-sample link is significant (p = 0.01), with 7 lags it is not (p = 0.10), while the business-cycle frequency test is significant with both (p = 0.01 and 0.04). The business-cycle result is therefore more robust than the full-sample one. Shorter and longer minimum windows change the number of significant periods but not the main episodes.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

Over 1959-2019 the term spread is a weak full-sample Granger cause of U.S. GDP growth (VAR(5); F test p = 0.04, robust lag-augmented Wald p = 0.09). The frequency-domain test of Breitung and Candelon (2006) shows that its predictive content is concentrated at business-cycle frequencies, cycles of 13 to 27 quarters, and absent at long-run and very short-run frequencies. The recursive evolving test of Shi, Phillips and Hurn (2018) dates significant causality to 1979-2003 and 2006-2008, not to the period after the Great Recession. Growth Granger-causes the term spread at almost all frequencies and in most periods, as expected from systematic monetary policy.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots and transformation | Step 1 |
| Full sample | Lags, F and robust Wald tests | Step 2 |
| Main result | Frequency-domain and time-varying tests | Step 3 |
| Diagnostics | Residual tests, stability | Step 4 |
| Robustness | Lags, windows | Step 5 |

**References.** Breitung, J. and Candelon, B. (2006), "Testing for Short- and Long-Run Causality: A Frequency-Domain Approach," *Journal of Econometrics* 132. Shi, S., Hurn, S. and Phillips, P. C. B. (2020), "Causal Change Detection in Possibly Integrated Systems: Revisiting the Money-Income Relationship," *Journal of Financial Econometrics* 18. Shi, S., Phillips, P. C. B. and Hurn, S. (2018), "Change Detection and the Causal Impact of the Yield Curve," *Journal of Time Series Econometrics* 10. Estrella, A. and Mishkin, F. S. (1998), "Predicting U.S. Recessions: Financial Variables as Leading Indicators," *Review of Economics and Statistics* 80.
