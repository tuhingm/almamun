title: Natural Rate of Interest Workflow (Holston-Laubach-Williams)
short: HLW r-star
when: You want to estimate the natural rate of interest with a semi-structural state-space model and report the specification checks, the sensitivity to the signal-to-noise ratios and the robustness a paper on r* needs
data: U.S. quarterly GDP, PCE inflation and the federal funds rate, 1960-2019
tools: Python · OES engine · statsmodels
oes: hlw_rstar
lead: Use this guide when you need an estimate of the natural rate of interest, r*, the real rate consistent with output at potential and stable inflation. The Holston, Laubach and Williams (2017) model is the standard reference. Its estimate is imprecise and depends on choices the data cannot settle, so a paper has to show the starting regressions, the signal-to-noise ratios, the maximum likelihood estimates and their bounds, state-space diagnostics, one-sided and two-sided paths and how the end-of-sample value moves with each assumption. The OES workflow runs this chain.
---

## The workflow

Output \(y_t\) (100 × log real GDP) is potential output plus a gap. The gap depends on its own lags and on the real-rate gap; inflation depends on its lags and on the output gap:

\[
\tilde y_t = a_{y1}\tilde y_{t-1} + a_{y2}\tilde y_{t-2} + \tfrac{a_r}{2}\textstyle\sum_{j=1}^{2}(r_{t-j} - r^*_{t-j}) + \varepsilon^{\tilde y}_t,
\qquad
\pi_t = b_\pi \pi_{t-1} + (1-b_\pi)\bar\pi_{t-2,t-4} + b_y \tilde y_{t-1} + \varepsilon^\pi_t .
\]

Potential output grows at trend rate \(g_t\), and \(r^*_t = g_t + z_t\), where \(g\) and \(z\) are random walks. The real rate is the policy rate minus expected inflation, the average of current and past three quarters of inflation. As in HLW, the ratios \(\lambda_g = \sigma_g/\sigma_{y^*}\) and \(\lambda_z = |a_r|\sigma_z/\sigma_{\tilde y}\) are fixed, because maximum likelihood pushes small trend variances to zero (the pile-up problem). HLW estimate them by median-unbiased methods; the workflow takes them as inputs and shows how much they matter.

| Variable | Definition |
|---|---|
| `log_gdp` | 100 × log real GDP (normalised to 0 in 1960Q1) |
| `pce_inflation` | PCE price inflation, annualised quarterly, % |
| `fedfunds` | effective federal funds rate, quarterly average, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots in output, inflation and the real rate |
| 2. Specification | Starting regressions on the HP gap; log likelihood and r* over a grid of \(\lambda_g, \lambda_z\) |
| 3. Estimation | Maximum likelihood estimates; r*, g, z and the gap with bands, one- and two-sided |
| 4. Diagnostics | Forecast-error tests; variance stability; whether the bounds on \(a_r\) and \(b_y\) bind |
| 5. Robustness | No z; larger \(\lambda_g\) and \(\lambda_z\); sample ending in 2007; sample starting in 1970 |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("macro_quarterly.csv").read()
spec = dict(y="log_gdp", inflation="pce_inflation", rate="fedfunds", time="date", lambda_g=0.05, lambda_z=0.03)
r = oes.run("hlw_rstar", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Log GDP is I(1), as the model's random-walk potential output assumes. Inflation and the ex-ante real rate are close to the unit-root boundary: the ADF tests do not reject a unit root at 5 per cent, Phillips-Perron does, and KPSS rejects stationarity. That persistence is why the model lets r* drift: a constant natural rate would not fit a real rate that moves this slowly.
</div>

## Step 2: starting regressions and the signal-to-noise ratios

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

On the Hodrick-Prescott gap the IS curve has a negative real-rate coefficient (-0.015) and the Phillips curve a positive gap coefficient (0.14), the two signs the model needs to identify r*. The grid shows the central problem of the literature. The log likelihood barely changes across \(\lambda_z\) (by less than 0.6 points for each \(\lambda_g\)), but the end-of-sample r* goes from 0.40 to -2.66 per cent. The data do not pin down how much of the fall in the real rate is a fall in r*, so the choice of \(\lambda_z\) is an assumption the paper has to state and vary.
</div>

## Step 3: estimates and the natural rate

```python
oes.show(r, "Step 3")
oes.plot(r, "Natural rate", size=(7, 3))
oes.plot(r, "Trend growth", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The IS slope is \(a_r = -0.036\) (s.e. 0.013) and the Phillips-curve slope is \(b_y = 0.10\) (s.e. 0.011), both away from their bounds. The output gap is persistent (\(a_{y1} + a_{y2} = 0.94\)). The natural rate falls from about 1.4 per cent in the 1960s to 0.8 per cent in 2005 and to -0.13 per cent in 2019Q3. The fall comes from both parts: trend growth slows from 3.8 to 2.6 per cent and z falls further after 2008. The 95 per cent band at the end of the sample runs from -5.0 to 4.7, which says how little the data reveal about the level of r*. At the end of the sample the one-sided and two-sided estimates coincide by construction; earlier, the real-time path differs, for example 1.4 against 0.8 in 2005.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The GDP forecast errors are not autocorrelated (p = 0.69), but the inflation errors are (p = 0.014), so the Phillips curve leaves some dynamics out. Both sets of errors are far from normal, mostly because of 2008 and the oil shocks. The GDP error variance falls by more than half between the first and last third of the sample (the Great Moderation), while the inflation variance rises. HLW assume constant variances, so the paper should say this, or estimate on a shorter sample as in step 5. Neither bound binds, which means the IS curve and the Phillips curve both carry information.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

Every assumption moves the end-of-sample estimate. Without z, so that r* moves only with trend growth, it is 0.32 per cent. Doubling \(\lambda_g\) gives 0.00 and doubling \(\lambda_z\) gives -1.42. With the sample ending in 2007 the natural rate is 2.05 per cent, well above the full-sample value for the same quarter, which shows how much the post-crisis data drive the decline. Starting in 1970 gives 0.05. The robust finding is the direction: a natural rate about 1.5 points lower than in the 1960s, with most of the fall after 1990. The level in 2019 moves by about 1.7 points across reasonable assumptions.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate the U.S. natural rate of interest with the Holston, Laubach and Williams (2017) model on quarterly data for 1960-2019, fixing the signal-to-noise ratios at \(\lambda_g = 0.05\) and \(\lambda_z = 0.03\). The IS-curve real-rate coefficient is -0.036 (s.e. 0.013) and the Phillips-curve output-gap coefficient is 0.10 (s.e. 0.011). The natural rate falls from about 1.4 per cent in the 1960s to -0.1 per cent in 2019Q3, driven by slower trend growth and by the other determinant z after 2008. The estimate is imprecise: the 95 per cent band in 2019Q3 spans almost 10 points, and the end-of-sample value ranges from -1.4 to 0.3 per cent across alternative signal-to-noise ratios and specifications. Inflation forecast errors remain autocorrelated, and error variances change over the sample, which the constant-variance model does not capture.
</div>

| Report | What | Where |
|---|---|---|
| Data | Descriptives, unit roots | Step 1 |
| Specification | Starting regressions, grid of signal-to-noise ratios | Step 2 |
| Main result | MLE, r* path with bands, g and z | Step 3 |
| Diagnostics | Forecast-error tests, variance stability, bounds | Step 4 |
| Robustness | No z, other ratios, other samples | Step 5 |

**References.** Holston, K., Laubach, T. and Williams, J. C. (2017), "Measuring the Natural Rate of Interest: International Trends and Determinants," *Journal of International Economics* 108. Laubach, T. and Williams, J. C. (2003), "Measuring the Natural Rate of Interest," *Review of Economics and Statistics* 85. Stock, J. H. and Watson, M. W. (1998), "Median Unbiased Estimation of Coefficient Variance in a Time-Varying Parameter Model," *Journal of the American Statistical Association* 93. Lewis, K. F. and Vazquez-Grande, F. (2019), "Measuring the Natural Rate of Interest: A Note on Transitory Shocks," *Journal of Applied Econometrics* 34.
