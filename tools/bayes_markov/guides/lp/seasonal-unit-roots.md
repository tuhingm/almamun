title: Seasonal Unit Roots and Seasonal Cointegration (HEGY, Canova-Hansen, EGHL)
short: Seasonal unit roots
when: You have quarterly data that are not seasonally adjusted and need to know which unit roots they have (long-run, semiannual, annual), whether two series share a relation at each frequency, and which differencing filter or seasonal error-correction model a paper should use
data: UK quarterly real consumption and disposable income, 1955Q1-1984Q4, logs, not seasonally adjusted (the HEGY 1990 data, from the R package urca)
tools: Python · OES engine · statsmodels
oes: seasonal_coint
lead: Use this workflow before you difference or adjust quarterly data. A fourth difference removes four unit roots at once; if only some are present it over-differences, and if seasonality is deterministic, seasonal dummies are enough. The HEGY test (Hylleberg, Engle, Granger and Yoo 1990) tests each root separately, Canova and Hansen (1995) test stable seasonality from the other side, and Engle, Granger, Hylleberg and Lee (1993) test cointegration frequency by frequency. The workflow chooses the filter and the model from those results and checks the choice out of sample.
---

The HEGY regression decomposes the fourth difference: \(\Delta_4 y_t = \pi_1 y_{1,t-1} + \pi_2 y_{2,t-1} + \pi_3 y_{3,t-2} + \pi_4 y_{3,t-1} + \text{deterministics} + \text{lags} + \varepsilon_t\), with \(y_{1t} = (1+L+L^2+L^3)y_t\), \(y_{2t} = -(1-L+L^2-L^3)y_t\) and \(y_{3t} = -(1-L^2)y_t\). A unit root at the zero frequency means \(\pi_1 = 0\), at the semiannual frequency \(\pi_2 = 0\), and at the annual frequency \(\pi_3 = \pi_4 = 0\). The critical values depend on the deterministic terms and the sample size, so the engine simulates them for your T. Only frequencies with a root in both series can cointegrate.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Quarterly, unadjusted data? Deterministic terms; critical values simulated for this T</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; seasonally adjusted data: use the raw series instead</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">HEGY t(pi1), t(pi2), F(pi3,pi4), F(pi2,pi3,pi4) for each series; Canova-Hansen stability test</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; roots present: test cointegration at that frequency; absent: deterministic seasonality via dummies</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">EGHL tests at the zero, semiannual and annual frequencies; filter implied by the roots</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; cointegrated: seasonal ECM; none: VAR in the differences that remove exactly the roots found</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Model in the root-implied differences; fourth-difference VAR as the baseline (ECM when a frequency cointegrates)</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; compare with the baseline</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Ljung-Box, Jarque-Bera, ARCH; signs of error-correction terms</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; autocorrelation: add lags</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Other deterministic terms, lags, normalisation, half samples</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; roots that flip with lags or deterministics: report both</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Recursive one-quarter-ahead forecasts of the competing filters</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, seed for the simulated critical values, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Quarter |
| `log_consumption` | Log of UK real consumption expenditure (not seasonally adjusted) |
| `log_income` | Log of UK real disposable income (not seasonally adjusted) |

Download the example data, [uk_consumption_income.csv](examples/uk_consumption_income.csv), and the replication script, [seasonal_coint_replication.py](examples/seasonal_coint_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("uk_consumption_income.csv").read()
spec = dict(y="log_consumption", x="log_income", time="date", deterministics="cst",
            max_lags=6, sims=3000, seed=1990)
r = oes.run("seasonal_coint", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The data are 120 quarters of unadjusted UK consumption and income, the series Hylleberg, Engle, Granger and Yoo (1990) used. The baseline includes a constant, seasonal dummies and a trend; seasonal dummies are needed to test seasonal unit roots against deterministic seasonality. The critical values are simulated for T = 120 with 3,000 draws, so they fit this sample rather than the tabulated sizes.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
oes.plot(r, "log_consumption and log_income", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

For consumption, t(pi1) = -2.20 against a 5 per cent value of -3.33 and t(pi2) = -2.54 against -2.85: unit roots at the zero and semiannual frequencies are not rejected. F(pi3,pi4) = 9.47 exceeds 6.27, so there is no annual root, and the joint seasonal test rejects all seasonal roots together (p = 0.004). Income has the same pattern, with a strong rejection at the annual frequency (19.65). The Canova-Hansen statistics (1.98 and 1.36 against 1.01) reject stable seasonality, which agrees with a seasonal root being present. The fourth difference therefore over-differences: it removes an annual root the data do not have.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Both series have roots at 0 and 1/2, so only those two frequencies can cointegrate. EGHL does not find cointegration at either: the zero-frequency statistic is -2.52 against -3.44 and the semiannual -1.89 against -2.75. The annual test is not applicable because neither series has an annual root. The tree therefore picks a VAR equation in (1-L^2) differences, the filter that removes exactly the roots found, with seasonal dummies for the remaining deterministic seasonality.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

In the (1-L^2) model the lagged filtered consumption has a coefficient of 0.22 (s.e. 0.08) and income adds nothing (0.09, s.e. 0.15); the seasonal dummies carry the annual pattern and the R-squared is 0.87. The fourth-difference baseline has a larger autoregressive coefficient (0.51) and a significant income term (0.16); its R-squared of 0.48 is not comparable because the left-hand variable differs.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The residuals of the chosen model are strongly autocorrelated (Ljung-Box 98.3 with 8 lags) and heteroskedastic (ARCH p = 0.001), while close to normal. One lag of the filtered series is not enough; a paper would add lags until the residuals are white, which Stage 6 starts to explore. There is no error-correction term to check.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The zero-frequency root for consumption is never rejected, whatever the deterministic terms or lags. The semiannual root is fragile: with no augmentation lags t(pi2) = -4.01 rejects it, and with only a constant the annual root is no longer rejected (F = 1.15 against 2.97). With four lags the annual F (5.68) falls below its critical value too. EGHL never finds cointegration, with any lag or with income as the dependent variable, so the absence of a long-run relation in these data is robust, while the exact seasonal roots depend on the specification.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

Out of sample the fourth-difference VAR forecasts best over the last 20 quarters (RMSE 2.06 per cent), ahead of the HEGY-filtered model (2.57, DM p = 0.03) and first differences with dummies (2.78). The over-differenced model wins because its extra lags absorb the residual autocorrelation the one-lag filtered model leaves; the forecast comparison is a reason to add lags to the filtered model, not to ignore the roots.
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

HEGY tests with a constant, seasonal dummies and a trend, using critical values simulated for 120 quarters, do not reject unit roots at the zero and semiannual frequencies in UK consumption (t(pi1) = -2.20, t(pi2) = -2.54) or income (-2.11, -2.40), but reject the annual root in both (F = 9.47 and 19.65 against 6.27). Seasonal cointegration tests (Engle et al. 1993) find no relation at either common frequency. The semiannual result is sensitive to the lag length and the annual result to the deterministic terms, so we report the filtered model in (1-L^2) differences together with the fourth-difference model, which forecasts better over 1980-1984.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The critical values are simulated, so the seed (1990) is part of the result: the same seed gives the same critical values and p-values. Raising the number of simulations changes them only in the second decimal.
</div>

## Common mistakes

- Testing seasonally adjusted data for seasonal unit roots: the adjustment filter has already removed or distorted what the test looks for.
- Taking fourth differences by habit; if the annual root is absent, as here, the fourth difference over-differences and induces non-invertible moving-average terms.
- Using HEGY critical values tabulated for another deterministic specification or sample size; they differ, which is why the workflow simulates them.
- Reading a rejection of the joint F(pi2,pi3,pi4) as 'no seasonal roots at all'; it can reject because one frequency has no root while another does.
- Testing cointegration at a frequency where only one series has a root.
- Ignoring breaks in the seasonal pattern; a change in seasonality can look like a seasonal unit root, so compare the half samples.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Which unit roots does each series have? | Stage 2 HEGY and Canova-Hansen rows. |
| Are the critical values right for your sample and deterministics? | Stage 1 and the Stage 2 note: simulated for this T. |
| Why this differencing filter? | Stage 3 tree: the filter removes exactly the roots found. |
| Is there a long-run or seasonal relation? | Stage 3 EGHL tests and the Stage 6 rows. |
| Are the residuals white noise? | Stage 5 Ljung-Box. |
| Does the choice matter for forecasting? | Stage 7 recursive forecasts. |

**References.** Hylleberg, S., Engle, R. F., Granger, C. W. J. and Yoo, B. S. (1990), "Seasonal Integration and Cointegration," *Journal of Econometrics* 44(1-2), 215-238. Engle, R. F., Granger, C. W. J., Hylleberg, S. and Lee, H. S. (1993), "Seasonal Cointegration: The Japanese Consumption Function," *Journal of Econometrics* 55(1-2), 275-298. Canova, F. and Hansen, B. E. (1995), "Are Seasonal Patterns Constant Over Time? A Test for Seasonal Stability," *Journal of Business and Economic Statistics* 13(3), 237-252. Ghysels, E. and Osborn, D. R. (2001), *The Econometric Analysis of Seasonal Time Series*, Cambridge University Press. Pfaff, B. (2008), *Analysis of Integrated and Cointegrated Time Series with R*, Springer (the urca package, source of the UKconinc data). Note: the Canova-Hansen 5% critical value of 1.01 for three degrees of freedom is the Nyblom-Hansen value as used in the engine; it was not checked against the printed table for this page.
