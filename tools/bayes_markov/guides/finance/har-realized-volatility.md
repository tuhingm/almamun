title: Realized Volatility Forecasting (HAR, HAR-L, HAR-CJ, HARQ)
short: HAR realized volatility
when: You have daily realized variance built from intraday returns and want to know which components (daily, weekly, monthly, leverage, jumps, measurement error) forecast it, and whether the richer models beat the plain HAR out of sample
data: SPY (S&P 500 ETF) daily realized measures from 5-minute returns, 2014-2019: realized variance, bipower variation, MedRV, realized quarticity, closing price; 1,495 trading days (R package highfrequency)
tools: Python · OES engine · statsmodels
oes: har_rv
lead: Use this workflow when you forecast volatility from high-frequency data. Corsi's (2009) HAR model regresses tomorrow's realized variance on today's, the past week's and the past month's averages; it mimics long memory with three terms. Extensions add negative returns (leverage), separate jumps from continuous variation (Andersen, Bollerslev and Diebold 2007) and let the daily coefficient fall when realized variance is measured with more error (HARQ, Bollerslev, Patton and Quaedvlieg 2016). The workflow tests whether each extension is needed, picks a model, and runs a rolling out-of-sample comparison with QLIKE and MSE losses.
---

The baseline is
\[
RV_{t+1} = \beta_0 + \beta_d RV_t + \beta_w RV^{(5)}_t + \beta_m RV^{(22)}_t + u_{t+1},
\]
where \(RV^{(5)}_t\) and \(RV^{(22)}_t\) average the last 5 and 22 days. HAR-L adds the same cascade of negative returns, HAR-CJ splits \(RV\) into its continuous part (bipower variation) and jumps, and HARQ multiplies the daily term by \(\sqrt{RQ_t}\), so the model trusts noisy days less. QLIKE, \(RV/F - \log(RV/F) - 1\), ranks forecasts consistently even though RV measures true variance with error (Patton 2011).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Daily RV from intraday returns; horizon; rolling window; which optional inputs (price, bipower variation, quarticity)</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a missing input switches its branch off</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Long memory (GPH), ADF and KPSS on log RV, Ljung-Box; leverage correlation, jump share, dispersion of sqrt(RQ)</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; each signal sends you to the matching extension</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">HAC Wald tests of leverage and jump terms, t test of the RQ interaction, BIC across specifications</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; significant and lowest BIC: chosen model</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">HAR baseline beside HAR-L, HAR-CJ and HARQ, Newey-West standard errors</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; compare the cascade weights</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Ljung-Box, ARCH, share of negative fitted variances, RESET</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; negative fits or curvature: consider the log-HAR</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Log-HAR, WLS-HAR, half samples, longer horizons</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a stable cascade supports the HAR reading</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Rolling out-of-sample forecasts, QLIKE and MSE, Diebold-Mariano against HAR; implied persistence</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Trading day |
| `rv5` | Realized variance from 5-minute log returns |
| `bpv5` | Bipower variation (jump-robust) |
| `medrv5` | MedRV (jump-robust, Andersen-Dobrev-Schaumburg) |
| `rq5` | Realized quarticity |
| `medrq5` | MedRQ (jump-robust quarticity) |
| `close` | Closing price |

Download the example data, [spy_realized.csv](examples/spy_realized.csv), and the replication script, [har_rv_replication.py](examples/har_rv_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("spy_realized.csv").read()
spec = dict(rv="rv5", price="close", bpv="bpv5", rq="rq5", time="date", horizon=1, window=1000)
r = oes.run("har_rv", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The target is tomorrow's realized variance for SPY. The sample has 1,495 days; a rolling window of 1,000 days leaves 495 out-of-sample forecasts. All three optional inputs are present, so every branch of the tree (leverage, jumps, measurement error) is tested.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Realized variance is extremely skewed (kurtosis 393) and its log is close to normal. The GPH estimate of the memory parameter of log RV is 0.57 (s.e. 0.12), so volatility is highly persistent, yet the ADF test rejects a unit root (-4.63) and KPSS does not reject stationarity: long memory, not a random walk, which is the case the HAR cascade is built for. Negative returns are followed by higher variance (correlation -0.44), jumps account for 9.3 per cent of variance on average, and sqrt(RQ) varies a lot (coefficient of variation 0.62), so all three extensions are worth testing.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Each extension passes its own test: the leverage terms (Wald 8.14, p = 0.043), the jump terms (9.35, p = 0.025) and the RQ interaction (t = -4.98). BIC then ranks HAR-L first (-28,144), ahead of HARQ (-28,102), so the tree picks HAR-L for Stage 4 and keeps the other models for the out-of-sample comparison.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

In the plain HAR the daily, weekly and monthly coefficients are 0.30, 0.28 and 0.15, a persistence of 0.72. Adding leverage raises the R-squared from 0.25 to 0.35 and moves weight from the RV terms to the negative-return terms. In HARQ the daily coefficient is 0.99 on an average day and falls with measurement error (interaction -3,881 on sqrt(RQ)), as Bollerslev, Patton and Quaedvlieg predict.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The HAR-L residuals show no autocorrelation (Ljung-Box p = 0.29) and no ARCH. Two warnings remain: 2.7 per cent of fitted variances are not positive, and the RESET test finds curvature (Wald 18.6). Both point to the log-HAR, which keeps forecasts positive.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The cascade is stable in shape. In logs the weights are 0.54, 0.26 and 0.11 (persistence 0.91), and weighted least squares gives a similar pattern. The daily weight is larger in 2017-2019 than in 2014-2016, and at 5- and 22-day horizons the weight moves to the monthly term, as the HAR interpretation implies.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Realized volatility", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

Out of sample, HARQ has the lowest QLIKE (0.221) and the log-HAR is close (0.223, significantly better than HAR, DM p = 0.009). HAR-L, the in-sample winner, has the lowest MSE but a very poor QLIKE (0.87) because its level forecasts fell below the smallest observed RV 38 times and had to be floored. The jump split does not help out of sample. The in-sample choice and the out-of-sample ranking differ, which is the main thing to report.
</div>

## Paper kit

```python
oes.show(r, "Stage 8, paper kit: Exhibits")
for part, text in oes.tables(r, "Stage 8, paper kit: Text")[0]["rows"]:
    print(part + ":", text, "\n")
oes.show(r, "Stage 8, paper kit: Questions")
```

<div class="write" markdown="1">
**How to write it: results**

SPY realized variance (2014-2019) is persistent with long memory (GPH d = 0.57) but stationary. In sample, leverage, jump and measurement-error terms are each significant and BIC prefers the HAR with leverage (R-squared 0.35 against 0.25 for the HAR). Out of sample, over 494 rolling one-day forecasts, the HARQ model has the lowest QLIKE loss (0.221 against 0.251 for the HAR), followed by the log-HAR (0.223, Diebold-Mariano p = 0.009 against the HAR). The leverage model produces negative level forecasts on some days, which makes it unreliable under QLIKE.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic. The example data come from the SPYRM data set of the R package highfrequency; the record lists the engine and package versions behind every number on this page.
</div>

## Common mistakes

- Evaluating volatility forecasts with MSE alone: it is dominated by a few turbulent days, and with noisy RV only MSE and QLIKE give consistent rankings (Patton 2011). Report QLIKE.
- Using plain OLS standard errors with overlapping multi-day targets; use HAC errors with at least 2h lags.
- Choosing the model in sample and reporting only its in-sample fit; the in-sample winner here loses out of sample.
- Ignoring negative fitted variances from a level HAR; floor them and say how often, or use logs.
- Adding the jump component without a jump-robust measure (bipower variation or MedRV) for the continuous part.
- Mixing scales: realized quarticity must be on the same return scale as realized variance before forming sqrt(RQ).

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why a HAR and not a GARCH? | Stage 2: long memory in realized variance, which the HAR cascade approximates. |
| Is each extension needed? | Stage 3 Wald and t tests and BIC. |
| Are the standard errors right with overlapping targets? | Stage 4 note: Newey-West. |
| Do fitted variances stay positive? | Stage 5 and the Stage 7 note on the insanity filter. |
| Do the extensions help out of sample, under a robust loss? | Stage 7 QLIKE and Diebold-Mariano. |
| Is the cascade stable? | Stage 6 half samples and horizons. |

**References.** Corsi, F. (2009), "A Simple Approximate Long-Memory Model of Realized Volatility," *Journal of Financial Econometrics* 7(2), 174-196. Andersen, T. G., Bollerslev, T. and Diebold, F. X. (2007), "Roughing It Up: Including Jump Components in the Measurement, Modeling, and Forecasting of Return Volatility," *Review of Economics and Statistics* 89(4), 701-720. Bollerslev, T., Patton, A. J. and Quaedvlieg, R. (2016), "Exploiting the Errors: A Simple Approach for Improved Volatility Forecasting," *Journal of Econometrics* 192(1), 1-18. Patton, A. J. (2011), "Volatility Forecast Comparison Using Imperfect Volatility Proxies," *Journal of Econometrics* 160(1), 246-256. Patton, A. J. and Sheppard, K. (2015), "Good Volatility, Bad Volatility: Signed Jumps and the Persistence of Volatility," *Review of Economics and Statistics* 97(3), 683-697. Geweke, J. and Porter-Hudak, S. (1983), "The Estimation and Application of Long Memory Time Series Models," *Journal of Time Series Analysis* 4(4), 221-238. Boudt, K., Kleen, O. and Sjoerup, E. (2022), "Analyzing Intraday Financial Data in R: The highfrequency Package," *Journal of Statistical Software* 104(8) (source of the SPY data).
