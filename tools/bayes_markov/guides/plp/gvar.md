title: Global VAR (GVAR)
short: Global VAR
when: You want to trace how a shock in one country spreads to many others, with too many countries for one unrestricted VAR
data: Output per head and saving rates in 10 economies, 1960-85, weighted by GDP
tools: Python · OES engine
oes: gvar
lead: Use this guide when a question is about spillovers across many countries, such as how a US output shock reaches Canada, Japan or India. A VAR in all countries at once has far too many coefficients. The global VAR of Pesaran, Schuermann and Weiner (2004) solves this by giving each country a small VAR augmented with "foreign" variables, which are weighted averages of the other countries, and then stacking the country models into one global model. The guide builds the weights, estimates the country models, checks that the foreign variables absorb the common movement, checks stability, and reads the generalised impulse responses.
---

## The model

Each country \(i = 1,\dots,N\) has a VARX\(^*(p,q)\) model in its own variables \(x_{it}\) and foreign variables \(x^*_{it} = \sum_{j} w_{ij} x_{jt}\), where \(w_{ii}=0\) and each row of weights sums to one:

\[
x_{it} = a_{i0} + a_{i1} t + \sum_{l=1}^{p}\Phi_{il}\,x_{i,t-l} + \Lambda_{i0}\,x^*_{it} + \sum_{l=1}^{q}\Lambda_{il}\,x^*_{i,t-l} + u_{it}.
\]

The foreign variables are treated as weakly exogenous, so each country model is estimated on its own by OLS. Because every \(x^*_{it}\) is a known linear function of the stacked vector \(x_t\), the country models stack into \(G_0 x_t = a_0 + a_1 t + \sum_l G_l x_{t-l} + u_t\), and the global VAR is \(x_t = G_0^{-1}(\dots)\). Responses to a shock are generalised impulse responses (Pesaran and Shin 1998), which use the covariance of all country residuals and do not depend on ordering.

<div class="read" markdown="1">
**Three checks before you trust a GVAR**

1. **Are the countries small relative to the foreign variables?** Weak exogeneity needs each country to have little effect on its own foreign average. A country with a large weight in everyone else's foreign variable, such as the US here, is the weak point.
2. **Do the foreign variables absorb the common movement?** Residual correlations across countries should be small once \(x^*\) is in the model.
3. **Is the global model stable?** Eigenvalues of the global VAR should lie inside the unit circle, with values close to one only where the data are integrated.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We estimate a global VAR (Pesaran, Schuermann and Weiner 2004; Dees, di Mauro, Pesaran and Smith 2007) for 10 economies over 1960-85. Each country model is a VARX*(1,1) in log real GDP per head and the saving rate, with a constant and a linear trend. Foreign variables are weighted averages of the other countries, with weights proportional to each country's average real GDP. The country models are estimated by OLS treating the foreign variables as weakly exogenous, then stacked into one 20-variable VAR. We report generalised impulse responses to a one standard deviation shock to US output.
</div>

## Data and weights

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # the engine is the folder oes/engine of this website

df = pd.read_csv("gvar_growth.csv")
print(df.groupby("country")[["log_gdp_pc", "saving_rate", "output"]].mean().round(2))

data = open("gvar_growth.csv").read()
spec = dict(vars=["log_gdp_pc", "saving_rate"], unit="country", time="year", weights="output",
            p=1, q=1, form="levels", trend="yes", shock_unit="USA", shock_var="log_gdp_pc", horizon=10)
r = oes.run("gvar", data, spec)
oes.summary(r)
oes.show(r, "Weights used")
```

<div class="read" markdown="1">
**How to read it**

Weights proportional to average real GDP make the US the dominant foreign economy: it has a weight between 0.43 and 0.49 in every other country's foreign variables, and Japan is second at about 0.13. Trade or financial weights are the usual choice in applied work; GDP weights are a simple stand-in when bilateral data are not at hand. The global model has 10 countries times 2 variables, so 20 equations, estimated on the 26 years in which all countries are observed.
</div>

## Country models and the foreign variables

```python
oes.show(r, "Country models")
oes.show(r, "Average pairwise")
```

<div class="read" markdown="1">
**How to read it**

The impact elasticity is the contemporaneous effect of a foreign variable on its domestic counterpart. For output it is significant at 5 per cent for Australia (1.76), Japan (1.80) and France (0.54), and close for the UK (0.88, p = 0.06); for most countries' saving rates it is not significant. The cross-section correlation table is the key diagnostic. Output per head has an average pairwise correlation of 0.93 in levels and 0.29 in differences, but only -0.06 in the country residuals; for the saving rate it is -0.03. Once the foreign variables are in the model, little common movement is left in the errors, which is what the GVAR needs.
</div>

## Stability

```python
oes.show(r, "Eigenvalues")
```

<div class="read" markdown="1">
**How to read it**

The largest eigenvalue modulus is 0.95, so the global model is stable and the effects of shocks die out. Moduli close to one are expected because output per head is trending; with clearly integrated and cointegrated data, the usual practice is a VECMX\(^*\) for each country, which this engine does not estimate.
</div>

## Spillovers of a US output shock

```python
oes.show(r, "Generalised impulse responses")
oes.plot(r, "Responses of log_gdp_pc", ncols=1, size=(6.5, 3))
g = pd.DataFrame(r["tables"][1]["rows"], columns=r["tables"][1]["columns"]).set_index("Response of")
print((100 * g.loc[[i for i in g.index if i.endswith("log_gdp_pc")], ["h=0", "h=1", "h=2"]]).round(2))
```

<div class="read" markdown="1">
**How to read it**

A one standard deviation shock raises US output per head by 1.5 per cent on impact, 1.3 per cent a year later and 0.7 per cent after two years. Canada responds most, by 1.1 per cent on impact, and Australia's response peaks at 0.9 per cent after one year. Japan, Italy and the European countries respond little on impact (Japan and Italy slightly negatively) and by 0.2 to 0.7 per cent after two years; Korea hardly responds. India's output moves the other way (about -2 per cent on impact), which comes from the residual correlation in a model with a poor fit for India and should not be read as a structural effect. Generalised responses are not identified structural shocks: they show the typical joint movement that comes with a US output surprise.
</div>

## Levels or differences

```python
rd = oes.run("gvar", data, dict(spec, form="differences", trend="no"))
oes.summary(rd)
oes.show(rd, "Average pairwise")
```

<div class="read" markdown="1">
**How to read it**

In first differences the responses are of growth rates, not levels, and they die out within about three years; the largest eigenvalue modulus falls to 0.55. US growth rises by 1.9 percentage points on impact and Canada's by 1.3. The residual cross-section correlations stay close to zero. The sign pattern of the spillovers is the same as in levels, which is reassuring, but the differenced model throws away any long-run relationship between the countries.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

Conditioning on the foreign variables removes nearly all cross-country correlation: the average pairwise correlation of output per head falls from 0.93 in the data to -0.06 in the country residuals. The global model is stable, with a largest eigenvalue modulus of 0.95. A one standard deviation shock to US output per head raises US output by 1.5 per cent on impact and by 0.7 per cent after two years. The shock spreads most to Canada (1.1 per cent on impact) and Australia (0.9 per cent after one year), with smaller and later effects in Europe and Japan. A model in first differences gives the same pattern of spillovers. The foreign variables are assumed weakly exogenous; this is least plausible for the US, which has a weight of 0.43-0.49 in every other country's foreign variables.
</div>

| Report | What | Where |
|---|---|---|
| Model | Country VARX*(p,q), deterministic terms, weights | Step 1 |
| Weights | Weight matrix and its source | Step 2 |
| Diagnostics | Impact elasticities, cross-section correlations | Step 3 |
| Stability | Eigenvalue moduli of the global VAR | Step 4 |
| Spillovers | Generalised impulse responses | Step 5 |
| Robustness | Levels versus differences | Step 6 |

**References.** Pesaran, M. H., Schuermann, T. and Weiner, S. M. (2004), "Modeling Regional Interdependencies Using a Global Error-Correcting Macroeconometric Model," *Journal of Business and Economic Statistics* 22. Dees, S., di Mauro, F., Pesaran, M. H. and Smith, L. V. (2007), "Exploring the International Linkages of the Euro Area: A Global VAR Analysis," *Journal of Applied Econometrics* 22. Pesaran, M. H. and Shin, Y. (1998), "Generalized Impulse Response Analysis in Linear Multivariate Models," *Economics Letters* 58. Chudik, A. and Pesaran, M. H. (2016), "Theory and Practice of GVAR Modelling," *Journal of Economic Surveys* 30.
