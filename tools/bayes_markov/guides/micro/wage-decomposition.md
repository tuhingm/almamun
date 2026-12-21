title: Gap Decomposition Workflow (Oaxaca-Blinder, Reweighting and RIF Quantile Decompositions)
short: Gap decomposition
when: Two groups differ in an outcome such as wages, and you want to know how much of the gap reflects differences in characteristics and how much differences in returns, at the mean and along the distribution
data: 28,155 men aged 18 to 70 in the March 1988 US Current Population Survey: weekly wages, schooling, experience, race, region, metropolitan residence and part-time work (Bierens and Ginther 2001; data set CPS1988 of the R package AER)
tools: Python · OES engine · numpy
oes: decomp
lead: Use this workflow for any two-group gap: race, gender, migrants, sectors. It tests the gap, the equality of returns and the common support, computes twofold and threefold Oaxaca-Blinder decompositions with three reference structures and a detailed decomposition with Yun's normalisation for categorical variables, checks the reweighting, and decomposes the gap at quantiles and in the variance with DiNardo-Fortin-Lemieux reweighting and RIF regressions.
---

With \(\bar y_A - \bar y_B = \bar X_A'\hat\beta_A - \bar X_B'\hat\beta_B\), a reference structure \(\beta^*\) splits the gap into an explained part \((\bar X_A - \bar X_B)'\beta^*\) and an unexplained part \(\bar X_A'(\hat\beta_A - \beta^*) + \bar X_B'(\beta^* - \hat\beta_B)\) (Oaxaca 1973; Blinder 1973). The pooled coefficients of a regression with a group dummy are a common choice (Fortin 2008; Jann 2008). Along the distribution, reweighting group A by \(\frac{P(B\mid X)}{1-P(B\mid X)}\frac{1-\pi}{\pi}\) gives the outcome distribution group A would have with group B's characteristics (DiNardo, Fortin and Lemieux 1996), and recentred influence-function (RIF) regressions give a detailed split at any quantile (Firpo, Fortin and Lemieux 2009).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome, group, characteristics, quantiles</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; explained and unexplained parts</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Raw gap; Chow test; equal slopes; common support; mean differences</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; returns differ</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Reference structure; Yun normalisation; distribution</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Twofold, threefold and detailed decompositions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Reweighting check; index-number range; largest weight</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">References, trimming, full-time only</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Quantile and variance decompositions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `wage`, `log_wage` | Weekly wage (dollars) and its log |
| `education`, `experience`, `experience_sq` | Years of schooling, potential experience and its square |
| `afam` | African American (1) or white (0) |
| `smsa`, `parttime` | Lives in a metropolitan area; works part time |
| `region` | Northeast, midwest, south or west (categorical) |

Download the example data, [cps1988_wages.csv](examples/cps1988_wages.csv), and the replication script, [decomp_replication.py](examples/decomp_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("cps1988_wages.csv").read()
spec = dict(y="log_wage", group="afam", x=["education", "experience", "experience_sq", "smsa", "parttime"], categorical=["region"],
            taus="0.1,0.25,0.5,0.75,0.9", boot=100)
r = oes.run("decomp", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Group A is the 25,923 white men and group B the 2,232 African American men. The question is how much of the wage gap between them is accounted for by differences in schooling, experience, location and part-time work.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The log wage gap is 0.312 (t = 20.6). The returns differ between groups (Wald 418) and so do the slopes alone (Wald 42.9), so the choice of reference coefficients matters. Every African American man lies within the white men's range of the group propensity, so the counterfactual is supported. White men have more schooling (13.1 against 12.3 years) and are less often metropolitan or part-time.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

With different returns the tree reports a twofold decomposition with an unexplained part, takes the pooled structure as the headline with the two group structures as bounds, normalises the region dummies, and moves on to quantiles in Stage 7.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

With the pooled reference 0.088 of the 0.312 gap (28%) is explained by characteristics and 0.224 (72%) is unexplained; the group-specific references give 27% to 28% explained. Schooling explains most: 0.068 log points. Region and part-time work add 0.019 each, and metropolitan residence works the other way (-0.014). In the unexplained part the experience profile and the constant offset each other, which is why individual unexplained terms should not be over-read.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The reweighted white sample reproduces the African American means to within 0.02 standard deviations, so the reweighting error in Stage 7 is small. The explained share varies only between 27.3% and 28.4% across references.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Trimming the outcome changes little (explained 0.082, unexplained 0.219). Among full-time workers the explained part shrinks to 0.072 and the unexplained part grows to 0.234.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Gap in log_wage by quantile", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The gap is largest at the median (0.347) and smaller at the 10th and 90th percentiles (0.263 and 0.283). Composition accounts for 0.114 at the 10th percentile but only 0.068 at the 90th, so differences in characteristics matter more at the bottom and differences in returns more at the top. The RIF decomposition gives similar explained parts, from 0.115 to 0.064.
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

In the 1988 CPS the log weekly wage gap between white and African American men is 0.31. Differences in schooling, experience, location and part-time work explain 28% of it under any of three reference structures, schooling alone 0.07 log points. The explained share falls from 43% at the 10th percentile to 24% at the 90th, where differences in returns dominate.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap (100 draws within groups) uses seed 1973. The data are CPS1988 from AER; experience is potential experience (age minus schooling minus six), so the detailed experience terms mix experience and age.
</div>

## Common mistakes

- Calling the unexplained part discrimination; it also contains omitted characteristics.
- Reporting detailed unexplained parts for dummies without a normalisation; they change with the omitted category.
- Choosing a reference structure without reporting the others.
- Decomposing only at the mean when the gap differs along the distribution.
- Ignoring common support: comparing groups with no comparable members.
- Reading the constant in the unexplained part as a structural quantity.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Does the reference structure drive the split? | Stages 4 and 5. |
| Are the groups comparable? | Stage 2. |
| Does the categorical normalisation matter? | Stage 4. |
| Is the gap the same at all wage levels? | Stage 7. |
| Does part-time work drive the result? | Stage 6. |

**References.** Oaxaca, R. (1973), "Male-Female Wage Differentials in Urban Labor Markets," *International Economic Review* 14(3), 693-709. Blinder, A. S. (1973), "Wage Discrimination: Reduced Form and Structural Estimates," *Journal of Human Resources* 8(4), 436-455. Neumark, D. (1988), "Employers' Discriminatory Behavior and the Estimation of Wage Discrimination," *Journal of Human Resources* 23(3), 279-295. Yun, M.-S. (2005), "A Simple Solution to the Identification Problem in Detailed Wage Decompositions," *Economic Inquiry* 43(4), 766-772. Jann, B. (2008), "The Blinder-Oaxaca Decomposition for Linear Regression Models," *Stata Journal* 8(4), 453-479. DiNardo, J., Fortin, N. M. and Lemieux, T. (1996), "Labor Market Institutions and the Distribution of Wages, 1973-1992," *Econometrica* 64(5), 1001-1044. Firpo, S., Fortin, N. M. and Lemieux, T. (2009), "Unconditional Quantile Regressions," *Econometrica* 77(3), 953-973. Fortin, N., Lemieux, T. and Firpo, S. (2011), "Decomposition Methods in Economics," in *Handbook of Labor Economics* 4A, 1-102. Bierens, H. J. and Ginther, D. K. (2001), "Integrated Conditional Moment Testing of Quantile Regression Models," *Empirical Economics* 26(1), 307-324. Kleiber, C. and Zeileis, A., AER: Applied Econometrics with R, R package (data set CPS1988, source of the data).
