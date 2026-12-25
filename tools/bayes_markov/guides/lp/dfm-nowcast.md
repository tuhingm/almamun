title: Dynamic Factor Nowcasting Workflow (Mixed Frequency, News Decomposition)
short: DFM nowcast
when: You want to nowcast quarterly GDP from monthly indicators and report everything a nowcasting paper needs, from the number of factors to the news behind each revision and an out-of-sample test
data: U.S. monthly indicators and quarterly GDP growth, 1985-2019
tools: Python · OES engine · statsmodels
oes: dfm_nowcast
lead: Use this guide when quarterly GDP comes out late and you want to estimate it from monthly data that arrive earlier. A nowcast by itself is not a paper. Referees ask whether the inputs are stationary, how many factors there are, how the quarterly series is tied to the monthly factors, which data releases moved the nowcast, whether the model beats simple benchmarks out of sample, and whether the answer depends on the number of factors. The OES workflow runs this chain in one model and the guide reads each step for a 2019Q4 nowcast.
---

## The workflow

Standardised monthly indicators \(x_{it}\) load on a few common factors that follow a VAR:

\[
x_{it} = \lambda_i' f_t + e_{it}, \qquad f_t = A_1 f_{t-1} + \dots + A_p f_{t-p} + u_t, \qquad e_{it} = \rho_i e_{i,t-1} + \varepsilon_{it}.
\]

Quarterly GDP growth is treated as a monthly series observed only in the last month of each quarter. It loads on the factors through the Mariano and Murasawa (2003) weights \((1, 2, 3, 2, 1)\) on the current and four previous months. The model is estimated by the EM algorithm of Banbura and Modugno (2014), which handles the missing months, ragged edges and mixed frequencies at once. The Kalman smoother then gives GDP for the current quarter before it is published.

| Variable | Definition |
|---|---|
| `ip_growth` | industrial production, annualised monthly growth, % |
| `unrate_change` | monthly change in the unemployment rate |
| `cpi_inflation` | CPI inflation, annualised monthly, % |
| `sp500_return` | S&P 500 return, annualised monthly, % |
| `baa_spread` | Baa corporate bond spread over the 10-year Treasury, % |
| `term_spread` | 10-year minus 3-month Treasury yield, % |
| `m2_growth` | M2, annualised monthly growth, % |
| `gdp_growth` | real GDP, annualised quarterly growth, % (last month of each quarter; 2019Q4 left blank) |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptive statistics; ADF, Phillips-Perron and KPSS tests |
| 2. Specification | Bai-Ng criteria for the number of factors |
| 3. Estimation | Loadings; the nowcast; the news decomposition of the last revision |
| 4. Diagnostics | Pseudo out-of-sample nowcasts against AR(1) and the mean; tests on the nowcast errors |
| 5. Robustness | One factor fewer or more; a shorter factor VAR |

## Step 1: pre-tests

```python
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("nowcast_us.csv").read()
spec = dict(monthly=["ip_growth", "unrate_change", "cpi_inflation", "sp500_return", "baa_spread", "term_spread", "m2_growth"],
            quarterly="gdp_growth", time="date", factor_lags=2, eval_quarters=20)
r = oes.run("dfm_nowcast", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Every input is stationary by the ADF tests. KPSS rejects stationarity for CPI inflation and the Baa spread, which is common for persistent rates and spreads; both enter as they are, as in most nowcasting models. GDP growth is observed in 139 of the 420 months, one month in three. Industrial production and stock returns have fat tails because of 2008 and a few crashes, which the factor model treats as large idiosyncratic shocks.
</div>

## Step 2: how many factors

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

All three Bai and Ng (2002) criteria keep falling up to the largest number tried, so the workflow uses three factors. With only seven indicators the criteria are a guide, not a test; three factors explain 62 per cent of the variance of the balanced panel. Step 5 checks two and four.
</div>

## Step 3: loadings, the nowcast and the news

```python
oes.show(r, "Step 3")
oes.plot(r, "Estimated factor", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The first factor is a real-activity factor: industrial production loads negatively and the unemployment change and the Baa spread load positively, so a high value means a weak economy. The second is mostly the term spread. The GDP loadings look small because they are multiplied by the five aggregation weights, which add up to nine. The nowcast of 2019Q4 growth is 2.17 per cent at an annual rate. The news table treats the December data as a new release: the nowcast before those data was 2.19, and the surprise in industrial production lowered it by 0.05 points, more than all the other indicators together. The impacts add up exactly to the revision of -0.02 points, which is how a nowcasting paper explains each update.
</div>

## Step 4: out-of-sample check

```python
oes.show(r, "Step 4")
oes.plot(r, "Pseudo out-of-sample", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

Over the last 20 quarters the factor nowcast has a root mean squared error of 1.12 points, slightly worse than an AR(1) (1.04) and the historical mean (1.06), and the Diebold-Mariano tests find no significant difference (p = 0.44 and 0.62). In 2015-2019 GDP growth was close to its mean, so simple benchmarks are hard to beat; nowcasting gains usually show up around turning points. The nowcast errors are unbiased (mean -0.02, p = 0.93) and not autocorrelated (p = 0.33). The evaluation uses the full-sample parameters and final data, so it checks the filter, not real-time parameter estimation.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

With two or four factors, or a VAR(1) for the factors, the out-of-sample error falls a little, to 1.09, and the 2019Q4 nowcast ranges from 2.17 to 2.32 per cent. The main number, a nowcast of a little over 2 per cent, does not depend on the specification, but the paper should not claim that three factors forecast better than two.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We nowcast U.S. real GDP growth with a mixed-frequency dynamic factor model of seven monthly indicators (1985-2019), estimated by EM (Banbura and Modugno 2014) with three factors chosen by the Bai and Ng (2002) criteria. The model nowcasts 2019Q4 growth at 2.2 per cent at an annual rate. The December releases lowered the nowcast by 0.02 points, mostly because of a negative surprise in industrial production. In a pseudo out-of-sample exercise over 2015-2019 the model does not beat an AR(1) or the historical mean (relative RMSE 1.08 and 1.06, Diebold-Mariano p > 0.4), a period with little variation in growth. The nowcast is between 2.2 and 2.3 per cent with two or four factors or a shorter factor VAR.
</div>

| Report | What | Where |
|---|---|---|
| Data | Descriptives, unit roots | Step 1 |
| Factors | Bai-Ng criteria | Step 2 |
| Main result | Loadings, nowcast, news decomposition | Step 3 |
| Evaluation | Out-of-sample RMSE, Diebold-Mariano, error tests | Step 4 |
| Robustness | Number of factors, factor lags | Step 5 |

**References.** Bai, J. and Ng, S. (2002), "Determining the Number of Factors in Approximate Factor Models," *Econometrica* 70. Banbura, M. and Modugno, M. (2014), "Maximum Likelihood Estimation of Factor Models on Datasets with Arbitrary Pattern of Missing Data," *Journal of Applied Econometrics* 29. Banbura, M., Giannone, D., Modugno, M. and Reichlin, L. (2013), "Now-casting and the Real-Time Data Flow," *Handbook of Economic Forecasting* 2A. Giannone, D., Reichlin, L. and Small, D. (2008), "Nowcasting: The Real-Time Informational Content of Macroeconomic Data," *Journal of Monetary Economics* 55. Mariano, R. S. and Murasawa, Y. (2003), "A New Coincident Index of Business Cycles Based on Monthly and Quarterly Series," *Journal of Applied Econometrics* 18.
