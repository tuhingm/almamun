title: Conformal Prediction Workflow (Split Conformal, Conformalized Quantile Regression, Jackknife+ and CV+)
short: Conformal prediction
when: You need prediction intervals for new observations that keep their promised coverage without assuming normal or homoskedastic errors, and you want to know whether the coverage holds for every kind of observation
data: 506 communities around Boston (the housing data of Harrison and Rubinfeld 1978, as distributed with Wooldridge's textbook data): log median house price, pollution, rooms, distance to jobs, highway access, property tax, student-teacher ratio, share of low-status residents and log crime
tools: Python · OES engine · numpy · statsmodels
oes: conformal
lead: Use this workflow whenever a forecast or prediction needs an honest interval. It tests the classical assumptions (heteroskedasticity, normal errors, the mean model) and exchangeability, builds intervals by split conformal prediction, conformalized quantile regression, jackknife+ and CV+ around the same linear model, compares them with the Gaussian interval on held-out data, tests marginal coverage with exact binomial tests and conditional coverage across quintiles of the prediction, repeats the evaluation over 50 random splits, and gives intervals for new observations.
---

Split conformal prediction fits a model on one part of the data, computes absolute residuals \(R_i = |Y_i - \hat\mu(X_i)|\) on a calibration part of size \(n\), and returns \(\hat\mu(x) \pm \hat q\), where \(\hat q\) is the \(\lceil (n+1)(1-\alpha) \rceil\)-th smallest residual. If the observations are exchangeable, the interval covers a new outcome with probability at least \(1-\alpha\) whatever the model or the error distribution (Vovk, Gammerman and Shafer 2005; Lei et al. 2018). Conformalized quantile regression replaces the fixed width by quantile regressions at \(\alpha/2\) and \(1-\alpha/2\) and conformalizes their errors, so intervals widen where the outcome is noisier (Romano, Patterson and Candès 2019). Jackknife+ and CV+ use leave-one-out or cross-validation fits and keep almost the whole sample for fitting; their worst-case guarantee is \(1-2\alpha\) (Barber et al. 2021).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome, predictors, squares; 90% target; 25% held out</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; 380 to fit, 126 to test</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Breusch-Pagan, Jarque-Bera, RESET; residual order in the file</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; heteroskedastic, non-normal errors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Gaussian, split, CQR, jackknife+ or CV+?</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; CQR, because the noise varies</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Held-out coverage and width of five intervals</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Exact binomial tests; coverage by quintile of the prediction</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">50 random splits; 80% target; smaller calibration set</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Intervals for new houses</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `lprice` | Log of the median house price in the community |
| `lnox` | Log of nitrogen oxides concentration (parts per 100 million) |
| `rooms` | Average number of rooms per house |
| `dist` | Weighted distance to five employment centres |
| `radial` | Index of access to radial highways |
| `proptax` | Property tax per 1,000 dollars of value |
| `stratio` | Students per teacher |
| `lowstat` | Percentage of residents of low socio-economic status |
| `lcrime` | Log of crimes committed per capita |

Download the example data, [hprice2.csv](examples/hprice2.csv), and the replication script, [conformal_replication.py](examples/conformal_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("hprice2.csv").read()
spec = dict(y="lprice", x=["lnox", "rooms", "dist", "radial", "proptax", "stratio", "lowstat", "lcrime"],
            squares=["rooms", "lowstat"], alpha=0.1, test_share=0.25, reps=50)
r = oes.run("conformal", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The mean model is a linear regression of the log price on eight characteristics, with squares of rooms and of the low-status share. A quarter of the 506 communities (126) are held out to check coverage; the other 380 fit and calibrate the intervals. The target is 90% coverage.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The errors are heteroskedastic (Breusch-Pagan p < 0.001) and far from normal (Jarque-Bera 294.5), so the Gaussian interval has no guarantee. The RESET test rejects the mean model, which narrows the intervals no method can fix but does not affect conformal coverage. Residuals are correlated in file order (Ljung-Box 244.3): the file is sorted by place, so the guarantee holds for random splits of these communities but would need care for houses in other cities.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Because the noise varies across communities, the tree chooses conformalized quantile regression, which lets the interval widen and narrow with the predicted price. Jackknife+ and CV+ are reported as the methods that use all 380 observations for fitting.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

On the 126 held-out communities the Gaussian interval covers 89.7%, CQR 86.5%, jackknife+ and CV+ 85.7% and split conformal 83.3%. One split of 126 observations is noisy, which is why Stage 5 tests the coverage and Stage 6 repeats the split 50 times. Split conformal gives the narrowest intervals (width 0.486) and CQR the widest on average (0.627) but with a median width of 0.524: it spends width where it is needed.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Mean interval width by quintile of the predicted value", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Only split conformal falls significantly short of 90% on this split (exact binomial p = 0.017). Conditional coverage shows the real difference: in the cheapest fifth of communities split conformal and jackknife+ cover 57.7% and the Gaussian interval 73.1%, while CQR covers 80.8%; CQR's worst quintile is the best of the five methods.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Over 50 random splits split conformal and CQR both cover 90.1% on average, jackknife+ 89.6% and CV+ 89.8%, as the theory promises; the Gaussian interval over-covers (91.9%) with wider intervals than jackknife+ (0.618 against 0.554). With an 80% target CQR covers 79.4% on the original split, and a smaller calibration set (30%) changes little.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

For a community with median characteristics the predicted log price is 9.984 and the CQR interval runs from 9.801 to 10.260, narrower than the Gaussian interval (9.691 to 10.276). With pollution at its 90th percentile the CQR interval is 9.786 to 10.105: dirtier air lowers both the prediction and the upper end of the interval.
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

Conformalized quantile regression gives 90% prediction intervals for log house prices that cover 90.1% of held-out communities on average over 50 random splits, with an average width of 0.632. Unlike the Gaussian interval, which over-covers on average but covers only 73.1% of the cheapest fifth of communities on the evaluation split, CQR keeps coverage above 80% in every quintile of the predicted price.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The test split, the calibration split, the CV+ folds and the 50 repeated splits use seed 2019. The jackknife+ residuals are exact leave-one-out residuals of the linear model (computed from the hat matrix), so no refits are needed.
</div>

## Common mistakes

- Reporting OLS prediction intervals when the errors are heteroskedastic or non-normal.
- Claiming coverage for each observation: conformal guarantees are on average over observations.
- Calibrating on the same data used to fit the model in split conformal.
- Judging coverage from one small test set without repeated splits.
- Ignoring exchangeability: time series or data from new places need other methods.
- Comparing interval widths without comparing coverage.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why not the usual OLS interval? | Stages 2 and 4. |
| Is coverage good for every kind of observation? | Stage 5. |
| Is one split enough? | Stage 6. |
| Are the data exchangeable? | Stage 2. |
| How wide are intervals for new cases? | Stage 7. |

**References.** Vovk, V., Gammerman, A. and Shafer, G. (2005), *Algorithmic Learning in a Random World*, Springer. Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J. and Wasserman, L. (2018), "Distribution-Free Predictive Inference for Regression," *Journal of the American Statistical Association* 113(523), 1094-1111. Romano, Y., Patterson, E. and Candès, E. (2019), "Conformalized Quantile Regression," *Advances in Neural Information Processing Systems* 32. Barber, R. F., Candès, E. J., Ramdas, A. and Tibshirani, R. J. (2021), "Predictive Inference With the Jackknife+," *Annals of Statistics* 49(1), 486-507. Angelopoulos, A. N. and Bates, S. (2023), "Conformal Prediction: A Gentle Introduction," *Foundations and Trends in Machine Learning* 16(4), 494-591. Koenker, R. and Bassett, G. (1978), "Regression Quantiles," *Econometrica* 46(1), 33-50. Breusch, T. S. and Pagan, A. R. (1979), "A Simple Test for Heteroscedasticity and Random Coefficient Variation," *Econometrica* 47(5), 1287-1294. Harrison, D. and Rubinfeld, D. L. (1978), "Hedonic Housing Prices and the Demand for Clean Air," *Journal of Environmental Economics and Management* 5(1), 81-102.
