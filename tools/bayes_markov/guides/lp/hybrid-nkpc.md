title: Hybrid New Keynesian Phillips Curve Workflow (GMM, Weak Identification, Slope Stability)
short: Hybrid NKPC
when: You estimate the slope of the Phillips curve and the weight on expected inflation, and you need instrument-strength tests, weak-identification-robust inference and evidence on whether the slope has changed
data: U.S. quarterly inflation (GDP deflator), labour share proxy (unit labour cost over the deflator), output gap, wage inflation and the term spread, 1959-2025, built from FRED series; 264 quarters
tools: Python · OES engine · statsmodels
oes: nkpc
lead: Use this workflow when a paper reports the slope of the Phillips curve. The hybrid New Keynesian Phillips curve of Gali and Gertler (1999) puts expected and lagged inflation and a driving variable on the right-hand side, and expected inflation must be instrumented. The workflow tests persistence and the trend in the driver, measures instrument strength with Sanderson-Windmeijer conditional F statistics, estimates by OLS, two-step GMM and CUE, reports Anderson-Rubin sets that stay valid with weak instruments, and tests whether the slope broke.
---

The model is
\[
\pi_t = \gamma_f\,E_t\pi_{t+1} + \gamma_b\,\pi_{t-1} + \lambda\,s_t + \varepsilon_t ,
\]
with \(s_t\) the labour share or the output gap. Replacing \(E_t\pi_{t+1}\) by \(\pi_{t+1}\) adds an expectational error, so the equation is estimated by GMM with variables dated \(t-1\) and earlier as instruments. When those instruments barely predict \(\pi_{t+1}\), GMM point estimates and t tests mislead (Mavroeidis, Plagborg-Moller and Stock 2014); the Anderson-Rubin test of \(H_0: (\gamma_f, \lambda) = (\gamma_f^0, \lambda^0)\) remains valid however weak the instruments are.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Inflation, driver, instruments, sample and HAC lags</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; write the hybrid equation</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF on inflation and the driver; first-stage F; Sanderson-Windmeijer F; Hansen J; OLS against GMM; CUSUM</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; trending driver: detrend; weak instruments: add CUE and Anderson-Rubin sets</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Detrending, endogeneity, instrument strength and validity</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; two-step GMM, CUE as the weak-instrument check</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">OLS, two-step GMM and CUE side by side</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; OLS is the biased benchmark</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Residual MA(1) pattern, Ljung-Box, sup-Wald break test in the slope</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; break found: split the sample</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Instrument lags, other drivers, subsamples, restricted model, Anderson-Rubin set</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a fragile slope is reported as fragile</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Rolling slope and the stable-root response of inflation</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Quarter |
| `inflation` | Annualised quarterly change in the log GDP deflator, percent |
| `labor_share` | 100 x log(unit labour cost / GDP deflator), a labour-share proxy |
| `output_gap` | Percent deviation of real GDP from its HP trend |
| `unrate` | Unemployment rate |
| `wage_inflation` | Annualised growth of compensation per hour |
| `spread` | 10-year Treasury yield minus the 3-month bill rate |
| `ffr` | Federal funds rate |

Download the example data, [nkpc_us.csv](examples/nkpc_us.csv), and the replication script, [nkpc_replication.py](examples/nkpc_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("nkpc_us.csv").read()
spec = dict(inflation="inflation", driver="labor_share", instruments=["wage_inflation", "spread"],
            alt_drivers=["output_gap"], time="date", lags=4, hac=4, break_date="1984Q1", detrend="auto")
r = oes.run("nkpc", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The question is how strongly inflation responds to the labour share and how much it looks forward. The sample runs from 1959Q2 to 2025Q1. Four lags of inflation, the labour share, wage inflation and the term spread serve as instruments, and Newey-West errors with 4 lags cover the MA(1) that the expectational error creates.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Inflation is persistent (ADF p = 0.061) and the labour share has a unit root even with a trend (p = 0.405), so the workflow removes a linear trend. The instruments predict the labour share well (F = 173.9) but future inflation poorly: the Sanderson-Windmeijer conditional F statistics are 2.61 for \(\pi_{t+1}\) and 165.63 for the driver. Hansen's J accepts the instruments (p = 0.846), and OLS differs from GMM (p = 0.018), so OLS is biased. Weak identification of \(\gamma_f\) is the central problem.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree keeps two-step GMM but adds CUE, which is less biased with weak instruments, and makes the Anderson-Rubin set the inference for the slope.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

OLS gives equal weights on future and past inflation (0.480 and 0.485) and a slope of -0.0055. GMM moves weight to the future (\(\gamma_f\) = 0.854, \(\gamma_b\) = 0.183) and gives a positive slope of 0.0301 (s.e. 0.0145); CUE gives 0.0422. The weights sum to 1.036, above one.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The residuals show the MA(1) pattern (lag-1 autocorrelation -0.417, lag-2 0.009) that the expectational error predicts. The sup-Wald statistic for a break in \(\lambda\) is 8.80, just below the 5% value of 8.85, with its maximum in 2012Q1: no significant break.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The slope survives changes in the instrument lags (0.0216 to 0.0321) but not the other choices. With the output gap as driver it turns negative (-0.0409), without detrending it is near zero, and after 1984 it falls to 0.0072 (s.e. 0.0117). Imposing \(\gamma_f + \gamma_b = 1\) gives 0.0222. The Anderson-Rubin set for \(\lambda\) runs from -0.0278 to 0.1458 and reaches the grid edge, so the data do not pin the slope down once weak instruments are taken seriously.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Rolling", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Because \(\gamma_f + \gamma_b\) exceeds one, both roots of the inflation equation lie inside the unit circle and there is no unique forward-looking solution at the point estimates; the long-run slope is not defined. The rolling 80-quarter slope shows how much the estimate moves over time.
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

Two-step GMM estimates of the hybrid Phillips curve give a forward-looking weight of 0.854 and a slope on the detrended labour share of 0.0301 (s.e. 0.0145). The instruments are weak for expected inflation (conditional F = 2.61), and the Anderson-Rubin set for the slope runs from -0.0278 to 0.1458, so the slope is not identified once weak instruments are allowed for. The point estimate falls to 0.0072 after 1984 and changes sign with the output gap as driver.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

GMM and CUE are deterministic. Replace the driver or the instruments in the spec to run the same chain on other countries or measures of slack.
</div>

## Common mistakes

- Reporting GMM t statistics for the slope without a weak-instrument test.
- Using a trending labour share in levels; the trend becomes the slope.
- Comparing slopes across studies that use different driving variables.
- Reading a weight sum above one as more forward-looking behaviour; it signals indeterminacy at the estimates.
- Using too many instrument lags, which weakens the Hansen test.
- Claiming the curve flattened from a subsample point estimate without a break test.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are the instruments strong? | Stage 2 conditional F statistics. |
| Is inference robust to weak instruments? | Stage 6 Anderson-Rubin set. |
| Does the slope depend on the driver? | Stage 6 rows. |
| Has the slope changed? | Stage 5 sup-Wald test and the Stage 7 rolling slope. |
| Are the over-identifying restrictions valid? | Stage 2 Hansen J. |
| Does the model have a unique solution? | Stage 7. |

**References.** Gali, J. and Gertler, M. (1999), "Inflation Dynamics: A Structural Econometric Analysis," *Journal of Monetary Economics* 44(2), 195-222. Hansen, L. P. (1982), "Large Sample Properties of Generalized Method of Moments Estimators," *Econometrica* 50(4), 1029-1054. Anderson, T. W. and Rubin, H. (1949), "Estimation of the Parameters of a Single Equation in a Complete System of Stochastic Equations," *Annals of Mathematical Statistics* 20(1), 46-63. Stock, J. H., Wright, J. H. and Yogo, M. (2002), "A Survey of Weak Instruments and Weak Identification in GMM," *Journal of Business and Economic Statistics* 20(4), 518-529. Sanderson, E. and Windmeijer, F. (2016), "A Weak Instrument F-Test in Linear IV Models with Multiple Endogenous Variables," *Journal of Econometrics* 190(2), 212-221. Mavroeidis, S., Plagborg-Moller, M. and Stock, J. H. (2014), "Empirical Evidence on Inflation Expectations in the New Keynesian Phillips Curve," *Journal of Economic Literature* 52(1), 124-188. Andrews, D. W. K. (1993), "Tests for Parameter Instability and Structural Change with Unknown Change Point," *Econometrica* 61(4), 821-856. U.S. Bureau of Economic Analysis and Bureau of Labor Statistics, via FRED, Federal Reserve Bank of St. Louis (source of the data).
