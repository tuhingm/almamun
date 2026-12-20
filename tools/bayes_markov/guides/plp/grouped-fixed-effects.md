title: Grouped Fixed Effects Workflow (Bonhomme-Manresa Latent Groups)
short: Grouped fixed effects
when: You suspect that units follow a few distinct time paths, not one common path, and want estimates that allow for these groups and tell you who belongs to which
data: Democracy (Freedom House index) and log GDP per capita for 92 countries, five-year periods 1970-2000 (Acemoglu, Johnson, Robinson and Yared 2008, via the R package pder); 644 country-periods
tools: Python · OES engine · statsmodels
oes: gfe
lead: Use this workflow when common time effects do not fit every unit. Two-way fixed effects give every unit the same time path; grouped fixed effects (Bonhomme and Manresa 2015) let units fall into a few groups, each with its own path, and estimate the groups from the data. The workflow tests for heterogeneous paths, chooses the number of groups by BIC, estimates grouped fixed effects with many random starts, checks how stable the grouping is, compares with interactive fixed effects and reports who is in each group.
---

The model is
\[
y_{it} = x_{it}'\theta + \alpha_{g_i t} + v_{it}, \qquad g_i \in \{1,\dots,G\},
\]
estimated by minimising \(\sum_{i,t}(y_{it} - x_{it}'\theta - \alpha_{g_i t})^2\) over \(\theta\), the group paths and the assignment. The algorithm alternates between assigning each unit to the closest path and re-estimating \(\theta\) and the paths, from many starting values. G is chosen by \(\text{BIC}(G) = \frac{1}{NT}\sum(\cdot)^2 + \hat\sigma^2\frac{GT+N+K}{NT}\ln(NT)\).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Balanced panel, outcome, regressors</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; grouped time paths</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">CD on two-way FE residuals; F test of unit trends; principal-component share</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; heterogeneous paths: group them</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">BIC over G; inference treating groups as known</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Pooled OLS, two-way FE and grouped FE</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Objective across re-runs; assignment agreement; CD after grouping</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">G minus and plus one; leave one regressor out; interactive fixed effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Group composition and long-run effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `country` | Country |
| `year` | First year of the five-year period |
| `democracy` | Freedom House political rights index, rescaled to 0-1 |
| `democracy_lag` | Democracy in the previous period |
| `income_lag` | Log real GDP per capita in the previous period |

Download the example data, [democracy_income.csv](examples/democracy_income.csv), and the replication script, [gfe_replication.py](examples/gfe_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("democracy_income.csv").read()
spec = dict(y="democracy", x=["democracy_lag", "income_lag"], unit="country", time="year", max_groups=8, starts=100)
r = oes.run("gfe", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The balanced panel has 92 countries and 7 five-year periods, from 1970 to 2000; with T = 7 some countries will be misclassified, so the stability checks matter.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Common time effects do not fit every country: the CD statistic on two-way fixed-effects residuals is 4.3836 and unit-specific trends are jointly significant (p < 0.001); the first principal component holds 31.8% of the residual variation.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The BIC falls steeply up to four groups and flattens after; its minimum is at G = 7 (0.0441), with G = 8 almost the same (0.0442). Inference treats the groups as known, which Bonhomme and Manresa justify as T grows.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Group-specific", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Two-way fixed effects give a persistence of 0.2811 and a negative income effect (-0.0356, insignificant), the result of Acemoglu et al. (2008). With grouped fixed effects persistence is 0.3451 and income has a small positive effect (0.0662, s.e. 0.0084). Pooled OLS, with no fixed effects, gives 0.6309 and 0.0972.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Independent re-runs with fewer starts reach higher objectives (median 10.644 against 10.413), and the median re-run assigns 90% of countries as in the best solution: membership of borderline countries is uncertain. The CD statistic falls to 2.3338 but some dependence remains.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

With six or eight groups the coefficients barely move (persistence 0.3594 to 0.4302, income 0.062 to 0.066). Interactive fixed effects with two factors give a negative persistence of -0.3578, a symptom of the short-T bias for a lagged dependent variable.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The groups are easy to interpret: 30 stable democracies (mean index 0.937), 22 stable non-democracies (0.173), and five groups that democratised at different times, such as the Latin American and East Asian transitions of the 1980s in group 2 (0.4 in 1970, 0.85 in 2000). The long-run effect of income is 0.1011.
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

Allowing for seven groups with their own paths of democracy, the effect of lagged income on democracy is small and positive (0.066, s.e. 0.008), whereas two-way fixed effects give a small negative effect. The groups separate stable democracies, stable autocracies and countries that democratised at different times, and the coefficients are stable for six to eight groups.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the random starts, so the grouping is reproducible. Raise starts in final work; the objective should not fall further.
</div>

## Common mistakes

- Using few random starts; the algorithm has many local minima.
- Picking G by the look of the paths instead of a criterion.
- Treating group membership as certain with short T.
- Reading groups as causal types without checking their composition.
- Comparing with interactive effects without noting the short-T bias.
- Running grouped fixed effects on an unbalanced panel without adapting the algorithm.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why not two-way FE? | Stage 2. |
| How was G chosen? | Stage 3 and Stage 6. |
| Is the grouping stable? | Stage 5. |
| Who is in each group? | Stage 7. |
| How does it compare with interactive effects? | Stage 6. |
| Are the coefficients sensitive to G? | Stage 6. |

**References.** Bonhomme, S. and Manresa, E. (2015), "Grouped Patterns of Heterogeneity in Panel Data," *Econometrica* 83(3), 1147-1184. Acemoglu, D., Johnson, S., Robinson, J. A. and Yared, P. (2008), "Income and Democracy," *American Economic Review* 98(3), 808-842. Bai, J. (2009), "Panel Data Models with Interactive Fixed Effects," *Econometrica* 77(4), 1229-1279. Pesaran, M. H. (2015), "Testing Weak Cross-Sectional Dependence in Large Panels," *Econometric Reviews* 34(6-10), 1089-1117. Croissant, Y. and Millo, G., pder: Panel Data Econometrics with R, R package (data set DemocracyIncome, source of the data).
