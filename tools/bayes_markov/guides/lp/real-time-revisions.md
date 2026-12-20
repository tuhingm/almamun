title: Real-Time Data and Revisions (News versus Noise, Real-Time Forecasting)
short: Real-time data and revisions
when: Your data are revised after first publication (GDP, employment, prices) and you need to show how large and predictable the revisions are, which release to use, and whether real-time data change your empirical result
data: U.S. real GDP vintage triangle: 89 quarterly vintages from 2002Q4 to 2024Q4, observations from 1980Q1 (real-time database of Indergand and Leist, distributed with the R package reviser)
tools: Python · OES engine · statsmodels
oes: realtime_rev
lead: Use this workflow whenever a result depends on data that were later revised: a Taylor-rule estimate, a forecast evaluation, a nowcast, an output-gap study. Each column of the data is one vintage, the data as published at one date; reading along a row follows one quarter's revisions. The workflow extracts the first, second and later releases, tests whether revisions are biased, whether they are news (unpredictable from the release) or noise (unrelated to the final value), finds the first efficient release, compares real-time estimators of the final value, checks robustness to the definition of 'final' and to benchmark revisions, and measures how much the vintage matters for forecasting.
---

Let \(y_t^{(k)}\) be the \(k\)-th release of observation \(t\) and \(y_t^{f}\) its final value, and let \(r_t = y_t^{f} - y_t^{(k)}\) be the revision. Mankiw and Shapiro (1986) separate two hypotheses. Under **news** the release is an efficient forecast of the final value, so the revision is uncorrelated with the release: in \(r_t = a + b\,y_t^{(k)} + e_t\), \(a = b = 0\). Under **noise** the release is the final value plus measurement error, so the revision is uncorrelated with the final value: in \(r_t = a + b\,y_t^{f} + e_t\), \(b = 0\). Revisions of neighbouring quarters are made in the same later vintages, so every test uses Newey-West errors.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Vintage triangle: observations in rows, vintages in columns; growth measure; which release is &#x27;final&#x27;; benchmark vintages</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; too few observations with a final value: lower the final release</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Mean revision by release; news and noise tests; variance ratios; autocorrelation of revisions</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; bias: correct it; not news: filter; noise: shrink toward the mean</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Tree: bias, news, noise; first efficient release; estimator of the final value</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the tree&#x27;s estimator is compared with the raw first release</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Mincer-Zarnowitz regressions by release; real-time estimators using only finals known at the time</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; in-sample predictability must survive real-time estimation</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Normality, ARCH, CUSUM of the mean revision, equal means in the two halves</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; unstable bias: correct with recent data</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Final = release 4, 8, 16 or the latest vintage; half samples; no benchmark revision; outliers; other growth measure</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a conclusion that flips with the definition of final is about definitions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">AR forecasts made with real-time data and with latest-vintage data; revision path charts</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Observation quarter (1980Q1 to 2024Q3) |
| `v2002Q4` ... `v2024Q4` | Real GDP (seasonally adjusted, thousands of the source unit) as published in that vintage; empty before first publication |

Download the example data, [realtime_gdp_us.csv](examples/realtime_gdp_us.csv), and the replication script, [realtime_rev_replication.py](examples/realtime_rev_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("realtime_gdp_us.csv").read()
spec = dict(time="date", final=12, growth="quarter", lags=2)
r = oes.run("realtime_rev", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The triangle has 179 observation dates and 89 vintages. Only quarters first published inside the vintage window have a true first release: 89 quarters, 2002Q3 to 2024Q3; earlier quarters exist only as revised history and are used in Stage 7 as forecasting history. With release 12 (three years after first publication) as the final value, 78 quarters have both. The workflow finds four benchmark vintages that rewrite most of the old history: 2003Q4, 2009Q3, 2013Q3 and 2018Q3.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Revisions from the first release to release 12 average -0.26 percentage points of annualised growth, not significantly different from zero (p = 0.16), and their mean absolute size is 1.06 points. The news hypothesis is rejected for releases 1 to 4 (p between 0.004 and 0.011) and not for release 8 (p = 0.07). The noise hypothesis is never rejected. The variance ratios slightly above one also lean toward noise: early releases vary a little more than the final values.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree follows the tests: no bias correction, revisions are predictable from the first release, and noise is not rejected, so the estimator for Stage 4 is a projection of the final value on the release (signal extraction). Release 8 is the first efficient one, two years after the first estimate.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

In the Mincer-Zarnowitz regressions the slopes are just below one (0.97) with small negative constants, and the joint test of (0, 1) rejects for releases 1 to 4. But the real-time comparison reverses the in-sample conclusion: over 48 quarters where each estimator uses only the final values known when the first release appeared, the raw first release has the lowest RMSE (1.30); bias correction (1.43) and the projection (1.42) do worse. The in-sample predictability does not survive real-time estimation.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The Mincer-Zarnowitz residuals are normal and homoskedastic, and the CUSUM of the mean revision stays inside its bounds. The mean revision does differ between the two halves (Welch t = -2.33, p = 0.02): it is -0.60 points in the first half and +0.08 in the second, which is why a full-sample bias correction fails in real time.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The news result depends on what 'final' means. Against releases 4 and 8, revisions to the first release look like news (p = 0.40 and 0.24); against release 16 and the latest vintage, news is rejected (p < 0.01). Removing the revisions that cross a benchmark vintage keeps the rejection (p = 0.03). The first half of the sample shows a significant downward bias (-0.60, p = 0.003); the second does not. Year-on-year growth gives no rejection at 5 per cent.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "First release", size=(7, 2.6))
oes.plot(r, "Revision path", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Across 80 vintages, AR(2) forecasts of next quarter's growth made with latest-vintage data have a lower RMSE against the first release (7.25) than forecasts made with the data available at the time (7.67), a gap of about 6 per cent that a real-time forecaster could not have had. A few pandemic quarters dominate the RMSE; by median absolute error the real-time forecasts are better (0.99 against 1.10). The historical mean beats both AR models in this period. The charts show the first release against release 12 and the vintage path of the most revised quarter.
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

Using 89 vintages of U.S. real GDP (2002Q4-2024Q4), the mean revision from the first release to the value three years later is -0.26 percentage points of annualised growth (p = 0.16) and the mean absolute revision is 1.06 points. Mankiw-Shapiro tests reject the news hypothesis for the first four releases and never reject noise, and release 8 is the first efficient release. The conclusion depends on the definition of the final value: against releases 4 or 8 revisions look like news. In real time, neither bias correction nor a projection on the first release improves on the first release itself (RMSE ratios 1.10 and 1.09), because the revision bias changed sign between the first and second halves of the sample.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic. The vintages come from the reviser package (MIT licence), which distributes the real-time database of Indergand and Leist (2014); the U.S. series is converted here to one column per vintage.
</div>

## Common mistakes

- Treating the earliest values in the first vintage as first releases; they are already revised history.
- Using the latest vintage as 'truth' without saying so; benchmark revisions change definitions, and conclusions can flip with the choice of final value.
- Testing news and noise with ordinary standard errors; revisions of neighbouring quarters overlap.
- Concluding that a filtered or bias-corrected release is better from in-sample fit; estimate the correction in real time.
- Evaluating a forecasting model or a policy rule on revised data that the forecaster or the central bank did not have.
- Mixing levels across vintages; base years change, so work in growth rates.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are your results robust to real-time data? | Stage 7 real-time versus latest-vintage forecasts. |
| Are revisions news or noise? | Stage 2 tests and variance ratios. |
| Which release can be treated as efficient? | Stage 3 tree. |
| Does the definition of 'final' matter? | Stage 6 rows for releases 4, 8, 16 and the latest vintage. |
| Are benchmark revisions driving the result? | Stage 6 row without benchmark crossings. |
| Could the first release be improved in real time? | Stage 4 real-time estimators. |

**References.** Mankiw, N. G. and Shapiro, M. D. (1986), "News or Noise? An Analysis of GNP Revisions," *Survey of Current Business* 66(5), 20-25. Croushore, D. and Stark, T. (2001), "A Real-Time Data Set for Macroeconomists," *Journal of Econometrics* 105(1), 111-130. Stark, T. and Croushore, D. (2002), "Forecasting with a Real-Time Data Set for Macroeconomists," *Journal of Macroeconomics* 24(4), 507-531. Croushore, D. (2011), "Frontiers of Real-Time Data Analysis," *Journal of Economic Literature* 49(1), 72-100. Aruoba, S. B. (2008), "Data Revisions Are Not Well Behaved," *Journal of Money, Credit and Banking* 40(2-3), 319-340. Jacobs, J. P. A. M. and van Norden, S. (2011), "Modeling Data Revisions: Measurement Error and Dynamics of 'True' Values," *Journal of Econometrics* 161(2), 101-109. Indergand, R. and Leist, S. (2014), "A Real-Time Data Set for Switzerland," *Swiss Journal of Economics and Statistics* 150, 331-352 (the database behind the example data). Burri, M. and Wegmueller, P., reviser: Analyzing Revisions in Real-Time Time Series Vintages, R package version 0.3.1 (data set gdp).
