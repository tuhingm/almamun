title: Climate Damage Function Workflow (Weather and Growth, Optimum Temperature, Growth versus Level Effects)
short: Climate damage function
when: You want to estimate how economic growth responds to temperature shocks, whether the response is nonlinear, and whether the effects are on the growth rate or only on the level of output
data: GDP per capita growth (World Bank) with population-weighted temperature and precipitation (NCEP-NCAR reanalysis) for 197 countries, 1962-2022, via the Python package climate-econometrics-toolkit (MIT licence); 9,820 country-years
tools: Python · OES engine · NumPy
oes: climate_damage
lead: Use this workflow for the Burke-Hsiang-Miguel design: regress growth on temperature and its square with country and year fixed effects and country-specific trends, so that only year-to-year weather shocks identify the response. The workflow measures how much within-country variation is left, tests nonlinearity, chooses the trends, estimates the response function and the growth-maximising temperature with delta-method and block-bootstrap intervals, runs a placebo with next year's weather, tests growth against level effects with distributed lags, and illustrates the implied change in growth under uniform warming.
---

The model is
\[
g_{it} = \beta_1 T_{it} + \beta_2 T_{it}^2 + \gamma_1 P_{it} + \gamma_2 P_{it}^2 + \mu_i + \eta_t + \theta_{i1} t + \theta_{i2} t^2 + \varepsilon_{it},
\]
with growth \(g\), temperature \(T\) and precipitation \(P\). The marginal effect of a degree is \(\beta_1 + 2\beta_2 T\), and growth peaks at \(T^* = -\beta_1/(2\beta_2)\) when \(\beta_2 < 0\). Adding lags \(T_{i,t-1},\dots,T_{i,t-L}\) separates growth effects (the cumulative effect persists) from level effects (it returns to zero) (Dell, Jones and Olken 2012).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Country panel; growth, temperature, precipitation</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a nonlinear response?</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Within variation left; joint and quadratic tests; CD</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; quadratic: compute the optimum</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Trend order by BIC; main estimator</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Fixed effects with year effects and quadratic trends; T* with two intervals</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Placebo with next year&#x27;s temperature; autocorrelation; hot extremes</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Trend orders, clustering, long panels, sub-periods; distributed lags</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Response function; marginal effects; illustrative warming</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `iso3`, `year` | Country code and year |
| `gdp_pc` | GDP per capita (World Bank series in the toolkit) |
| `growth` | First difference of log GDP per capita |
| `temp` | Population-weighted mean temperature, degrees Celsius |
| `precip` | Population-weighted total precipitation, metres |

Download the example data, [climate_growth.csv](examples/climate_growth.csv), and the replication script, [climate_damage_replication.py](examples/climate_damage_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("climate_growth.csv").read()
spec = dict(y="growth", temp="temp", precip="precip", unit="iso3", time="year", trend_order=2, lags=5, warming=2, boot=200)
r = oes.run("climate_damage", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The unbalanced panel covers 197 countries from 1962 to 2022, a median of 57 years each. Country effects, year effects and country-specific quadratic trends are partialled out, so the response is identified by weather shocks around each country's own trend.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

After trends and year effects, 53.3% of the within-country temperature variance is left to identify the model. Temperature matters jointly (Wald 6.51, p = 0.039) and the quadratic term is negative and significant (t = -2.14). Residuals stay correlated across countries (CD 4.76), so Stage 6 also clusters by year.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The BIC prefers no country trends, because each trend costs 197 parameters; the baseline keeps quadratic trends as in Burke, Hsiang and Miguel, and Stage 6 shows the other orders.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The coefficients are 0.0111 on temperature and -0.00035 on its square. Growth peaks at 16.1 degrees, but the optimum is imprecise: the delta-method 90% interval runs from 6.7 to 25.5 degrees and the block bootstrap from 7.9 to 43.0, although 98.5% of the bootstrap draws are concave.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Next year's temperature does not predict this year's growth (p = 0.851), residuals are not autocorrelated (-0.013), and the curvature survives without the hottest 5% of country-years (p = 0.026).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The curvature depends on the trends: without country trends it shrinks and loses significance (t = -0.91), with linear trends it is similar (t = -2.21). Clustering by year lowers the t statistic to -1.44, and the curvature is weak before 1992 (t = -0.36). In the distributed-lag model a degree at the median temperature (21.8) lowers growth by 0.0014 in the same year and by 0.0166 cumulatively over six years, neither significant: the data cannot separate growth from level effects.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Response of growth", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

An extra degree raises growth by 0.58 percentage points in a cool country (7.6 degrees) and lowers it by 0.39 and 0.74 points at 21.8 and 26.8 degrees, with wide bands. Applying the curve to each country's average climate, two degrees of uniform warming would raise growth by 0.86 points a year in the coolest third and lower it by 0.84 and 1.57 points in the middle and hottest thirds; this ignores adaptation and is an illustration, not a projection.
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

Growth responds to temperature shocks in an inverted U that peaks near 16 degrees, but the optimum is imprecise and the curvature depends on the trend specification and on how standard errors allow for common shocks. Hot countries lose growth in warm years, cool countries gain, and the distributed lags cannot yet tell growth effects from level effects.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The block bootstrap draws countries with a fixed seed (2015), so the interval for the optimum reproduces exactly.
</div>

## Common mistakes

- Identifying the response from cross-country differences in climate instead of within-country weather shocks.
- Reading the optimum temperature without its interval; it is a ratio of two noisy coefficients.
- Treating short-run weather responses as long-run climate damages, which ignores adaptation.
- Clustering only by country when residuals are correlated across countries in the same year.
- Claiming growth effects without the distributed-lag test.
- Adding country trends without checking how much within variation is left.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the effect identified from weather shocks? | Stage 1 and the Stage 2 within-variance share. |
| Is the nonlinearity robust? | Stages 5 and 6. |
| How uncertain is the optimum? | Stage 4. |
| Growth or level effects? | Stage 6 distributed lags. |
| Is there a placebo? | Stage 5. |
| What about common shocks? | Stage 2 CD test and Stage 6 clustering by year. |

**References.** Burke, M., Hsiang, S. M. and Miguel, E. (2015), "Global Non-Linear Effect of Temperature on Economic Production," *Nature* 527(7577), 235-239. Dell, M., Jones, B. F. and Olken, B. A. (2012), "Temperature Shocks and Economic Growth: Evidence from the Last Half Century," *American Economic Journal: Macroeconomics* 4(3), 66-95. Burke, M. and Emerick, K. (2016), "Adaptation to Climate Change: Evidence from US Agriculture," *American Economic Journal: Economic Policy* 8(3), 106-140. Kalnay, E. et al. (1996), "The NCEP/NCAR 40-Year Reanalysis Project," *Bulletin of the American Meteorological Society* 77(3), 437-471. Pesaran, M. H. (2015), "Testing Weak Cross-Sectional Dependence in Large Panels," *Econometric Reviews* 34(6-10), 1089-1117. climate-econometrics-toolkit, Python package (MIT licence), version 1.0.1 (pre-processed NCEP reanalysis and World Bank data, source of the example data).
