title: Marginal Treatment Effects Workflow (Local IV, ATE, ATT, ATU and Policy-Relevant Effects)
short: Marginal treatment effects
when: Effects differ across people, people choose treatment partly on their gains, and you want to know who gains, why IV, ATE and ATT differ, and what a policy that expands treatment would achieve
data: 3,010 young men from the US National Longitudinal Survey of Young Men in 1976: wages, schooling, college proximity and family background (Card 1995; the card data of the R package ivmodel)
tools: Python · OES engine · numpy
oes: mte
lead: Use this workflow when a single IV estimate is not enough because effects are heterogeneous and selection may be on gains. It estimates the propensity score, checks its support, fits a separable marginal treatment effect (MTE) curve by local instrumental variables, derives the ATE, ATT, ATU, the marginal policy-relevant effect (MPRTE) and the effect of a policy that raises every propensity score, tests for essential heterogeneity and compares polynomial and joint-normal specifications.
---

Let \(D = 1[P(Z,X) \ge U_D]\) with \(U_D\) uniform. The marginal treatment effect \(\text{MTE}(x,u) = E[Y_1 - Y_0 \mid X=x, U_D=u]\) is the gain of people indifferent at resistance \(u\). It is identified as \(\partial E[Y\mid X=x, P=p]/\partial p\) at \(p = u\) (Heckman and Vytlacil 2005). With separability, \(E[Y\mid X,P] = X\beta_0 + PX(\beta_1-\beta_0) + K(P)\) and \(\text{MTE}(x,u) = x(\beta_1-\beta_0) + K'(u)\). Every treatment parameter is a weighted average of the MTE: the ATE weights all \(u\) equally, the ATT puts weight \(\Pr(P>u)/E[P]\) on low resistance, and the IV estimand uses weights set by the instrument.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Binary treatment (here college); instruments; controls</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; who gains, and at which margin</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Instruments in the choice probit; support of P; source of variation</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; relevant, partial support</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Polynomial local IV; extrapolation warning; heterogeneity test</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">OLS, IV with P, ATE, ATT, ATU, MPRTE, PRTE</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Essential heterogeneity; normal model slope; MTE slope</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Polynomial degree, normal model, trimming</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">MTE curve and the weights behind ATT and ATU</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `lwage` | Log hourly wage in 1976 |
| `educ` | Years of schooling; treatment is `educ >= 13` (any college) |
| `nearc4`, `nearc2` | Grew up near a four-year, two-year college |
| `black`, `smsa`, `smsa66`, `south66` | Race and region of residence in 1976 and 1966 |
| `momdad14`, `sinmom14` | Lived with both parents, with a single mother at age 14 |
| `age76`, `region66` | Age in 1976; census region in 1966 (categorical) |

Download the example data, [card_schooling.csv](examples/card_schooling.csv), and the replication script, [mte_replication.py](examples/mte_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("card_schooling.csv").read()
spec = dict(y="lwage", treatment="educ", threshold=13, instruments=["nearc4", "nearc2"],
            x=["black", "smsa", "smsa66", "south66", "momdad14", "sinmom14", "age76"], categorical=["region66"],
            degree=2, trim=0.01, shift=0.05, boot=100)
r = oes.run("mte", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The treatment is any college education (13 or more years of schooling). Proximity to a college lowers its cost, so it shifts the probability of going; the MTE asks how the wage gain varies with the unobserved reluctance to go.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The two proximity instruments are jointly significant in the choice probit (LR 14.5, p < 0.001). The propensity score overlaps for college-goers and others between 0.13 and 0.80, and 2,948 of 3,010 men lie inside it. Only 6.5% of the variance of the propensity score comes from the instruments; the rest comes from the controls, so the separability assumption carries most of the identification.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The instruments move P, so local IV is possible, but the support stops short of 0 and 1. The tree fits a quadratic MTE and warns that ATE, ATT and ATU use the curve outside the support. The heterogeneity test does not reject a flat MTE (p = 0.27).
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

OLS gives a college premium of 0.119 log points. IV with the propensity score gives 0.422 (s.e. 0.202). The MTE-based ATE is 0.521 (s.e. 0.215); the ATT is -0.359 and the ATU 1.422, both with standard errors above 0.7, so their gap is not precisely estimated. The marginal policy-relevant effect is 0.541 (s.e. 0.215) and a policy that raised every propensity by 5 points would yield 0.626 per extra college-goer.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Neither test detects essential heterogeneity: the quadratic term has p = 0.27 and the normal model's slope has p = 0.61. The estimated curve still rises by 2.26 log points across the support, which would mean that the men most reluctant to attend would gain most, but the tests say the data cannot distinguish this from a flat curve.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The parameters depend on the specification. The normal selection model gives an ATE of 0.514 and a smaller gap between ATT (0.396) and ATU (0.634). A cubic K(P) gives an ATE of 0.398; a quartic gives -0.152. Only the MPRTE is stable, between 0.50 and 0.56 across all variants, because it uses the MTE where the data are.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Marginal treatment effect", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The quadratic MTE runs from -0.72 at u = 0.13 to 1.53 at u = 0.80. The weights show why the parameters differ: the ATT weight is 1.98 at low resistance and zero at the top, the ATU weight the reverse. With a rising curve the ATT falls below the ATE and the ATU above it.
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

Local IV estimates of the return to college for men in the NLSYM put the marginal policy-relevant effect at 0.54 log points (s.e. 0.21), stable across specifications. Average effects that need the curve outside the observed support of the propensity score (0.13 to 0.80) depend on the polynomial, and we find no significant evidence of selection on gains.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap uses seed 2011 and holds the first-stage propensity score fixed. The data are Card's 3,010-man sample; the proximity instruments are modest predictors of college, so standard errors are large.
</div>

## Common mistakes

- Reporting ATE, ATT and ATU without saying they extrapolate outside the support of P.
- Calling the MTE identified when the variation in P comes almost entirely from the controls.
- Reading a rising or falling point estimate of the MTE as selection on gains when the heterogeneity test does not reject.
- Choosing the polynomial degree to obtain a preferred ATE.
- Comparing the IV estimate with the ATE as if both had the same weights.
- Bootstrapping the outcome equation only and calling the standard errors complete.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Where does the variation in P come from? | Stage 2. |
| Is the MTE identified where it is reported? | Stages 2 and 7. |
| Is there essential heterogeneity? | Stage 5. |
| Does the curve depend on the polynomial? | Stage 6. |
| Why do ATE, ATT, ATU and IV differ? | Stage 7. |

**References.** Heckman, J. J. and Vytlacil, E. (2005), "Structural Equations, Treatment Effects, and Econometric Policy Evaluation," *Econometrica* 73(3), 669-738. Heckman, J. J., Urzua, S. and Vytlacil, E. (2006), "Understanding Instrumental Variables in Models with Essential Heterogeneity," *Review of Economics and Statistics* 88(3), 389-432. Carneiro, P., Heckman, J. J. and Vytlacil, E. J. (2011), "Estimating Marginal Returns to Education," *American Economic Review* 101(6), 2754-2781. Heckman, J. J., Schmierer, D. and Urzua, S. (2010), "Testing the Correlated Random Coefficient Model," *Journal of Econometrics* 158(2), 177-203. Brinch, C. N., Mogstad, M. and Wiswall, M. (2017), "Beyond LATE with a Discrete Instrument," *Journal of Political Economy* 125(4), 985-1039. Card, D. (1995), "Using Geographic Variation in College Proximity to Estimate the Return to Schooling," in Christofides, Grant and Swidinsky (eds.), *Aspects of Labour Market Behaviour*, University of Toronto Press, 201-222.
