title: Asymmetric Causality Workflow (Hatemi-J)
short: Asymmetric causality
when: You suspect that increases and decreases of one variable predict another differently, as in interest-rate pass-through or oil prices and growth
data: U.S. federal funds rate and BAA corporate bond yield, monthly, 1970-2019
tools: Python · OES engine
oes: asym_causality
lead: Use this guide when the causal link may depend on the direction of the change. Hatemi-J (2012) splits each series into the cumulative sums of its positive and negative changes and tests Granger causality between them in a Toda-Yamamoto VAR, with critical values from a leveraged bootstrap that is robust to non-normal and ARCH errors. The OES workflow runs the unit-root tests that fix the extra lags, lag selection by the Hatemi-J criterion, the symmetric and the four asymmetric tests in both directions, residual diagnostics and robustness checks. The guide asks whether rises and cuts in the federal funds rate pass through to corporate bond yields in the same way.
---

## The workflow

Write \(x_t = x_0 + \sum_{i\le t}\Delta x_i\) and split the changes into positive and negative parts:

\[
x_t^+ = \sum_{i=1}^t \max(\Delta x_i, 0), \qquad x_t^- = \sum_{i=1}^t \min(\Delta x_i, 0),
\]

and the same for \(y_t\). For each pair, for example \((x_t^+, y_t^+)\), the workflow fits a VAR(\(p + d_{max}\)) in levels and tests that the first \(p\) lags of the cause are zero in the equation of the effect (Toda and Yamamoto 1995). The extra \(d_{max}\) lags make the Wald statistic valid with unit roots. Because the cumulative components have fat-tailed, heteroskedastic errors, critical values come from the leveraged bootstrap of Hacker and Hatemi-J (2006).

| Symbol | Variable | Definition |
|---|---|---|
| \(x\) | `fedfunds` | effective federal funds rate, % |
| \(y\) | `baa_yield` | Moody's BAA corporate bond yield, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots, which set \(d_{max}\) |
| 2. Specification | Lag order of every pair by HJC, AIC and BIC |
| 3. Estimation | Symmetric and asymmetric MWALD tests with bootstrap critical values, both directions |
| 4. Diagnostics | Normality, ARCH and autocorrelation of the test equations |
| 5. Robustness | Other lag criteria, one more extra lag |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("passthrough.csv").read()
spec = dict(y="baa_yield", x="fedfunds", time="date", max_lags=12, boot=300)
r = oes.run("asym_causality", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
oes.plot(r, "Cumulative", ncols=2, size=(4.6, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The BAA yield is I(1). The funds rate is borderline: the ADF test with a trend rejects a unit root, KPSS rejects stationarity. The highest order of integration is one, so \(d_{max} = 1\). The charts show why the split matters: the increases of the funds rate add up to 71 points over the sample and the cuts to 79, spread over very different episodes.
</div>

## Step 2: lag orders

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

HJC chooses 3 lags for the levels, 2 for the pair of negative components, and 10 or 11 for the pairs that involve positive components. AIC chooses long lags everywhere, BIC short ones; HJC is in between, which is the behaviour Hatemi-J (2003) documents.
</div>

## Step 3: the causality tests

```python
oes.show(r, "Step 3")
```

<div class="read" markdown="1">
**How to read it**

The symmetric test rejects non-causality from the funds rate to the BAA yield (bootstrap p = 0.03). The split shows where it comes from. Increases in the funds rate predict increases in the BAA yield (MWALD 42.1 against a 5% bootstrap critical value of 21.2, p = 0.003). Cuts in the funds rate do not predict falls in the yield (p = 0.12). Cuts do predict yield increases (p = 0.02), consistent with rate cuts that happen in recessions, when credit spreads widen. Pass-through is asymmetric: tightening reaches corporate borrowing costs, easing does not lower them. Feedback runs both ways: rises in the yield predict both rises and cuts in the funds rate.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The residuals are far from normal (Jarque-Bera in the thousands) and the symmetric and negative-component equations have ARCH effects. This is the case the leveraged bootstrap was designed for, and the reason to report bootstrap rather than chi-squared p-values. There is no remaining autocorrelation.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The positive-to-positive link survives AIC's 12 lags and one more extra lag, but not BIC's 2 lags (p = 0.11), so the evidence rests on allowing long dynamics. The link from cuts to yield increases holds under all three criteria. Cuts never predict falls in the yield.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

Following Hatemi-J (2012), we decompose the federal funds rate and the BAA corporate bond yield (monthly, 1970-2019) into cumulative positive and negative changes and test Granger causality between the components in Toda-Yamamoto VARs with one extra lag, using leveraged bootstrap critical values (300 replications) because the residuals are non-normal and heteroskedastic. Increases in the funds rate Granger-cause increases in the BAA yield (MWALD = 42.1, bootstrap p = 0.003), whereas decreases in the funds rate do not Granger-cause decreases in the yield (p = 0.12). Pass-through of monetary policy to corporate borrowing costs is therefore asymmetric. The positive link holds with AIC lags and two extra lags but not with BIC's short lag order.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots and \(d_{max}\); the components | Step 1 |
| Specification | Lag orders by HJC, AIC, BIC | Step 2 |
| Main result | Symmetric and asymmetric MWALD tests, bootstrap critical values | Step 3 |
| Diagnostics | Non-normality and ARCH | Step 4 |
| Robustness | Lag criteria, \(d_{max} + 1\) | Step 5 |

**References.** Granger, C. W. J. and Yoon, G. (2002), "Hidden Cointegration," University of California, San Diego, Discussion Paper 2002-02. Hacker, R. S. and Hatemi-J, A. (2006), "Tests for Causality between Integrated Variables Using Asymptotic and Bootstrap Distributions: Theory and Application," *Applied Economics* 38. Hatemi-J, A. (2003), "A New Method to Choose Optimal Lag Order in Stable and Unstable VAR Models," *Applied Economics Letters* 10. Hatemi-J, A. (2012), "Asymmetric Causality Tests with an Application," *Empirical Economics* 43. Toda, H. Y. and Yamamoto, T. (1995), "Statistical Inference in Vector Autoregressions with Possibly Integrated Processes," *Journal of Econometrics* 66.
