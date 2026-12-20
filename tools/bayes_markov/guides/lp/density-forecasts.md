title: Density Forecast Evaluation (Log Score, CRPS, PIT Calibration and Pooling)
short: Density forecasts
when: You forecast a whole distribution, not just a number, and need to show which model gives the best predictive densities, whether they are calibrated, and whether combining them helps
data: U.S. quarterly GDP-deflator inflation (annualised, %), 1959Q2-2025Q1, from FRED-QD; 264 quarters
tools: Python · OES engine · statsmodels · SciPy
oes: density_fc
lead: Use this workflow when risk around a forecast matters: inflation fan charts, growth-at-risk, the probability of a recession. A point forecast is scored by its error; a density forecast is scored by proper scoring rules, the log score and the continuous ranked probability score, and checked for calibration through the probability integral transform. The workflow chooses candidate densities from the pre-tests (fat tails, ARCH, instability), scores them out of sample with the Amisano-Giacomini test, checks their PITs, tests robustness to the forecast sample and the specification, and builds equal-weight and optimised linear pools.
---

For a predictive density \(p_t\) and outcome \(y_{t+1}\) the log score is \(\log p_t(y_{t+1})\) and the CRPS is
\[
\mathrm{CRPS}(P_t, y) = \int \left(P_t(z) - \mathbf 1\{z \ge y\}\right)^2 dz ,
\]
which has closed forms for the normal and Student-t densities. If the density is correct, the PIT \(u_{t+1} = P_t(y_{t+1})\) is uniform and independent over time (Diebold, Gunther and Tay 1998); Berkowitz (2001) tests this on \(\Phi^{-1}(u)\). A linear pool \(\sum_j w_j p_{j,t}\) with weights chosen on past log scores can beat every member (Hall and Mitchell 2007; Geweke and Amisano 2011).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Variable, forecast start, expanding window, scores used</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; every density uses only data before its target date</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF and KPSS, ARCH LM, Jarque-Bera, Ljung-Box, CUSUM on the training sample</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; fat tails: Student-t; ARCH: GARCH; persistence or instability: random-walk density</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Candidate densities chosen from the pre-tests plus the AR Gaussian and unconditional benchmarks</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the best log score wins unless a pool does better</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Out-of-sample log scores and CRPS; Amisano-Giacomini and Diebold-Mariano tests against AR Gaussian</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; significant gain: a better density</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">PIT Kolmogorov-Smirnov, Berkowitz LR, Ljung-Box of z, interval coverage</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; miscalibrated: do not report its intervals as they are</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Later forecast start, rolling window, other lag lengths</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a ranking that survives is the one to report</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Equal-weight and recursively optimised linear pools; weights; fan chart and PIT histogram</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Quarter |
| `inflation` | 400 x quarterly log change in the GDP deflator |
| `gdp_growth` | 400 x quarterly log change in real GDP |
| `unrate` | Unemployment rate, % |
| `tbill` | 3-month Treasury bill rate, % |

Download the example data, [us_quarterly_growth.csv](examples/us_quarterly_growth.csv), and the replication script, [density_fc_replication.py](examples/density_fc_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("us_quarterly_growth.csv").read()
spec = dict(y="inflation", time="date", lags=2, start_oos="", rw_window=20)
r = oes.run("density_fc", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

With the default start at 60 per cent of the sample, the workflow makes 106 one-quarter-ahead density forecasts of inflation, from 1998Q4 to 2025Q1, each estimated on an expanding window that ends before its target. The densities are scored by the log score and the CRPS and checked through their PITs.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

On the training sample, inflation is persistent (ADF p = 0.35) although KPSS does not reject stationarity at 5 per cent, the AR(2) residuals show ARCH effects (p = 0.004) and fat tails (Jarque-Bera 18.3), and the CUSUM path crosses its bound (ratio 1.11). Each finding adds a candidate: a Student-t density, a GARCH density and a random-walk density with a 20-quarter variance. The residuals are white noise, so two lags are enough.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

All five candidates enter: the AR Gaussian benchmark, the three suggested by the pre-tests and an unconditional normal that uses no dynamics. The final choice is the best density by log score unless a pool scores better.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

AR-GARCH has the best mean log score (-1.485) and CRPS (0.583), but the Student-t and random-walk densities are within 0.003 of it, and none beats the AR Gaussian significantly (Amisano-Giacomini p between 0.27 and 0.59). The unconditional normal is far worse by both scores (p < 0.001), so modelling the dynamics clearly matters, while the choice among the dynamic densities does not.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "PIT histogram", size=(5, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Only the AR Gaussian and the AR Student-t pass every calibration test. AR-GARCH and the random-walk density have uniform-looking PITs (KS p = 0.20 and 0.32) but fail the Berkowitz test (p = 0.013 and 0.017), and the GARCH density's 70 per cent interval covers 79 per cent of outcomes (p = 0.03): its intervals are too wide. The best-scoring density is therefore not calibrated.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Starting the forecasts in 2008Q4 changes the order: the Student-t density is best (-1.715), ahead of the random walk and AR-GARCH, and the unconditional normal is still worst. A 40-quarter rolling window makes the AR Gaussian worse (-1.623), and the AR(4) is slightly better than the AR(2). The robust conclusion is that dynamic densities with fat tails or time-varying variance beat the Gaussian AR by a small margin, not that one of them wins.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "inflation: outcome", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The recursively optimised pool has the best log score of all (-1.453) and, unlike its best member, is calibrated (Berkowitz p = 0.83). Its final weights put 0.46 on AR-GARCH and 0.35 on the random walk, with nothing on the unconditional normal. The equal-weight pool scores well (-1.469) but is miscalibrated (p = 0.007), because it gives a fifth of its weight to the unconditional density.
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

We evaluate 106 one-quarter-ahead density forecasts of U.S. inflation (1998Q4-2025Q1) from five models chosen by pre-tests for fat tails, ARCH effects and instability. AR-GARCH has the best mean log score (-1.485) and CRPS (0.583), but no dynamic density beats the Gaussian AR significantly (Amisano-Giacomini p > 0.25), and the ranking changes when the evaluation starts in 2008. AR-GARCH densities fail the Berkowitz calibration test (p = 0.013). A linear pool with weights optimised on past log scores scores best (-1.453) and is the only top-ranked density that is calibrated (Berkowitz p = 0.83); its weights favour AR-GARCH (0.46) and the random-walk density (0.35).
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic. The example file is built from FRED-QD (GDP deflator, real GDP, unemployment, Treasury bill); the record gives the engine and package versions.
</div>

## Common mistakes

- Ranking density forecasts by the RMSE of their means; two densities with the same mean can differ completely in their tails.
- Using an improper score (for example the probability at the mode); only proper scores reward the true density.
- Reporting the density with the best score without checking its PITs; a well-scoring density can still be miscalibrated.
- Choosing pool weights on the whole sample and evaluating the pool on the same sample; weights must be estimated recursively.
- Ignoring parameter estimation error in calibration tests with short training samples; the tests are then approximate.
- Evaluating on one forecast sample only; inflation density rankings shift around 2008 and 2021.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Which densities did you consider and why? | Stage 2 pre-tests and the Stage 3 tree. |
| Are the score differences significant? | Stage 4 Amisano-Giacomini and Diebold-Mariano tests. |
| Are the densities calibrated? | Stage 5 PIT tests and coverage. |
| Does the ranking depend on the evaluation sample? | Stage 6 later start, rolling window and lags. |
| Would a combination do better? | Stage 7 pools and weights. |
| Are the pool weights chosen in real time? | Stage 7 note: recursive weights. |

**References.** Amisano, G. and Giacomini, R. (2007), "Comparing Density Forecasts via Weighted Likelihood Ratio Tests," *Journal of Business and Economic Statistics* 25(2), 177-190. Gneiting, T. and Raftery, A. E. (2007), "Strictly Proper Scoring Rules, Prediction, and Estimation," *Journal of the American Statistical Association* 102(477), 359-378. Diebold, F. X., Gunther, T. A. and Tay, A. S. (1998), "Evaluating Density Forecasts with Applications to Financial Risk Management," *International Economic Review* 39(4), 863-883. Berkowitz, J. (2001), "Testing Density Forecasts, with Applications to Risk Management," *Journal of Business and Economic Statistics* 19(4), 465-474. Hall, S. G. and Mitchell, J. (2007), "Combining Density Forecasts," *International Journal of Forecasting* 23(1), 1-13. Geweke, J. and Amisano, G. (2011), "Optimal Prediction Pools," *Journal of Econometrics* 164(1), 130-141. McCracken, M. W. and Ng, S. (2020), "FRED-QD: A Quarterly Database for Macroeconomic Research," NBER Working Paper 26872 (source of the data).
