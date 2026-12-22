title: Trend Inflation Workflow (UC-SV, Stock and Watson)
short: UC-SV trend inflation
when: You want trend inflation with time-varying volatility and need the pre-tests, a constant-variance benchmark, the posterior, MCMC checks, real-time forecasts and sensitivity a paper reports
data: U.S. quarterly PCE inflation, 1960-2019
tools: Python · OES engine
oes: ucsv
lead: Use this guide when you want to split inflation into a persistent trend and a transitory part whose relative size changes over time. Stock and Watson (2007) showed that this unobserved-components model with stochastic volatility forecasts U.S. inflation as well as anything else. A paper needs evidence that volatility changed, a constant-variance benchmark, the posterior of the trend and of both volatilities, convergence checks, out-of-sample forecasts and sensitivity to the one tuning parameter. The OES workflow runs this chain.
---

## The workflow

\[
\pi_t = \tau_t + \eta_t, \quad \eta_t = \sigma_{\eta,t}\,\zeta_{\eta,t}; \qquad
\tau_t = \tau_{t-1} + \varepsilon_t, \quad \varepsilon_t = \sigma_{\varepsilon,t}\,\zeta_{\varepsilon,t};
\]
\[
\ln\sigma^2_{\eta,t} = \ln\sigma^2_{\eta,t-1} + \gamma\nu_{\eta,t}, \qquad \ln\sigma^2_{\varepsilon,t} = \ln\sigma^2_{\varepsilon,t-1} + \gamma\nu_{\varepsilon,t}.
\]

Trend inflation \(\tau_t\) is a random walk; both shocks have log variances that are random walks with standard deviation \(\gamma = 0.2\), as in Stock and Watson. The workflow draws from the posterior with a Gibbs sampler: the trend by the precision-based sampler, the log volatilities by the Kim, Shephard and Chib (1998) mixture. A particle filter with \(\gamma\) fixed gives the real-time (one-sided) trend used for forecasting.

| Variable | Definition |
|---|---|
| `pce_inflation` | PCE price inflation, annualised quarterly, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots; ARCH and variance-ratio tests on the change in inflation |
| 2. Specification | Constant-variance local level model as benchmark |
| 3. Estimation | Posterior of trend inflation and of both shock volatilities |
| 4. Diagnostics | Effective sample sizes and Geweke tests; tests on the standardised transitory part |
| 5. Robustness | Real-time forecasts 1 and 4 quarters ahead against Atkeson-Ohanian, AR and the local level; sensitivity to \(\gamma\) |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("macro_quarterly.csv").read()
spec = dict(y="pce_inflation", time="date", gamma=0.2, draws=5000, burn=2000, particles=2000, seed=12345)
r = oes.run("ucsv", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Inflation behaves like a unit-root process by the ADF test (p = 0.06) and KPSS, which is what a random-walk trend implies. The evidence on changing volatility is mixed: the ARCH test does not reject (p = 0.30), but the variance of the change in inflation differs between 1960-1989 and 1990-2019 (F = 0.65, p = 0.02). The model does not need ARCH effects; it needs the relative size of permanent and transitory shocks to change, which step 3 shows.
</div>

## Step 2: constant-variance benchmark

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

With constant variances the trend shock has a standard deviation of 0.78 and the transitory shock 0.94, a signal-to-noise ratio of 0.70. This one ratio has to describe both the 1970s, when inflation shocks were persistent, and the 2000s, when they were not.
</div>

## Step 3: trend inflation and the two volatilities

```python
oes.show(r, "Step 3")
oes.plot(r, "Trend inflation (UC-SV", size=(7, 3))
oes.plot(r, "Standard deviations", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Trend inflation rises from about 1 per cent in 1960 to 9.8 per cent in 1979 and falls to 1.5 per cent in 2019Q3 (68 per cent band 1.16 to 1.82). The split between shocks changes completely. In the 1970s the permanent shock accounted for about two thirds of the variance of inflation surprises; by 2019 it accounts for 3.5 per cent. In 2008Q4 inflation fell to -6.4 per cent but the trend stayed near 1.9, because the model reads the fall as a transitory shock with a volatility of 2.4. This is the Stock and Watson result: U.S. inflation became much less persistent after the mid-1980s.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The trend itself mixes well (effective sample size near 5,000), but the volatility of the permanent shock mixes slowly (ESS 46 to 48 out of 5,000), a known feature of this sampler because the trend and its volatility are drawn one after the other. Geweke tests flag the end-of-sample quantities at 5 per cent. For a paper, run 20,000 or more draws and report the volatility with that caveat; the trend estimates do not change. The standardised transitory component is autocorrelated (Ljung-Box p < 0.001) and has fat tails, so the model leaves some short-run dynamics, which a richer transitory part would capture.
</div>

## Step 5: forecasts and sensitivity

```python
oes.show(r, "Step 5")
oes.plot(r, "Trend inflation in real time", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

From 1979Q4 on, the real-time UC-SV trend forecasts inflation one quarter ahead with an RMSE of 1.44, against 1.53 for the average of the last four quarters (Atkeson and Ohanian 2001), 1.49 for an AR model and 1.47 for the constant-variance local level. Four quarters ahead the ranking is the same (1.64 against 1.73 to 1.79). The gains are 2 to 9 per cent and not significant by Diebold-Mariano, except at the 10 per cent level against the local level four quarters ahead (p = 0.057). Halving or raising \(\gamma\) by half leaves the trend almost unchanged (correlation above 0.998) and changes the volatility levels, not their pattern.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate trend inflation with the unobserved-components model with stochastic volatility of Stock and Watson (2007) on quarterly U.S. PCE inflation for 1960-2019 (\(\gamma = 0.2\), 5,000 posterior draws). Trend inflation peaks at 9.8 per cent in 1979 and is 1.5 per cent in 2019Q3 (68 per cent band 1.2 to 1.8). The share of the permanent shock in the variance of inflation surprises falls from about two thirds in the 1970s to under 5 per cent in the 2010s, so inflation movements became mostly transitory. In real-time forecasts since 1979 the UC-SV trend has a lower RMSE than the Atkeson-Ohanian four-quarter average, an autoregression and a constant-variance local level at one- and four-quarter horizons, by 2 to 9 per cent, though the differences are not significant at 5 per cent. The trend is insensitive to \(\gamma\) between 0.1 and 0.3. The volatility of the permanent shock mixes slowly in the sampler, so its level is reported with wider uncertainty than the trend.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, volatility tests | Step 1 |
| Benchmark | Constant-variance local level | Step 2 |
| Main result | Trend and volatilities with bands | Step 3 |
| Diagnostics | MCMC convergence, residual tests | Step 4 |
| Robustness | Out-of-sample forecasts, gamma | Step 5 |

**References.** Atkeson, A. and Ohanian, L. E. (2001), "Are Phillips Curves Useful for Forecasting Inflation?" *Federal Reserve Bank of Minneapolis Quarterly Review* 25. Chan, J. C. C. and Jeliazkov, I. (2009), "Efficient Simulation and Integrated Likelihood Estimation in State Space Models," *International Journal of Mathematical Modelling and Numerical Optimization* 1. Kim, S., Shephard, N. and Chib, S. (1998), "Stochastic Volatility: Likelihood Inference and Comparison with ARCH Models," *Review of Economic Studies* 65. Stock, J. H. and Watson, M. W. (2007), "Why Has U.S. Inflation Become Harder to Forecast?" *Journal of Money, Credit and Banking* 39.
