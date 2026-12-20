title: LATE Diagnostics Workflow (IV Validity Test, Strata, Compliers and Kappa Weights)
short: LATE diagnostics
when: You have a binary treatment and a binary instrument, effects probably differ across people, and you need to show what the IV estimate means, for whom, and whether the instrument's assumptions hold
data: Mothers aged 21-35 with at least two children in the 1980 US census: more than two children, the sex of the first two children and weeks worked (Angrist and Evans 1998, a 30,000-mother sample from the R package AER)
tools: Python · OES engine · statsmodels
oes: late_diag
lead: Use this workflow when the IV estimate is a local average treatment effect (LATE) and readers will ask what population it describes. It checks the first stage and the balance of the instrument, tests the testable implications of exclusion and monotonicity, estimates the Wald and 2SLS effects with Anderson-Rubin sets, recovers the potential-outcome means of compliers, always-takers and never-takers, uses separate instruments for an overidentification test, and describes compliers with Abadie's kappa weights.
---

With binary \(Z\) and \(D\), and independence, exclusion and monotonicity, the Wald ratio
\[
\frac{E[Y\mid Z=1]-E[Y\mid Z=0]}{E[D\mid Z=1]-E[D\mid Z=0]} = E[Y(1)-Y(0)\mid \text{complier}]
\]
(Imbens and Angrist 1994). The same assumptions imply, for every set \(A\) of outcome values, \(\Pr(Y\in A, D=1\mid Z=1) \ge \Pr(Y\in A, D=1\mid Z=0)\) and \(\Pr(Y\in A, D=0\mid Z=0) \ge \Pr(Y\in A, D=0\mid Z=1)\), which Kitagawa (2015) tests. Abadie's \(\kappa = 1 - \frac{D(1-Z)}{1-\Pr(Z=1\mid X)} - \frac{(1-D)Z}{\Pr(Z=1\mid X)}\) weights describe compliers.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Binary treatment and instrument; controls</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a LATE for compliers</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">First stage; balance; testable implications; strata shares</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; strong, balanced, not rejected</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Wald or 2SLS; LATE interpretation; complier profiles</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">OLS, Wald, 2SLS, Anderson-Rubin set; second outcome</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Potential-outcome means by stratum; Hausman test</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Separate instruments and Sargan test; subgroups</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Complier characteristics</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `weeks_worked`, `worked` | Weeks worked in 1979 and whether the mother worked at all |
| `morekids` | Has more than two children (1 = yes) |
| `samesex` | First two children are of the same sex (1 = yes) |
| `twoboys`, `twogirls` | First two children are two boys, two girls |
| `boy1`, `boy2` | First, second child is a boy |
| `age`, `afam`, `hispanic`, `other` | Mother's age and race or ethnicity |

Download the example data, [fertility_samesex.csv](examples/fertility_samesex.csv), and the replication script, [late_diag_replication.py](examples/late_diag_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("fertility_samesex.csv").read()
spec = dict(y="weeks_worked", treatment="morekids", instrument="samesex", x=["age", "afam", "hispanic", "other", "boy1"],
            outcome2="worked", alt_instruments=["twoboys", "twogirls"], bins=10, boot=300)
r = oes.run("late_diag", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The 30,000 mothers each have at least two children. Parents whose first two children are of the same sex are more likely to have a third, which makes the sex mix a candidate instrument for family size (Angrist and Evans 1998).
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The first stage is strong (robust F = 151): a same-sex pair raises the chance of a third child by 6.7 points. The instrument is unrelated to the controls (p = 0.18), and the testable implications are not violated (largest standardised violation -1.65). Only 6.7% of mothers are compliers; 34.4% would have a third child anyway and 58.9% never would.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

With a strong, balanced instrument and no detected violation, the tree reads the IV estimate as a LATE for the 6.7% of mothers whose fertility responds to the sex mix, and describes them in Stage 7.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

OLS says a third child goes with 6.9 fewer weeks of work; the Wald estimate is -6.0 (s.e. 3.5) and 2SLS with controls -5.8 (s.e. 3.6), with an Anderson-Rubin set from -13.0 to 1.4 that includes zero. For working at all, 2SLS gives -0.144 (s.e. 0.083).
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Compliers would work 19.6 weeks without a third child and 13.6 with one. Never-takers work 21.6 weeks without, so compliers are selected on lower labour supply; the Hausman test does not reject equality of 2SLS and OLS (p = 0.77).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Using two boys and two girls as separate instruments gives -5.1 and a Sargan statistic of 1.09 (p = 0.30), so the two instruments agree. The effect looks larger in small subgroups, but their first stages are weak (for example 0.020 for African American mothers), so those estimates are not reliable.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Potential-outcome means", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Compliers are a third as likely to be African American as the average mother (ratio 0.30), less often Hispanic (0.65) and less likely to have a first-born son (0.83). The LATE describes these mothers, not the whole population.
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

Using a same-sex pair of first two children as an instrument, a third child reduces weeks worked by about 6 for the 6.7% of mothers whose fertility responds to the sex mix (2SLS -5.8, s.e. 3.6; Anderson-Rubin set -13.0 to 1.4). The instrument is strong and balanced, its testable implications hold, and the two-boys and two-girls instruments agree.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap for the validity test and the Wald standard error uses seed 1997. The file is the 30,000-mother sample shipped with AER, so estimates are noisier than in the full census extract of Angrist and Evans.
</div>

## Common mistakes

- Reading a LATE as the effect for everyone.
- Skipping the testable implications because exclusion is 'untestable'.
- Reporting subgroup IV estimates with weak subgroup first stages.
- Using Wald and 2SLS with controls interchangeably without checking balance.
- Ignoring that compliers may differ from the population in observable ways.
- Relying on 2SLS intervals alone when the effect is near zero; report the Anderson-Rubin set.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the instrument strong? | Stage 2. |
| Is it as good as random? | Stage 2 balance. |
| Could exclusion or monotonicity fail? | Stage 2 testable implications. |
| Who are the compliers? | Stages 5 and 7. |
| Do different instruments agree? | Stage 6. |
| Why does IV differ from OLS? | Stage 5. |

**References.** Imbens, G. W. and Angrist, J. D. (1994), "Identification and Estimation of Local Average Treatment Effects," *Econometrica* 62(2), 467-475. Angrist, J. D., Imbens, G. W. and Rubin, D. B. (1996), "Identification of Causal Effects Using Instrumental Variables," *Journal of the American Statistical Association* 91(434), 444-455. Imbens, G. W. and Rubin, D. B. (1997), "Estimating Outcome Distributions for Compliers in Instrumental Variables Models," *Review of Economic Studies* 64(4), 555-574. Abadie, A. (2003), "Semiparametric Instrumental Variable Estimation of Treatment Response Models," *Journal of Econometrics* 113(2), 231-263. Kitagawa, T. (2015), "A Test for Instrument Validity," *Econometrica* 83(5), 2043-2063. Angrist, J. D. and Evans, W. N. (1998), "Children and Their Parents' Labor Supply: Evidence from Exogenous Variation in Family Size," *American Economic Review* 88(3), 450-477. Kleiber, C. and Zeileis, A., AER: Applied Econometrics with R, R package (data set Fertility2, source of the data).
