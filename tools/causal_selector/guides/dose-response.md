title: Dose-Response with the Generalized Propensity Score Workflow (Hirano-Imbens, Stabilised IPW, Subclassification)
short: Dose-response (GPS)
when: The treatment is a continuous dose rather than a yes/no, the dose depends on observed characteristics, and you want the whole dose-response curve rather than one coefficient
data: 9,708 ever-smokers in the 1987 US National Medical Expenditure Survey: lifetime pack-years, medical spending and background characteristics (Imai and van Dyk 2004; the nmes_data of the R package causaldrf)
tools: Python · OES engine · numpy
oes: dose_gps
lead: Use this workflow when the treatment is a dose: years of smoking, hours of training, the size of a grant. It models the dose given the covariates, computes the generalized propensity score (GPS), checks balance by blocking and by weighted correlations, estimates the dose-response curve with the Hirano-Imbens GPS regression, a stabilised inverse-probability-weighted marginal structural model, subclassification and OLS, and treats disagreement between them as a finding.
---

With a continuous treatment \(T\), weak unconfoundedness says \(Y(t) \perp T \mid X\) for each \(t\). Hirano and Imbens (2004) model \(T \mid X \sim N(X'\gamma, \sigma^2)\) and define the GPS \(R = \phi((T - X'\gamma)/\sigma)/\sigma\). Conditional on \(R\) the dose is independent of \(X\), so \(E[Y(t)] = E_X\{E[Y \mid T=t, R=r(t,X)]\}\), estimated by regressing \(Y\) on a flexible function of \(T\) and \(R\) and averaging over the sample at each \(t\). A marginal structural model instead weights each unit by \(f(T)/f(T\mid X)\) (Robins, Hernán and Brumback 2000).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Continuous dose; confounders; scale of dose and outcome</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the whole curve E[Y(t)]</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Normality of the dose model; R2; balance raw and after weighting; weights</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; approximate normality, partial balance</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">GPS regression, IPW, subclassification</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; report every estimator when balance is incomplete</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Effects 25th to 75th percentile; slopes; curve</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">GPS terms in the outcome model; quadratic against cubic; largest weight</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Cubic, capped weights, trimmed doses, levels</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Curve with band; marginal effect</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `medical_exp` | Total medical expenditure in 1987 (dollars) |
| `packyears` | Lifetime pack-years of smoking |
| `age`, `age_start` | Age at the survey, age at which smoking started |
| `male`, `race`, `marital`, `region` | Sex, race, marital status, census region |
| `educ`, `poverty`, `beltuse` | Education category, poverty status, seat-belt use |
| `weight` | Survey weight (not used in the example) |

Download the example data, [nmes_smoking.csv](examples/nmes_smoking.csv), and the replication script, [dose_gps_replication.py](examples/dose_gps_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("nmes_smoking.csv").read()
spec = dict(y="medical_exp", treatment="packyears", x=["age", "age_start", "male"],
            categorical=["race", "beltuse", "educ", "marital", "region", "poverty"], transform_y="log", transform_t="log", boot=100)
r = oes.run("dose_gps", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The dose is log pack-years and the outcome log medical spending, so 1,445 smokers with no spending drop out and 8,263 remain. Stage 6 repeats the analysis in levels with the zeros kept.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The dose model explains 32% of the variance of log pack-years, so doses are far from random: the largest raw correlation of a covariate with the dose is 0.46. The residuals are not normal (skewness -1.36), so the normal GPS is an approximation. Stabilised weights cut the largest weighted correlation to 0.05, but blocking on the GPS leaves 16 of 63 covariate-by-tercile cells above |t| = 1.96 (31 before), and the weights keep only 39% of the effective sample.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Balance is incomplete and the weights are extreme, so the tree does not crown a single estimator: it reports the GPS regression, IPW, subclassification and OLS, and reads their range as the answer.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Moving from the 25th to the 75th percentile of pack-years (log values 1.95 and 3.56) raises log spending by 0.50 with the GPS regression (s.e. 0.03), 0.08 with IPW (s.e. 0.05) and 0.11 with OLS (s.e. 0.04). Subclassification on the propensity index gives a slope of 0.045 per log pack-year, close to OLS. The GPS curve is U-shaped, falling to 6.17 at the 25th percentile and rising to 6.96 at the 95th.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The GPS terms matter in the outcome model (Wald 70.6, p < 0.001), so the GPS regression differs from OLS by construction. The quadratic and cubic GPS curves differ by up to 0.15, and the largest raw weight is about 15,000 before capping, which explains why IPW is noisy.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The GPS effect stays large with trimmed doses (0.51) but halves with the dose in levels (0.23) and shrinks with a cubic (0.42). IPW with weights capped at the 95th percentile gives 0.27. In levels with zeros kept, the GPS regression gives about 1,260 dollars.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Dose-response of", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The marginal effect at the median dose is 0.36 log points per log pack-year, -0.20 at the 10th percentile and 0.40 at the 90th. The chart shows where the estimators part: they agree at low doses and diverge above the median, where the GPS regression extrapolates from a quadratic in the score.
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

More smoking is associated with higher medical spending, but the size depends on how confounding is modelled: from the 25th to the 75th percentile of pack-years, log spending rises by 0.08 (IPW), 0.11 (OLS) or 0.50 (GPS regression). Because balance on the generalized propensity score is incomplete, we report the range rather than a single estimate.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap (100 draws, treatment model refitted) uses seed 2004. The file is the NMES extract of Imai and van Dyk (2004) shipped with causaldrf; survey weights are included but not used.
</div>

## Common mistakes

- Reporting one dose-response curve when estimators that use the same covariates disagree.
- Skipping the balance check because the GPS 'adjusts for everything'.
- Using raw inverse weights without stabilising or capping them.
- Reading the curve outside the range of observed doses.
- Dropping zero outcomes on a log scale without saying so.
- Treating a normal dose model as exact when the residuals are skewed.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the treatment model adequate? | Stages 2 and 6. |
| Does the GPS balance the covariates? | Stage 2. |
| Do the estimators agree? | Stages 4 and 7. |
| Are extreme weights driving IPW? | Stages 2, 5 and 6. |
| What happens to the zeros? | Stages 1 and 6. |

**References.** Hirano, K. and Imbens, G. W. (2004), "The Propensity Score with Continuous Treatments," in Gelman, A. and Meng, X.-L. (eds.), *Applied Bayesian Modeling and Causal Inference from Incomplete-Data Perspectives*, Wiley, 73-84. Imai, K. and van Dyk, D. A. (2004), "Causal Inference with General Treatment Regimes: Generalizing the Propensity Score," *Journal of the American Statistical Association* 99(467), 854-866. Robins, J. M., Hernán, M. A. and Brumback, B. (2000), "Marginal Structural Models and Causal Inference in Epidemiology," *Epidemiology* 11(5), 550-560. Zhu, Y., Coffman, D. L. and Ghosh, D. (2015), "A Boosting Algorithm for Estimating Generalized Propensity Scores with Continuous Treatments," *Journal of Causal Inference* 3(1), 25-40. Galagate, D., causaldrf: Estimating Causal Dose Response Functions, R package (data set nmes_data, source of the data).
