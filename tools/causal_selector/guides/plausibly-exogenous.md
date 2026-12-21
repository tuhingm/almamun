title: Plausibly Exogenous IV and Omitted-Variable Sensitivity Workflow (Conley-Hansen-Rossi, Oster, Cinelli-Hazlett)
short: Plausibly exogenous IV
when: Your instrument is believable but not airtight, or your OLS controls may miss a confounder, and you need to show how wrong the assumption would have to be before the answer changes
data: 401(k) eligibility, participation and net financial assets of 9,915 US households in the 1991 Survey of Income and Program Participation (Chernozhukov and Hansen 2004; the pension data of the R package hdm)
tools: Python · OES engine · numpy
oes: pexo_iv
lead: Use this workflow when a referee will say 'your instrument might affect the outcome directly' or 'you have omitted a confounder'. It estimates OLS and 2SLS, replaces the exclusion restriction by a range or a prior for the direct effect of the instrument (Conley, Hansen and Rossi 2012), and measures how strong an omitted confounder would need to be with Oster's (2019) delta and the robustness values and benchmark bounds of Cinelli and Hazlett (2020).
---

Write the structural equation as \(y = \beta d + \gamma z + x'\delta + u\). The usual IV estimate imposes \(\gamma = 0\). If instead \(\gamma\) lies in \([0, \bar\gamma]\), the 2SLS estimate of \(y - \gamma z\) on \(d\) traces out the possible values of \(\beta\); the union of their confidence intervals (UCI) covers \(\beta\) for any \(\gamma\) in the range. With a prior \(\gamma \sim (\mu, \sigma^2)\), the local-to-zero (LTZ) approximation gives \(\hat\beta \approx N(\hat\beta_{2SLS} - A\mu,\; V + A\sigma^2A')\) with \(A = (X'P_ZX)^{-1}X'z\). For OLS, a confounder that explains a share \(R^2_{D\sim Z|X}\) of the treatment and \(R^2_{Y\sim Z|D,X}\) of the outcome biases the estimate by \(\text{se}\sqrt{\text{dof}}\sqrt{R^2_{Y\sim Z|D,X}R^2_{D\sim Z|X}/(1-R^2_{D\sim Z|X})}\).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Treatment, instrument, controls, outcome scale</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; two doubtful assumptions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">First stage; reduced form; Hausman test; coefficient movement</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; strong instrument, OLS and IV differ</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Which sensitivity tools</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; UCI and LTZ for IV; Oster and Cinelli-Hazlett for OLS</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">OLS, 2SLS, union of intervals, local-to-zero</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Robustness values, Oster delta, benchmark bounds</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Range of direct effects, prior spread, Rmax, breakdown point</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Estimate against the direct effect</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `net_tfa` | Net total financial assets (dollars; divided by 1,000 in the example) |
| `p401` | Participates in a 401(k) plan (1 = yes) |
| `e401` | Eligible for a 401(k) plan through the employer (1 = yes) |
| `inc`, `age`, `fsize`, `educ` | Family income, age, family size and years of education |
| `marr`, `twoearn`, `db`, `pira`, `hown` | Married, two earners, defined-benefit pension, IRA participant, home owner |

Download the example data, [pension_401k.csv](examples/pension_401k.csv), and the replication script, [pexo_iv_replication.py](examples/pexo_iv_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("pension_401k.csv").read()
spec = dict(y="net_tfa", treatment="p401", instrument="e401", x=["inc", "age", "fsize", "educ", "marr", "twoearn", "db", "pira", "hown"],
            benchmark="inc", scale=1000, rmax_factor=1.3)
r = oes.run("pexo_iv", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The question is how much 401(k) participation raises household wealth. Eligibility is set by the employer, so it is a natural instrument, but eligible workers may also save more for reasons that eligibility itself causes or signals. Both the IV and the OLS answer rest on an assumption that can be questioned.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The instrument is very strong (robust F = 7,551) and the reduced form is significant (t = 3.87). The Hausman test separates 2SLS from OLS (p = 0.013). Adding the controls moves OLS from 27.4 to 11.6 thousand dollars while R2 rises from 0.036 to 0.235, and eligibility is strongly related to the controls (Wald 1,741), so the instrument is at best valid conditional on them.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

With a strong instrument the question is exclusion, not strength. The tree reports union-of-intervals and local-to-zero sets for the IV estimate and, because OLS and IV differ, bounds the OLS estimate against omitted confounders, using income as the benchmark covariate.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

2SLS gives 8.5 thousand dollars (s.e. 2.2), below OLS with controls (11.6). Allowing a direct effect of eligibility of up to 2.95 thousand dollars, half the reduced form of 5.90, the union of intervals runs from -0.05 to 12.80 and just includes zero. With a uniform prior on the same range, the local-to-zero estimate is 6.38 (s.e. 2.51), with a 95% interval from 1.45 to 11.30.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

A confounder would need to explain 8.3% of the residual variance of both participation and wealth to remove the OLS estimate, and 6.5% to make it insignificant. Oster's adjusted coefficient with Rmax = 0.306 is 6.02, and selection on unobservables would have to be 2.08 times selection on observables to drive it to zero. A confounder as strong as income would leave 3.95 (t = 3.04); one twice as strong would reverse the sign.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The IV result survives a direct effect of up to 2.91 thousand dollars, about 49% of the reduced form, before its interval reaches zero; with a direct effect up to a quarter of the reduced form the union interval is 2.08 to 12.80. Oster's conclusion depends on Rmax: with Rmax = 1 the adjusted coefficient is -48.9, so the claim 'robust to equal selection' holds only for the conventional Rmax = 1.3 R2.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "2SLS estimate and 95% interval", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The chart shows the 2SLS estimate falling one for one with the assumed direct effect, scaled by 1.44, and its interval crossing zero at a direct effect of about 2.9 thousand dollars. A reader who believes eligibility raises wealth directly by less than that can keep a positive effect.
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

Instrumenting 401(k) participation with eligibility gives an effect of 8.5 thousand dollars on net financial assets (s.e. 2.2). The positive effect survives a direct effect of eligibility of up to about half the reduced form; the OLS estimate of 11.6 survives confounding as strong as income but not twice as strong (robustness value 8.3%).
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Nothing in this workflow is random, so the seed (2012) only labels the run. The data are the 9,915-household 401(k) sample shipped with hdm, the sample of Chernozhukov and Hansen (2004).
</div>

## Common mistakes

- Reporting 2SLS with gamma = 0 as if exclusion were proven.
- Choosing the range of the direct effect after seeing which range keeps the result significant.
- Quoting Oster's delta without saying which Rmax was used.
- Treating a robustness value as a p-value; it is a measure of confounding strength.
- Benchmarking against a covariate that is itself a weak predictor, which makes any confounder look strong.
- Forgetting that the bounds use the classical OLS standard error.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why should the instrument be excludable? | Stages 2 and 6. |
| How large a direct effect would overturn the IV result? | Stage 6 breakdown point. |
| How strong would a confounder need to be? | Stage 5. |
| Does the prior on gamma drive the LTZ interval? | Stage 6. |
| Does Rmax matter? | Stage 6. |

**References.** Conley, T. G., Hansen, C. B. and Rossi, P. E. (2012), "Plausibly Exogenous," *Review of Economics and Statistics* 94(1), 260-272. Oster, E. (2019), "Unobservable Selection and Coefficient Stability: Theory and Evidence," *Journal of Business and Economic Statistics* 37(2), 187-204. Cinelli, C. and Hazlett, C. (2020), "Making Sense of Sensitivity: Extending Omitted Variable Bias," *Journal of the Royal Statistical Society B* 82(1), 39-67. Altonji, J. G., Elder, T. E. and Taber, C. R. (2005), "Selection on Observed and Unobserved Variables," *Journal of Political Economy* 113(1), 151-184. Chernozhukov, V. and Hansen, C. (2004), "The Effects of 401(k) Participation on the Wealth Distribution," *Review of Economics and Statistics* 86(3), 735-751. Chernozhukov, V., Hansen, C. and Spindler, M., hdm: High-Dimensional Metrics, R package (data set pension, source of the data).
