title: Inequality and Poverty Workflow (Gini, GE and Atkinson Indices, FGT, Decompositions and Dominance Tests)
short: Inequality and poverty
when: You have household survey incomes and need to measure inequality and poverty, compare groups or regions, and say which differences survive other measures and other poverty lines
data: 632 households in the Ilocos region of the Philippines from the 1997 Family Income and Expenditure Survey: annual income, household size, sex of the head, urban or rural residence and province (the Ilocos data of the R package ineq)
tools: Python · OES engine · numpy
oes: inequality
lead: Use this workflow whenever the question is how unequal, how poor and who is poor. It chooses the welfare measure and weights, checks skewness and the top of the distribution, computes the Gini, generalized entropy and Atkinson indices, shares and ratios, and the FGT poverty family and Watts index with bootstrap standard errors, tests Lorenz and poverty dominance between groups, checks robustness to equivalence scales, weights, poverty lines and top incomes, and decomposes inequality and poverty by group.
---

The Gini is \(G = 1 - \sum_k (P_k - P_{k-1})(L_k + L_{k-1})\) over the Lorenz curve \((P, L)\). The generalized entropy family \(GE(\alpha) = \frac{1}{\alpha(\alpha-1)}E[(y/\mu)^\alpha - 1]\) includes the mean log deviation (\(\alpha = 0\)) and Theil's index (\(\alpha = 1\)) and splits exactly into within- and between-group parts (Shorrocks 1980). The Foster-Greer-Thorbecke measures \(FGT(\alpha) = E[1(y<z)((z-y)/z)^\alpha]\) give the headcount, the poverty gap and its square, and add up across subgroups. One distribution Lorenz-dominates another when its Lorenz curve is never below; then every inequality measure that respects transfers from rich to poor agrees (Atkinson 1970).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Income, household size, groups; welfare measure; weights; poverty line</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; per-person income, person weights, 60% of the median</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Skewness; lognormality; top 1%; group sizes</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; right-skewed, top-heavy</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Gini plus GE and Atkinson; FGT; dominance; bootstrap</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">All measures overall and by group, with bootstrap errors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Lorenz and poverty dominance; consistency of rankings</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Equivalence scales, weights, poverty lines, top 1%</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Within and between decomposition; who are the poor</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `income` | Annual household income (pesos) |
| `family_size` | Number of household members (some values are fractional in the source) |
| `sex` | Sex of the household head |
| `urbanity` | Urban or rural |
| `province` | Ilocos Norte, Ilocos Sur, La Union or Pangasinan |

Download the example data, [ilocos_income.csv](examples/ilocos_income.csv), and the replication script, [inequality_replication.py](examples/inequality_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("ilocos_income.csv").read()
spec = dict(income="income", size="family_size", group="urbanity", region="province", theta=1, line="0.6", person_weights="yes", boot=200)
r = oes.run("inequality", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Welfare is household income per person, weighted by household size so that the measures describe the 3,282 people rather than the 632 households. The poverty line is 60% of the median income per person, 8,791 pesos a year.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Income per person is very right-skewed (skewness 4.5) and not lognormal; the top 1% of people receive 6.8% of income, enough to move the Theil index. Both urban (331) and rural (301) samples are large enough for group estimates.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree reports the Gini with the GE and Atkinson families, uses GE indices for the group decomposition because the Gini does not decompose exactly, measures poverty with the FGT family, ranks groups with dominance tests and uses the bootstrap because the file has no survey design.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The Gini is 0.437 (s.e. 0.012), Theil's index 0.344 and the mean log deviation 0.316; the top 10% receive 34% of income and the Palma ratio is 2.2. 23.0% of people are poor (s.e. 1.9), with a poverty gap of 0.059. Inequality is similar in towns and the countryside (Gini 0.438 and 0.411), but poverty is almost twice as common in rural areas (30.8% against 16.4%).
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The Lorenz curves of urban and rural incomes do not differ significantly at any decile (largest |t| 1.60 against a Sidak critical value of 2.77). Urban poverty headcounts are significantly lower over the whole range of lines from 50% to 150% of the line (largest |t| 4.18), so urban areas have less poverty for any line in that range. Gini and Theil rank the groups the same way.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The Gini falls to 0.416 with an equivalence exponent of 0.5 and to 0.409 without the top 1%, but stays between 0.41 and 0.45 in every variant. The headcount is 13.8% with a line at 50% of the median and 30.9% at 70%, so the poverty level depends on the line while the urban-rural ranking does not (Stage 5).
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Lorenz curves by urbanity", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Differences between urban and rural areas account for only 4.6% of the Theil index and differences between provinces for 1.0%: inequality is overwhelmingly within groups. Rural residents are 46% of the population but 62% of the poor and 64% of the poverty gap; Pangasinan, with 64% of the population, holds 66% of the poor.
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

In the Ilocos region in 1997 the Gini coefficient of income per person was 0.44 and 23% of people lived below 60% of the median. Inequality is almost entirely within urban and rural areas (between-group share 4.6%), but poverty is concentrated in rural areas, which hold 62% of the poor; urban areas have significantly less poverty for every line from 50% to 150% of the poverty line.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap (200 household resamples, and resamples within groups for the dominance tests) uses seed 1984. The file has no strata, clusters or sampling weights, so the bootstrap treats it as a simple random sample.
</div>

## Common mistakes

- Mixing household and person weights between measures or groups.
- Reporting a Gini decomposition by group as if it were exact.
- Choosing a single poverty line without checking dominance or other lines.
- Ignoring the top of the distribution, which moves Theil and GE(2) much more than the Gini.
- Testing Lorenz curves decile by decile without adjusting for multiple comparisons.
- Comparing groups with different poverty lines without saying so.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the welfare measure right? | Stages 1 and 6. |
| Do the results depend on the poverty line? | Stages 5 and 6. |
| Do a few rich households drive the indices? | Stage 6. |
| Within or between groups? | Stage 7. |
| Is the urban-rural ranking robust? | Stage 5. |

**References.** Atkinson, A. B. (1970), "On the Measurement of Inequality," *Journal of Economic Theory* 2(3), 244-263. Shorrocks, A. F. (1980), "The Class of Additively Decomposable Inequality Measures," *Econometrica* 48(3), 613-625. Foster, J., Greer, J. and Thorbecke, E. (1984), "A Class of Decomposable Poverty Measures," *Econometrica* 52(3), 761-766. Atkinson, A. B. (1987), "On the Measurement of Poverty," *Econometrica* 55(4), 749-764. Foster, J. E. and Shorrocks, A. F. (1988), "Poverty Orderings," *Econometrica* 56(1), 173-177. Bishop, J. A., Formby, J. P. and Thistle, P. D. (1992), "Convergence of the South and Non-South Income Distributions, 1969-1979," *American Economic Review* 82(1), 262-272. Cowell, F. A. (2011), *Measuring Inequality*, 3rd ed., Oxford University Press. Zeileis, A., ineq: Measuring Inequality, Concentration, and Poverty, R package (data set Ilocos, source of the data).
