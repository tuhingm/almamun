title: Threshold VAR with an Endogenous Threshold (Copula Control Function)
short: TVAR, endogenous threshold
when: The regime in your threshold VAR is set by the current value of a variable that reacts to the same shocks, such as the output gap, expected inflation or financial stress, and you want the threshold and the regime responses without endogeneity bias
data: US quarterly data, 1960Q1-2019Q4: PCE inflation, the federal funds rate and the CBO output gap
tools: Python · OES engine
oes: tvar_copula
lead: Use this guide when your paper asks whether monetary policy, fiscal policy or credit shocks work differently in two regimes, and the regime is decided by a variable measured in the same quarter. A standard threshold VAR either uses a lagged threshold variable, which rules out a switch on impact, or treats the current value as exogenous, which biases the threshold when that variable moves with the shocks. Christopoulos, McAdam and Tzavalis (ECB Working Paper 3263, 2026) add a Gaussian-copula control function of the threshold variable to each regime, which removes the bias. The OES workflow tests the series, estimates the threshold with and without the correction, tests linearity by bootstrap and exogeneity by Wald, reports regime responses with bootstrap bands, checks the copula, and re-runs the model with other controls, lags, trimming and samples.
---

## The model

Two regimes are set by the current value of the threshold variable \(z_t\):

\[
y_t = A^{(1)}Y_{t-1} + \Lambda^{(1)}z^{(1)\star}_t + \varepsilon^{(1)}_t \ \text{ if } z_t\le\delta ,\qquad
y_t = A^{(2)}Y_{t-1} + \Lambda^{(2)}z^{(2)\star}_t + \varepsilon^{(2)}_t \ \text{ if } z_t>\delta ,
\]

with \(Y_{t-1}=(1,y_{t-1}',\dots,y_{t-p}')'\). If \(z_t\) is correlated with the VAR innovations, least squares that ignores it estimates both \(\delta\) and \(A^{(i)}\) with bias. Under a Gaussian copula the conditional mean of the innovation given \(z_t\) is linear in \(z^{(i)\star}_t=\Phi^{-1}(F^{(i)}(z_t))\), the normal score of the regime-truncated distribution of \(z_t\), so adding that score as a regressor (the control function) removes the bias. The distribution of \(z_t\) is estimated by its empirical CDF, with no parametric form. The threshold minimises the total residual sum of squares over a grid, linearity is tested by a likelihood ratio with a bootstrap p-value (the threshold is not identified under the null), and \(\Lambda^{(i)}=0\) is a Wald test of exogeneity.

| Symbol | Variable | Definition |
|---|---|---|
| \(y_t\) | `inflation`, `fedfunds` | PCE inflation, %; federal funds rate, % |
| \(z_t\) | `output_gap` | CBO output gap, % of potential (current quarter) |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots |
| 2. Specification | Lag order (AIC), trimming, grid, bootstrap |
| 3. Estimation | Threshold with and without the copula control; linearity and exogeneity tests; regime coefficients; regime impulse responses |
| 4. Diagnostics | Residual tests by regime; copula checks (rank correlation, Hermite term) |
| 5. Robustness | No control, Hermite control, trimming, lag length, trimmed samples |

<div class="write" markdown="1">
**How to write it: the model**

We estimate a two-regime threshold VAR in inflation and the federal funds rate, 1960Q1-2019Q4, in which the regime is set by the current output gap. Because the output gap responds to the same shocks as inflation and the policy rate, we treat it as an endogenous threshold variable and add a Gaussian-copula control function in each regime (Christopoulos, McAdam and Tzavalis 2026). The threshold is estimated by concentrated least squares over a grid between the 10th and 90th percentiles of the output gap; linearity is tested with a moving-block bootstrap, and exogeneity of the threshold variable with a Wald test on the control-function coefficients.
</div>

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("taylor.csv").read()
spec = dict(vars=["inflation", "fedfunds"], threshold_var="output_gap", time="date", maxlag=4, boot=199)
r = oes.run("tvar_copula", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

The output gap is stationary, as a threshold variable must be. Inflation and the funds rate behave like unit-root processes over this sample. Like the paper, the VAR is estimated in levels, which keeps the impulse responses consistent if the variables are cointegrated; a paper should say so.
</div>

## Step 2: specification

The AIC picks four lags. The threshold grid has 60 points between the 10th and 90th percentiles of the output gap, so each regime keeps at least 10% of the quarters. The linearity test and the threshold confidence set use 199 moving-block bootstrap draws with blocks of \(T^{1/3}\approx 6\) quarters.

## Step 3: estimation

```python
oes.show(r, "Threshold and regimes")
oes.show(r, "Tests")
oes.show(r, "Impulse responses")
oes.plot(r, ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

With the copula control the threshold is an output gap of 0.13%, which splits the sample into slack (129 quarters) and expansion (107 quarters). Ignoring the endogeneity puts the threshold at -0.34%, a shift of almost half a percentage point. The 90% confidence set runs from -0.52 to 0.13 and is not connected. Linearity is rejected (likelihood ratio 116.5, bootstrap p = 0.005). Exogeneity of the output gap is rejected jointly (Wald 11.5, p = 0.02), mainly in the slack regime (p = 0.02), so the correction matters. The regimes differ most in the policy response: after an inflation shock, the funds rate peaks at 1.51 points in expansions but barely moves in slack (peak -0.20).
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The residuals show no autocorrelation in the slack regime (portmanteau p = 0.59) and only mild autocorrelation in the funds-rate equation in expansions (Ljung-Box p = 0.02). The funds-rate residuals are fat-tailed, as is usual for policy rates. After the control, the residuals are unrelated to the output gap (rank correlations below 0.07). In expansions, however, the second Hermite term is significant (p < 0.001), so the dependence there is not fully Gaussian. The paper proposes the Hermite term as a robustness device, and Step 5 re-runs the model with it.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The copula-corrected threshold stays close to 0.1 with the Hermite term, with 15% trimming, with five lags and without the first or last tenth of the sample. With three lags it moves to -0.24. Without the control, the threshold falls to -0.34 and the high regime grows to 63% of the sample, which is the bias the method removes. Linearity is rejected in every row, and exogeneity of the output gap is rejected in every row where it is tested.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The estimated threshold for the output gap is 0.13% (90% bootstrap confidence set -0.52 to 0.13). Ignoring the endogeneity of the output gap would place the threshold at -0.34%. Linearity is rejected (bootstrap p = 0.005), and the Wald test rejects exogeneity of the output gap (p = 0.02). In expansions the federal funds rate responds strongly to inflation shocks (peak 1.51 points); in slack it does not. The threshold estimate is robust to a non-Gaussian (Hermite) correction, the trimming share, five lags and trimming either end of the sample.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots; the threshold variable is stationary | Step 1 |
| Specification | Lags, grid, bootstrap | Step 2 |
| Main result | Threshold with and without correction; linearity and exogeneity tests; regime responses | Step 3 |
| Diagnostics | Residual tests; copula checks | Step 4 |
| Robustness | Control function, trimming, lags, samples | Step 5 |

**Validation.** The paper's own data (a survey-based expected-inflation threshold and the excess bond premium) are not public in one file, so the OES code was checked on the paper's Monte Carlo design (bivariate TVAR(1), threshold variable uniform on [-4, 3], true threshold 1.25, regime-dependent endogeneity with correlations 0.8 and -0.7). In 200 samples of 500 observations the corrected threshold was unbiased (mean error 0.004), while least squares that ignores the endogeneity was biased by -3.2. The paper reports the same pattern (its Table 1). The bootstrap here keeps the regressors fixed (Hansen 1996), and the responses use a recursive (Cholesky) ordering rather than the paper's external-instrument identification.

**References.** Christopoulos, D., McAdam, P. and Tzavalis, E. (2026), "Threshold Endogeneity in Vector Autoregressions: Reassessing Monetary State Dependence," ECB Working Paper 3263. Chan, K. S. (1993), "Consistency and Limiting Distribution of the Least Squares Estimator of a Threshold Autoregressive Model," *Annals of Statistics* 21. Hansen, B. E. (1996), "Inference When a Nuisance Parameter Is Not Identified under the Null Hypothesis," *Econometrica* 64. Park, S. and Gupta, S. (2012), "Handling Endogenous Regressors by Joint Estimation Using Copulas," *Marketing Science* 31.
