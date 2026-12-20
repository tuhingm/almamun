title: Exchange-Rate Forecasting against the Random Walk (Meese-Rogoff, Clark-West)
short: Exchange-rate forecasting
when: You claim that a fundamental (an interest differential, the forward premium, money or output) predicts exchange-rate changes, and you need to show it beats the random walk out of sample with the right tests for nested models
data: Monthly U.S. dollar per British pound spot rate and one-month forward premium, 1979-2001 (Datastream, via the R package Ecdat); 276 months
tools: Python · OES engine · statsmodels
oes: fx_rw
lead: Use this workflow for any claim of exchange-rate predictability. Since Meese and Rogoff (1983), the driftless random walk has been the benchmark that structural models struggle to beat out of sample. The workflow tests the unit root, runs the Fama regression and the test of uncovered interest parity, records the Engel-West persistence condition, forecasts with a rolling window, and compares each model with the random walk using the Clark-West test for nested models, Diebold-Mariano, the Giacomini-White conditional test and the Pesaran-Timmermann direction test, reporting every window size.
---

The target is the one-month change \(\Delta s_{t+1} = s_{t+1} - s_t\) of the log exchange rate. The Fama regression is \(\Delta s_{t+1} = a + b\,(f_t - s_t) + u_{t+1}\); uncovered interest parity implies \(b = 1\), while estimates are usually negative (the forward-premium puzzle). The random walk forecasts \(\Delta s_{t+1} = 0\), so every model nests it, and the Clark-West (2007) statistic
\[
\hat f_{t+1} = e_{1,t+1}^2 - \left(e_{2,t+1}^2 - \hat y_{2,t+1}^2\right)
\]
corrects the mean-squared-error comparison for the noise the larger model adds by estimating parameters that are zero under the null.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Log exchange rate and predictor; rolling window; number of forecasts</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the driftless random walk is the benchmark</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF on levels, changes and the predictor; Engel-West persistence; Fama regression; UIP test; ARCH</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; I(1) rate: forecast changes; persistent fundamentals: expect small gains; UIP rejected: the UIP forecast will not help</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Nested models, so Clark-West; candidates: drift, Fama regression, UIP-restricted, AR(1)</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; each model is forecast out of sample</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Full-sample HAC estimates of the competing models</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; in-sample significance is not the test</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">CUSUM and rolling slopes of the Fama regression</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; sign changes: in-sample fit will not carry over</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Rolling windows of 60, 90 and 150 months, a recursive window, halves of the forecast sample</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; report every window</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Out-of-sample MSPE ratios, Clark-West, Diebold-Mariano, Giacomini-White, Pesaran-Timmermann; cumulative error chart</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Month |
| `log_usd_gbp` | 100 x log U.S. dollars per pound |
| `fwd_premium_gbp` | 100 x (log one-month forward rate - log spot rate), dollars per pound |
| `log_usd_eur` | 100 x log U.S. dollars per euro (ECU before 1999) |
| `fwd_premium_eur` | Forward premium, dollars per euro |

Download the example data, [fx_forward.csv](examples/fx_forward.csv), and the replication script, [fx_rw_replication.py](examples/fx_rw_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("fx_forward.csv").read()
spec = dict(y="log_usd_gbp", x="fwd_premium_gbp", time="date", window=120)
r = oes.run("fx_rw", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The question is whether the one-month forward premium forecasts the change in the dollar-pound rate better than a random walk. With 276 months and a rolling window of 120, the workflow makes 155 out-of-sample forecasts, re-estimating every model each month on the previous ten years only.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The exchange rate has a unit root (ADF p = 0.26) and its change is stationary, so the target is the change and the benchmark is no change. The forward premium is stationary and only moderately persistent (AR coefficient 0.87), so the Engel-West argument for a near-random walk is weaker here. In sample the Fama slope is -2.21 (HAC s.e. 1.07, p = 0.04) and uncovered interest parity is rejected (p = 0.003): the familiar forward-premium puzzle. The residuals are heteroskedastic, so every test uses HAC errors.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

All four models reduce to the random walk when their coefficients are zero, so the Clark-West test is the right comparison; Diebold-Mariano is reported as a complement but is undersized for nested models.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Over the full sample the Fama regression has a constant of -0.51 and a slope of -2.21; the AR(1) in changes finds no momentum (0.07, s.e. 0.07), and the average monthly change of -0.13 per cent is not different from zero.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Rolling", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The CUSUM does not reject stability, but the rolling 120-month Fama slope ranges from -5.41 to 2.26 and changes sign. A relation whose sign flips between decades cannot be expected to forecast well, whatever its full-sample t statistic.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

No window gives a significant gain: the Fama regression's MSPE is 2 to 12 per cent above the random walk's for every rolling window, the recursive scheme and both halves of the forecast sample. The closest case is a 60-month window (Clark-West p = 0.053), and reporting it alone would be the window-mining that Rossi and Inoue (2012) warn about.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Cumulative squared-error", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Out of sample nothing beats the random walk. The Fama regression's MSPE is 9 per cent higher (Clark-West p = 0.66), the AR(1) is 2 per cent higher, and the UIP-restricted forecast is indistinguishable from the random walk (ratio 1.000). None predicts the direction of change better than chance (hit rates 48 to 54 per cent, Pesaran-Timmermann p > 0.13). The cumulative squared-error chart shows the Fama regression losing ground over most of the forecast period.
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

In sample the dollar-pound forward premium predicts the next month's change with the wrong sign for uncovered interest parity (Fama slope -2.21, HAC s.e. 1.07; UIP rejected, p = 0.003). Out of sample, with a 120-month rolling window and 155 forecasts from 1989 to 2001, no model beats the driftless random walk: the Fama regression's MSPE ratio is 1.09 (Clark-West p = 0.66), and none of the models predicts the direction of change. The result holds for windows of 60 to 150 months and a recursive scheme, and the rolling Fama slope changes sign over the sample, consistent with Meese and Rogoff (1983) and Rossi (2013).
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic; the record lists the engine and package versions. Replace the predictor with an interest differential or a Taylor-rule fundamental to test other models with the same chain.
</div>

## Common mistakes

- Claiming predictability from an in-sample t statistic; the question is out-of-sample.
- Comparing nested models with Diebold-Mariano alone; it is undersized, and the Clark-West adjustment is needed.
- Using the random walk with drift as the benchmark; the driftless random walk is the standard and harder to beat.
- Reporting only the window that works; report every window or use window-robust tests.
- Using revised fundamentals that were not available at the forecast date.
- Ignoring the sign instability of the predictive slope over time.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the benchmark the driftless random walk? | Stage 3 tree. |
| Are the tests valid for nested models? | Stage 7 Clark-West column. |
| Does the result depend on the window? | Stage 6. |
| Is the relation stable? | Stage 5 rolling slope and CUSUM. |
| Is the gain economically meaningful? | Stage 7 direction-of-change tests. |
| Why should the random walk be hard to beat? | Stage 2 Engel-West row. |

**References.** Meese, R. A. and Rogoff, K. (1983), "Empirical Exchange Rate Models of the Seventies: Do They Fit Out of Sample?" *Journal of International Economics* 14(1-2), 3-24. Clark, T. E. and West, K. D. (2007), "Approximately Normal Tests for Equal Predictive Accuracy in Nested Models," *Journal of Econometrics* 138(1), 291-311. Engel, C. and West, K. D. (2005), "Exchange Rates and Fundamentals," *Journal of Political Economy* 113(3), 485-517. Fama, E. F. (1984), "Forward and Spot Exchange Rates," *Journal of Monetary Economics* 14(3), 319-338. Giacomini, R. and White, H. (2006), "Tests of Conditional Predictive Ability," *Econometrica* 74(6), 1545-1578. Rossi, B. (2013), "Exchange Rate Predictability," *Journal of Economic Literature* 51(4), 1063-1119. Rossi, B. and Inoue, A. (2012), "Out-of-Sample Forecast Tests Robust to the Choice of Window Size," *Journal of Business and Economic Statistics* 30(3), 432-453. Pesaran, M. H. and Timmermann, A. (1992), "A Simple Nonparametric Test of Predictive Performance," *Journal of Business and Economic Statistics* 10(4), 461-465. Croissant, Y. and Graves, S., Ecdat: Data Sets for Econometrics, R package (data set Forward, source of the data).
