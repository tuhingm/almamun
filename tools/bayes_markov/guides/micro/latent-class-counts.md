title: Latent Class Count Workflow (Finite Mixture of Negative Binomial Regressions)
short: Latent class counts
when: Your outcome is a count of visits, trips, patents or purchases, it is overdispersed, and you suspect that the sample mixes groups of people who use it in different ways
data: 4,406 people aged 66 and over covered by Medicare in the 1987-88 National Medical Expenditure Survey: physician office visits, chronic conditions, self-rated health, insurance and demographics (data NMES1988 of the R package AER, the sample of Deb and Trivedi 1997)
tools: Python · OES engine · numpy · scipy
oes: fmm
lead: Use this workflow when a single count model leaves unexplained heterogeneity that looks like distinct types of users. It tests for overdispersion and excess zeros, compares Poisson, negative binomial and finite mixtures of negative binomial regressions by AIC, BIC and CAIC (a likelihood-ratio test is not valid for the number of classes), estimates the chosen mixture by maximum likelihood from several starting values, checks the predicted frequencies, the separation of the classes and the stability of the optimum, and describes who is in each class with class-specific marginal effects.
---

A finite mixture of negative binomial (NB2) regressions writes the density of a count as \(f(y \mid x) = \sum_{c=1}^{C} \pi_c\, f_{NB2}(y \mid \mu_c = e^{x'\beta_c}, \alpha_c)\), with class shares \(\pi_c\) that sum to one. Each latent class has its own coefficients and dispersion, so the model can separate, say, a large group of moderate users from a smaller group whose use is high and erratic (Deb and Trivedi 1997). A restricted version keeps the slopes common and lets only the intercepts, dispersions and shares differ. Because the null hypothesis of fewer classes puts parameters on the boundary of the parameter space, the likelihood-ratio statistic for the number of classes does not have its usual chi-square distribution, and the number of classes is chosen by information criteria.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Count outcome, regressors; mean, variance, zeros; classes 2 to 3</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a variance eight times the mean</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Cameron-Trivedi overdispersion test; Poisson against NB2; zeros</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; overdispersed, NB2 preferred</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">BIC across Poisson, NB2 and mixtures; common or free slopes</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; two classes with common slopes</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">NB2 and the chosen mixture with standard errors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Predicted frequencies, class separation, random starts</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Free slopes, three classes, top 1% of counts removed</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Class profiles and class-specific marginal effects</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `visits` | Number of physician office visits in the survey year |
| `chronic` | Number of chronic conditions |
| `health_poor`, `health_excellent` | Self-rated health is poor or excellent (average is the base) |
| `adl_limited` | Has a condition that limits activities of daily living |
| `age` | Age in years divided by 10 |
| `afam`, `male`, `married` | African American, male, married |
| `school` | Years of education |
| `income` | Family income in tens of thousands of dollars |
| `employed`, `insurance`, `medicaid` | Employed, has private insurance, covered by Medicaid |
| `region` | Northeast, midwest, west or other |

Download the example data, [nmes1988_visits.csv](examples/nmes1988_visits.csv), and the replication script, [fmm_replication.py](examples/fmm_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("nmes1988_visits.csv").read()
spec = dict(y="visits", x=["chronic", "health_poor", "health_excellent", "adl_limited", "age", "afam", "male", "married",
                           "school", "income", "employed", "insurance", "medicaid"], categorical=["region"], classes=3, starts=5)
r = oes.run("fmm", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Office visits average 5.77 a year with a variance of 45.68 and 15.5% zeros, the typical shape of health-care use. Every class shares the same regressors; the workflow will compare mixtures with two and three classes.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The Cameron-Trivedi test rejects equidispersion (t = 11.89), and the boundary likelihood-ratio test prefers NB2 to Poisson by a wide margin. Poisson predicts 1.2% zeros against the observed 15.5%; NB2 predicts 14.0%, close but not exact, which leaves room for a mixture. The table also states why no likelihood-ratio test is used for the number of classes.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

BIC is 24555.4 for NB2, 24473.8 for a two-class mixture with common slopes, 24571.8 for two classes with free slopes and 24594.4 for three classes. The common-slope mixture wins: the data support two latent groups that differ in their level and dispersion of use, not in how they respond to the regressors. AIC would pick three classes, which is why the choice is made on BIC and CAIC, which penalise the 56 parameters of that model.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The two classes hold 76.9% and 23.1% of people. The larger class has the lower intercept (0.866 against 1.061) and much less dispersion (alpha 0.49 against 2.38): a large group of regular users and a smaller group whose visits are high and erratic. The common slopes are close to NB2: each chronic condition raises expected visits by about 21% (coefficient 0.1937), and private insurance by 42% (0.3531).
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Count frequencies: observed and predicted", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The mixture reproduces the distribution of visits better than NB2 (chi-square distance 26.8 against 47.8), mainly at one to five visits. The classes overlap (entropy 0.32), so posterior class probabilities are better read as a continuous index of being a heavy user than as hard labels. All five starting values reach the same optimum, and the smaller class holds 23.1% of people, far from an outlier class.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

With free slopes the two classes become 38.3% and 61.7%, and three free classes give 6.4%, 34.5% and 59.0%: more flexible models split the sample differently, as expected when classes overlap. Removing the top 1% of counts shrinks the dispersed class to 4.4%: the heavy users carry that class, which is part of what it describes.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

People most likely to belong to the dispersed class have more expected visits (7.02 against 5.54) and are more often in poor health (0.18 against 0.12); 395 of the 4,406 people are assigned to it by their largest posterior probability. The unconditional marginal effects of the mixture are close to NB2: a chronic condition adds 1.13 visits (NB2 1.11) and private insurance 2.06 (NB2 2.01).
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

Physician office visits of the elderly are overdispersed (Cameron-Trivedi t = 11.89) and BIC prefers a two-class mixture of negative binomial regressions with common slopes (BIC 24473.8 against 24555.4 for NB2). About 77% of people are regular users and 23% belong to a class with the same responses to health and insurance but far more dispersed use (alpha 2.38 against 0.49). Each chronic condition raises visits by about 21%, and private insurance by about 42%.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The random starting values use seed 1997. All five starts reach the same log likelihood, so the optimum does not depend on the seed.
</div>

## Common mistakes

- Choosing the number of classes with a likelihood-ratio test and chi-square critical values.
- Naming the classes before looking at who is in them (Stage 7).
- Reading posterior class assignments as certain when the classes overlap.
- Estimating from a single starting value: mixture likelihoods have local maxima.
- Interpreting a mixture as proof of distinct populations rather than as a flexible model of heterogeneity.
- Comparing class coefficients without checking whether common slopes fit as well.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why not a single negative binomial? | Stages 2 and 3. |
| How was the number of classes chosen? | Stage 3. |
| Are the classes driven by outliers? | Stages 5 and 6. |
| Is the optimum global? | Stage 5 random starts. |
| Who is in each class? | Stage 7. |

**References.** Cameron, A. C. and Trivedi, P. K. (1990), "Regression-Based Tests for Overdispersion in the Poisson Model," *Journal of Econometrics* 46(3), 347-364. Deb, P. and Trivedi, P. K. (1997), "Demand for Medical Care by the Elderly: A Finite Mixture Approach," *Journal of Applied Econometrics* 12(3), 313-336. Deb, P. and Trivedi, P. K. (2002), "The Structure of Demand for Health Care: Latent Class versus Two-Part Models," *Journal of Health Economics* 21(4), 601-625. Bozdogan, H. (1987), "Model Selection and Akaike's Information Criterion (AIC): The General Theory and Its Analytical Extensions," *Psychometrika* 52(3), 345-370. Andrews, D. W. K. (1988), "Chi-Square Diagnostic Tests for Econometric Models: Theory," *Econometrica* 56(6), 1419-1453. McLachlan, G. and Peel, D. (2000), *Finite Mixture Models*, Wiley. Kleiber, C. and Zeileis, A., AER: Applied Econometrics with R, R package (data set NMES1988, source of the data).
