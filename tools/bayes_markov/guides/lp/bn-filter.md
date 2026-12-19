title: Output Gap Workflow (Beveridge-Nelson Filter, Kamber-Morley-Wong)
short: BN filter
when: You need an output gap that is not revised much in real time and want the full chain of tests a paper reports, from the choice of the signal-to-noise ratio to comparisons with other filters and real-time revisions
data: U.S. quarterly real GDP and NBER recession dates, 1960-2019
tools: Python · OES engine · statsmodels
oes: bn_filter
lead: Use this guide when you need an output gap. The Hodrick-Prescott filter is revised heavily at the end of the sample, and the plain Beveridge-Nelson decomposition gives a small, noisy cycle. Kamber, Morley and Wong (2018) fix the second problem by imposing a low signal-to-noise ratio on the autoregression for growth. A paper has to justify that ratio, compare the gap with other filters and with recessions, show what the restriction costs in fit, and show that the gap is not revised much as data arrive. The OES workflow runs this chain.
---

## The workflow

For output \(y_t\) with growth \(\Delta y_t\) following a stationary AR(p) around mean \(\mu\), the Beveridge-Nelson trend is the long-horizon forecast of the level and the cycle is minus the sum of expected future growth above the mean:

\[
c_t = -\sum_{j=1}^{\infty} E_t\left[\Delta y_{t+j} - \mu\right] = -\mathbf{e}_1' F (I - F)^{-1} X_t ,
\]

with \(F\) the companion matrix and \(X_t\) the vector of current and lagged demeaned growth. The signal-to-noise ratio is \(\delta = \sigma^2_{\Delta\tau}/\sigma^2_e = 1/(1 - \phi(1))^2\), where \(\phi(1)\) is the sum of the AR coefficients. The BN filter fixes \(\phi(1) = 1 - 1/\sqrt{\delta}\) in the Dickey-Fuller form of the autoregression and shrinks the remaining coefficients toward zero. The automatic rule picks the \(\delta\) below one where the amplitude-to-noise ratio, the variance of the cycle over the variance of the forecast errors, has a local maximum.

| Variable | Definition |
|---|---|
| `log_gdp` | 100 × log real GDP (normalised to 0 in 1960Q1) |
| `nber_recession` | 1 in NBER recession quarters |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives of growth; unit roots in the level; Ljung-Box tests on growth |
| 2. Specification | Lag length; the grid of \(\delta\) and the automatic choice |
| 3. Estimation | Restricted and OLS autoregressions; BN gap against HP, Hamilton and UC gaps and recessions |
| 4. Diagnostics | Residual tests; the cost of the restriction |
| 5. Robustness | Quasi-real-time revisions; lags, fixed \(\delta\), a break in mean growth |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("macro_quarterly.csv").read()
spec = dict(y="log_gdp", recession="nber_recession", time="date", p=12, delta="automatic", break_date="2006Q1")
r = oes.run("bn_filter", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Log GDP has a unit root, so a trend-cycle decomposition with a stochastic trend is appropriate. Growth averages 0.74 per cent a quarter and is predictable: the Ljung-Box tests reject white noise strongly (p < 0.001). Predictable growth is what creates a BN cycle; if growth were white noise, the gap would be zero.
</div>

## Step 2: lags and the signal-to-noise ratio

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

AIC and BIC both prefer two lags, but KMW use 12 and rely on shrinkage. Unrestricted OLS gives \(\delta = 2.41\): trend shocks would be more volatile than growth surprises, which leaves almost nothing for the cycle. The amplitude-to-noise ratio peaks at \(\delta = 0.26\), close to the 0.24 that KMW report for U.S. GDP. At that value the AR coefficients sum to -0.97 and the cycle has a standard deviation of 1.3 per cent.
</div>

## Step 3: the gap and other filters

```python
oes.show(r, "Step 3")
oes.plot(r, "Output gap", size=(7, 3))
```

<div class="read" markdown="1">
**How to read it**

The restricted autoregression has mostly negative coefficients that sum to -0.97, against +0.36 for OLS. The BN gap has a standard deviation of 1.3 per cent and is persistent (first-order autocorrelation 0.94). It correlates 0.86 with the Hamilton gap, 0.67 with HP and 0.64 with the UC gap. It averages -1.8 per cent in recessions and +0.2 per cent in expansions, a sharper contrast than HP (-1.3) and the UC gap (-1.4). The unrestricted BN cycle is small (s.d. 0.65), barely correlated with the others and positive in recessions, which is exactly the problem the filter solves. The gap reaches -2.6 per cent in 1982 and -1.3 per cent in 2011 and is about zero in 2019.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The restriction has a cost. The residual standard deviation rises from 0.73 to 0.89, the residuals are strongly autocorrelated (Ljung-Box p < 0.001) and the F test rejects the imposed sum against OLS (p < 0.001). KMW accept this trade-off because the purpose is a gap with an intuitive shape that is not revised, not a forecasting model. A paper should state the cost and show that the gap's shape does not depend on the exact \(\delta\), as step 5 does.
</div>

## Step 5: real-time revisions and robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

Re-running each filter on data that end at each of the last 40 quarters, the BN gap is revised by 0.13 points on average (0.21 of its standard deviation), against 0.71 points for HP, whose end-of-sample values correlate only 0.70 with the final ones. Hamilton's gap is also one-sided and is revised little relative to its larger size. The gap barely changes with 8 or 16 lags or with \(\delta\) fixed between 0.05 and 0.5 (correlations above 0.98); four lags give a smaller gap (correlation 0.85). Allowing mean growth to fall in 2006 changes the gap in 2019 from -0.1 to +0.8 per cent, because the economy then looks as if it was growing above its new lower trend. That break is the main judgement call for the recent level of the gap.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate the U.S. output gap with the Beveridge-Nelson filter of Kamber, Morley and Wong (2018) on quarterly real GDP for 1960-2019, using a 12-lag autoregression for growth. The automatic rule selects a signal-to-noise ratio of 0.26, close to the value KMW report. The resulting gap has a standard deviation of 1.3 per cent, averages -1.8 per cent in NBER recessions and +0.2 per cent in expansions, and correlates 0.86 with the Hamilton (2018) regression gap and 0.67 with the HP gap. Imposing the low signal-to-noise ratio costs fit (residual s.d. 0.89 against 0.73 for OLS). In quasi-real time the BN gap is revised by 0.13 points on average, against 0.71 for the HP gap. The gap is robust to the lag length and to signal-to-noise ratios between 0.05 and 0.5, but its level in 2019 depends on whether mean growth is allowed to fall in 2006.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, predictability of growth | Step 1 |
| Specification | Lags, choice of delta | Step 2 |
| Main result | Gap, comparison with filters and recessions | Step 3 |
| Diagnostics | Residual tests, cost of the restriction | Step 4 |
| Robustness | Real-time revisions, lags, delta, mean break | Step 5 |

**References.** Beveridge, S. and Nelson, C. R. (1981), "A New Approach to Decomposition of Economic Time Series into Permanent and Transitory Components," *Journal of Monetary Economics* 7. Hamilton, J. D. (2018), "Why You Should Never Use the Hodrick-Prescott Filter," *Review of Economics and Statistics* 100. Kamber, G., Morley, J. and Wong, B. (2018), "Intuitive and Reliable Estimates of the Output Gap from a Beveridge-Nelson Filter," *Review of Economics and Statistics* 100. Morley, J. C., Nelson, C. R. and Zivot, E. (2003), "Why Are the Beveridge-Nelson and Unobserved-Components Decompositions of GDP So Different?" *Review of Economics and Statistics* 85. Orphanides, A. and van Norden, S. (2002), "The Unreliability of Output-Gap Estimates in Real Time," *Review of Economics and Statistics* 84.
