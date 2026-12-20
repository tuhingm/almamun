title: DiD with a Non-Binary Treatment Workflow (de Chaisemartin-D'Haultfoeuille DID(l), Two-Way FE Weights)
short: DiD with a non-binary treatment
when: Your treatment takes several values or changes more than once, units are treated at different times, and you suspect two-way fixed effects mixes good and bad comparisons
data: US county panel, 1994-2005: growth of mortgage loan volumes and house prices, and the state index of interstate branching deregulation, 0 to 3 in the sample (Favara and Imbs 2015, as distributed with the R package DIDmultiplegtDYN, MIT licence); 1,157 county-years for 99 counties
tools: Python · OES engine · NumPy
oes: cdid
lead: Use this workflow when a policy is a dial, not a switch: the treatment is discrete or continuous, it changes at different times in different places, and it may change again. Two-way fixed effects then compares newly treated units with already treated ones and can put negative weights on some effects. The workflow measures those weights, estimates the dynamic effects of de Chaisemartin and D'Haultfoeuille, which compare each unit after its first treatment change with units that share its baseline treatment and have not changed yet, normalises them per unit of treatment, tests placebos, and repeats the analysis for a second outcome.
---

For a unit \(g\) whose treatment first changes at \(F_g\), the effect \(l\) periods later is estimated by
\[
\text{DID}_{g,l} = \big(Y_{g,F_g-1+l} - Y_{g,F_g-1}\big) - \frac{1}{|\mathcal{C}_{g,l}|}\sum_{g' \in \mathcal{C}_{g,l}}\big(Y_{g',F_g-1+l} - Y_{g',F_g-1}\big),
\]
where \(\mathcal{C}_{g,l}\) holds units with the same baseline treatment \(D_{g',1} = D_{g,1}\) whose treatment has not changed by \(F_g-1+l\). \(\text{DID}_l\) averages \(\text{DID}_{g,l}\) across switchers (signed by the direction of the change); dividing by the average cumulative change in treatment gives the normalised effect, and the average total effect per unit of treatment divides the sum of the effects by the sum of the treatment changes they reflect (de Chaisemartin and D'Haultfoeuille 2024).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">County panel; non-binary, staggered treatment; weights; clusters</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; heterogeneity-robust effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Negative weights in two-way FE; switchers and never-switchers</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; negative weights: avoid two-way FE</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Binary or not; number of effects; placebos</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">DID(l), normalised effects, two-way FE, average total effect</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Joint placebo test; equality of effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Unweighted; without the largest weights; single change; fewer effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Comparison with two-way FE; second outcome</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `county`, `state`, `year` | County and state FIPS codes, year |
| `loan_growth` | Growth of the volume of mortgage loans (log difference) |
| `hpi_growth` | Growth of the house price index (log difference) |
| `deregulation` | Index of interstate branching deregulation in the state |
| `weight` | County weight supplied with the data |

Download the example data, [bank_deregulation.csv](examples/bank_deregulation.csv), and the replication script, [cdid_replication.py](examples/cdid_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("bank_deregulation.csv").read()
spec = dict(y="loan_growth", treatment="deregulation", unit="county", time="year", weight="weight", cluster="state",
            outcome2="hpi_growth", effects=5, placebos=3, boot=200)
r = oes.run("cdid", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel follows 99 counties over 12 years. The deregulation index takes four values (0 to 3) and changes at different times in different states, so it is neither binary nor absorbing. Inference bootstraps states, because the treatment varies at the state level.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Two-way fixed effects would put negative weight on 174 of the 642 treated county-years (27.1%), with the negative weights summing to -0.181. 71 counties change treatment and 28 never do, so clean controls exist.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree picks the heterogeneity-robust DID(l) with normalised effects, five dynamic effects (67 switchers contribute to each) and three placebos.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Event study of loan_growth", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The effects on loan growth rise from -0.010 in the year of the first change to 0.20 four years later, all with standard errors near 0.2. Per unit of deregulation the normalised effects grow to about 0.03. Two-way fixed effects gives -0.016 (s.e. 0.081), while the average total effect per unit of treatment is 0.070 (s.e. 0.135): the two even differ in sign, though neither is significant.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The placebos fail jointly (p = 0.014): counties that deregulated were already on different loan-growth paths before their first change, which weakens the causal reading. Equal effects across horizons are not rejected (p = 0.052).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Without weights the average effect falls to 0.014, and keeping only counties with a single treatment change gives 0.032; dropping the 5% largest-weight counties leaves it at 0.074. The early effects change sign across variants.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

For house-price growth the heterogeneity-robust effect per unit of deregulation is 0.007, against 0.016 from two-way fixed effects. In this 99-county sample the evidence for an effect of deregulation on loan growth is weak once the comparisons are restricted to clean ones.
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

With 27% of treated observations negatively weighted, two-way fixed effects is not a reliable summary of the effect of branching deregulation in this sample. The heterogeneity-robust estimate is positive but imprecise (0.070 per unit of the index, s.e. 0.135), and the placebo test shows pre-existing differences between switchers and controls.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap over states uses seed 2020. The example file is the 99-county extract that ships with the DIDmultiplegtDYN package, not the full Favara-Imbs sample, so the magnitudes differ from the paper's.
</div>

## Common mistakes

- Reporting two-way fixed effects with a staggered, non-binary treatment without its weights.
- Comparing switchers with units at a different baseline treatment level.
- Reading normalised effects as effects of the current treatment only; they cumulate past changes.
- Ignoring failed placebos because the post-treatment effects look significant.
- Clustering below the level at which the treatment varies.
- Using effects at long horizons that rest on few switchers.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why not two-way FE? | Stage 2 negative weights and Stage 7 comparison. |
| Who are the controls? | Stages 1 and 4. |
| Are pre-trends parallel? | Stage 5 placebo test. |
| How should the effect be scaled? | Stage 4 normalised effects and the average total effect. |
| Is a large unit driving it? | Stage 6. |
| Does it carry over to another outcome? | Stage 7. |

**References.** de Chaisemartin, C. and D'Haultfoeuille, X. (2020), "Two-Way Fixed Effects Estimators with Heterogeneous Treatment Effects," *American Economic Review* 110(9), 2964-2996. de Chaisemartin, C. and D'Haultfoeuille, X. (2024), "Difference-in-Differences Estimators of Intertemporal Treatment Effects," *Review of Economics and Statistics*, forthcoming (doi:10.1162/rest_a_01414). Favara, G. and Imbs, J. (2015), "Credit Supply and the Price of Housing," *American Economic Review* 105(3), 958-992. Patron, A. M., Trelles, A., de Chaisemartin, C. et al., DIDmultiplegtDYN, R package version 2.4.1 (MIT licence; data set favara_imbs, source of the example data).
