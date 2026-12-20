title: Panel Stochastic Frontier Workflow (Pitt-Lee, Battese-Coelli 1992 and 1995, True Fixed Effects)
short: Panel stochastic frontier
when: You observe producers over several years and want to measure how far each is from the best-practice frontier, whether that gap shrinks over time and what explains it
data: Rice production on 43 farms in the Philippines, 1990-1997 (Battese and Coelli data, via the R package frontier); 344 farm-years
tools: Python · OES engine · SciPy
oes: panel_sfa
lead: Use this workflow when a cross-section frontier is not enough because you follow the same producers over time. It tests the functional form and the presence of inefficiency, estimates five frontier models that treat inefficiency differently (pooled, time-invariant Pitt-Lee, time-varying Battese-Coelli 1992, the Battese-Coelli 1995 model with determinants, and Greene's true fixed effects), compares the efficiency rankings across models, and reports elasticities, returns to scale and what drives inefficiency, all estimated in one step.
---

The frontier is
\[
\ln q_{it} = f(\ln x_{it}, t;\beta) + v_{it} - u_{it}, \qquad v_{it}\sim N(0,\sigma_v^2), \quad u_{it}\ge 0 .
\]
Battese and Coelli (1992) let \(u_{it} = \exp\{-\eta(t-T_i)\}\,u_i\) with \(u_i \sim N^+(\mu,\sigma_u^2)\); Pitt and Lee (1981) is the case \(\eta = \mu = 0\). Battese and Coelli (1995) let \(u_{it} \sim N^+(z_{it}'\delta, \sigma_u^2)\), so the determinants enter the likelihood directly. Efficiency is \(TE_{it} = E[\exp(-u_{it}) \mid \varepsilon]\) (Battese and Coelli 1988).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Panel of farms; log output on log inputs; determinants</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; efficiency and its causes</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Translog against Cobb-Douglas; M3 skewness test; LR test of no inefficiency; persistent unit gaps</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; frontier in translog form</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">BC92 against Pitt-Lee; BC95 determinants; true FE</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; Pitt-Lee as the main model</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Five frontier models; efficiency distributions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Rank correlations; gamma; residual skew; true FE degeneracy</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Exponential inefficiency; trimmed sample; the other functional form</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Elasticities and returns to scale; most and least efficient farms; determinants</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `farm`, `year` | Farm code and year |
| `prod`, `log_prod` | Rice output (tonnes) and its log |
| `area`, `labor`, `npk` and their logs | Area planted (ha), labour (days) and fertiliser (kg) |
| `age`, `edyrs`, `hhsize`, `banrat` | Age and years of schooling of the household head, household size, share of area under bantap |

Download the example data, [rice_farms.csv](examples/rice_farms.csv), and the replication script, [panel_sfa_replication.py](examples/panel_sfa_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("rice_farms.csv").read()
spec = dict(y="log_prod", x=["log_area", "log_labor", "log_npk"], z=["age", "edyrs", "hhsize", "banrat"],
            unit="farm", time="year", form="auto", trend="yes")
r = oes.run("panel_sfa", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The balanced panel follows 43 farms for 8 years. Inputs are centred at their means, so the first-order coefficients are elasticities at the average farm, and the four farm characteristics enter the mean of inefficiency.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The translog form is preferred (LR 34.66, p < 0.001). OLS residuals are skewed left (-0.750; M3 z = -5.68) and the LR test of no inefficiency is 32.36 against a 5% critical value of 2.706, so a frontier is needed. Farms differ persistently (F = 2.36, p < 0.001), which calls for panel models.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Letting inefficiency change over time does not help: BC92 against Pitt-Lee gives LR 1.72 (p = 0.423), with eta = 0.099. The four determinants matter jointly (LR 12.24, p = 0.016). The true fixed-effects model degenerates (sigma_v goes to zero) with only 8 years per farm, so the workflow keeps the persistent-inefficiency models and uses Pitt-Lee as the main one.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Output responds most to area (elasticity 0.607 in Pitt-Lee), then labour (0.196) and fertiliser (0.190). Mean efficiency is 0.820 in Pitt-Lee, 0.816 in BC92, 0.782 in BC95 and 0.728 in the pooled model, whose half-normal assumption puts more of the noise into inefficiency.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Rankings are stable across the persistent models (Spearman 0.94 to 0.99). In the pooled model 89.6% of the composed-error variance is inefficiency, and the frontier residuals keep a negative skew (-0.706). The true fixed-effects row explains why its scores are left out.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

An exponential inefficiency distribution gives a mean efficiency of 0.791 and a rank correlation of 0.928 with the main model; dropping the 5% largest residuals raises mean efficiency to 0.847; the Cobb-Douglas form gives 0.818 and a rank correlation of 0.953.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Mean technical efficiency", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Returns to scale are constant (0.992) and the frontier shifts up by 1.5% a year. The least efficient farm reaches 0.572 of its frontier output, the most efficient 0.951. None of the four determinants is individually significant in BC95, even though they matter jointly.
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

Rice farms in the sample produce on average 82% of the output their inputs allow; the gap is persistent rather than shrinking, and the ranking of farms hardly changes across frontier models. Area is the input with the largest elasticity and returns to scale are constant.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Maximum likelihood is deterministic here (no random starts), so the numbers reproduce exactly. The likelihoods are written out in the engine (wf9_panel.py) for checking.
</div>

## Common mistakes

- Regressing efficiency scores on determinants in a second step; the scores are estimated under the assumption that the determinants do not matter.
- Reading the true fixed-effects model in a short panel, where the unit dummies absorb the noise.
- Assuming a time pattern for inefficiency without testing eta against zero.
- Using a Cobb-Douglas frontier when the LR test prefers the translog, or the reverse without checking.
- Ignoring a positive residual skew, which means the data show no one-sided error.
- Reporting efficiency to three decimals without the rank correlations across models.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is there inefficiency at all? | Stage 2. |
| Why this time pattern? | Stage 3 BC92 against Pitt-Lee. |
| Inefficiency or heterogeneity? | Stage 3 and Stage 5 on true fixed effects. |
| Are rankings robust? | Stages 5 and 6. |
| What explains inefficiency? | Stage 7 BC95 determinants. |
| Returns to scale? | Stage 7. |

**References.** Aigner, D., Lovell, C. A. K. and Schmidt, P. (1977), "Formulation and Estimation of Stochastic Frontier Production Function Models," *Journal of Econometrics* 6(1), 21-37. Pitt, M. M. and Lee, L.-F. (1981), "The Measurement and Sources of Technical Inefficiency in the Indonesian Weaving Industry," *Journal of Development Economics* 9(1), 43-64. Battese, G. E. and Coelli, T. J. (1988), "Prediction of Firm-Level Technical Efficiencies with a Generalized Frontier Production Function and Panel Data," *Journal of Econometrics* 38(3), 387-399. Battese, G. E. and Coelli, T. J. (1992), "Frontier Production Functions, Technical Efficiency and Panel Data: With Application to Paddy Farmers in India," *Journal of Productivity Analysis* 3(1-2), 153-169. Battese, G. E. and Coelli, T. J. (1995), "A Model for Technical Inefficiency Effects in a Stochastic Frontier Production Function for Panel Data," *Empirical Economics* 20(2), 325-332. Coelli, T. J. (1995), "Estimators and Hypothesis Tests for a Stochastic Frontier Function: A Monte Carlo Analysis," *Journal of Productivity Analysis* 6(3), 247-268. Greene, W. (2005), "Reconsidering Heterogeneity in Panel Data Estimators of the Stochastic Frontier Model," *Journal of Econometrics* 126(2), 269-303. Wang, H.-J. and Schmidt, P. (2002), "One-Step and Two-Step Estimation of the Effects of Exogenous Variables on Technical Efficiency Levels," *Journal of Productivity Analysis* 18(2), 129-144. Chen, Y.-Y., Schmidt, P. and Wang, H.-J. (2014), "Consistent Estimation of the Fixed Effects Stochastic Frontier Model," *Journal of Econometrics* 181(2), 65-76. Coelli, T. and Henningsen, A., frontier: Stochastic Frontier Analysis, R package (data set riceProdPhil, source of the data).
