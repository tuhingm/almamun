title: BART Workflow (Bayesian Additive Regression Trees and Causal BART)
short: BART
when: You want a treatment effect from observational data without guessing the functional form of the outcome model, with credible intervals for the average effect and for subgroups, and an honest signal of where the data run out
data: 614 men: the 185 trainees of the National Supported Work demonstration and 429 comparison men from the Panel Study of Income Dynamics (LaLonde 1986; Dehejia and Wahba 1999), with earnings in 1978, 1974 and 1975, age, education and demographics (data lalonde of the R package MatchIt)
tools: Python · OES engine · numpy
oes: bart
lead: Use this workflow when covariates are badly unbalanced and the outcome surface is nonlinear, so that a linear regression adjustment would extrapolate. It checks balance, overlap and linearity, fits Bayesian additive regression trees to the outcome as a function of the treatment and the covariates (Hill 2011), adds the estimated propensity score as a covariate (Hahn, Murray and Carvalho 2020), and reports the posterior of the effect on the treated beside OLS and IPW. It checks four MCMC chains with split R-hat, Geweke tests and effective sample sizes, uses the posterior uncertainty of counterfactuals to show where the model extrapolates, varies the prior and the support, and estimates effects for subgroups from the same posterior.
---

BART writes \(E[Y \mid x] = \sum_{j=1}^{m} g(x; T_j, M_j)\), a sum of \(m\) small regression trees, each kept shallow by a prior that splits a node at depth \(d\) with probability \(\alpha(1+d)^{-\beta}\), with leaf values shrunk toward zero so that every tree explains a little (Chipman, George and McCulloch 2010). A Metropolis-within-Gibbs sampler grows and prunes the trees one at a time. For causal effects, fit \(f(x, t)\) and take, draw by draw, the difference \(f(x_i, 1) - f(x_i, 0)\) for each treated unit; averaging over the treated gives the posterior of the ATT (Hill 2011). Adding the propensity score \(\hat e(x)\) as a covariate guards against regularisation-induced confounding, the bias that arises when the trees shrink the very confounding they should adjust for (Hahn, Murray and Carvalho 2020).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome, treatment, covariates; 100 trees; 4 chains</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; 614 units, 185 treated</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Standardised differences; propensity overlap; RESET of the linear model</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; severe imbalance, nonlinear outcome</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Outcome model or weighting; propensity score as a covariate</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; BART and ps-BART</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">ATT by difference in means, OLS, IPW, BART, ps-BART; benchmark</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Split R-hat, Geweke, effective sample size, counterfactual uncertainty</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Stronger shrinkage, common support, extrapolating units dropped</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Effects for subgroups of the treated</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `treat` | Trainee in the National Supported Work demonstration (1) or comparison man from the PSID (0) |
| `re78` | Earnings in 1978 (dollars) |
| `re74`, `re75` | Earnings in 1974 and 1975 (dollars) |
| `age`, `educ` | Age and years of schooling |
| `black`, `hispan`, `married`, `nodegree` | African American, Hispanic, married, no high-school degree |

Download the example data, [lalonde_psid.csv](examples/lalonde_psid.csv), and the replication script, [bart_replication.py](examples/bart_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("lalonde_psid.csv").read()
spec = dict(y="re78", treatment="treat", x=["age", "educ", "black", "hispan", "married", "nodegree", "re74", "re75"],
            trees=100, burn=500, draws=250, chains=4, benchmark=1794.34)
r = oes.run("bart", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The 185 trainees are compared with 429 men from a general survey, the classic hard case for observational methods. The benchmark of 1794.34 dollars is the experimental difference in mean 1978 earnings between trainees and randomised controls in the Dehejia-Wahba sample, computed from the experimental data used in the policy-learning guide.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The groups are very different: 84% of trainees are African American against 20% of the comparison men (standardised difference 1.67), and trainees earned far less in 1974 (2,096 against 5,619 dollars). 4.3% of trainees have a propensity score above every comparison man. The RESET test rejects the linear outcome model (528.7 against a 5% critical value of 5.99).
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Imbalance and nonlinearity point to a flexible outcome model. The tree chooses BART, adds the propensity score as a covariate (ps-BART) and keeps IPW beside it as a weighting-based comparison.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The raw difference in means is -635 dollars, because the comparison men earn much more. Adjustment reverses the sign: OLS gives 1548 (s.e. 741), IPW 1214, BART 1214 and ps-BART 814, with a posterior standard deviation of 1333 and a 95% credible interval from -1713 to 3412. Every adjusted estimate is below the experimental 1794, and the Bayesian intervals are the widest because they carry the uncertainty about the outcome surface that OLS ignores.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Posterior draws of the ATT (ps-BART, in draw order)", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The four chains agree on the ATT (split R-hat 1.024) and on sigma (1.041), with 395 effective draws of the ATT out of 1,000. The Geweke test for sigma in the first chain is borderline (p = 0.04), so a longer burn-in is a cheap improvement. The median treated unit's counterfactual is twice as uncertain as its factual fit (ratio 2.01), and 52.4% of trainees have a ratio above 2: the model extrapolates for many trainees, a warning the OLS standard error does not give.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

More shrinkage (k = 3) gives 997. Restricting to common support by the propensity score drops 65 units and lowers the ATT to 411; dropping the 97 trainees with the most uncertain counterfactuals gives 451. All credible intervals include zero and the experimental benchmark: with this comparison group the data cannot pin down the effect.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

Subgroup effects are imprecise: married trainees gain 2187 on average (posterior probability of a positive effect 0.77) and unmarried trainees 494 (0.64), but every interval spans zero. These are descriptions from one posterior, not separate tests.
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

Comparing NSW trainees with PSID men, the raw earnings difference is -635 dollars, but BART adjustment for age, schooling, race, marital status and past earnings gives an effect on the treated of 1214, and 814 when the propensity score enters as a covariate (95% credible interval -1713 to 3412). The experimental benchmark of 1794 lies inside every interval. Posterior uncertainty of the counterfactuals shows that half of the trainees have no close comparison men, so the observational estimate rests heavily on the model.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The four chains use seeds drawn from seed 2011, so the same seed reproduces every draw. With seeds 7 and 99 the ps-BART posterior mean of the ATT is 663 and 557 instead of 814, and the two-chain BART mean 548 and 771 instead of 1214: Monte Carlo variation of a few hundred dollars, inside the posterior standard deviation of about 1,300 but large enough to report more chains or draws in a paper. The sampler uses grow and prune moves only (no change or swap moves), a simplification of Chipman, George and McCulloch (2010).
</div>

## Common mistakes

- Reading a flexible outcome model as a cure for unmeasured confounding.
- Reporting a posterior mean without the credible interval or the MCMC diagnostics.
- Running one chain: BART chains can sit in different tree structures; compare several with split R-hat.
- Ignoring units whose counterfactuals the model has to extrapolate.
- Leaving the propensity score out when confounding is strong (regularisation-induced confounding).
- Treating subgroup posteriors as confirmatory findings.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the result driven by functional form? | Stage 4. |
| Is there common support? | Stages 2, 5 and 6. |
| Did the sampler converge? | Stage 5. |
| How sensitive is it to the prior? | Stage 6. |
| Who benefits? | Stage 7. |

**References.** Chipman, H. A., George, E. I. and McCulloch, R. E. (2010), "BART: Bayesian Additive Regression Trees," *Annals of Applied Statistics* 4(1), 266-298. Hill, J. L. (2011), "Bayesian Nonparametric Modeling for Causal Inference," *Journal of Computational and Graphical Statistics* 20(1), 217-240. Hill, J. and Su, Y.-S. (2013), "Assessing Lack of Common Support in Causal Inference Using Bayesian Nonparametrics," *Annals of Applied Statistics* 7(3), 1386-1420. Hahn, P. R., Murray, J. S. and Carvalho, C. M. (2020), "Bayesian Regression Tree Models for Causal Inference: Regularization, Confounding, and Heterogeneous Effects," *Bayesian Analysis* 15(3), 965-1056. Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A. and Rubin, D. B. (2013), *Bayesian Data Analysis*, 3rd ed., CRC Press. Dehejia, R. H. and Wahba, S. (1999), "Causal Effects in Nonexperimental Studies: Reevaluating the Evaluation of Training Programs," *Journal of the American Statistical Association* 94(448), 1053-1062. LaLonde, R. J. (1986), "Evaluating the Econometric Evaluations of Training Programs with Experimental Data," *American Economic Review* 76(4), 604-620. Imbens, G. W. and Rubin, D. B. (2015), *Causal Inference for Statistics, Social, and Biomedical Sciences*, Cambridge University Press. Ho, D., Imai, K., King, G. and Stuart, E., MatchIt: Nonparametric Preprocessing for Parametric Causal Inference, R package (data set lalonde, source of the data).
