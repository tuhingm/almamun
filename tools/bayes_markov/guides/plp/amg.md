title: Augmented Mean Group (AMG)
short: AMG
when: You estimate slopes that differ by country in a macro panel where all countries are hit by the same unobserved shocks, such as gasoline demand across OECD countries
data: Gasoline demand in 18 OECD countries, 1960-78 (Baltagi and Griffin 1983)
tools: Python · OES engine · statsmodels
oes: amg
lead: Use this guide when your panel has heterogeneous slopes and cross-sectional dependence from common shocks, and you want an estimator that is simple and transparent. The augmented mean group estimator (Eberhardt and Teal 2010; Bond and Eberhardt 2013) first estimates the common dynamic process from year effects in a pooled first-difference regression, then adds it to every country regression and averages the country slopes. The guide tests for dependence and heterogeneity, compares AMG with mean group and CCE mean group, reads the common process and the spread of country slopes, and writes up the results.
---

## The model

For country \(i\) and year \(t\),

\[
y_{it} = \alpha_i + \beta_i' x_{it} + u_{it}, \qquad u_{it} = \lambda_i' f_t + \varepsilon_{it},
\]

where \(f_t\) are unobserved common factors (oil shocks, technology, world demand) with country-specific loadings \(\lambda_i\). If the factors also drive \(x_{it}\), pooled estimators and the Pesaran-Smith mean group are biased. AMG proceeds in two stages:

1. Pooled regression in first differences with year dummies, \(\Delta y_{it} = \beta'\Delta x_{it} + \sum_t c_t \Delta D_t + e_{it}\). The coefficients \(\hat c_t\) trace the **common dynamic process** \(\hat\mu_t\), an estimate of the average evolution of the unobserved factors.
2. Country regressions in levels with \(\hat\mu_t\) as an extra regressor, \(y_{it} = a_i + b_i' x_{it} + d_i \hat\mu_t + e_{it}\) (or with \(\hat\mu_t\) subtracted from \(y_{it}\), imposing \(d_i = 1\)). The AMG estimate is the average \(\bar b = N^{-1}\sum_i b_i\), with standard error \(s_b/\sqrt N\).

<div class="read" markdown="1">
**Three checks before you trust AMG**

1. **Is there cross-sectional dependence?** The Pesaran (2015) CD test tells you whether common shocks matter. Without dependence, the plain mean group is enough.
2. **Are the slopes heterogeneous?** The Pesaran-Yamagata test tells you whether averaging country slopes is needed at all.
3. **Is N large enough for the average?** The standard error uses the spread of N country estimates; with fewer than about 15 units it is unreliable.
</div>

<div class="write" markdown="1">
**How to write it: the model**

We estimate the long-run demand for gasoline per car in 18 OECD countries over 1960-78 with the augmented mean group estimator (Eberhardt and Teal 2010; Bond and Eberhardt 2013). Each country has its own income, price and car-ownership elasticities. Common shocks are captured by a common dynamic process, estimated from the year effects of a pooled first-difference regression and included as an additional regressor in every country regression. We report the average of the country elasticities with nonparametric standard errors.
</div>

## Load the data and test for dependence and heterogeneity

```python
import numpy as np
import pandas as pd
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("gasoline.csv").read()
df = pd.read_csv("gasoline.csv")
print(f"{df.country.nunique()} countries, {df.year.min()}-{df.year.max()}")
print(df[["lgaspcar", "lincomep", "lrpmg", "lcarpcap"]].describe().round(3).loc[["mean", "std", "min", "max"]])
spec = dict(y="lgaspcar", x=["lincomep", "lrpmg", "lcarpcap"], unit="country", time="year")
r = oes.run("amg", data, spec)
oes.show(r, "Cross-sectional dependence")
```

<div class="read" markdown="1">
**How to read it**

The panel is balanced: 18 countries, 19 years each. All four variables are strongly cross-sectionally dependent: the CD statistics range from 18.9 (gasoline use per car) to 53.0 (cars per capita), and the mean absolute correlation across country pairs is 0.98 for income and car ownership. These two variables share a common trend in every country, exactly the situation where a common factor drives both the regressors and the error. The Pesaran-Yamagata test rejects homogeneous slopes (adjusted delta = 17.0, p < 0.001), so a pooled estimator with one slope per variable is not appropriate.
</div>

## AMG next to mean group and CCE mean group

```python
oes.summary(r)
oes.show(r, "Augmented mean group")
mg = r["tables"][2]
cce = oes.run("mg", data, dict(spec, method="cce"))
comp = pd.DataFrame({"MG": [x[1] for x in mg["rows"]], "CCE-MG": [x[1] for x in cce["tables"][0]["rows"][:3]],
                     "AMG": [x[1] for x in r["tables"][0]["rows"][:3]]}, index=spec["x"])
print(comp.round(3))
```

<div class="read" markdown="1">
**How to read it**

The AMG income elasticity is 0.13 (s.e. 0.10) and is not significant, the price elasticity is -0.22 (s.e. 0.04) and the car-ownership elasticity is -0.61 (s.e. 0.06). The coefficient on the common dynamic process averages 0.94, close to one, so the countries follow the common trend almost one for one. The Pesaran-Smith mean group, which ignores the common factor, gives a much larger income elasticity (0.35) and a smaller car-ownership effect (-0.43). CCE mean group, which removes the factors with cross-section averages, gives 0.29 for income, -0.20 for price and -0.72 for car ownership. The income elasticity is the coefficient that moves most across estimators, which is expected: income trends together across countries, so its effect is hard to separate from the common factor.
</div>

## The common dynamic process

```python
oes.plot(r, "Common dynamic process", ncols=1, size=(6.5, 3))
imp = oes.run("amg", data, dict(spec, cdp="imposed"))
print("AMG with the common process imposed (unit coefficient):")
print(pd.DataFrame([x[:3] for x in imp["tables"][0]["rows"]], columns=["", "coef", "s.e."]).set_index(""))
```

<div class="read" markdown="1">
**How to read it**

The common dynamic process is the cumulated year effect from the first-difference regression, set to zero in 1960. It traces how gasoline use per car moved in all countries together after the regressors are accounted for, including the fall after the 1973 oil shock. Imposing a unit coefficient on it, instead of estimating one per country, changes the price and car-ownership elasticities very little (-0.20 and -0.62) and lowers the income elasticity to 0.04. The two versions agree that price and car ownership matter and that the income effect is small and imprecise once common shocks are removed.
</div>

## How different are the countries?

```python
oes.show(r, "Distribution of unit slopes")
oes.plot(r, "Unit slopes", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

The average hides a wide spread. Country income elasticities range from -0.70 to 0.92 with a standard deviation of 0.43, and half of them are positive. Price elasticities are negative in 17 of the 18 countries and range from -0.51 to 0.07. Car ownership lowers gasoline use per car in every country, which fits the idea that additional cars are driven less. When the spread is this large, report it next to the average: the average says what happens in a typical country, not in each one.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

Gasoline demand per car is strongly cross-sectionally dependent across the 18 countries (CD statistics between 19 and 53) and the slopes differ by country (Pesaran-Yamagata adjusted delta = 17.0, p < 0.001). The augmented mean group estimates give a price elasticity of -0.22 (s.e. 0.04) and a car-ownership elasticity of -0.61 (s.e. 0.06); the income elasticity of 0.13 is not significant (s.e. 0.10). Countries follow the common dynamic process almost one for one (average coefficient 0.94). The mean group estimator without the common process puts the income elasticity at 0.35, which suggests that ignoring common shocks attributes part of the common trend to income.
</div>

| Report | What | Where |
|---|---|---|
| Model | Country regressions, the common dynamic process, how it enters | Step 1 |
| Data | Cross-sectional dependence and slope heterogeneity tests | Step 2 |
| Estimates | AMG with nonparametric standard errors; MG and CCE-MG for comparison | Step 3 |
| Common process | Its path; regressor versus imposed | Step 4 |
| Heterogeneity | Distribution of country slopes | Step 5 |

**References.** Eberhardt, M. and Teal, F. (2010), "Productivity Analysis in Global Manufacturing Production," Oxford Department of Economics Discussion Paper 515. Bond, S. and Eberhardt, M. (2013), "Accounting for Unobserved Heterogeneity in Panel Time Series Models," University of Oxford. Eberhardt, M. (2012), "Estimating Panel Time-Series Models with Heterogeneous Slopes," *Stata Journal* 12. Pesaran, M. H. (2006), "Estimation and Inference in Large Heterogeneous Panels with a Multifactor Error Structure," *Econometrica* 74. Pesaran, M. H. and Yamagata, T. (2008), "Testing Slope Homogeneity in Large Panels," *Journal of Econometrics* 142. Baltagi, B. and Griffin, J. (1983), "Gasoline Demand in the OECD," *European Economic Review* 22.
