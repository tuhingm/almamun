title: Difference-in-Discontinuities Workflow (Two Jumps, Density and Covariate Checks, Placebo Cutoffs)
short: Difference in discontinuities
when: A policy changed what happens at a threshold, but other things also change at that threshold, so a regression discontinuity after the change alone would mix the two
data: Unemployment spells of Austrian job seekers by age at entry, before and after the Regional Extended Benefit Program raised benefit duration for those aged 50 and over (Lalive 2008, via the R package RDHonest); 29,371 spells
tools: Python · OES engine · NumPy
oes: diff_disc
lead: Use this workflow when you observe the same cutoff before and after a policy reform. The jump at the cutoff before the reform measures everything else that changes there, so the difference between the two jumps isolates the reform (Grembi, Nannicini and Troiano 2016). The workflow checks for sorting at the cutoff in both periods and for changes in composition, picks a common bandwidth, estimates both jumps and their difference in one regression, runs placebo cutoffs, and checks bandwidth, kernel, polynomial, a donut and clustering.
---

With running variable \(x\) centred at the cutoff, \(D = 1(x\ge 0)\) and period indicator \(P\), the local linear model
\[
y = \alpha + \tau D + \beta_1 x + \beta_2 D x + P\,(\alpha' + \tau' D + \beta_1' x + \beta_2' D x) + e
\]
is fitted with kernel weights within the bandwidth. \(\tau\) is the jump before the reform, \(\tau+\tau'\) the jump after, and \(\tau'\) the difference in discontinuities. The bandwidth is the average of the Imbens and Kalyanaraman (2012) bandwidths in the two periods.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Running variable, cutoff, period indicator</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; did the reform change the jump?</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Density on each side in each period; covariate jumps</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; sorting and composition change: read with care</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Pre-period jump; common bandwidth; polynomial and kernel</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Jump before, jump after, difference</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Placebo cutoffs on each side</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Bandwidth, kernel, polynomial, donut, clustering, log outcome</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Subgroups; effect relative to the mean</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `age` | Age at the start of the unemployment spell (years, monthly precision) |
| `after` | Spell starts after the benefit extension was introduced (1 = yes) |
| `female` | Woman (1 = yes) |
| `duration` | Unemployment duration, weeks |

Download the example data, [rebp_austria.csv](examples/rebp_austria.csv), and the replication script, [diff_disc_replication.py](examples/diff_disc_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("rebp_austria.csv").read()
spec = dict(y="duration", running="age", post="after", cutoff=50, x=["female"])
r = oes.run("diff_disc", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

There are 13,978 spells before the reform and 15,393 after. Age is recorded by month (96 distinct values), so the running variable is discrete. The common bandwidth is 2.68 years, the mean of the period bandwidths 3.73 and 1.63.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

There is sorting at age 50 in both periods, and much more after the reform: 510 spells start in the three months just below 50 against 1,228 in the three months above. Job seekers time their entry into unemployment to qualify for the longer benefit, and the share of women just above the cutoff rises by 19 points more after the reform. Both facts threaten the design and are taken up below.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Before the reform the jump at 50 is 3.3 weeks (s.e. 1.7), not significant at 5%; the tree still uses the difference so that anything else at age 50 is netted out.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "duration around the cutoff", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

After the reform the jump is 70.9 weeks (s.e. 2.9); the difference in discontinuities is 67.6 weeks (s.e. 3.4). Extending benefits to 209 weeks for those aged 50 and over lengthened their spells enormously.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

None of the four placebo cutoffs, 1.3 or 2.7 years either side of 50, shows a difference in discontinuities (p from 0.15 to 0.87).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The estimate ranges from 54.6 weeks with a donut that drops about 1.6 months either side of the cutoff to 76.6 with a local quadratic; halving and doubling the bandwidth gives 75.9 and 60.8. Clustering by value of the running variable doubles the standard error to 6.8, still far from zero. In logs the effect is 1.43.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The effect is concentrated among women: 118 weeks for women against 9.7 weeks for men, which matches the composition change in Stage 2. The overall effect is four times the mean duration just below the cutoff (16.6 weeks).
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

The benefit extension raised unemployment duration at age 50 by about 68 weeks relative to the pre-reform discontinuity (s.e. 3.4). The effect survives the bandwidth, kernel, polynomial and donut checks but is concentrated among women, and job seekers sorted across the age cutoff after the reform, so part of the jump reflects who became unemployed when.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Local linear regression is deterministic, so the results reproduce exactly. The bandwidth formula follows Imbens and Kalyanaraman (2012, section 4.2).
</div>

## Common mistakes

- Using a regression discontinuity after the reform alone when other policies change at the same threshold.
- Ignoring sorting at the cutoff, especially when the reform itself creates an incentive to sort.
- Using different bandwidths before and after, so the two jumps compare different people.
- Treating a discrete running variable as continuous without a donut or clustering check.
- Reporting the pooled effect without the subgroups that drive it.
- Reading placebo cutoffs that overlap the true cutoff's window.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is there sorting? | Stage 2 and the Stage 6 donut. |
| Why the difference rather than a simple RD? | Stage 3. |
| Is it the bandwidth? | Stage 6. |
| Placebo cutoffs? | Stage 5. |
| Who drives the effect? | Stage 7. |
| Is the running variable discrete? | Stage 1 and Stage 6 clustering. |

**References.** Grembi, V., Nannicini, T. and Troiano, U. (2016), "Do Fiscal Rules Matter?" *American Economic Journal: Applied Economics* 8(3), 1-30. Lalive, R. (2008), "How Do Extended Benefits Affect Unemployment Duration? A Regression Discontinuity Approach," *Journal of Econometrics* 142(2), 785-806. Imbens, G. W. and Kalyanaraman, K. (2012), "Optimal Bandwidth Choice for the Regression Discontinuity Estimator," *Review of Economic Studies* 79(3), 933-959. McCrary, J. (2008), "Manipulation of the Running Variable in the Regression Discontinuity Design: A Density Test," *Journal of Econometrics* 142(2), 698-714. Kolesar, M. and Rothe, C. (2018), "Inference in Regression Discontinuity Designs with a Discrete Running Variable," *American Economic Review* 108(8), 2277-2304. Kolesar, M., RDHonest: Honest Inference in Regression Discontinuity Designs, R package (data set rebp, source of the data).
