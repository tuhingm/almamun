title: Panel Smooth Transition Regression Workflow (PSTR)
short: PSTR
when: You think the slopes of a panel regression change smoothly with an observed variable, such as unemployment, debt or firm size, and need linearity tests, the PSTR estimates, misspecification tests and robustness a paper reports
data: U.S. state production data (Munnell), 48 states, 1970-1986
tools: Python · OES engine
oes: pstr
lead: Use this guide when one fixed-effects slope for every unit and period seems too restrictive and you can name the variable that should shift it. The panel smooth transition regression of González, Teräsvirta and van Dijk lets each slope move between two values as the transition variable crosses a threshold, smoothly or sharply. A paper has to test linearity first, choose the transition variable, estimate the model, report marginal effects across the transition variable, test for remaining nonlinearity and parameter constancy, and compare with linear and threshold models. The OES workflow runs this chain.
---

## The workflow

\[
y_{it} = \mu_i + \beta_0' x_{it} + \beta_1' x_{it}\, g(q_{it}; \gamma, c) + u_{it}, \qquad g(q; \gamma, c) = \frac{1}{1 + \exp\{-(\gamma/s_q)(q - c)\}} .
\]

The transition function \(g\) runs from 0 to 1 as the transition variable \(q\) rises past the location \(c\); \(\gamma\) sets how sharp the change is (scaled by the standard deviation \(s_q\)). A very large \(\gamma\) gives Hansen's (1999) panel threshold model. The effect of each regressor at a given \(q\) is \(\beta_0 + \beta_1 g(q)\). The model is estimated by nonlinear least squares after removing unit means.

| Variable | Definition |
|---|---|
| `log_gsp` | log gross state product |
| `log_pcap` | log public capital |
| `log_pc` | log private capital |
| `log_emp` | log employment |
| `unemp` | unemployment rate, % (transition variable) |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; cross-sectional dependence; slope heterogeneity |
| 2. Specification | Linearity tests for each candidate transition variable (LM, LM_F, cluster-robust Wald) |
| 3. Estimation | PSTR coefficients; marginal effects at quantiles of the transition variable |
| 4. Diagnostics | No remaining nonlinearity; parameter constancy; residual CD |
| 5. Robustness | Linear FE; sharp threshold; another transition variable; subperiods |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("produc.csv").read()
spec = dict(y="log_gsp", x=["log_pcap", "log_pc", "log_emp"], transition="unemp", alt_transition=["log_pcap"], unit="state", time="year")
r = oes.run("pstr", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Unemployment ranges from 2.8 to 18 per cent across states and years, wide enough to move a transition function. All variables are strongly correlated across states (mean absolute correlations near 0.9), and the Pesaran-Yamagata test rejects equal slopes across states (p < 0.001). A PSTR is one way to make that heterogeneity systematic.
</div>

## Step 2: linearity tests

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

The standard LM and LM_F tests reject linearity strongly for both candidates, unemployment and public capital (p < 0.001). The cluster-robust Wald test, which allows for heteroskedasticity and serial correlation within states, tells a different story. The first-order tests no longer reject (p = 0.19 for unemployment and 0.18 for public capital); only the third-order versions do (p = 0.005 and 0.004). Much of the apparent nonlinearity in the standard tests comes from treating 17 correlated years per state as independent.
</div>

## Step 3: estimates and marginal effects

```python
oes.show(r, "Step 3")
oes.plot(r, "Marginal effects", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The estimated transition is very smooth (\(\gamma = 0.92\)) and centred at 6.3 per cent unemployment. None of the regime-change coefficients \(\beta_1\) is significant with clustered standard errors. The marginal effects barely move: the output elasticity of employment rises from 0.76 at 3.6 per cent unemployment to 0.79 at 11 per cent, and that of private capital falls from 0.31 to 0.27, both well inside their standard errors. Public capital has no significant effect at any level of unemployment. The PSTR lowers the residual sum of squares from 1.153 to 1.095.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

A second transition is not needed (cluster-robust p = 0.29). Parameter constancy over time is strongly rejected (p < 0.001), and residual cross-sectional dependence is high (CD = 31.7). The coefficients drift over 1970-1986 in a way that unemployment does not capture, and common shocks across states remain in the errors.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

A sharp threshold at 7.1 per cent unemployment gives the same small differences between regimes. With public capital as the transition variable the fit is better (SSR 1.046) and the regimes differ more: the private-capital elasticity falls from 0.24 to 0.10 and the employment elasticity rises from 0.84 to 1.08 in states with a large public capital stock. Because public capital mostly measures state size, that pattern is hard to interpret causally. The coefficients also change a lot between 1970-1978 and 1979-1986, which matches the failed constancy test.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We test whether the output elasticities of public capital, private capital and employment in U.S. states (1970-1986) vary with the unemployment rate, using a panel smooth transition regression. Standard LM tests reject linearity (p < 0.001), but cluster-robust versions reject only the third-order test (p = 0.005). The estimated transition is smooth and centred at 6.3 per cent unemployment, and none of the regime-specific changes in the elasticities is significant. The employment elasticity is between 0.76 and 0.79 and the private-capital elasticity between 0.27 and 0.31 across the range of unemployment, and public capital has no significant effect. Parameter constancy over time is rejected and residual cross-sectional dependence is strong, so the evidence for unemployment-dependent elasticities is weak.
</div>

| Report | What | Where |
|---|---|---|
| Data | Descriptives, CD, slope heterogeneity | Step 1 |
| Specification | Linearity tests, transition variable | Step 2 |
| Main result | PSTR estimates, marginal effects | Step 3 |
| Diagnostics | Remaining nonlinearity, constancy, residual CD | Step 4 |
| Robustness | Linear FE, threshold, other transition, subperiods | Step 5 |

**References.** Colletaz, G. and Hurlin, C. (2006), "Threshold Effects of the Public Capital Productivity: An International Panel Smooth Transition Approach," LEO Working Paper 2006-01. González, A., Teräsvirta, T. and van Dijk, D. (2005), "Panel Smooth Transition Regression Models," SSE/EFI Working Paper 604. Hansen, B. E. (1999), "Threshold Effects in Non-Dynamic Panels: Estimation, Testing, and Inference," *Journal of Econometrics* 93. Munnell, A. H. (1990), "Why Has Productivity Growth Declined? Productivity and Public Investment," *New England Economic Review*.
