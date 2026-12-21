title: Augmented Synthetic Control with Staggered Adoption Workflow (Partial Pooling, Ridge Augmentation, Jackknife)
short: Augmented SCM
when: Many units adopt a policy at different dates, you have a pool of units that never adopt, parallel trends is doubtful, and you want unit-by-unit synthetic controls averaged into event-time effects
data: Women's suicide rates in 49 US states, 1964-1996, and the year each state adopted unilateral divorce (Stevenson and Wolfers 2006; the divorce data of the R package bacondecomp)
tools: Python · OES engine · numpy
oes: ascm
lead: Use this workflow when synthetic control is the natural method but there is more than one treated unit and adoption is staggered. It checks pre-trends in a two-way fixed-effects event study and whether treated paths lie inside the donors' range, fits partially pooled synthetic-control weights for every adopting unit (Ben-Michael, Feller and Rothstein 2022), removes the remaining imbalance with a ridge outcome model, reports event-time effects with jackknife standard errors and compares them with TWFE and a never-treated DiD.
---

For each adopting unit \(j\) with adoption time \(T_j\), synthetic-control weights \(\gamma_j\) on the never-treated units solve
\[
\min_{\gamma_j\in\Delta}\; \nu\,\Big\|\tfrac{1}{J}\textstyle\sum_j (\tilde Y_{j,\text{pre}} - \tilde Y_{0,\text{pre}}'\gamma_j)\Big\|^2 + (1-\nu)\,\tfrac{1}{J}\textstyle\sum_j \|\tilde Y_{j,\text{pre}} - \tilde Y_{0,\text{pre}}'\gamma_j\|^2 ,
\]
where tildes denote outcomes demeaned by each unit's pre-adoption mean and the first term balances the average path in event time. The augmented estimate subtracts the imbalance predicted by a ridge regression of post-adoption on pre-adoption outcomes among donors: \(\hat\tau_j(e) = \tilde Y_{j,T_j+e} - \gamma_j'\tilde Y_{0,T_j+e} - \hat\eta_e'(\tilde Y_{j,\text{pre}} - \tilde Y_{0,\text{pre}}'\gamma_j)\) (Ben-Michael, Feller and Rothstein 2021).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Staggered adoption; never-adopters as donors</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; effects by period since adoption</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">TWFE pre-trends; pre-periods by cohort; convex-hull check</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; no pre-trends, some paths outside the hull</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Pooling nu; ridge augmentation</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">TWFE, never-treated DiD, separate SCM, augmented pooled SCM</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Imbalance, effective donors, ridge penalty</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">nu = 0 and 1, no augmentation, cohorts, in-time placebo</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Event-time chart; pre-treatment fit; cohort effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `state` | State (two-letter code) |
| `year` | Year, 1964 to 1996 |
| `suicide_rate` | Women's suicide rate, as given in the Stevenson-Wolfers file (variable suicrt) |
| `adopt` | Year the state adopted unilateral divorce (0 = not by 1996) |
| `unilateral` | 1 from the adoption year on |
| `log_income` | Log personal income per head (not used in the example) |

Download the example data, [divorce_suicide.csv](examples/divorce_suicide.csv), and the replication script, [ascm_replication.py](examples/ascm_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("divorce_suicide.csv").read()
spec = dict(y="suicide_rate", unit="state", time="year", treatment="unilateral", horizon=10, nu="auto", augment="ridge")
r = oes.run("ascm", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

29 states adopted unilateral divorce between 1969 and 1985 and 20 had not by 1996; the two states treated before 1964 are dropped. The estimand is the average effect on women's suicide in the ten years after adoption.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The TWFE event study shows no joint pre-trend (p = 0.49). The 1969 adopters have only five pre-adoption years, the 1985 adopter 21. About 10% of treated pre-adoption values lie outside the donors' range after demeaning, so plain synthetic control cannot fit every unit and augmentation is needed.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Separate synthetic controls leave a unit-level imbalance of 0.115 but an average-path imbalance of only 0.018, so the rule of Ben-Michael, Feller and Rothstein sets nu = 0.159: mostly unit-level fit, with some weight on the average path. Ridge augmentation is switched on.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The augmented partially pooled estimate of the average effect over ten years is -0.072 (jackknife s.e. 0.039, interval -0.149 to 0.005). TWFE gives -0.013, the never-treated DiD -0.038 and separate synthetic controls without augmentation -0.048. By event time the effect grows from -0.015 in the adoption year to around -0.10 after seven years, with every yearly interval including zero.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Pooling barely changes the unit-level fit (0.115 in both cases) and lowers the average-path imbalance from 0.018 to 0.016. The median treated state draws on 3.7 effective donors and the largest single weight is 0.76. Leave-one-out cross-validation chooses a ridge penalty of 1.9.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The estimate ranges from -0.048 (no augmentation) to -0.081 (dropping the 1985 adopter); full pooling gives -0.055 and separate augmented fits -0.072. Moving every adoption three years earlier and looking only at the years before the real adoption gives 0.010, close to zero, so there is no sign of an effect before adoption.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Effect of unilateral", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The chart shows the three estimators agreeing in the first years and the synthetic-control estimate becoming more negative later. Cohort averages range from -0.29 (one 1977 adopter) to 0.17 (the single 1985 adopter), a reminder that single-state cohorts are noisy.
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

Using augmented synthetic controls for the 29 states that adopted unilateral divorce between 1969 and 1985, women's suicide rates fell by 0.072 on average in the following ten years (jackknife s.e. 0.039), a larger decline than two-way fixed effects suggest (-0.013). The estimate is negative across pooling choices, augmentation and cohort exclusions, and an in-time placebo shows no effect before adoption.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Nothing is random: weights come from a deterministic solver and the jackknife leaves out each of the 49 states in turn (seed 2022 only labels the run). The data are the Stevenson-Wolfers state panel distributed with bacondecomp, women only.
</div>

## Common mistakes

- Using treated-from-the-start units as donors or as treated units.
- Reporting TWFE with staggered adoption without a heterogeneity-robust comparison.
- Judging synthetic control by its average pre-treatment fit only; unit-level fit matters too.
- Choosing nu or the ridge penalty to get a preferred answer instead of by the stated rules.
- Reading late event times as precise when only a few cohorts reach them.
- Calling a single-state cohort effect an estimate of heterogeneity.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Do synthetic units track the treated units before adoption? | Stages 5 and 7. |
| Is the answer driven by pooling or augmentation? | Stage 6. |
| Why not TWFE? | Stage 4. |
| Any effect before adoption? | Stage 6 in-time placebo. |
| How many donors carry each fit? | Stage 5. |

**References.** Abadie, A., Diamond, A. and Hainmueller, J. (2010), "Synthetic Control Methods for Comparative Case Studies," *Journal of the American Statistical Association* 105(490), 493-505. Ben-Michael, E., Feller, A. and Rothstein, J. (2021), "The Augmented Synthetic Control Method," *Journal of the American Statistical Association* 116(536), 1789-1803. Ben-Michael, E., Feller, A. and Rothstein, J. (2022), "Synthetic Controls with Staggered Adoption," *Journal of the Royal Statistical Society B* 84(2), 351-381. Goodman-Bacon, A. (2021), "Difference-in-Differences with Variation in Treatment Timing," *Journal of Econometrics* 225(2), 254-277. Stevenson, B. and Wolfers, J. (2006), "Bargaining in the Shadow of the Law: Divorce Laws and Family Distress," *Quarterly Journal of Economics* 121(1), 267-288. Flack, E. and Jee, E., bacondecomp: Goodman-Bacon Decomposition, R package (data set divorce, source of the data).
