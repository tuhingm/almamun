title: Nonlinear Unit-Root Workflow (KSS and Fourier KSS)
short: KSS nonlinear unit root
when: You suspect a series is stationary but adjusts slowly near its mean and fast far from it, so linear unit-root tests may miss mean reversion, and you need the full chain of tests a paper reports
data: U.S. monthly real interest rate (federal funds rate minus 12-month CPI inflation), 1960-2019
tools: Python · OES engine
oes: kss_ur
lead: Use this guide when a linear unit-root test does not reject but theory says the series should revert to a mean, as for real exchange rates, real interest rates or inflation gaps. Transaction costs or policy bands can make adjustment nonlinear, and then ADF tests lose power. A paper has to show the linear tests, test linearity, run the Kapetanios-Shin-Snell (KSS) test and its Fourier version for smooth breaks, estimate the ESTAR model, report half-lives by the size of the deviation, check the residuals and show robustness. The OES workflow runs this chain.
---

## The workflow

KSS (2003) test a unit root against a globally stationary exponential smooth transition autoregression (ESTAR). For the demeaned or detrended series \(x_t\), the ESTAR model with an inner unit root is

\[
\Delta x_t = \phi\, x_{t-1}\left[1 - e^{-\gamma x_{t-d}^2}\right] + \varepsilon_t .
\]

Near the mean the series behaves like a random walk; far from it, it reverts at rate \(\phi\). A first-order Taylor expansion in \(\gamma\) gives the test regression \(\Delta x_t = \delta x_{t-1}^3 + \sum_j \rho_j \Delta x_{t-j} + e_t\), and \(t_{NL}\) is the t ratio of \(\delta\). The Fourier KSS test (Christopoulos and León-Ledesma 2010) first removes a smooth break with one sine and cosine pair at frequency \(k\).

| Variable | Definition |
|---|---|
| `real_rate` | effective federal funds rate minus 12-month CPI inflation, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; ADF, PP and KPSS; linearity tests against ESTAR at delays 1 to 4 |
| 2. Specification | KSS and Fourier KSS tests with tabulated and simulated critical values |
| 3. Estimation | ESTAR model; half-lives by the size of the deviation |
| 4. Diagnostics | Residual tests; fit against the linear AR |
| 5. Robustness | Deterministic terms, lags, Fourier frequency, subsamples |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("real_rate.csv").read()
spec = dict(y="real_rate", time="date", deterministic="demeaned", max_lags=12, ic="bic", kmax=3, sims=1000)
r = oes.run("kss_ur", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

The real rate averages 1.4 per cent with a standard deviation of 2.4. The ADF tests do not reject a unit root (p = 0.13 with a constant), Phillips-Perron does (p = 0.005) and KPSS rejects stationarity, the usual conflict for a persistent rate. The linearity tests are weak: only delay 3 rejects at 10 per cent (p = 0.08), so the evidence for nonlinear adjustment is thin before any nonlinear model is fitted.
</div>

## Step 2: the nonlinear unit-root tests

```python
oes.show(r, "Step 2")
oes.plot(r, "real_rate and the smooth Fourier mean", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The KSS statistic is -2.49 with 12 lags, above the 5 per cent critical value of -2.93 in KSS's table and -2.91 from simulation at this sample size, so the unit root is not rejected (simulated p = 0.16). Allowing a smooth break with \(k = 1\) does not help: the Fourier KSS statistic is -2.47 against a simulated 5 per cent value of -3.59. Over 1960-2019 as a whole, the real rate does not show mean reversion that these tests can detect.
</div>

## Step 3: the ESTAR model

```python
oes.show(r, "Step 3")
```

<div class="read" markdown="1">
**How to read it**

The speed-of-transition parameter \(\gamma\) sits at its lower bound, so the data cannot separate \(\phi\) and \(\gamma\); only their product, -0.009, is identified, which is the cubic slope the KSS test uses. Read the half-lives with that in mind. A deviation of half a standard deviation (1.2 points) would take about 300 months to halve, one of three standard deviations (7 points) about 10 months. The linear AR gives one half-life of 35 months for every size.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

With 12 lags the residuals show no autocorrelation (Ljung-Box p = 0.90). They are far from normal and have strong ARCH effects, mostly from the Volcker years, so the simulated critical values, which assume homoskedastic shocks, are approximate. The ESTAR model barely improves on the linear AR (residual standard deviation 0.519 against 0.521, AIC -898 against -893).
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The conclusion depends on choices. The test rejects with 10 lags (p = 0.01), with a Fourier term at \(k = 3\) (p = 0.02), and in 1960-1989 (p < 0.01), but not with the baseline 12 lags, a trend, \(k = 1\) or 2, or in 1990-2019. The raw-series version rejects too, but it assumes a zero mean, which a real rate of 1.4 per cent on average does not have. A paper should report this sensitivity rather than the most favourable row: the evidence for nonlinear mean reversion in the U.S. real rate is concentrated in the high-inflation decades.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We test for a unit root in the U.S. real interest rate (monthly, 1960-2019) against nonlinear mean reversion with the KSS (2003) test and its Fourier extension. Linear tests give mixed results (ADF p = 0.13, Phillips-Perron p = 0.005), and linearity against ESTAR is rejected only at the 10 per cent level for a delay of three months. The KSS statistic is -2.49 (simulated p = 0.16) and the Fourier KSS statistic with one frequency is -2.47 (p = 0.39), so neither rejects the unit root over the full sample. The rejection is sensitive to the lag length and the Fourier frequency, and it holds clearly in 1960-1989 (t = -4.20) but not in 1990-2019 (t = -1.83). The ESTAR parameters are not separately identified, and the model fits only marginally better than a linear autoregression.
</div>

| Report | What | Where |
|---|---|---|
| Data | Descriptives, linear unit roots, linearity | Step 1 |
| Main test | KSS and Fourier KSS with critical values | Step 2 |
| Model | ESTAR, half-lives by size | Step 3 |
| Diagnostics | Residuals, fit against linear AR | Step 4 |
| Robustness | Deterministic terms, lags, frequency, subsamples | Step 5 |

**References.** Christopoulos, D. K. and León-Ledesma, M. A. (2010), "Smooth Breaks and Non-linear Mean Reversion: Post-Bretton Woods Real Exchange Rates," *Journal of International Money and Finance* 29. Kapetanios, G., Shin, Y. and Snell, A. (2003), "Testing for a Unit Root in the Nonlinear STAR Framework," *Journal of Econometrics* 112. Taylor, M. P., Peel, D. A. and Sarno, L. (2001), "Nonlinear Mean-Reversion in Real Exchange Rates," *International Economic Review* 42. Teräsvirta, T. (1994), "Specification, Estimation, and Evaluation of Smooth Transition Autoregressive Models," *Journal of the American Statistical Association* 89.
