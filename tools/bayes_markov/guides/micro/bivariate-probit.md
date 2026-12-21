title: Recursive Bivariate Probit Workflow (Binary Outcome with a Binary Endogenous Regressor)
short: Bivariate probit
when: Both the outcome and the endogenous regressor are yes/no variables, you have an excluded instrument, and you want average effects in probability points with a test of exogeneity
data: Mothers aged 21-35 with at least two children in the 1980 US census: whether they worked, whether they had a third child and the sex of the first two children (Angrist and Evans 1998, a 30,000-mother sample from the R package AER)
tools: Python · OES engine · scipy
oes: biprobit
lead: Use this workflow when a binary outcome depends on a binary choice that is itself endogenous. It checks the instrument in the treatment probit, compares with OLS and linear 2SLS, fits the recursive bivariate probit by maximum likelihood with an analytic gradient, reports the ATE and ATT with delta-method standard errors, tests rho = 0 and the fit of the joint distribution, and shows how much the answer depends on normality when the exclusion restriction is dropped.
---

The model is \(y = 1[x'\beta + \delta d + \varepsilon_1 > 0]\), \(d = 1[x'\gamma + \pi z + \varepsilon_2 > 0]\), with \((\varepsilon_1, \varepsilon_2)\) standard bivariate normal with correlation \(\rho\). Each observation contributes \(\Phi_2(q_1(x'\beta + \delta d),\, q_2(x'\gamma + \pi z);\, q_1q_2\rho)\) with \(q_k = 2\cdot\text{outcome}_k - 1\). The average treatment effect is \(\frac{1}{n}\sum_i [\Phi(x_i'\beta + \delta) - \Phi(x_i'\beta)]\). The model is identified by functional form alone, but an excluded instrument \(z\) makes identification far less fragile (Wilde 2000).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Binary outcome; binary endogenous regressor; instrument; controls</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; average effects in probability points</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Instrument in the treatment probit; probit, OLS and 2SLS benchmarks</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; strong instrument</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Bivariate probit; exogeneity test decides whether it is needed</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">ATE, ATT, coefficients, rho</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">LR test of rho = 0; grouped cell fit; Hosmer-Lemeshow; comparison with 2SLS</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">No exclusion restriction; other instruments; subsample</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Average marginal effects; predicted probabilities</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `worked` | Worked in 1979 (1 = yes) |
| `morekids` | Has more than two children (1 = yes) |
| `samesex` | First two children are of the same sex |
| `twoboys`, `twogirls` | First two children are two boys, two girls |
| `age`, `afam`, `hispanic`, `other`, `boy1` | Mother's age, race or ethnicity, first child a boy |

Download the example data, [fertility_samesex.csv](examples/fertility_samesex.csv), and the replication script, [biprobit_replication.py](examples/biprobit_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("fertility_samesex.csv").read()
spec = dict(y="worked", treatment="morekids", instruments=["samesex"], x=["age", "afam", "hispanic", "other", "boy1"],
            alt_instruments=["twoboys", "twogirls"])
r = oes.run("biprobit", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Whether a mother works and whether she has a third child are both binary and both choices. The sex mix of the first two children shifts the second choice and, plausibly, nothing else.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The instrument is strong in the treatment probit (LR 150). A third child goes with a 14-point lower chance of working in OLS (-0.142) and in linear 2SLS (-0.144, p = 0.08). 58% of mothers with two children work against 45% with three; no cell is rare.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The instrument identifies the model without leaning on normality alone. The exogeneity test does not reject rho = 0 (p = 0.64), so a single probit would also be consistent; the tree reports both.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The bivariate probit gives an ATE of -0.104 (s.e. 0.083) and an ATT of -0.104; neither is significant. The probit that treats a third child as exogenous gives -0.142. The error correlation is -0.06 (s.e. 0.13). In the treatment equation a same-sex pair raises the index by 0.18 (s.e. 0.015).
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The LR test of rho = 0 gives 0.22 (p = 0.64): no evidence of selection on unobservables. The joint cells within quintiles of the treatment index fit (chi2 16.8, p = 0.16) and so does the outcome margin (Hosmer-Lemeshow p = 0.24). The bivariate probit and 2SLS differ by 0.04, well within their standard errors.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Without the exclusion restriction the model is identified by normality alone and the ATE flips to +0.34 with rho = -0.76: the result is meaningless without the instrument. With two boys and two girls as separate instruments the ATE is -0.085, and among mothers who are not African American it is -0.078.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Effect of morekids by estimator", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Being African American raises the probability of working by 23 points and each year of age by 1.3 points. The chart compares the five estimates of the effect of a third child, which range from -0.10 to -0.14.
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

In a recursive bivariate probit with the sex mix of the first two children as instrument, a third child lowers the probability that a mother works by 10 points (s.e. 8), in line with linear 2SLS (-14 points). We cannot reject exogeneity (rho = -0.06, p = 0.64), and the model fits the joint distribution; without the exclusion restriction the estimate is unreliable.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Maximum likelihood is deterministic (seed 1998 labels the run); the bivariate normal probabilities use a 20-point Gauss-Legendre rule accurate to about 1e-10. The data are the 30,000-mother sample shipped with AER.
</div>

## Common mistakes

- Fitting a bivariate probit without an excluded instrument and trusting the answer.
- Reporting the coefficient on the endogenous dummy instead of average effects in probability points.
- Using the control-function IV probit with a binary endogenous regressor.
- Ignoring the comparison with linear 2SLS.
- Reading an insignificant rho as proof of exogeneity when the instrument is weak.
- Forgetting that ATE and ATT differ when effects vary with the covariates.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the instrument strong? | Stage 2. |
| Is the regressor endogenous? | Stage 5. |
| Does normality drive the result? | Stages 5 and 6. |
| Why not linear 2SLS? | Stage 4: both are reported. |
| Which effect is reported? | Stage 4: ATE and ATT. |

**References.** Heckman, J. J. (1978), "Dummy Endogenous Variables in a Simultaneous Equation System," *Econometrica* 46(4), 931-959. Maddala, G. S. (1983), *Limited-Dependent and Qualitative Variables in Econometrics*, Cambridge University Press. Wilde, J. (2000), "Identification of Multiple Equation Probit Models with Endogenous Dummy Regressors," *Economics Letters* 69(3), 309-312. Angrist, J. D. (2001), "Estimation of Limited Dependent Variable Models with Dummy Endogenous Regressors," *Journal of Business and Economic Statistics* 19(1), 2-16. Chiburis, R. C., Das, J. and Lokshin, M. (2012), "A Practical Comparison of the Bivariate Probit and Linear IV Estimators," *Economics Letters* 117(3), 762-766. Angrist, J. D. and Evans, W. N. (1998), "Children and Their Parents' Labor Supply," *American Economic Review* 88(3), 450-477.
