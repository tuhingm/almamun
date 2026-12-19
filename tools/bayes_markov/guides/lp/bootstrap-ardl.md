title: Bootstrap ARDL Bounds Test and Dynamic Simulation Workflow
short: Bootstrap ARDL
when: You estimate a long-run relation with an ARDL model and need bootstrap critical values for all three bounds tests, a dynamic simulation of a permanent change, and the diagnostics and robustness a paper reports
data: U.S. annual real dividends and real earnings (Shiller), 1871-2022
tools: Python · OES engine · statsmodels
oes: ardl_boot
lead: Use this guide when you test for a long-run relation with the ARDL bounds test. The Pesaran-Shin-Smith bounds leave an inconclusive zone, the asymptotic values can mislead in small samples, and a significant F test alone does not rule out degenerate cases. McNown, Goh and Sam (2018) bootstrap all three tests; Jordan and Philips (2018) show results as simulated responses to a permanent change. A paper has to show the unit-root and I(2) checks, the lag choice, the three bounds tests, long-run coefficients, a dynamic simulation, diagnostics with CUSUM and robustness. The OES workflow runs this chain.
---

## The workflow

The ARDL model in unrestricted error-correction form is

\[
\Delta y_t = c + \pi_y y_{t-1} + \pi_x' x_{t-1} + \sum_{i=1}^{p-1} \phi_i \Delta y_{t-i} + \sum_{i=0}^{q-1} \psi_i' \Delta x_{t-i} + \varepsilon_t .
\]

Cointegration needs three rejections: the F test of \(\pi_y = \pi_x = 0\), the t test of \(\pi_y = 0\) and the F test of \(\pi_x = 0\). The last one rules out the degenerate case in which \(y\) reverts to its own mean but not to \(x\). The long-run coefficient is \(\theta = -\pi_x/\pi_y\) and the speed of adjustment is \(\pi_y\). The bootstrap imposes each null, regenerates \(y\) recursively from the restricted model with resampled residuals while holding \(x\) fixed, and re-estimates.

| Variable | Definition |
|---|---|
| `log_real_dividend` | log real S&P composite dividends |
| `log_real_earnings` | log real S&P composite earnings |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots in levels and differences (I(2) check) |
| 2. Specification | ARDL lag selection by BIC |
| 3. Estimation | Unrestricted ECM; bootstrap bounds tests; long run; dynamic simulation |
| 4. Diagnostics | Serial correlation, heteroskedasticity, RESET, normality, CUSUM |
| 5. Robustness | Other lags, a trend, two halves of the sample |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("dividends_earnings.csv").read()
spec = dict(y="log_real_dividend", x=["log_real_earnings"], time="year", max_lags=4, max_order=4, ic="bic", boot=499, horizon=40)
r = oes.run("ardl_boot", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Both series are I(1): ADF does not reject a unit root in levels (p = 0.95 and 0.99) and rejects it in first differences, so neither is I(2) and the bounds test applies.
</div>

## Step 2: lag selection

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

BIC chooses ARDL(3, 1): three lags of dividends and one lag of earnings in levels, which leaves the current change in earnings in the short run. The model is then re-estimated on the longest sample these lags allow, 148 years.
</div>

## Step 3: bounds tests, long run and dynamic simulation

```python
oes.show(r, "Step 3")
oes.plot(r, "Dynamic simulation", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

All three tests reject strongly. The overall F is 25.8 against a bootstrap 1 per cent value of 7.1, the t statistic on lagged dividends is -6.9 against -3.5, and the F on lagged earnings is 51.6 against 10.9, all with bootstrap p-values below 0.002. Dividends and earnings are cointegrated, and the relation is not degenerate. The long-run elasticity is 0.76 (s.e. 0.03): a 1 per cent permanent rise in earnings raises dividends by 0.76 per cent, the partial payout Lintner (1956) describes. Dividends close 22 per cent of a gap each year, a half-life of 2.8 years. In the simulation, a permanent earnings rise of 0.22 log points (one standard deviation of the yearly change) lifts dividends by 0.03 in the first year, 0.13 after three years and 0.17 in the long run, with tight 95 per cent bands.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
oes.plot(r, "CUSUM", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

No residual autocorrelation (Breusch-Godfrey p = 0.26) and no sign of a wrong functional form (RESET p = 0.69). Heteroskedasticity and non-normality are borderline (p = 0.07 and 0.05), which the residual bootstrap partly allows for. The CUSUM stays inside its 5 per cent bounds, so the coefficients look stable over 150 years.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The bounds statistics stay far above the baseline bootstrap critical values with AIC lags, one lag more, a trend and in each half of the sample. The long-run elasticity is between 0.72 and 0.76 everywhere except 1947-2022, where it rises to 0.91 and adjustment slows to 11 per cent a year. That shift is consistent with firms' growing use of buybacks and smoother payout policies after the war, and a paper should report it.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate the long-run relation between U.S. real dividends and real earnings (annual, 1871-2022) with an ARDL(3, 1) model chosen by BIC. Bootstrap bounds tests (McNown, Goh and Sam 2018; 499 replications) reject all three nulls: the overall F is 25.8, the t statistic on lagged dividends -6.9 and the F on lagged earnings 51.6, all with p-values below 0.01, so the relation is cointegrating and not degenerate. The long-run elasticity of dividends to earnings is 0.76 (s.e. 0.03), and dividends close 22 per cent of a deviation each year. A dynamic simulation shows that a permanent one-standard-deviation rise in earnings raises dividends by about four fifths of their long-run response within three years. The model passes serial-correlation, functional-form and CUSUM stability tests, and the elasticity lies between 0.72 and 0.76 across lag choices, a trend and the pre-1947 sample, rising to 0.91 after 1947.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, I(2) check | Step 1 |
| Specification | Lag selection | Step 2 |
| Main result | Bootstrap bounds tests, long run, dynamic simulation | Step 3 |
| Diagnostics | LM, BP, RESET, JB, CUSUM | Step 4 |
| Robustness | Lags, trend, subsamples | Step 5 |

**References.** Jordan, S. and Philips, A. Q. (2018), "Cointegration Testing and Dynamic Simulations of Autoregressive Distributed Lag Models," *Stata Journal* 18. Lintner, J. (1956), "Distribution of Incomes of Corporations Among Dividends, Retained Earnings, and Taxes," *American Economic Review* 46. McNown, R., Goh, C. and Sam, C. Y. (2018), "Bootstrapping the Autoregressive Distributed Lag Test for Cointegration," *Applied Economics* 50. Pesaran, M. H., Shin, Y. and Smith, R. J. (2001), "Bounds Testing Approaches to the Analysis of Level Relationships," *Journal of Applied Econometrics* 16.
