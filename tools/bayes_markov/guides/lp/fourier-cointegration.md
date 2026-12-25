title: Fourier Cointegration Test (Smooth Breaks)
short: Fourier cointegration
when: You want to test for a long-run relation whose intercept may shift gradually over time
data: U.S. real dividends and real earnings per share, annual, 1871-2022 (Shiller)
tools: Python · OES engine
oes: fourier_coint
lead: Use this guide when a cointegration test may give the wrong answer because the long-run relation has shifted. Over 150 years, the share of earnings that firms pay out has drifted, and an ordinary test can read that drift as the absence of a long-run relation. The Fourier cointegration test of Tsong, Lee, Tsai and Hu (2016) lets the intercept of the cointegrating relation move smoothly, approximated by low-frequency sine and cosine terms. Its null hypothesis is cointegration. The guide runs the test, checks whether the Fourier terms are needed, and reads the cointegrating coefficient.
---

## The model

The cointegrating regression with a Fourier intercept is

\[
y_t = \alpha_0 + \alpha_1 \sin\!\left(\frac{2\pi k t}{T}\right) + \alpha_2 \cos\!\left(\frac{2\pi k t}{T}\right) + x_t'\beta + \sum_{j=-q}^{q}\Delta x_{t-j}'\delta_j + v_t,
\]

estimated by dynamic OLS, where the leads and lags of \(\Delta x\) remove the correlation between \(v_t\) and the regressors. The test statistic is a KPSS-type statistic of the residuals,

\[
CI^{f} = T^{-2}\,\hat\omega^{-2}\sum_{t=1}^{T} S_t^2, \qquad S_t = \sum_{s\le t}\hat v_s,
\]

with \(\hat\omega^2\) the long-run variance. Large values reject the null of cointegration. The frequency \(k\) is chosen by the smallest sum of squared residuals. OES simulates the critical values for the sample size, frequency and number of regressors, and also reports the Shin (1994) test without Fourier terms.

<div class="read" markdown="1">
**Three checks before you trust a Fourier cointegration test**

1. **Are the variables I(1)?** Check each one first, for example with the Fourier unit-root tests.
2. **Are the Fourier terms needed?** An F test of \(\alpha_1=\alpha_2=0\) says whether the smooth intercept matters.
3. **Remember which way the null goes.** Not rejecting is consistent with cointegration; it is not proof, especially in short samples where the test has little power.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We test for cointegration between log real dividends and log real earnings per share with the Fourier cointegration test of Tsong, Lee, Tsai and Hu (2016), which allows the intercept of the long-run relation to change smoothly. The cointegrating regression is estimated by dynamic OLS with two leads and lags of the differenced regressor, the frequency is chosen from 1 to 3 by the smallest sum of squared residuals, and critical values are simulated for this sample. The null hypothesis is cointegration.
</div>

## The test

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("dividends_earnings.csv").read()
spec = dict(y="log_real_dividend", x=["log_real_earnings"], time="year", trend="c", sims=1000)
r = oes.run("fourier_coint", data, spec)
oes.summary(r)
oes.show(r, "Fourier cointegration test")
oes.show(r, "Are the Fourier terms needed")
```

<div class="read" markdown="1">
**How to read it**

The selected frequency is \(k = 2\), two slow cycles over 147 years. The Fourier statistic is 0.039, far below its simulated 5 per cent critical value of 0.26, so the test does not reject cointegration. The F test rejects the absence of the Fourier terms (p = 0.01): the intercept of the dividend-earnings relation has shifted, consistent with the long changes in payout policy. Here the ordinary Shin test does not reject cointegration either, so allowing for the smooth shift strengthens rather than changes the conclusion.
</div>

## The long-run coefficient and the shifting intercept

```python
oes.show(r, "Dynamic OLS")
oes.plot(r, "log_real_dividend", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

The dynamic OLS coefficient on log real earnings is 0.73 with and without the Fourier terms: a 10 per cent permanent rise in real earnings goes with a 7.3 per cent rise in real dividends in the long run. The chart shows dividends net of the earnings effect together with the fitted Fourier intercept, which moves slowly over the sample. A long-run elasticity below one means that the payout ratio falls as earnings grow, in line with dividend smoothing.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The Fourier cointegration test does not reject cointegration between real dividends and real earnings (statistic 0.039 against a simulated 5 per cent critical value of 0.26, frequency \(k = 2\)). The Fourier terms are significant (F test p = 0.01), so the intercept of the long-run relation has shifted smoothly over 1871-2022; the Shin test without these terms gives the same conclusion. The dynamic OLS estimate of the long-run elasticity of dividends with respect to earnings is 0.73.
</div>

| Report | What | Where |
|---|---|---|
| Model | Fourier DOLS regression, frequency, leads and lags | Step 1 |
| Test | Statistic, simulated critical values, F test of the Fourier terms | Step 2 |
| Long run | DOLS coefficients and fitted intercept | Step 3 |

**References.** Tsong, C.-C., Lee, C.-F., Tsai, L.-J. and Hu, T.-C. (2016), "The Fourier Approximation and Testing for the Null of Cointegration," *Empirical Economics* 51. Shin, Y. (1994), "A Residual-Based Test of the Null of Cointegration Against the Alternative of No Cointegration," *Econometric Theory* 10. Stock, J. H. and Watson, M. W. (1993), "A Simple Estimator of Cointegrating Vectors in Higher Order Integrated Systems," *Econometrica* 61. Becker, R., Enders, W. and Lee, J. (2006), "A Stationarity Test in the Presence of an Unknown Number of Smooth Breaks," *Journal of Time Series Analysis* 27.
