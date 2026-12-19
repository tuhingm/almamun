title: MIDAS Regression Workflow (Mixed-Frequency Nowcasting)
short: MIDAS
when: You regress a quarterly variable on a monthly predictor and need the lag choice, the weighting scheme, tests of the weight restrictions, out-of-sample nowcasts and robustness that a MIDAS paper reports
data: U.S. quarterly GDP growth and monthly industrial production, 1985-2019
tools: Python · OES engine
oes: midas
lead: Use this guide when the dependent variable is quarterly and the predictor is monthly. Averaging the predictor to quarters throws away timing; one coefficient per month uses too many parameters. MIDAS regressions put a smooth weight function on the monthly lags. Referees ask how many lags, which weight function, whether the restriction is rejected against unrestricted lags (U-MIDAS) and against a plain quarterly average, whether the model nowcasts well out of sample, and how much the total effect moves with the choices. The OES workflow runs all of it.
---

## The workflow

With \(x^{(m)}_{t-j/3}\) the monthly predictor \(j\) months before the end of quarter \(t\),

\[
y_t = \alpha + \rho\, y_{t-1} + \beta \sum_{j=0}^{K-1} w_j(\theta)\, x^{(m)}_{t-j/3} + \varepsilon_t, \qquad \sum_j w_j(\theta) = 1 .
\]

The exponential Almon weights are \(w_j \propto \exp(\theta_1 j + \theta_2 j^2)\) and the beta weights follow a beta density on the lags (Ghysels, Santa-Clara and Valkanov 2004; Ghysels, Sinko and Valkanov 2007). Because the weights sum to one, \(\beta\) is the total effect of a sustained one-unit change in the predictor. The model is estimated by nonlinear least squares, profiling out the linear coefficients, with Newey-West standard errors.

| Variable | Definition |
|---|---|
| `gdp_growth` | real GDP, annualised quarterly growth, % (recorded in the last month of each quarter) |
| `ip_growth` | industrial production, annualised monthly growth, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Unit roots at each variable's own frequency; descriptives |
| 2. Specification | Number of monthly lags by BIC; Almon, beta, U-MIDAS and flat weights; F tests of the restrictions |
| 3. Estimation | MIDAS coefficients with HAC errors; the lag weights |
| 4. Diagnostics | Residual tests |
| 5. Robustness | Expanding-window nowcasts against U-MIDAS, flat weights and AR; other lag lengths and weights |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("nowcast_us.csv").read()
spec = dict(y="gdp_growth", x="ip_growth", time="date", weights="expalmon", max_k=18, ylags=1)
r = oes.run("midas", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Both series are stationary at their own frequency: GDP growth on its 139 quarterly observations and industrial production growth on 420 months. Monthly industrial production growth is three times as volatile as quarterly GDP growth, which is why weighting the months matters.
</div>

## Step 2: lags and weights

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

BIC chooses six monthly lags, the current and previous quarter; longer lags add nothing because their estimated weights are zero. All four weighting schemes fit about equally well (R-squared 0.42 to 0.45). The F test does not reject the exponential Almon restriction against U-MIDAS (p = 0.67), so the smooth weights lose nothing. Flat weights, the plain quarterly average, are rejected only at the 10 per cent level (p = 0.066), so the evidence that timing within the quarter matters is weak for this pair of series.
</div>

## Step 3: estimates and weights

```python
oes.show(r, "Step 3")
oes.plot(r, "MIDAS lag weights", size=(6, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The total effect is 0.34 (HAC s.e. 0.05): a sustained 1-point rise in annualised industrial production growth goes with 0.34 points more GDP growth. The weights are hump-shaped and peak two months back, the first month of the current quarter, which is what the time aggregation of growth rates implies. The U-MIDAS coefficients in the last column follow the same shape, which is the visual version of the F test in step 2. Lagged GDP growth is not significant once industrial production is in the model.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The residuals show no autocorrelation (Ljung-Box p = 0.29), no ARCH (p = 0.92) and are close to normal (Jarque-Bera p = 0.71). The HAC standard errors are a precaution rather than a necessity here.
</div>

## Step 5: robustness and out-of-sample nowcasts

```python
oes.show(r, "Step 5")
oes.plot(r, "Out-of-sample", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

In expanding-window nowcasts over the last 56 quarters the MIDAS model beats an AR(1) without industrial production (relative RMSE 0.89), but the plain quarterly average does better than either MIDAS scheme (RMSE 1.84 against 2.08). None of the differences is significant (Diebold-Mariano p between 0.12 and 0.36). The total effect is 0.34 with 9 or 12 lags and 0.33 with beta weights; only three lags, which cut off part of the quarter, give a smaller 0.23. The honest conclusion is that industrial production helps to nowcast GDP, while the gain from estimating the weights is small for this predictor.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We nowcast quarterly U.S. GDP growth with a MIDAS regression on monthly industrial production growth (1985-2019). BIC selects six monthly lags. With exponential Almon weights the total effect is 0.34 (Newey-West s.e. 0.05), and the weights peak in the first month of the quarter. The parametric weights are not rejected against unrestricted monthly coefficients (F p = 0.67), while flat weights are rejected only at the 10 per cent level (p = 0.07). Out of sample, the MIDAS nowcast improves on an autoregression (relative RMSE 0.89), but a regression on the quarterly average performs at least as well (Diebold-Mariano p = 0.13). The total effect is between 0.33 and 0.35 for 6 to 12 lags and either weighting scheme.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots at each frequency, descriptives | Step 1 |
| Specification | Lags, weighting schemes, restriction tests | Step 2 |
| Main result | Total effect, weights | Step 3 |
| Diagnostics | Residual tests | Step 4 |
| Robustness | Out-of-sample nowcasts, other lags and weights | Step 5 |

**References.** Andreou, E., Ghysels, E. and Kourtellos, A. (2013), "Should Macroeconomic Forecasters Use Daily Financial Data and How?" *Journal of Business and Economic Statistics* 31. Clements, M. P. and Galvão, A. B. (2008), "Macroeconomic Forecasting with Mixed-Frequency Data," *Journal of Business and Economic Statistics* 26. Foroni, C., Marcellino, M. and Schumacher, C. (2015), "Unrestricted Mixed Data Sampling (MIDAS)," *Journal of the Royal Statistical Society A* 178. Ghysels, E., Santa-Clara, P. and Valkanov, R. (2004), "The MIDAS Touch: Mixed Data Sampling Regression Models," working paper. Ghysels, E., Sinko, A. and Valkanov, R. (2007), "MIDAS Regressions: Further Results and New Directions," *Econometric Reviews* 26.
