title: Cross-Quantilogram (Directional Tail Predictability)
short: Cross-quantilogram
when: You want to know whether an extreme move in one market or variable is followed by an extreme move in another, in the tails rather than on average
data: Daily log returns of the German DAX and the British FTSE, 1991-1998; 1,859 trading days
tools: Python · OES engine
oes: cross_quantilogram
lead: Use this guide when your paper asks about tail spillovers, such as whether a crash in one stock market predicts a crash in another, or whether oil-price spikes are followed by high inflation. Correlations and Granger tests look at the mean; the cross-quantilogram of Han, Linton, Oka and Whang (2016) looks at the quantiles. It asks whether one series being in its lower (or upper) tail today predicts the other series being in its tail k periods later, with stationary-bootstrap confidence intervals and portmanteau tests. The OES workflow tests the series, estimates the cross-quantilogram at several quantiles, checks each series' own tail clustering and repeats the analysis with other bootstrap block lengths and samples.
---

## The workflow

For a quantile \(\alpha\), let \(\psi_\alpha(u)=1(u<0)-\alpha\) be the quantile hit. The cross-quantilogram at lag \(k\) is the correlation of the hits of \(y_1\) at time \(t\) and of \(y_2\) at time \(t-k\):

\[
\rho_\alpha(k)=\frac{E[\psi_\alpha(y_{1t}-q_1(\alpha))\,\psi_\alpha(y_{2,t-k}-q_2(\alpha))]}{\sqrt{E[\psi_\alpha^2(y_{1t}-q_1(\alpha))]}\sqrt{E[\psi_\alpha^2(y_{2,t-k}-q_2(\alpha))]}} ,
\]

with \(q_1, q_2\) the sample quantiles. \(\rho_\alpha(k)>0\) at a low \(\alpha\) means a day in the lower tail of \(y_2\) raises the chance of a lower-tail day in \(y_1\) \(k\) days later. The portmanteau statistic \(Q_\alpha(p)=T(T+2)\sum_{k=1}^{p}\hat\rho_\alpha^2(k)/(T-k)\) tests that there is no predictability at lags 1 to \(p\). Because the hits cluster under volatility clustering, the confidence intervals and p-values come from the stationary bootstrap of Politis and Romano, which keeps that dependence.

| Symbol | Variable | Definition |
|---|---|---|
| \(y_1\) | `r_ftse` | FTSE 100 daily log return |
| \(y_2\) | `r_dax` | DAX daily log return |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots; autocorrelation, normality, ARCH |
| 2. Specification | Quantiles, lags and bootstrap block length |
| 3. Estimation | Cross-quantilogram with bootstrap intervals; portmanteau tests |
| 4. Diagnostics | Each series' own tail clustering |
| 5. Robustness | Other block lengths, halves and trimmed samples |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("../../finance-guide/examples/eustock.csv").read()
spec = dict(y="r_ftse", x="r_dax", time="t", lags=10, boot=200, quantiles="0.05,0.1,0.5,0.9,0.95")
r = oes.run("cross_quantilogram", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Both return series are stationary. Both have fat tails (kurtosis 5.6 for the FTSE and 9.3 for the DAX) and strong ARCH effects, so extreme days come in clusters. That is why the inference below uses a block bootstrap.
</div>

## Step 2: specification

The workflow uses the same quantile for both series (5%, 10%, 50%, 90% and 95%), lags 1 to 10, and a stationary bootstrap with mean block length \(T^{1/3}\approx 12\) days and 200 replications. The 5% and 10% quantiles ask about losses, the 90% and 95% about gains, and the median is a check on the centre of the distribution.

## Step 3: the cross-quantilogram and the portmanteau tests

```python
oes.show(r, "Cross-quantilogram")
oes.show(r, "Portmanteau")
oes.plot(r, ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

In the lower tail, a DAX loss day predicts FTSE loss days. At the 5% quantile \(\hat\rho\) is 0.049 at lag 1, with a bootstrap interval of 0.004 to 0.106, and is also significant at lags 3 and 5. The portmanteau tests reject no predictability at the 5% quantile (Q(5) = 28.1, p = 0.015) and at the 10% quantile (Q(5) = 29.9, p = 0.005). At the median and in the upper tail the portmanteau tests do not reject: Q(10) p-values are 0.61 at the median and 0.36 at the 90% quantile. A few single lags there fall outside their bands (lag 10 in the upper tail, lags 6 and 9 at the median), about what 5% intervals at 50 lag-quantile pairs produce by chance. The evidence of spillover is in the losses.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

Each market's own lower-tail days cluster strongly (own-tail Q(5) = 32.7 for the FTSE and 43.0 for the DAX), while upper-tail days cluster only weakly (p = 0.11 and 0.07). Losses follow losses within each market as well as across them. An i.i.d. bootstrap would ignore this clustering and give intervals that are too narrow.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The lower-tail result holds without the first or last tenth of the sample (Q(10) p = 0.04 and 0.03) and with longer blocks (p < 0.01). It weakens with short blocks of 5 days (p = 0.19), which ignore part of the clustering, and in each half of the sample alone (p = 0.19 and 0.27), where only about 46 tail days remain. The upper tail never rejects. The evidence for lower-tail spillover is real but moderate, and a paper should report it with these qualifications.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We test for directional tail predictability from the DAX to the FTSE with the cross-quantilogram of Han, Linton, Oka and Whang (2016), using daily returns from 1991 to 1998 and stationary-bootstrap inference (mean block length 12, 200 replications). A DAX return in its lower 5% tail predicts a lower-tail FTSE return in the following days (\(\hat\rho\) = 0.049 at lag 1, 95% interval 0.004 to 0.106; Q(5) = 28.1, p = 0.015). There is no such predictability at the median or in the upper tail. The lower-tail result survives trimming either end of the sample and longer bootstrap blocks, but is not significant in each half of the sample alone.
</div>

| Report | What | Where |
|---|---|---|
| Data | Stationarity, fat tails, ARCH | Step 1 |
| Specification | Quantiles, lags, block length | Step 2 |
| Main result | Cross-quantilogram and portmanteau tests | Step 3 |
| Diagnostics | Own-tail clustering | Step 4 |
| Robustness | Block length, samples | Step 5 |

**References.** Han, H., Linton, O., Oka, T. and Whang, Y.-J. (2016), "The Cross-Quantilogram: Measuring Quantile Dependence and Testing Directional Predictability between Time Series," *Journal of Econometrics* 193(1). Linton, O. and Whang, Y.-J. (2007), "The Quantilogram: With an Application to Evaluating Directional Predictability," *Journal of Econometrics* 141. Politis, D. N. and Romano, J. P. (1994), "The Stationary Bootstrap," *Journal of the American Statistical Association* 89.
