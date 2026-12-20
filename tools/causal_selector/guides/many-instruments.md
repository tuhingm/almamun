title: Many-Instrument IV Workflow (LIML, Fuller, JIVE, Split-Sample, Post-Lasso, Bekker Standard Errors)
short: Many-instrument IV
when: You have many instruments, for example an instrument interacted with region or cohort dummies, each one weak, and need estimates and standard errors that do not drift toward OLS
data: Card's (1995) sample of 3,010 young men from the National Longitudinal Survey of Young Men: log wages in 1976, schooling, experience, and whether a two- or four-year college was nearby, interacted with 1966 region and family structure (via the R package ivmodel)
tools: Python · OES engine · NumPy
oes: many_iv
lead: Use this workflow when 2SLS rests on many instruments. Adding weak instruments raises the first-stage fit but biases 2SLS toward OLS, and conventional standard errors become too small. The workflow measures instrument strength and the concentration parameter, compares 2SLS with LIML, Fuller, the jackknife IV estimator, unbiased split-sample IV and post-lasso IV, uses Bekker's many-instrument standard errors, and traces how 2SLS and LIML move as instruments are added.
---

For one endogenous regressor \(x\), exogenous controls \(W\) and excluded instruments \(Z\), the k-class estimator is
\[
\hat\beta(\kappa) = \big[X'(I-\kappa M_{Z})X\big]^{-1} X'(I-\kappa M_{Z})\,y, \qquad X = (x, W),
\]
with \(\kappa = 1\) for 2SLS, \(\kappa\) the smallest root of \(\det(Y'M_W Y - \kappa\,Y'M_{[Z,W]}Y) = 0\) for LIML and \(\kappa_{LIML} - 1/(n-L)\) for Fuller. JIVE replaces each first-stage fitted value with its leave-one-out prediction (Angrist, Imbens and Krueger 1999), and Bekker (1994) standard errors keep their coverage when the number of instruments grows with the sample.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome, endogenous regressor, base instruments, interactions, controls</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; many weak instruments?</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">First-stage F with base and all instruments; concentration parameter; Sargan</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; weak per instrument: many-IV estimators</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Many or few; weak or strong; selection</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">OLS, 2SLS, LIML, Fuller, JIVE, split-sample IV, post-lasso IV</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">2SLS against LIML; Bekker against conventional; LIML against JIVE</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Estimates as instruments are added</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Reduced form and first stage; selected instruments</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `lwage` | Log hourly wage, 1976 |
| `educ` | Years of schooling |
| `exper`, `expersq` | Potential experience and its square |
| `black`, `smsa`, `south`, `smsa66`, `south66` | Race and residence in 1976 and 1966 |
| `nearc2`, `nearc4` | Grew up near a two-year, four-year college |
| `region66` | Region of residence in 1966 (1-9) |
| `momdad14`, `sinmom14` | Lived with both parents, with a single mother at 14 |
| `age76` | Age in 1976 |

Download the example data, [card_schooling.csv](examples/card_schooling.csv), and the replication script, [many_iv_replication.py](examples/many_iv_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("card_schooling.csv").read()
spec = dict(y="lwage", endogenous="educ", instruments=["nearc4", "nearc2"], interact_with=["region66", "momdad14"],
            controls=["exper", "expersq", "black", "smsa", "south", "smsa66"], boot=100)
r = oes.run("many_iv", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The two college-proximity dummies interacted with nine regions and with family structure give 20 excluded instruments for schooling; the region and family-structure dummies themselves enter as controls.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The instruments are weak: the robust first-stage F is 8.8 for the two base instruments and 2.6 for all twenty, and the concentration parameter is 1.4 per instrument. The Sargan test does not reject the overidentifying restrictions (p = 0.16).
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Twenty weak instruments call for LIML or Fuller with Bekker standard errors, with JIVE and post-lasso selection as checks.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

OLS gives a return to schooling of 0.074. With the base instruments alone 2SLS gives 0.154 (s.e. 0.051); with all twenty it falls to 0.112, pulled toward OLS. LIML gives 0.151 and Fuller 0.148, both with a Bekker standard error of 0.059; JIVE1 gives 0.228 (s.e. 0.133). Unbiased split-sample IV is uninformative here (0.028, s.e. 0.091), and no instrument passes the lasso's plug-in penalty, a sign that no sparse subset is strong.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

2SLS sits half way from LIML to OLS, the signature of many-instrument bias; Bekker standard errors are 37% larger than conventional LIML standard errors; LIML and JIVE1 differ by 0.077, which can reflect heteroskedasticity.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
oes.plot(r, "2SLS and LIML", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

With the single strongest instrument (nearc4) 2SLS and LIML both give 0.1315, essentially Card's classic estimate, even though this specification also controls for family structure at 14. As instruments are added LIML stays between 0.10 and 0.15, while 2SLS ends at 0.112.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

Living near a four-year college raises schooling by 0.33 years and log wages by 0.044, so the just-identified estimate is about 0.13.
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

Instrumenting schooling with college proximity interacted with region and family structure gives 20 weak instruments (first-stage F = 2.6). 2SLS with all of them (0.112) is pulled toward OLS (0.074); LIML (0.151, Bekker s.e. 0.059) and Fuller (0.148) stay close to the just-identified estimate of 0.13.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The split-sample draw and its bootstrap use seed 1995. With nearc4 alone and the controls of Wooldridge's Example 15.4 (no family-structure dummy) the engine gives 0.1315 with a robust standard error of 0.054; the published estimate is 0.132 with a conventional standard error of 0.055.
</div>

## Common mistakes

- Adding interactions to raise the first-stage R-squared without checking the F per instrument.
- Reporting 2SLS with many weak instruments; it is biased toward OLS.
- Using conventional LIML standard errors when the number of instruments is large.
- Treating a non-rejected Sargan test as proof of validity when K is large.
- Including the main effects of the interacted variables among the instruments instead of the controls.
- Controlling for experience and age dummies together when experience is age minus schooling.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are the instruments weak? | Stage 2. |
| Is 2SLS biased toward OLS? | Stages 5 and 6. |
| Are the standard errors right? | Stage 4 Bekker standard errors. |
| What if only strong instruments are used? | Stage 4 base-instrument and post-lasso rows. |
| Is heteroskedasticity a problem for LIML? | Stage 5 LIML against JIVE. |
| How does the estimate move with the instrument count? | Stage 6. |

**References.** Card, D. (1995), "Using Geographic Variation in College Proximity to Estimate the Return to Schooling," in L. N. Christofides, E. K. Grant and R. Swidinsky (eds.), *Aspects of Labour Market Behaviour*, University of Toronto Press, 201-222. Bekker, P. A. (1994), "Alternative Approximations to the Distributions of Instrumental Variable Estimators," *Econometrica* 62(3), 657-681. Angrist, J. D., Imbens, G. W. and Krueger, A. B. (1999), "Jackknife Instrumental Variables Estimation," *Journal of Applied Econometrics* 14(1), 57-67. Angrist, J. D. and Krueger, A. B. (1995), "Split-Sample Instrumental Variables Estimates of the Return to Schooling," *Journal of Business and Economic Statistics* 13(2), 225-235. Hansen, C., Hausman, J. and Newey, W. (2008), "Estimation with Many Instrumental Variables," *Journal of Business and Economic Statistics* 26(4), 398-422. Belloni, A., Chen, D., Chernozhukov, V. and Hansen, C. (2012), "Sparse Models and Methods for Optimal Instruments with an Application to Eminent Domain," *Econometrica* 80(6), 2369-2429. Fuller, W. A. (1977), "Some Properties of a Modification of the Limited Information Estimator," *Econometrica* 45(4), 939-953. Hausman, J., Newey, W., Woutersen, T., Chao, J. and Swanson, N. (2012), "Instrumental Variable Estimation with Heteroskedasticity and Many Instruments," *Quantitative Economics* 3(2), 211-255. Wooldridge, J. M. (2020), *Introductory Econometrics: A Modern Approach*, 7th ed., Cengage, Example 15.4.
