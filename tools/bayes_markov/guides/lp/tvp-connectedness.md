title: TVP-VAR Connectedness (Dynamic Spillovers)
short: TVP-VAR connectedness
when: You want to know how strongly a set of markets or variables are linked and how those links change over time, without choosing a rolling window
data: U.S. monthly stock returns, industrial production growth, changes in the federal funds rate and in the credit spread, 1985-2019
tools: Python · OES engine
oes: tvp_connectedness
lead: Use this guide when your paper asks how spillovers between markets, countries or sectors evolve, for example during a crisis. The Diebold-Yilmaz connectedness table comes from a VAR; the rolling-window version loses the first window of data and depends on its length. The TVP-VAR approach of Antonakakis, Chatziantoniou and Gabauer (2020) lets the VAR coefficients and the error covariance move every period through a Kalman filter, so a connectedness table exists for every date. The OES workflow tests the series, estimates the dynamic connectedness, compares it with the constant table, checks the residuals and repeats the analysis with other forgetting factors, horizons, lags and samples.
---

## The workflow

The VAR coefficients and the error covariance change over time:

\[
y_t = B_t z_{t-1} + u_t,\qquad u_t\sim N(0,\Sigma_t),\qquad \operatorname{vec}(B_t)=\operatorname{vec}(B_{t-1})+\xi_t ,
\]

where \(z_{t-1}\) stacks \(p\) lags of \(y\). A Kalman filter with a forgetting factor \(\kappa_1\) for the coefficients and an exponentially weighted covariance with decay \(\kappa_2\) (Koop and Korobilis 2014) gives \(B_t\) and \(\Sigma_t\) at every date, starting from the constant VAR. At each date the generalised forecast-error variance decomposition (Pesaran and Shin 1998) gives \(\tilde\theta_{ij,t}(H)\), the share of the \(H\)-step forecast-error variance of \(i\) due to shocks to \(j\), with rows normalised to one. The total connectedness index and the directional measures are

\[
TCI_t = \frac{100}{k}\sum_{i\ne j}\tilde\theta_{ij,t},\qquad TO_{j,t}=100\sum_{i\ne j}\tilde\theta_{ij,t},\qquad FROM_{i,t}=100\sum_{j\ne i}\tilde\theta_{ij,t},\qquad NET_{i,t}=TO_{i,t}-FROM_{i,t}.
\]

| Symbol | Variable | Definition |
|---|---|---|
| \(y_1\) | `sp500_return` | S&P 500 monthly return, % |
| \(y_2\) | `ip_growth` | industrial production growth, % |
| \(y_3\) | `d_fedfunds` | change in the federal funds rate, points |
| \(y_4\) | `d_credit_spread` | change in the credit spread, points |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots; autocorrelation, normality, ARCH |
| 2. Specification | VAR lag by BIC; forgetting factors; horizon |
| 3. Estimation | Average dynamic connectedness table; directional and pairwise spillovers; the index over time; comparison with the constant table |
| 4. Diagnostics | Residual tests of the constant VAR |
| 5. Robustness | Other forgetting factors, horizon, lags and samples |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("returns.csv").read()
spec = dict(x=["sp500_return", "ip_growth", "d_fedfunds", "d_credit_spread"], time="date", horizon=10, maxlag=4)
r = oes.run("tvp_connectedness", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

All four series are stationary by ADF, Phillips-Perron and KPSS, so the VAR is in the right units. Every series has fat tails (kurtosis from 6.9 for the policy rate to 18.8 for the credit spread) and ARCH effects. A volatility that moves over time is one reason to let the VAR covariance move too, which the TVP-VAR does.
</div>

## Step 2: specification and the dynamic connectedness table

```python
oes.show(r, "Average dynamic connectedness")
```

<div class="read" markdown="1">
**How to read it**

BIC picks one lag. With forgetting factors of 0.99 the coefficients and the covariance adapt slowly, which is the standard choice. Averaged over 1985 to 2019, 18.4% of the ten-month forecast-error variance of the system comes from spillovers. Each variable is driven mostly by its own shocks (76% to 88%). The largest cross effects are from the credit spread to stock returns (12.6%) and from stock returns to the credit spread (20.0%).
</div>

## Step 3: who transmits, who receives, and when

```python
oes.show(r, "Directional")
oes.show(r, "Net pairwise")
oes.show(r, "Total connectedness over time")
oes.show(r, "Comparison")
oes.plot(r, ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

Stock returns are the largest net transmitter (net +13.4) and are a transmitter at every date. The credit spread transmits on 96% of dates (net +4.6). Industrial production and the federal funds rate are net receivers, the policy rate the most (net -13.6). Among pairs, the largest net flow is from the credit spread to the policy rate (8.7 points), followed by stock returns to the credit spread (7.3). Total connectedness ranges from 9.3% (July 1998) to 33.7% (October 2008), so spillovers more than tripled during the financial crisis. The constant VAR gives a similar average (19.3%) but hides that swing.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The residuals of the constant VAR are autocorrelated (multivariate portmanteau p < 0.001), non-normal, and show ARCH in three of the four equations. A single set of coefficients and one covariance matrix do not describe the whole sample, which supports the time-varying model.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The average connectedness stays between 18% and 25% under every change, and the roles never flip: stock returns and the credit spread transmit, industrial production and the policy rate receive. Faster adaptation (a covariance decay of 0.96) raises the crisis peak to 43%, as expected when the covariance reacts more quickly. Dropping the first 42 months raises the average to 24.9%, because the quiet late 1980s leave the sample.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We measure dynamic connectedness among U.S. stock returns, industrial production growth, and changes in the federal funds rate and the credit spread (monthly, 1985-2019) with the TVP-VAR approach of Antonakakis, Chatziantoniou and Gabauer (2020), using one lag (BIC), forgetting factors of 0.99 and a ten-month horizon. On average 18.4% of the forecast-error variance comes from spillovers. Stock returns are the dominant net transmitter (net +13.4) and the policy rate the main net receiver (net -13.6). Total connectedness rises from 9.3% in mid-1998 to 33.7% in October 2008. The ranking of transmitters and receivers is unchanged with other forgetting factors, horizons, a second lag and shorter samples.
</div>

| Report | What | Where |
|---|---|---|
| Data | Stationarity, fat tails, ARCH | Step 1 |
| Specification | Lag, forgetting factors, horizon | Step 2 |
| Main result | Dynamic connectedness table, roles, the index over time | Steps 2-3 |
| Diagnostics | Constant-VAR residuals | Step 4 |
| Robustness | Factors, horizon, lags, samples | Step 5 |

**References.** Antonakakis, N., Chatziantoniou, I. and Gabauer, D. (2020), "Refined Measures of Dynamic Connectedness based on Time-Varying Parameter Vector Autoregressions," *Journal of Risk and Financial Management* 13(4), 84. Diebold, F. X. and Yilmaz, K. (2012), "Better to Give than to Receive: Predictive Directional Measurement of Volatility Spillovers," *International Journal of Forecasting* 28. Koop, G. and Korobilis, D. (2014), "A New Index of Financial Conditions," *European Economic Review* 71. Pesaran, H. H. and Shin, Y. (1998), "Generalized Impulse Response Analysis in Linear Multivariate Models," *Economics Letters* 58.
