title: Convergence Clubs Workflow (Phillips-Sul log t Test, Clustering and Merging)
short: Convergence clubs
when: You want to know whether countries or regions converge to a common income path and, if they do not, which groups converge among themselves
data: Real GDP per capita for 152 countries, 1970-2003 (Penn World Table data used by Phillips and Sul 2009, via the R package ConvergenceClubs); 5,168 country-years
tools: Python · OES engine · statsmodels
oes: clubs
lead: Use this workflow when beta and sigma convergence give an incomplete picture. The Phillips-Sul log t test asks whether units converge to one path in relative terms, allowing transitional heterogeneity; when it rejects, their clustering algorithm finds the clubs that do converge. The workflow filters the series, tests overall convergence alongside beta and sigma convergence, forms and merges clubs, tests whether adjacent clubs are distinct, checks the classification against the filter, the trimming and the sieve threshold, and profiles the clubs.
---

Write \(\log y_{it} = \delta_{it}\,\mu_t\) and define the relative transition path \(h_{it} = \log y_{it} / N^{-1}\sum_j \log y_{jt}\) and \(H_t = N^{-1}\sum_i (h_{it}-1)^2\). Phillips and Sul (2007) show that convergence (\(\delta_{it}\to\delta\)) implies \(H_t\to 0\), and test it with
\[
\log\frac{H_1}{H_t} - 2\log(\log t) = a + b\,\log t + u_t, \qquad t = [rT],\dots,T,
\]
rejecting convergence when the HAC t statistic of \(b\) is below -1.65.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Balanced panel; log and HP trend</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; one path or clubs?</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">log t for all units; sigma and beta convergence</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; convergence rejected: cluster</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Ordering, core group, sieve threshold c*, merging</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Clubs with their log t regressions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Merge tests between adjacent clubs</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Filter lambda, trimming, c*, ordering: adjusted Rand index</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Transition paths and club profiles</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `country` | Country |
| `year` | Year, 1970-2003 |
| `gdp_pc` | Real GDP per capita (PPP), as in the ConvergenceClubs data |

Download the example data, [gdp_pc_152.csv](examples/gdp_pc_152.csv), and the replication script, [clubs_replication.py](examples/clubs_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("gdp_pc_152.csv").read()
spec = dict(y="gdp_pc", unit="country", time="year", log="yes", hp_lambda=400, trim=0.3333, cstar=0)
r = oes.run("clubs", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel has 152 countries over 34 years. Log income is smoothed with a Hodrick-Prescott filter (lambda = 400 for annual data), and the log t regression drops the first third of the sample.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Overall convergence is rejected decisively (t = -162.5, b = -0.875). Dispersion of log income rises over time (slope 0.0053 a year) and there is no beta convergence (slope -0.0004, p = 0.80): the world as a whole diverges.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The algorithm finds 7 initial clubs and 4 divergent countries; two merges pass the log t test, leaving 5 clubs.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Club 1 holds 73 countries led by Luxembourg, the United States and Norway; clubs 2 to 5 hold 24, 25, 17 and 9 countries, the last made of the poorest African economies and Afghanistan. Rwanda, Somalia, the Democratic Republic of the Congo and Liberia diverge from everyone. All club t statistics are positive, and b is below 2 everywhere, so clubs converge in growth rates rather than levels.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The merges join initial clubs 2 and 3 and then the result with club 4 (t = 6.87 and 3.44); every remaining pair of adjacent clubs is distinct (t from -2.74 to -30.89).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The classification is fairly stable: lambda = 100 gives an adjusted Rand index of 0.949, lambda = 1600 0.792, a liberal sieve 0.855. Trimming 20% instead of a third and ordering by the mean of the last third change it more (0.596 and 0.628), mainly by splitting or merging the middle clubs.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Relative transition paths", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Average growth falls monotonically across clubs, from 2.57% a year in club 1 to -1.26% in club 5, and the relative transition paths fan out: club 1 ends 12.7% above the cross-section mean of log income, club 5 23.4% below.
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

Income per capita in 152 countries does not converge to a single path between 1970 and 2003 (log t = -162.5). The Phillips-Sul algorithm finds five convergence clubs and four divergent countries; clubs are ordered by income and growth, and the classification survives most changes to the filter and the sieve.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The algorithm is deterministic, so the clubs reproduce exactly. The same 152-country data and settings are the standard example of the ConvergenceClubs package (Sichera and Pizzuto 2019), which lets you compare club memberships.
</div>

## Common mistakes

- Running the log t test on raw, unfiltered series, so business cycles drive the transition paths.
- Treating beta convergence as evidence for or against club convergence.
- Reporting the initial clubs without the merge tests.
- Ignoring the sensitivity to the trimming fraction in short panels.
- Interpreting clubs as causal regimes rather than statistical groupings.
- Forgetting that b < 2 means convergence in growth rates, not in levels.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is there overall convergence? | Stage 2. |
| How were the clubs formed? | Stage 3. |
| Are the clubs distinct? | Stage 5. |
| Is the classification robust? | Stage 6. |
| What characterises each club? | Stage 7. |
| Which countries diverge? | Stage 4. |

**References.** Phillips, P. C. B. and Sul, D. (2007), "Transition Modeling and Econometric Convergence Tests," *Econometrica* 75(6), 1771-1855. Phillips, P. C. B. and Sul, D. (2009), "Economic Transition and Growth," *Journal of Applied Econometrics* 24(7), 1153-1185. Andrews, D. W. K. (1991), "Heteroskedasticity and Autocorrelation Consistent Covariance Matrix Estimation," *Econometrica* 59(3), 817-858. Sichera, R. and Pizzuto, P. (2019), "ConvergenceClubs: A Package for Performing the Phillips and Sul's Club Convergence Clustering Procedure," *R Journal* 11(2), 142-151 (source of the data). Hubert, L. and Arabie, P. (1985), "Comparing Partitions," *Journal of Classification* 2(1), 193-218.
