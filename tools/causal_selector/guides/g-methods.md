title: G-Methods Workflow (IP-Weighted Marginal Structural Model, G-Formula, G-Estimation, AIPW)
short: G-methods
when: You want the average causal effect of a treatment from observational data, adjusting for measured confounders and missing outcomes, and want to see whether the answer depends on which part of the problem you model
data: NHEFS, the National Health and Nutrition Examination Survey I Epidemiologic Follow-up Study: weight change from 1971 to 1982 and quitting smoking for 1,629 smokers (Hernan and Robins, Causal Inference: What If, via the R package causaldata, MIT licence)
tools: Python · OES engine · statsmodels
oes: gmethods
lead: Use this workflow for a point treatment with measured confounding. Robins' g-methods estimate the same average effect three ways: by weighting the data so that treatment is independent of the confounders (IP weighting of a marginal structural model), by modelling the outcome and standardising (the g-formula), and by finding the effect that makes treatment unrelated to the treatment-free outcome (g-estimation). The workflow checks balance, overlap and censoring, estimates all three with a doubly robust estimator and bootstrap intervals, checks the weights and the balance they achieve, and explores effect modification.
---

With treatment \(A\), confounders \(L\) and censoring indicator \(C\), the stabilised weights are
\[
SW = \frac{f(A)}{f(A\mid L)} \times \frac{\Pr(C=0\mid A)}{\Pr(C=0\mid A, L)},
\]
and the weighted regression of \(Y\) on \(A\) among the uncensored estimates the marginal structural model \(E[Y^a] = \beta_0 + \beta_1 a\). The g-formula averages \(E[Y\mid A=a, L]\) over the distribution of \(L\). G-estimation solves \(\sum_i W_i^C\,(A_i - \hat p_i)(Y_i - \psi A_i) = 0\) for the structural nested mean model \(E[Y^a - Y^0 \mid A=a, L] = \psi a\).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Treatment, confounders, censoring, outcome</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; average causal effect</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Imbalance before weighting; overlap; censoring by treatment</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; confounding and censoring: weight</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Positivity; censoring weights; which models</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Unadjusted, regression, IPW, g-formula, g-estimation, AIPW</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Balance after weighting; weights; effective sample size</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Truncated weights; no censoring weights; no squares; trimmed propensity</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Effect modification; potential-outcome means</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `seqn` | Participant identifier |
| `qsmk` | Quit smoking between 1971 and 1982 (1 = yes) |
| `wt82_71` | Weight change 1971-1982, kg (missing for 63 participants) |
| `sex`, `race`, `age`, `education` | Demographics in 1971 (education in five categories) |
| `smokeintensity`, `smokeyrs` | Cigarettes per day and years of smoking in 1971 |
| `exercise`, `active` | Recreational exercise and daily activity, three categories each |
| `wt71` | Weight in 1971, kg |
| `censored` | Weight in 1982 missing (1 = yes) |

Download the example data, [nhefs.csv](examples/nhefs.csv), and the replication script, [gmethods_replication.py](examples/gmethods_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("nhefs.csv").read()
spec = dict(y="wt82_71", treatment="qsmk", x=["sex", "race", "age", "smokeintensity", "smokeyrs", "wt71"],
            squares=["age", "smokeintensity", "smokeyrs", "wt71"], categorical=["education", "exercise", "active"],
            censored="censored", interact=["smokeintensity"], modifier="sex", boot=200)
r = oes.run("gmethods", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Of 1,629 smokers, 1,566 have their 1982 weight; the other 63 are handled by censoring weights. The confounders are those of Hernan and Robins: sex, race, age, education, smoking intensity and years, exercise, activity and baseline weight, with squares of the continuous ones.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Quitters are older (standardised mean difference 0.31 for age), so adjustment matters. Overlap is good (99.4% of propensity scores lie in the common range) and quitters are 2.7 points more likely to be censored (p = 0.031), so censoring weights matter too.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

All checks point to the same plan: adjust for confounding with stabilised weights, add censoring weights, and compare the treatment-model, outcome-model and doubly robust estimators.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The unadjusted difference is 2.54 kg. All adjusted estimates are close: IPW 3.50 kg (95% interval 2.60 to 4.48), the g-formula 3.52, g-estimation 3.44 and AIPW 3.46. Hernan and Robins report about 3.5 kg for standardisation and 3.4 kg for g-estimation in chapters 13 and 14 of their book.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

After weighting every standardised difference is below 0.06, the stabilised weights average 0.996 with a maximum of 4.09, and the effective sample size is 1,450 of 1,566.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Truncating the weights at the 1st and 99th percentiles gives 3.49; IPW on the uncensored units without censoring weights gives 3.44, the chapter 12 estimate of Hernan and Robins (3.4 kg, 95% CI 2.4 to 4.5); dropping the squared terms lowers all three g-methods to about 3.4.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Estimates by method", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The effect is similar for men and women (IPW 3.59 and 3.40). Had everyone quit, average weight gain would have been 5.18 kg; had no one quit, 1.66 kg.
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

Quitting smoking increased weight gain over 11 years by about 3.5 kg (IPW 3.50, 95% interval 2.60 to 4.48), against an unadjusted difference of 2.54 kg. The IP-weighted, g-formula, g-estimation and doubly robust estimates agree within 0.1 kg, and the weights balance every confounder.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap re-estimates every model in each of 200 draws with seed 2020. The stabilised-weight estimate without censoring weights reproduces the chapter 12 result of Hernan and Robins.
</div>

## Common mistakes

- Using unstabilised weights that create a few huge weights.
- Dropping censored units without censoring weights when censoring depends on treatment.
- Checking balance only before weighting.
- Bootstrapping the effect but not the weights.
- Treating agreement across methods as protection against unmeasured confounding.
- Adjusting for variables affected by the treatment.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is there enough overlap? | Stage 2. |
| Do the weights balance the confounders? | Stage 5. |
| Does the answer depend on the model? | Stages 4 and 6. |
| How are missing outcomes handled? | Stages 2 and 6. |
| Are the weights well behaved? | Stage 5. |
| Is the effect the same for everyone? | Stage 7. |

**References.** Robins, J. M. (1986), "A New Approach to Causal Inference in Mortality Studies with a Sustained Exposure Period," *Mathematical Modelling* 7(9-12), 1393-1512. Robins, J. M., Hernan, M. A. and Brumback, B. (2000), "Marginal Structural Models and Causal Inference in Epidemiology," *Epidemiology* 11(5), 550-560. Hernan, M. A. and Robins, J. M. (2020), *Causal Inference: What If*, Chapman and Hall/CRC, chapters 12-14. Bang, H. and Robins, J. M. (2005), "Doubly Robust Estimation in Missing Data and Causal Inference Models," *Biometrics* 61(4), 962-973. Huntington-Klein, N. and Barrett, M., causaldata: Example Data Sets for Causal Inference Textbooks, R package (data set nhefs, source of the data).
