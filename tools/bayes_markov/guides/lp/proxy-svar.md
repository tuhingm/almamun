title: Proxy SVAR (External Instrument) Workflow
short: Proxy SVAR
when: You have an external shock series, such as high-frequency monetary policy surprises, and need the full chain of tests a proxy-SVAR paper reports
data: U.S. monthly macro data and monetary policy surprises, 1990-2019
tools: Python · OES engine
oes: proxy_svar
lead: Use this guide when you identify a structural shock with an external instrument. A proxy SVAR by itself is not a paper. Referees ask for unit-root and lag-order checks, evidence that the instrument is strong and not predictable from past data, responses with bands that survive a weak instrument, variance shares, residual diagnostics and robustness to the lag order and the identification. The OES workflow runs this whole chain in one model. The guide traces a federal funds rate shock identified by monetary policy surprises and reads each step.
---

## The workflow

The reduced-form VAR is \(y_t = c + A_1 y_{t-1} + \dots + A_p y_{t-p} + u_t\), with \(u_t = B\varepsilon_t\). The instrument \(z_t\) is correlated with the policy shock \(\varepsilon_{1t}\) and uncorrelated with every other shock. Then

\[
b = \frac{\operatorname{Cov}(z_t, u_t)}{\operatorname{Cov}(z_t, u_{1t})}
\]

is the impact of a shock that moves the policy variable by one unit (Stock and Watson 2012; Mertens and Ravn 2013). The responses at horizon \(h\) are \(\Psi_h b\), where \(\Psi_h\) are the moving-average coefficients of the VAR.

| Symbol | Variable | Definition |
|---|---|---|
| policy | `ffr` | effective federal funds rate, % |
| | `log_ip` | 100 × log industrial production |
| | `log_cpi` | 100 × log consumer price index |
| | `credit_spread` | corporate bond spread, % |
| \(z_t\) | `mp_shock` | monetary policy surprise around FOMC announcements |

The workflow has five steps. Every table title starts with its step, so `oes.show(r, "Step 2")` prints all of step 2.

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptive statistics; ADF, Phillips-Perron and KPSS tests |
| 2. Specification | Lag-order selection; instrument relevance, predictability and serial correlation |
| 3. Estimation | Proxy-identified responses with bootstrap bands; Anderson-Rubin sets; variance shares |
| 4. Diagnostics | Residual tests of the VAR; stability; weak draws in the bootstrap |
| 5. Robustness | Other lag orders, recursive identification, a shorter instrument sample |

## Step 1: pre-tests

```python
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("monetary_proxy.csv").read()
spec = dict(vars=["ffr", "log_ip", "log_cpi", "credit_spread"], shock="ffr", instrument="mp_shock",
            time="date", lags=12, horizon=48, boot=200, level="90")
r = oes.run("proxy_svar", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Industrial production and prices are I(1). The ADF test rejects a unit root in the funds rate and the credit spread, while KPSS rejects stationarity, which is typical of persistent rates. The VAR is still estimated in levels: impulse responses from a levels VAR stay consistent with I(1) and cointegrated variables (Sims, Stock and Watson 1990), and differencing would throw away any long-run relation. The instrument is close to white noise with heavy tails (kurtosis 25), because a few FOMC meetings dominate.
</div>

## Step 2: lags and the instrument

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

AIC picks 6 lags and BIC 2. We keep the 12 lags that are standard for monthly data with a year of dynamics, and step 5 checks 2 and 6. The instrument is strong: the heteroskedasticity-robust first-stage F is 17.4, above the threshold of 10. Two exogeneity warnings matter. Lags of the VAR variables predict the surprise (p = 0.03), and the surprise is serially correlated (Ljung-Box p = 0.01). A true shock should be neither, so the paper should say that the identification is approximate, or clean the surprise first by regressing it on lagged data.
</div>

## Step 3: responses, robust intervals and variance shares

```python
oes.show(r, "Step 3")
oes.plot(r, "Response of", ncols=2, size=(4.6, 2.8))
```

<div class="read" markdown="1">
**How to read it**

A surprise that raises the funds rate by 1 point raises it further, to about 2.3 points after a year, before it falls back. Prices fall: the CPI is 0.67 per cent lower after six months, and the 90% band excludes zero there. Industrial production does not respond significantly at any horizon. The credit spread narrows by 0.7 points after a year, the opposite of the financial-accelerator channel of Gertler and Karadi (2015) in their 1979-2012 sample. The Anderson-Rubin sets for the impact effects are bounded because the instrument is strong, and all three contain zero. The shock explains most of the funds rate's variance at short horizons, a quarter of the credit spread's after four years, and less than 10 per cent of output and prices.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

There is no residual autocorrelation (portmanteau p = 1.00). Residuals are not normal and industrial production shows mild ARCH effects, which is why the bands come from a wild bootstrap that allows heteroskedasticity. The largest root is 0.997, as expected for a levels VAR of I(1) variables. In 7.5 per cent of the bootstrap draws the first-stage F falls below 10, so weak-instrument uncertainty is small but not zero.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The funds rate path is similar across 6 and 12 lags (2.1 and 2.3 points after a year) and with recursive identification (2.3). With BIC's 2 lags the path is flatter (1.4). The recursive Cholesky ordering gives a price response with the wrong sign on impact (+0.11), which is the classic price puzzle the external instrument is meant to remove. With the instrument only up to 2004, the output response on impact turns positive and large, a sign that the early surprises carry different information. The conclusions that survive every row are the hump-shaped funds rate path and the narrowing of the credit spread after a year.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We identify monetary policy shocks in a monthly VAR in levels (1990-2019, 12 lags) with high-frequency policy surprises as an external instrument. The instrument is relevant (robust first-stage F = 17.4), although lagged macro data predict it (p = 0.03), so we read the results as conditional on approximate exogeneity. A shock that raises the federal funds rate by 1 percentage point lowers consumer prices by 0.7 per cent after six months (90% wild bootstrap band excludes zero). Industrial production does not respond significantly, and the credit spread narrows by 0.7 points after a year. Weak-instrument-robust Anderson-Rubin sets for the impact effects contain zero. The funds rate path is robust to 6 lags, to recursive identification and to a shorter instrument sample; with recursive identification prices rise on impact, the price puzzle that the instrument removes.
</div>

| Report | What | Where |
|---|---|---|
| Data | Descriptives, unit roots, why levels | Step 1 |
| Instrument | First-stage F, predictability, serial correlation | Step 2 |
| Main result | Responses with bands, AR sets, variance shares | Step 3 |
| Diagnostics | Residual tests, stability, weak bootstrap draws | Step 4 |
| Robustness | Lags, Cholesky, instrument sample | Step 5 |

**References.** Gertler, M. and Karadi, P. (2015), "Monetary Policy Surprises, Credit Costs, and Economic Activity," *American Economic Journal: Macroeconomics* 7. Mertens, K. and Ravn, M. O. (2013), "The Dynamic Effects of Personal and Corporate Income Tax Changes in the United States," *American Economic Review* 103. Montiel Olea, J. L., Stock, J. H. and Watson, M. W. (2021), "Inference in Structural Vector Autoregressions Identified with an External Instrument," *Journal of Econometrics* 225. Sims, C. A., Stock, J. H. and Watson, M. W. (1990), "Inference in Linear Time Series Models with Some Unit Roots," *Econometrica* 58. Stock, J. H. and Watson, M. W. (2012), "Disentangling the Channels of the 2007-09 Recession," *Brookings Papers on Economic Activity*. Stock, J. H. and Watson, M. W. (2018), "Identification and Estimation of Dynamic Causal Effects in Macroeconomics Using External Instruments," *Economic Journal* 128.
