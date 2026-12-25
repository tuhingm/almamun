title: Quantile-on-Quantile Regression
short: Quantile-on-quantile
when: You want to see how the relation between two series changes across the distributions of both, for example in calm and stressed markets
data: Monthly S&P 500 returns and changes in the won-dollar exchange rate, 1981-2025
tools: Python · OES engine
oes: qq
lead: Use this guide when quantile regression is not enough because the effect may depend on the state of the explanatory variable as well as of the outcome. Quantile-on-quantile regression (Sim and Zhou 2015) estimates a slope for every pair of quantiles: a quantile of the outcome and a quantile of the regressor. The guide estimates the grid, reads it as a surface, checks it against ordinary quantile regression, and explains why the method is descriptive.
---

## The model

Quantile regression gives the slope \(\beta(\theta)\) at quantile \(\theta\) of \(y\), averaged over all values of \(x\). Quantile-on-quantile regression adds a second index, the quantile \(\tau\) of \(x\). For each pair \((\theta,\tau)\) it approximates the relation near \(x^\tau\) by a first-order expansion and estimates

\[
\min_{b_0,b_1,\phi}\ \sum_t \rho_\theta\!\big(y_t - b_0 - b_1(x_t - x^{\tau}) - \phi\,y_{t-1}\big)\;K\!\left(\frac{F_n(x_t)-\tau}{h}\right),
\]

where \(F_n\) is the empirical distribution function of \(x\), \(K\) is a Gaussian kernel and \(h\) the bandwidth. The slope \(\hat b_1(\theta,\tau)\) is how \(y\) at its \(\theta\) quantile responds when \(x\) is near its \(\tau\) quantile.

| Symbol | Variable | Definition |
|---|---|---|
| \(y_t\) | `krw_change` | monthly percentage change in the won per U.S. dollar rate (positive = won weakens) |
| \(x_t\) | `sp500_return` | monthly S&P 500 return, per cent |

<div class="read" markdown="1">
**Three checks before you trust a quantile-on-quantile grid**

1. **Is the bandwidth sensible?** A small \(h\) gives a noisy surface, a large one smooths away the second dimension. \(h = 0.05\) is the usual choice; try 0.1.
2. **Does it agree with quantile regression?** Averaging the slopes over \(\tau\) should come close to the quantile regression slope at each \(\theta\).
3. **Is the pattern broad or a single cell?** The method reports no standard errors. Interpret regions of the grid, not isolated cells.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We estimate the quantile-on-quantile model of Sim and Zhou (2015) for monthly changes in the won-dollar rate on S&P 500 returns, 1981-2025, controlling for the lagged change in the exchange rate. Slopes are estimated on a 9 by 9 grid of quantiles of the exchange-rate change (\(\theta\)) and of the stock return (\(\tau\)), with Gaussian kernel weights on the empirical distribution of the stock return and a bandwidth of 0.05. We check the grid against standard quantile regression.
</div>

## The grid of slopes

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("markets.csv").read()
spec = dict(y="krw_change", x="sp500_return", time="date", step="0.1", bandwidth=0.05)
r = oes.run("qq", data, spec)
oes.summary(r)
oes.show(r, "Quantile-on-quantile slopes")
```

<div class="read" markdown="1">
**How to read it**

Rows are quantiles of the change in the won, columns quantiles of the S&P 500 return. Most slopes are negative: when U.S. stocks rise the won tends to strengthen. The cells vary a lot from one to the next, which is normal for a method without smoothing across cells, so look at regions. Large negative slopes appear in the top rows (the won weakening sharply) when stock returns are low, for example -0.61 at \(\theta = 0.9,\ \tau = 0.1\) and -0.80 at \(\theta = 0.8,\ \tau = 0.3\): won sell-offs move most with U.S. stocks when U.S. stocks are weak. In the bottom rows (the won strengthening), slopes are mixed when stock returns are low.
</div>

```python
G = pd.DataFrame([row[1:] for row in r["tables"][0]["rows"]], index=[row[0] for row in r["tables"][0]["rows"]],
                 columns=r["tables"][0]["columns"][1:]).astype(float)
regions = pd.DataFrame({"stocks low (tau 0.1-0.3)": G.iloc[:, :3].mean(1), "stocks middle (0.4-0.6)": G.iloc[:, 3:6].mean(1),
                        "stocks high (0.7-0.9)": G.iloc[:, 6:].mean(1)})
regions.index = ["theta " + i for i in regions.index]
print(regions.round(2))
```

<div class="read" markdown="1">
**How to read it**

Averaging over three blocks of stock-return quantiles makes the pattern easier to see. When stock returns are high, the slope is negative in every row, between -0.17 and -0.45: good months for U.S. stocks go with a stronger won across the whole distribution. When stock returns are low, the slope is close to zero in the lower rows and reaches -0.40 at \(\theta = 0.8\): in bad months for U.S. stocks, the link shows up mainly in large won depreciations. Around the middle of the stock-return distribution the slopes are small and change sign, so ordinary months carry little information.
</div>

## Check against quantile regression

```python
oes.show(r, "Check")
oes.plot(r, "QQ slope by quantile of krw_change", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

The average of the quantile-on-quantile slopes over \(\tau\) is within 0.05 of the quantile regression slope from the 30th percentile up; at the 10th and 20th percentiles the gap is about 0.1. This is the consistency check of Sim and Zhou (2015), and it passes reasonably well. Quantile regression itself finds slopes of about -0.13 in the lower quantiles, -0.10 at the median and -0.27 at the 90th percentile, so stock returns matter most for large won depreciations.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

S&P 500 returns are negatively associated with changes in the won-dollar rate across most of the quantile grid: higher U.S. stock returns go with a stronger won. When U.S. stock returns are high, the slope is negative at every quantile of the exchange-rate change (block averages -0.17 to -0.45). When stock returns are low, the link is concentrated in large won depreciations (a block average of -0.40 at the 80th percentile) and is close to zero in the lower quantiles. Averaged over the quantiles of stock returns, the slopes are close to the quantile regression slopes, which range from -0.10 at the median to -0.27 at the 90th percentile. The method is descriptive and reports conditional associations, not causal effects.
</div>

| Report | What | Where |
|---|---|---|
| Model | Kernel, bandwidth, grid, controls | Step 1 |
| Surface | Grid of slopes, as a table or heat map | Step 2 |
| Consistency | Quantile regression versus averaged QQ slopes | Step 3 |

**References.** Sim, N. and Zhou, H. (2015), "Oil Prices, US Stock Return, and the Dependence Between Their Quantiles," *Journal of Banking and Finance* 55. Koenker, R. and Bassett, G. (1978), "Regression Quantiles," *Econometrica* 46. Koenker, R. (2005), *Quantile Regression*, Cambridge University Press.
