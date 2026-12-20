title: Taylor Rule Workflow (Real-Time Data, Interest Smoothing, GMM, Regimes)
short: Taylor rule
when: You estimate how a central bank sets its policy rate in response to inflation and the output gap, and you need to deal with interest smoothing, endogeneity, the lower bound, real-time data and regime changes
data: U.S. quarterly federal funds rate, inflation (4-quarter GDP deflator), HP output gap and a real-time output gap from vintage GDP, 1960-2025, built from FRED series and the R package reviser; 261 quarters
tools: Python · OES engine · statsmodels
oes: taylor
lead: Use this workflow when a paper estimates a monetary policy rule. A static Taylor (1993) rule leaves strongly autocorrelated residuals, inflation and the gap respond to the policy rate within the quarter, the rule is censored at the lower bound, and the gap the central bank saw at the time differs from today's revised estimate. The workflow tests each of these, estimates the partial-adjustment rule of Clarida, Gali and Gertler (2000) by GMM, compares the regimes before and after 1979, re-estimates with the real-time gap (Orphanides 2001), and tests for a threshold in inflation.
---

The partial-adjustment rule is
\[
i_t = \rho\, i_{t-1} + (1-\rho)\left[\alpha + \beta\,\pi_t + \gamma\,x_t\right] + \varepsilon_t ,
\]
where \(\beta\) and \(\gamma\) are the long-run responses to inflation and the output gap. The Taylor principle requires \(\beta > 1\): the real rate must rise when inflation rises. The workflow estimates the linear form \(i_t = c + \rho i_{t-1} + b_\pi \pi_t + b_x x_t\) and recovers \(\beta = b_\pi/(1-\rho)\) and \(\gamma = b_x/(1-\rho)\) with delta-method standard errors.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Policy rate, inflation, gap, real-time gap; lower-bound quarters</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; partial-adjustment rule</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF; Ljung-Box of the static rule; first-stage F; sup-F break test; real-time against final gap</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; autocorrelation: smoothing; break: split the sample</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Smoothing, endogeneity, instrument strength, regime, lower bound</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; two-step GMM of the smoothed rule</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Static OLS, smoothed OLS and smoothed GMM; long-run responses</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; test beta &gt; 1</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Ljung-Box, ARCH, Hansen J, CUSUM</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; autocorrelated shocks can mimic smoothing</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Before and after 1979; real-time gap; two lags of the rate; instrument lags; lower-bound quarters</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Threshold in inflation with a bootstrap p-value</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Quarter |
| `ffr` | Effective federal funds rate, percent |
| `inflation` | 4-quarter change in the log GDP deflator, percent |
| `pce_inflation` | 4-quarter PCE inflation, percent |
| `output_gap` | Percent deviation of real GDP from its HP trend (final data) |
| `unrate` | Unemployment rate |
| `gap_realtime` | Last point of a one-sided HP filter on each GDP vintage (available from 2002Q4) |

Download the example data, [taylor_rt.csv](examples/taylor_rt.csv), and the replication script, [taylor_replication.py](examples/taylor_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("taylor_rt.csv").read()
spec = dict(rate="ffr", inflation="inflation", gap="output_gap", gap_realtime="gap_realtime",
            time="date", zlb=0.25, lags=4, hac=4, break_date="1979Q3", seed=2000)
r = oes.run("taylor", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The sample runs from 1960Q1 to 2025Q1. 36 quarters have the funds rate at or below 0.25 per cent; the rule is censored there, so they leave the baseline. The real-time gap covers 89 quarters.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The static rule's residuals are strongly autocorrelated (Ljung-Box 587.39), the standard sign that the rate is smoothed. Lagged values predict inflation and the gap well (conditional F 454.3 and 111.0), so GMM is identified. The sup-F test finds a break (30.42, largest at 2001Q4). The real-time gap is unbiased on average (mean difference 0.1144, p = 0.466) but correlates only 0.466 with the final gap, so policy saw a much noisier gap than we do today.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree adds smoothing, treats inflation and the gap as endogenous, keeps two-step GMM because the instruments are strong, and splits the sample at the date given (1979Q3) to compare regimes.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The static rule gives \(\beta\) = 1.054, close to Taylor's 1.5 only in spirit. With smoothing (\(\rho\) = 0.900) the GMM long-run responses are \(\beta\) = 1.237 (s.e. 0.208) and \(\gamma\) = 2.688 (s.e. 0.555). The t statistic for \(\beta - 1\) is 1.14, so the Taylor principle is not significantly satisfied over the whole sample.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Residuals remain autocorrelated (Ljung-Box p = 0.007), which Rudebusch (2002) reads as serially correlated shocks that mimic smoothing. Hansen's J rejects (p = 0.012), a sign that the rule is not stable over the sample, and the residuals are heteroskedastic.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Before 1979Q3 the inflation response is 0.479, below one; from 1979Q3 it is 2.073 (s.e. 0.25), as Clarida, Gali and Gertler (2000) found. With the real-time gap the 49-quarter sample gives an imprecise \(\beta\) of 6.628 (s.e. 4.09), so the real-time comparison here is uninformative rather than reassuring. Adding a second lag of the rate lowers \(\beta\) to 0.936.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "ffr and the rule", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

A threshold in inflation at 4.54 per cent is significant at the 5% level (bootstrap p = 0.045). Above it the response to the gap is larger (3.77 against 1.04) and the response to inflation slightly smaller (1.45 against 1.80).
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

Estimated by GMM on 221 quarters away from the lower bound, the smoothed rule has \(\rho\) = 0.900 and long-run responses of 1.237 to inflation and 2.688 to the output gap. The Taylor principle holds after 1979Q3 (\(\beta\) = 2.073) but not before (0.479). Hansen's J and the sup-F test both point to instability, and the real-time sample is too short to pin the rule down.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the bootstrap of the threshold test. Swap in PCE inflation or the unemployment gap to run the same chain on other measures.
</div>

## Common mistakes

- Estimating the static rule by OLS and reading its autocorrelated residuals as noise.
- Treating inflation and the gap as exogenous to the policy rate within the quarter.
- Including lower-bound quarters as if the rule were linear there.
- Using today's revised gap to describe what the central bank reacted to.
- Pooling regimes with different inflation responses.
- Reporting b_pi instead of the long-run response b_pi / (1 - rho).

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the rate smoothed? | Stage 2 Ljung-Box and Stage 4 rho. |
| Are the instruments strong and valid? | Stage 2 conditional F; Stage 5 Hansen J. |
| Does the Taylor principle hold? | Stage 4 t statistic and the Stage 6 regimes. |
| What about real-time data? | Stage 2 real-time rows and Stage 6. |
| Is the rule linear? | Stage 7 threshold test. |
| What about the lower bound? | Stage 1 and the Stage 6 row that keeps those quarters. |

**References.** Taylor, J. B. (1993), "Discretion versus Policy Rules in Practice," *Carnegie-Rochester Conference Series on Public Policy* 39, 195-214. Clarida, R., Gali, J. and Gertler, M. (2000), "Monetary Policy Rules and Macroeconomic Stability: Evidence and Some Theory," *Quarterly Journal of Economics* 115(1), 147-180. Orphanides, A. (2001), "Monetary Policy Rules Based on Real-Time Data," *American Economic Review* 91(4), 964-985. Rudebusch, G. D. (2002), "Term Structure Evidence on Interest Rate Smoothing and Monetary Policy Inertia," *Journal of Monetary Economics* 49(6), 1161-1187. Hansen, B. E. (1996), "Inference When a Nuisance Parameter Is Not Identified Under the Null Hypothesis," *Econometrica* 64(2), 413-430. Andrews, D. W. K. (1993), "Tests for Parameter Instability and Structural Change with Unknown Change Point," *Econometrica* 61(4), 821-856. Federal Reserve Board and U.S. Bureau of Economic Analysis via FRED; real-time vintages from the R package reviser (sources of the data).
