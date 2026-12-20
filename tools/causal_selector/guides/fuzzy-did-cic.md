title: Fuzzy DiD and Changes-in-Changes Workflow (Wald-DiD, Athey-Imbens CiC, Quantile Effects)
short: Fuzzy DiD and changes-in-changes
when: A policy changed the treatment of one group more than another, you want the effect per unit of treatment as well as the reduced-form DiD, and you doubt that a mean shift captures what happened to the whole distribution
data: Weeks on workers' compensation for injured workers in Kentucky before and after a 1980 rise in the benefit cap that affected only high earners (Meyer, Viscusi and Durbin 1995, via the R package wooldridge); 5,626 workers
tools: Python · OES engine · NumPy
oes: fuzzy_did
lead: Use this workflow for a two-group, two-period policy comparison with repeated cross-sections when the treatment intensity varies and the outcome distribution matters. It checks the composition of the groups, the first stage and the support of the outcome, estimates the DiD, the Wald-DiD (the outcome DiD divided by the treatment DiD) and the changes-in-changes model of Athey and Imbens, with quantile effects and bounds for discrete outcomes, and repeats the comparison in another state.
---

With groups \(G\in\{0,1\}\) and periods \(T\in\{0,1\}\), the Wald-DiD is
\[
W_{DID} = \frac{E[Y\mid 11]-E[Y\mid 10]-E[Y\mid 01]+E[Y\mid 00]}{E[D\mid 11]-E[D\mid 10]-E[D\mid 01]+E[D\mid 00]},
\]
which de Chaisemartin and D'Haultfoeuille (2018) show identifies a causal effect when the treatment effect is stable over time. Changes-in-changes assumes \(Y(0) = h(U, T)\), monotone in \(U\), with the distribution of \(U\) stable within groups, and builds the counterfactual for the treated as \(F^{-1}_{Y,01}(F_{Y,00}(Y_{10}))\) (Athey and Imbens 2006).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Two groups, two periods, treatment intensity, covariates</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; mean and distributional effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">First stage; composition; support; pre-period distributions</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; fuzzy, doubtful additivity: Wald-DiD and CiC</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Sharp or fuzzy; additive or not; discrete outcome</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">DiD, CiC, Wald-DiD, CiC bounds; quantile effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Joint composition test; DiD against CiC; bootstrap against analytical s.e.</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Covariates; top outcomes; another state</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Cell means and the CiC counterfactual</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `durat`, `ldurat` | Weeks on workers' compensation and its log |
| `afchnge` | Injury after the benefit change (1 = yes) |
| `highearn` | High earner, affected by the higher cap (1 = yes) |
| `ky`, `mi` | Kentucky or Michigan |
| `benefit`, `log_benefit` | Weekly benefit and its log |
| `male`, `married`, `age`, `hosp`, `manuf`, `construc` | Worker and injury characteristics |

Download the example data, [injury_benefits.csv](examples/injury_benefits.csv), and the replication script, [fuzzy_did_replication.py](examples/fuzzy_did_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("injury_benefits.csv").read()
spec = dict(y="ldurat", group="highearn", post="afchnge", treatment="log_benefit",
            x=["male", "married", "age", "hosp", "manuf", "construc"], subset_col="ky", subset_val=1, boot=300)
r = oes.run("fuzzy_did", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The Kentucky sample has 5,626 workers, from 1,161 to 1,705 per cell. The cap rise raised benefits for high earners only, so the log benefit changed more in the treated group: the design is fuzzy. Weeks are whole numbers, so the outcome is discrete.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The first stage is strong: the log benefit rose by 0.47 more for high earners (F = 924). The groups kept their composition in five of six characteristics; the share of construction workers fell by 5 points (p = 0.006). Treated outcomes sit inside the control support, and the two groups' pre-period distributions differ (KS p = 0.018), so an additive shift may not describe the change.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree reports the Wald-DiD because the treatment is an intensity, and changes-in-changes next to the DiD because the groups differ in shape, with bounds because the outcome is discrete.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Quantile effects on ldurat", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The DiD is 0.191 (s.e. 0.069): high earners' spells grew about 19% more after the cap rise, the textbook estimate of Wooldridge (Example 13.4). Per unit of log benefit the Wald-DiD is 0.404 (s.e. 0.144), an elasticity of duration with respect to benefits of about 0.4. The CiC mean effect is smaller, 0.137 (s.e. 0.131), and the discrete-outcome bounds run from 0.137 to 0.584. Quantile effects are zero in the lower quarter of the distribution (short spells of a week or two) and 0.11 to 0.22 above the median.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Taken together the covariates shift (p = 0.038), driven by the construction share, and the DiD and CiC point estimates are within two bootstrap standard errors of each other; bootstrap and analytical standard errors agree.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Adjusting for the covariates gives 0.183 (s.e. 0.064) on the 5,347 complete cases, dropping the top 1% of durations gives 0.230, and the same comparison in Michigan gives 0.192 with a much larger standard error (0.158).
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The CiC counterfactual for treated workers after the change has a mean log duration of 1.444, against 1.580 observed, and a median of 1.386 against 1.609 observed: the change lengthened typical and long spells, not the shortest ones.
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

Raising the benefit cap lengthened high earners' time on workers' compensation by about 19% (DiD 0.191, s.e. 0.069), which implies an elasticity of duration with respect to benefits of about 0.40. Changes-in-changes gives a smaller mean effect, with no change in the shortest spells, and covariate adjustment and a second state give similar DiD estimates.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap resamples within cells with seed 2006. The DiD matches the published textbook estimate (0.191, s.e. 0.069).
</div>

## Common mistakes

- Dividing by a weak treatment DiD; check the first stage first.
- Reading the Wald-DiD as causal without the stable-effect assumption.
- Using quantile DiD as if it were invariant to rescaling the outcome; CiC is.
- Applying the continuous CiC formula to a discrete outcome without reporting the bounds.
- Dropping incomplete covariates from the main sample and changing the estimand silently.
- Ignoring composition changes between the groups.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the composition stable? | Stages 2 and 5. |
| How strong is the first stage? | Stage 2. |
| Why CiC as well as DiD? | Stage 2 pre-period KS test. |
| Is the effect the same across the distribution? | Stage 4 quantile effects. |
| Does it hold elsewhere? | Stage 6 other state. |
| How is a discrete outcome handled? | Stage 4 bounds. |

**References.** Athey, S. and Imbens, G. W. (2006), "Identification and Inference in Nonlinear Difference-in-Differences Models," *Econometrica* 74(2), 431-497. de Chaisemartin, C. and D'Haultfoeuille, X. (2018), "Fuzzy Differences-in-Differences," *Review of Economic Studies* 85(2), 999-1028. Meyer, B. D., Viscusi, W. K. and Durbin, D. L. (1995), "Workers' Compensation and Injury Duration: Evidence from a Natural Experiment," *American Economic Review* 85(3), 322-340. Wooldridge, J. M. (2020), *Introductory Econometrics: A Modern Approach*, 7th ed., Cengage, Example 13.4. Shea, J., wooldridge: 115 Data Sets from "Introductory Econometrics", R package (data set injury, source of the data).
