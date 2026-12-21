title: Double-Hurdle Workflow (Tobit, Cragg Hurdles, Independent and Dependent Double Hurdles)
short: Double hurdle
when: Your outcome is zero for many units and positive and continuous for the rest, and you suspect that whether people spend and how much they spend are different decisions
data: 1,000 US households in the 1998 Consumer Expenditure Survey: annual spending on alcohol and other goods, income, household size and demographics (the Interview data of the R package mhurdle)
tools: Python · OES engine · scipy
oes: dhurdle
lead: Use this workflow for corner-solution outcomes: spending on a good, hours, donations, loans. It checks the share of zeros and the shape of the positive amounts, fits a tobit, Cragg's truncated-normal and lognormal hurdles and the independent and dependent double hurdles by maximum likelihood, tests the tobit restriction with Cragg's likelihood-ratio test and the amount distribution with Vuong's test, reports average partial effects on participation and on spending, and splits the effect of income into its participation and amount parts.
---

A tobit says one index drives both decisions: \(y = \max(0, x'\beta + \varepsilon)\). Cragg (1971) separates them: a probit \(\Pr(y>0) = \Phi(z'\gamma)\) and, for the positive part, a truncated normal (or lognormal) amount. The double hurdle lets a zero arise either from not participating or from a corner amount, \(\Pr(y=0) = 1 - \Phi_2(z'\gamma, x'\beta/\sigma; \rho)\), with \(\rho = 0\) in Cragg's independent version and \(\rho\) free in Jones's (1992) dependent version. The tobit is nested in the truncated-normal hurdle, so a likelihood-ratio test checks it; the truncated-normal and lognormal hurdles are not nested and are compared with Vuong's (1989) test.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome with zeros; participation and amount regressors</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; two decisions or one</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Share of zeros; normality of amounts and of their logs</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; many zeros, lognormal amounts</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Cragg LR, Vuong test, rho test</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; hurdle model</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Five models: fit, coefficients, average partial effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Tests; predicted zeros</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Top 1% dropped, exclusion restriction, IHS tobit</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Participation and amount parts of the income effect</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `alcohol` | Annual spending on alcohol, as given in the mhurdle Interview data (zero for 62% of households) |
| `tobacco` | Annual spending on tobacco (not used in the example) |
| `income`, `linc` | Household income and its centred log |
| `size`, `age`, `educ` | Household size, centred age of the reference person, years of education |
| `smsa`, `female`, `white`, `hispanic` | Metropolitan, female reference person, white, Hispanic |

Download the example data, [interview_expenditure.csv](examples/interview_expenditure.csv), and the replication script, [dhurdle_replication.py](examples/dhurdle_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("interview_expenditure.csv").read()
spec = dict(y="alcohol", participation=["linc", "size", "educ", "age", "smsa", "female", "white", "hispanic"],
            amount=["linc", "size", "age", "smsa", "female"])
r = oes.run("dhurdle", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

617 of 1,000 households report no alcohol spending. Education, race and ethnicity enter only the participation equation, which gives the double hurdle an exclusion restriction.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The positive amounts are far from normal (Jarque-Bera 3,531) but their logs are close to normal (Jarque-Bera 4.97, p = 0.08), which favours a lognormal amount.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Cragg's likelihood-ratio statistic is 216 (p < 0.001): one index cannot describe both decisions. Vuong's test cannot separate the truncated-normal and lognormal hurdles (z = 0.80). The double-hurdle models collapse: their participation index diverges, so every household clears the first hurdle and the model becomes a tobit, and rho is not identified.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The truncated-normal hurdle has the lowest BIC (1,103), against 1,116 for the lognormal hurdle and 1,278 for the tobit. Income raises the probability of buying alcohol (probit coefficient 0.61, s.e. 0.07); an average partial effect of 0.20 on participation and 0.16 on spending per unit of log income. Women are 6 points less likely to buy alcohol, white households 15 points more likely and Hispanic households 12 points less.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The truncated-normal hurdle predicts 61.7% zeros, exactly the observed share; the tobit predicts 64.5%. The rho test is not informative because the double hurdle degenerated.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Dropping the top 1% of spenders lowers the income coefficient of the truncated-normal amount equation from 2.91 to 1.63, so the largest spenders shape the amount equation. Dropping `female` from the amount equation leaves it at 2.98.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

In the truncated-normal hurdle 37% of the income effect on spending comes from more households buying alcohol and 63% from larger amounts among buyers.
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

Alcohol spending in the 1998 Consumer Expenditure Survey is better described by a hurdle model than by a tobit (Cragg LR 216, p < 0.001). Income raises both the probability of buying (by 20 points per log unit) and the amount; 37% of the income effect works through participation. The double-hurdle specification is not identified in these data.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Maximum likelihood with BFGS and a numerical Hessian (seed 1971 labels the run). The data are the Interview sample shipped with mhurdle, in the units of that package.
</div>

## Common mistakes

- Running OLS on the positive amounts only, or on the whole sample.
- Reporting a tobit without testing it against a hurdle model.
- Estimating a dependent double hurdle with no exclusion restriction and trusting rho.
- Reading coefficients as partial effects; report effects on the probability, the conditional and the unconditional mean.
- Ignoring a diverging participation index, which means the double hurdle is not identified.
- Letting a few very large spenders drive the amount equation.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why not a tobit? | Stage 3. |
| Why this amount distribution? | Stages 2, 3 and 4. |
| Is the double hurdle identified? | Stages 3 and 5. |
| Which decision does income move? | Stage 7. |
| Do large spenders drive the result? | Stage 6. |

**References.** Cragg, J. G. (1971), "Some Statistical Models for Limited Dependent Variables with Application to the Demand for Durable Goods," *Econometrica* 39(5), 829-844. Jones, A. M. (1989), "A Double-Hurdle Model of Cigarette Consumption," *Journal of Applied Econometrics* 4(1), 23-39. Jones, A. M. (1992), "A Note on Computation of the Double-Hurdle Model with Dependence with an Application to Tobacco Expenditure," *Bulletin of Economic Research* 44(1), 67-74. Smith, M. D. (2002), "On Specifying Double-Hurdle Models," in Ullah, Wan and Chaturvedi (eds.), *Handbook of Applied Econometrics and Statistical Inference*, Marcel Dekker, 535-552. Vuong, Q. H. (1989), "Likelihood Ratio Tests for Model Selection and Non-Nested Hypotheses," *Econometrica* 57(2), 307-333. Wooldridge, J. M. (2010), *Econometric Analysis of Cross Section and Panel Data*, 2nd ed., MIT Press, chapter 17. Croissant, Y., Carlevaro, F. and Hoareau, S., mhurdle: Multiple Hurdle Tobit Models, R package (data set Interview, source of the data).
