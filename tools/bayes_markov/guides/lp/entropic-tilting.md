title: Entropic Tilting Workflow (Density Forecasts Tilted to Factor-Model Moments)
short: Entropic tilting
when: You have a density forecast from a simple model and outside information about its mean or variance (a factor model, a survey, a nowcast) and want a density that agrees with that information while changing the forecast as little as possible
data: 26 monthly US series from the FRED-MD database (2023-10 vintage shipped with the R package BVAR), January 1959 to September 2023: CPI, industrial production, payrolls, unemployment, interest rates and spreads, money, housing and prices
tools: Python · OES engine · numpy · statsmodels
oes: etilt
lead: Use this workflow to combine a model's predictive distribution with a moment forecast from elsewhere. It builds an autoregressive density forecast for inflation from draws, takes the mean (and variance) forecast of a factor-augmented regression as the target, and reweights the draws by entropic tilting so that their moments match the target while staying as close as possible, in Kullback-Leibler divergence, to the original density. It evaluates 404 pseudo out-of-sample forecasts by the log score and the CRPS, tests the gains with Amisano-Giacomini and Diebold-Mariano tests, checks calibration with Berkowitz tests and PIT histograms, and varies the window, the number of factors, the horizon and the sample.
---

Given draws \(x_1, \ldots, x_M\) from a base predictive density and target moments \(E[g(X)] = \bar g\), entropic tilting chooses weights \(w_m\) that minimise the Kullback-Leibler divergence \(\sum_m w_m \log(M w_m)\) subject to \(\sum_m w_m g(x_m) = \bar g\). The solution is exponential, \(w_m \propto \exp(\gamma' g(x_m))\), with \(\gamma\) found by minimising the convex function \(\log \frac{1}{M}\sum_m \exp(\gamma'(g(x_m) - \bar g))\) (Robertson, Tallman and Whiteman 2005). Tilting the mean shifts the density without changing its shape more than needed; tilting the variance as well rescales it. Krüger, Clark and Ravazzolo (2017) use it to combine BVAR densities with external nowcasts.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Target, panel, transformations; first origin 1990-01; draws</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; expanding window, 404 forecasts</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF on the target; Ljung-Box and ARCH on the AR residuals; Bai-Ng factors</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; persistent target, constant variance, 8 factors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">AR lag by BIC; factor forecast as the target; mean or mean and variance</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; AR(9), tilt the mean</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Out-of-sample RMSE, log score and CRPS of four densities</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Amisano-Giacomini and Diebold-Mariano tests; Berkowitz calibration; effective sample size</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Rolling window, factors, parameter uncertainty, horizon 12, halves</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">When does tilting help: the largest tilts</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Month (1959-01 to 2023-09) |
| `CPIAUCSL` | Consumer price index, all items; the target is 1200 times its monthly change in logs |
| `INDPRO`, `IPMAT`, `CUMFNS` | Industrial production (total, materials) and capacity utilisation |
| `PAYEMS`, `USGOOD`, `UNRATE`, `CLAIMSx`, `AWHMAN`, `CES0600000008` | Payrolls, goods-producing employment, unemployment rate, initial claims, weekly hours and hourly earnings in manufacturing |
| `FEDFUNDS`, `TB3MS`, `GS1`, `GS5`, `GS10`, `AAAFFM`, `T10YFFM` | Policy rate, Treasury yields and spreads over the federal funds rate |
| `M2SL`, `RPI`, `DPCERA3M086SBEA`, `HOUST`, `PERMIT` | Money, real income, real consumption, housing starts and permits |
| `PCEPI`, `PPICMM`, `OILPRICEx`, `EXUSUKx` | Other prices, oil and the dollar-pound exchange rate |

Download the example data, [fred_md_subset.csv](examples/fred_md_subset.csv), and the replication script, [etilt_replication.py](examples/etilt_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("fred_md_subset.csv").read()
spec = dict(time="date", target="CPIAUCSL", transform="dlog12",
            level_vars=["UNRATE", "FEDFUNDS", "GS10", "TB3MS", "GS1", "GS5", "AAAFFM", "T10YFFM", "CUMFNS", "AWHMAN"],
            horizon=1, p_max=12, r_max=8, draws=2000, start="1990-01", window="expanding")
r = oes.run("etilt", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The target is monthly CPI inflation at an annual rate. Interest rates, spreads, unemployment, utilisation and hours enter the factor panel in first differences, the other 15 series in log differences. Forecasts start in 1990-01 and use an expanding window, which gives 404 one-month-ahead densities.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Inflation is very persistent before 1990 (ADF p = 0.30), so the autoregression keeps the series in levels with up to 12 lags, as most inflation forecasting studies do. The AR(9) residuals show no autocorrelation (Ljung-Box p = 0.99) and no ARCH effects (p = 0.27). The Bai-Ng criterion picks 8 factors, the largest number allowed; Stage 6 checks 7 and 9.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

BIC picks an AR(9) base model. The factor-augmented regression supplies the target mean, and because the ARCH test finds no changing volatility, the tree tilts the mean only; the mean-and-variance tilt is evaluated beside it.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The factor model has a lower RMSE than the autoregression (2.88 against 3.04). Tilting the AR density toward the factor mean gives the best mean log score, -2.398 against -2.667 for the base and -2.480 for the Gaussian factor density, and the lowest CRPS (1.474 against 1.548). Tilting the variance as well does worse (log score -2.526): the factor model's residual variance is not a better guide to uncertainty than the AR draws.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "PIT histograms (a flat line at 0.1 means good calibration)", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The log-score gain of the mean tilt is not significant (Amisano-Giacomini t = 1.51, p = 0.131), but its CRPS gain is (Diebold-Mariano t = 2.27, p = 0.024). The base and the factor densities are miscalibrated (Berkowitz p = 0.018 and 0.011), while the mean-tilted density passes (p = 0.18). The median tilt keeps an effective sample of 92% of the draws, so the targets are never far from the base density.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Tilting improves the log score in every variant: with a 240-month rolling window (-2.647 against -2.726), with 7 or 9 factors, without parameter uncertainty in the draws and in both halves of the evaluation sample. At a 12-month horizon the log score still improves slightly (-3.070 against -3.146) but the CRPS does not (1.789 against 1.773): the factor model's information fades with the horizon.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "annualised monthly growth of CPIAUCSL (1200 x change in log): outcome, base mean and tilted mean", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The gain comes from the largest quarter of tilts: there the log score improves by 1.08 on average, against nothing in the other three quarters. Tilting pays when the factor model disagrees with the autoregression, which is when outside information is news.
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

Tilting an autoregressive density forecast of US CPI inflation toward the mean forecast of an eight-factor model raises the average log score from -2.667 to -2.398 and lowers the CRPS from 1.548 to 1.474 over 404 one-month-ahead forecasts from 1990 to 2023. The CRPS gain is significant (Diebold-Mariano p = 0.024), the log-score gain is not (Amisano-Giacomini p = 0.131), and only the tilted density passes the Berkowitz calibration test. Tilting the variance as well does not help.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The predictive draws use seed 2005; with 2,000 draws per origin the scores change only in the third decimal across seeds. The data are one vintage, so the forecasts are pseudo out of sample, not real time.
</div>

## Common mistakes

- Calling a tilted density a better density because its mean is better; test the whole density (log score, CRPS, PIT).
- Tilting toward a target built with information the base forecast could not have had at the forecast origin.
- Tilting so far that a handful of draws carry the density; check the effective sample size.
- Tilting the variance by default: it only helps if the target variance is better than the base one.
- Evaluating on one sample split without checking halves and windows.
- Reading a one-vintage exercise as real-time evidence.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the gain just a better point forecast? | Stage 4 mean-only tilt and Stage 5 tests. |
| Is the tilted density calibrated? | Stage 5. |
| Is the tilt extreme? | Stage 5 effective sample size; Stage 7. |
| Does it depend on the factors, the window or the horizon? | Stage 6. |
| Real time or revised data? | Stage 9 and the limitations paragraph. |

**References.** Robertson, J. C., Tallman, E. W. and Whiteman, C. H. (2005), "Forecasting Using Relative Entropy," *Journal of Money, Credit and Banking* 37(3), 383-401. Krüger, F., Clark, T. E. and Ravazzolo, F. (2017), "Using Entropic Tilting to Combine BVAR Forecasts With External Nowcasts," *Journal of Business and Economic Statistics* 35(3), 470-485. Stock, J. H. and Watson, M. W. (2002), "Macroeconomic Forecasting Using Diffusion Indexes," *Journal of Business and Economic Statistics* 20(2), 147-162. Bai, J. and Ng, S. (2002), "Determining the Number of Factors in Approximate Factor Models," *Econometrica* 70(1), 191-221. Amisano, G. and Giacomini, R. (2007), "Comparing Density Forecasts via Weighted Likelihood Ratio Tests," *Journal of Business and Economic Statistics* 25(2), 177-190. Gneiting, T. and Raftery, A. E. (2007), "Strictly Proper Scoring Rules, Prediction, and Estimation," *Journal of the American Statistical Association* 102(477), 359-378. Berkowitz, J. (2001), "Testing Density Forecasts, With Applications to Risk Management," *Journal of Business and Economic Statistics* 19(4), 465-474. McCracken, M. W. and Ng, S. (2016), "FRED-MD: A Monthly Database for Macroeconomic Research," *Journal of Business and Economic Statistics* 34(4), 574-589. Kuschnig, N. and Vashold, L., BVAR: Hierarchical Bayesian Vector Autoregression, R package (data set fred_md, source of the data).
