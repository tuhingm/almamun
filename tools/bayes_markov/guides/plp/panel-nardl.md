title: Panel NARDL Workflow (Asymmetric Pooled Mean Group)
short: Panel NARDL
when: You want to know whether a panel of countries or firms responds differently to increases and decreases of a variable, in the short and long run, and need the chain of tests a panel paper reports
data: OECD gasoline demand, 18 countries, 1960-1978 (Baltagi and Griffin)
tools: Python · OES engine
oes: panel_nardl
lead: Use this guide when the effect of a rise may differ from the effect of a fall, as for oil prices, exchange rates or interest rates, and you have a panel with a long enough time dimension for ARDL dynamics. The panel NARDL splits the regressor into partial sums of increases and decreases and estimates the long run by pooled mean group. A paper has to show panel unit-root and cross-sectional dependence tests, justify pooling, report the asymmetric long run, the short run, asymmetry tests and multipliers, check the residuals and compare estimators. The OES workflow runs this chain.
---

## The workflow

For unit \(i\), the regressor \(x_{it}\) is split into \(x^+_{it} = \sum_{s\le t} \max(\Delta x_{is}, 0)\) and \(x^-_{it} = \sum_{s\le t} \min(\Delta x_{is}, 0)\) (Shin, Yu and Greenwood-Nimmo 2014). The panel ARDL(1,1) in error-correction form is

\[
\Delta y_{it} = \phi_i\left(y_{i,t-1} - \theta^+ x^+_{i,t-1} - \theta^- x^-_{i,t-1} - \theta_z' z_{i,t-1}\right) + \gamma^+_i \Delta x^+_{it} + \gamma^-_i \Delta x^-_{it} + \gamma_{zi}'\Delta z_{it} + \mu_i + \varepsilon_{it} .
\]

PMG pools the long run \(\theta\) and lets the speed of adjustment and the short run differ by unit (Pesaran, Shin and Smith 1999).

| Variable | Definition |
|---|---|
| `lgaspcar` | log gasoline consumption per car |
| `lrpmg` | log real gasoline price (asymmetric) |
| `lincomep` | log real income per capita |
| `lcarpcap` | log cars per capita |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; CIPS unit roots; CD and slope-homogeneity tests |
| 2. Specification | Hausman test of PMG against MG |
| 3. Estimation | PMG long run; mean-group short run; asymmetry tests; cumulative multipliers |
| 4. Diagnostics | CD on residuals; unit-level speeds of adjustment; residual autocorrelation |
| 5. Robustness | MG, DFE, symmetric PMG, fewer controls, CS-ARDL |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("gasoline.csv").read()
spec = dict(y="lgaspcar", x="lrpmg", controls=["lincomep", "lcarpcap"], unit="country", time="year", horizon=10)
r = oes.run("panel_nardl", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

CIPS does not reject a unit root in any variable in levels and rejects it in first differences, so all four are I(1). Cross-sectional dependence is strong (mean absolute correlations from 0.50 to 0.98), as expected for countries facing the same oil market, and slopes are heterogeneous. Both facts matter for the choice of estimator in steps 2 and 5.
</div>

## Step 2: pooling the long run

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

The Hausman test does not reject long-run homogeneity (p = 0.30), so PMG, which pools the long run, is preferred to mean group. With 19 years per country the test has limited power, which is why step 5 reports MG as well.
</div>

## Step 3: asymmetric long run, short run and multipliers

```python
oes.show(r, "Step 3")
oes.plot(r, "Cumulative multipliers", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

Price increases cut gasoline use per car by 0.38 per cent for each 1 per cent rise in the long run (s.e. 0.02), but price decreases raise it by only 0.11 per cent (s.e. 0.05). Long-run symmetry is rejected (Wald 32.7, p < 0.001), and short-run symmetry is rejected at 5 per cent (p = 0.046). Countries close 46 per cent of a gap each year, and 10 of 18 have a negative and significant speed of adjustment. The multipliers show the response to an increase almost complete in the first year (-0.36 of -0.38), while the response to a decrease builds slowly. Higher car ownership lowers use per car; income has no significant long-run effect once car ownership is controlled for.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

Cross-sectional dependence remains in the residuals (CD = 3.0, p = 0.003), though weaker (mean absolute correlation 0.22). No country's speed of adjustment is below -2, and only 2 of 18 show residual autocorrelation, so ARDL(1,1) is adequate for most.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The asymmetry is not robust. Mean group gives a larger response to increases than decreases (-0.40 against -0.23), but the difference is not significant (p = 0.31), and dynamic fixed effects even reverses the order. Without the income and car controls the PMG asymmetry disappears (p = 0.43). The symmetric PMG elasticity is -0.22. A careful paper would report the PMG asymmetry as suggestive and conditional on the controls, not as a robust finding.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate a panel NARDL model of gasoline consumption per car for 18 OECD countries (1960-1978) by pooled mean group, splitting the real gasoline price into cumulative increases and decreases. All variables are I(1) by the CIPS test, and the Hausman test supports pooling the long run (p = 0.30). In the PMG estimates, the long-run price elasticity is -0.38 for increases and -0.11 for decreases, and symmetry is rejected in the long run (p < 0.001) and the short run (p = 0.046). Countries close 46 per cent of a deviation each year. The asymmetry is not robust: mean-group and dynamic fixed-effects estimates do not reject symmetry, and it disappears without income and car ownership as controls. Residual cross-sectional dependence remains (CD = 3.0).
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, CD, slope heterogeneity | Step 1 |
| Pooling | Hausman PMG vs MG | Step 2 |
| Main result | Asymmetric long run, short run, multipliers | Step 3 |
| Diagnostics | Residual CD, unit speeds, autocorrelation | Step 4 |
| Robustness | MG, DFE, symmetric PMG, controls | Step 5 |

**References.** Baltagi, B. H. and Griffin, J. M. (1983), "Gasoline Demand in the OECD: An Application of Pooling and Testing Procedures," *European Economic Review* 22. Pesaran, M. H. (2007), "A Simple Panel Unit Root Test in the Presence of Cross-Section Dependence," *Journal of Applied Econometrics* 22. Pesaran, M. H., Shin, Y. and Smith, R. P. (1999), "Pooled Mean Group Estimation of Dynamic Heterogeneous Panels," *Journal of the American Statistical Association* 94. Shin, Y., Yu, B. and Greenwood-Nimmo, M. (2014), "Modelling Asymmetric Cointegration and Dynamic Multipliers in a Nonlinear ARDL Framework," in *Festschrift in Honor of Peter Schmidt*, Springer.
