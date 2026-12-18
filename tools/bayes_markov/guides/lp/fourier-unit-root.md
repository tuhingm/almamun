title: Fourier Unit-Root Tests (Smooth Breaks)
short: Fourier unit root
when: A series may be stationary around gradual structural breaks of unknown number, date and form
data: U.S. 10-year Treasury yield, monthly, 1959-2025 (FRED)
tools: Python · OES engine
oes: fourier_ur
lead: Use this guide when an ordinary unit-root test may be fooled by breaks. A series that is stationary around a shifting mean looks like a random walk to the ADF test, and break-date tests such as Zivot-Andrews assume one or two sharp breaks at specific dates. Fourier tests approximate any number of smooth breaks with a few low-frequency sine and cosine terms. The guide runs the Fourier ADF and Fourier KPSS tests, tests whether the Fourier terms are needed at all, and shows how to report the result.
---

## The model

The Fourier ADF test of Enders and Lee (2012) adds a single-frequency Fourier pair to the ADF regression:

\[
\Delta y_t = \alpha + \gamma_1 \sin\!\left(\frac{2\pi k t}{T}\right) + \gamma_2 \cos\!\left(\frac{2\pi k t}{T}\right) + \rho\, y_{t-1} + \sum_{j=1}^{p} c_j \Delta y_{t-j} + e_t,
\]

with \(H_0: \rho = 0\) (unit root). The frequency \(k\) is chosen by the smallest sum of squared residuals. A low \(k\) produces a slowly moving mean that can mimic one or several breaks. The Fourier KPSS test of Becker, Enders and Lee (2006) reverses the null: \(H_0\) is stationarity around the same Fourier mean. Critical values depend on \(k\) and the sample size, so OES simulates them for the data at hand.

<div class="read" markdown="1">
**Three checks before you trust a Fourier unit-root test**

1. **Are the Fourier terms needed?** If the F test of \(\gamma_1=\gamma_2=0\) does not reject, the Fourier terms only cost power; use the ordinary ADF and KPSS.
2. **Do the two tests agree?** Strong evidence of stationarity around smooth breaks is a rejection by the Fourier ADF together with no rejection by the Fourier KPSS.
3. **Is \(k\) small?** Fourier terms are meant for smooth, low-frequency change. A selected \(k\) at the upper limit points to something else, such as seasonality or outliers.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We test for a unit root in the U.S. 10-year Treasury yield with the Fourier ADF test of Enders and Lee (2012) and the Fourier KPSS test of Becker, Enders and Lee (2006), which allow for smooth structural change of unknown form. The frequency is chosen from 1 to 5 by the smallest sum of squared residuals, the ADF lag length by BIC, and critical values are simulated for this sample size, frequency and lag order.
</div>

## The tests

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # pip install -e open-econometric-systems/oes-engine

data = open("us_monthly.csv").read()
spec = dict(y="gs10", time="date", trend="c", sims=1000)
r = oes.run("fourier_ur", data, spec)
oes.summary(r)
oes.show(r, "Fourier unit-root and stationarity tests")
oes.plot(r, "gs10 and its Fourier", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

The selected frequency is \(k = 1\): one slow cycle over the whole sample, which tracks the rise of yields to the early 1980s and their long fall afterwards. The Fourier ADF statistic is -3.43 against a simulated 5 per cent critical value of -3.75 (p = 0.11), so it does not reject a unit root, and the Fourier KPSS statistic of 0.32 is well above its 5 per cent critical value of 0.17 (p = 0.006), so it rejects stationarity around the Fourier mean. Both tests point the same way. The F test of the Fourier terms (6.8, p = 0.07) does not reject at 5 per cent either, so the smooth mean shift is not needed to describe the data, and the ordinary tests, which have more power in that case, apply: the ADF does not reject a unit root (p = 0.54) and the KPSS rejects stationarity. The 10-year yield is treated as I(1) over this sample.
</div>

## Constant and trend

```python
rt = oes.run("fourier_ur", data, dict(spec, trend="ct"))
oes.show(rt, "Fourier unit-root and stationarity tests")
```

<div class="read" markdown="1">
**How to read it**

Adding a linear trend lets the deterministic part follow the long fall in yields directly. The conclusion does not change: the Fourier ADF statistic is -3.57 (p = 0.25), the F test of the Fourier terms has p = 0.20, and the Fourier KPSS rejects stationarity. A robust finding should hold with and without the trend; report the constant-only version and mention the other.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The Fourier ADF test does not reject a unit root in the 10-year Treasury yield (statistic -3.43, simulated p = 0.11, frequency \(k = 1\)), and the Fourier KPSS test rejects stationarity around a smooth Fourier mean (0.32, p = 0.006). The F test does not reject the absence of the Fourier terms at 5 per cent (p = 0.07), so we rely on the ordinary ADF and KPSS tests, which also point to a unit root. The results are the same with a linear trend. We treat the yield as integrated of order one; smooth structural change does not explain its persistence.
</div>

| Report | What | Where |
|---|---|---|
| Model | Fourier ADF and KPSS, frequency and lag selection | Step 1 |
| Tests | Statistics, simulated critical values, F test of the Fourier terms | Step 2 |
| Robustness | Constant versus constant and trend | Step 3 |

**References.** Enders, W. and Lee, J. (2012), "The Flexible Fourier Form and Dickey-Fuller Type Unit Root Tests," *Economics Letters* 117. Becker, R., Enders, W. and Lee, J. (2006), "A Stationarity Test in the Presence of an Unknown Number of Smooth Breaks," *Journal of Time Series Analysis* 27. Enders, W. and Lee, J. (2012), "A Unit Root Test Using a Fourier Series to Approximate Smooth Breaks," *Oxford Bulletin of Economics and Statistics* 74. Kwiatkowski, D., Phillips, P. C. B., Schmidt, P. and Shin, Y. (1992), "Testing the Null Hypothesis of Stationarity Against the Alternative of a Unit Root," *Journal of Econometrics* 54.
