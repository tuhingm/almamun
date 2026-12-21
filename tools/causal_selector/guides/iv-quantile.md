title: IV Quantile Regression Workflow (Chernozhukov-Hansen Inverse Quantile Regression and Complier Quantile Effects)
short: IV quantile regression
when: The treatment is endogenous, you have an instrument, and you want to know whether the effect differs across the distribution of the outcome, not only on average
data: 401(k) eligibility, participation and net financial assets of 9,915 US households in the 1991 Survey of Income and Program Participation (Chernozhukov and Hansen 2004; the pension data of the R package hdm)
tools: Python · OES engine · numpy
oes: ivqr
lead: Use this workflow when a mean effect hides who gains. It checks the instrument and the pattern of non-compliance, estimates exogenous quantile regressions, instrumental-variable quantile regressions by inverse quantile regression with weak-instrument-robust confidence sets (Chernozhukov and Hansen 2006), and unconditional quantile effects for compliers that do not need rank similarity, then checks the shape of the IVQR objective and the sensitivity to trimming and controls.
---

The structural quantile model is \(Y = D\alpha(U) + X'\beta(U)\) with \(U \sim U(0,1)\) and \(U \perp Z \mid X\). Under rank similarity, \(\Pr(Y \le D\alpha(\tau) + X'\beta(\tau) \mid Z, X) = \tau\), so at the true \(\alpha(\tau)\) the instrument has no explanatory power in the \(\tau\)-quantile regression of \(Y - D\alpha\) on \((Z, X)\). Inverse quantile regression searches over \(\alpha\) for the value at which the coefficient on \(Z\) is zero; the set of \(\alpha\) at which a Wald test of that coefficient does not reject is a confidence set that remains valid with weak instruments (Chernozhukov and Hansen 2005, 2006).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Binary treatment and instrument; controls; outcome scale</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; effects at several quantiles</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">First stage; non-compliance; relation to controls; skewness</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; strong, one-sided, conditional</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">IVQR as headline; complier QTE as a check</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">QR, IVQR with dual sets, complier QTE, 2SLS</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Objective profile; heterogeneity across quantiles</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Trimming, fewer controls, unconditional instrument</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Quantile profile; objective chart</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `net_tfa` | Net total financial assets (dollars; divided by 1,000 in the example) |
| `p401` | Participates in a 401(k) plan (1 = yes) |
| `e401` | Eligible for a 401(k) plan (1 = yes) |
| `inc`, `age`, `fsize`, `educ` | Family income, age, family size and years of education |
| `marr`, `twoearn`, `db`, `pira`, `hown` | Married, two earners, defined-benefit pension, IRA participant, home owner |

Download the example data, [pension_401k.csv](examples/pension_401k.csv), and the replication script, [ivqr_replication.py](examples/ivqr_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("pension_401k.csv").read()
spec = dict(y="net_tfa", treatment="p401", instrument="e401", x=["inc", "age", "fsize", "educ", "marr", "twoearn", "db", "pira", "hown"],
            scale=1000, taus="0.1,0.25,0.5,0.75,0.9", boot=100)
r = oes.run("ivqr", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Net financial assets are very unequal across households, so a mean effect of 401(k) participation says little about whether the plan helps households with little wealth. Eligibility instruments participation, as in Chernozhukov and Hansen (2004).
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The first stage is overwhelming (F = 7,551). No ineligible household participates, so non-compliance is one-sided: monotonicity holds by design and compliers are the participants (69% of eligible households). Eligibility is related to the controls (Wald 1,741), so both estimators condition on them. Wealth is extremely skewed (skewness 10.6) and 29% of households have negative net assets.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree uses IVQR as the headline, because it conditions on the controls and gives structural quantile effects, and reports complier quantile effects as a check that does not rely on rank similarity.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

IVQR effects rise along the distribution: 3.2 thousand dollars at the 10th percentile, 5.5 at the median and 14.9 at the 90th, with dual 95% sets of 2.2 to 4.4, 4.4 to 6.5 and 7.4 to 20.0. Exogenous quantile regressions are larger at every quantile (4.2, 6.8, 21.9), as expected if savers select into participation. The mean effect from 2SLS is 8.5. Unconditional complier effects are smaller at the bottom (2.0) and larger at the median and above (9.2, 20.4).
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The objective has a single clear minimum on the grid at every quantile, with Wald statistics close to zero at the estimate. The sets at the 10th and 90th percentiles (2.2 to 4.4 and 7.4 to 20.0) do not overlap, so the effect differs across the distribution.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Trimming the top and bottom 1% of wealth hardly moves the median effect (5.46, set 4.28 to 6.68), and keeping only income and age as controls gives 5.75. Ignoring the controls in the complier estimator raises the median effect to 15.2, which shows how much of the raw difference is driven by income.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Quantile effects of", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The chart shows the IVQR band widening at the top, where data are sparse, and the exogenous quantile regression above it throughout. Participation adds about 3 thousand dollars for households near the bottom of the wealth distribution and about 15 thousand near the top.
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

Instrumenting 401(k) participation with eligibility, the effect on net financial assets rises from 3.2 thousand dollars at the 10th percentile (95% set 2.2 to 4.4) to 5.5 at the median and 14.9 at the 90th (7.4 to 20.0). The effects at the bottom and the top differ significantly, and exogenous quantile regressions overstate them at every quantile.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap for the complier quantile effects uses seed 2004; IVQR sets come from a grid refined by bisection, so their ends are accurate to about one hundredth of the step. Quantile regressions are fitted by iteratively reweighted least squares, which agrees with linear programming to about 0.01 here.
</div>

## Common mistakes

- Reading exogenous quantile regressions as causal when participation is chosen.
- Reporting IVQR point estimates without the dual confidence sets.
- Calling quantile effects 'effects on the poor': they compare quantiles of two distributions, which need not hold the same households (rank similarity is an assumption).
- Dropping negative or zero outcomes because they look odd.
- Ignoring that the instrument is valid only conditional on the controls.
- Using a grid too coarse to locate the minimum of the objective.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is rank similarity plausible? | Stage 3 and the complier effects in Stage 4. |
| Are the sets robust to weak instruments? | Stage 4. |
| Is the objective well behaved? | Stage 5. |
| Do outliers drive the upper quantiles? | Stage 6. |
| Does the effect really differ across quantiles? | Stage 5. |

**References.** Chernozhukov, V. and Hansen, C. (2004), "The Effects of 401(k) Participation on the Wealth Distribution: An Instrumental Quantile Regression Analysis," *Review of Economics and Statistics* 86(3), 735-751. Chernozhukov, V. and Hansen, C. (2005), "An IV Model of Quantile Treatment Effects," *Econometrica* 73(1), 245-261. Chernozhukov, V. and Hansen, C. (2006), "Instrumental Quantile Regression Inference for Structural and Treatment Effect Models," *Journal of Econometrics* 132(2), 491-525. Abadie, A. (2002), "Bootstrap Tests for Distributional Treatment Effects in Instrumental Variable Models," *Journal of the American Statistical Association* 97(457), 284-292. Frölich, M. and Melly, B. (2013), "Unconditional Quantile Treatment Effects under Endogeneity," *Journal of Business and Economic Statistics* 31(3), 346-357. Koenker, R. and Bassett, G. (1978), "Regression Quantiles," *Econometrica* 46(1), 33-50.
