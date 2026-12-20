title: GARCH-MIDAS: Macroeconomic Drivers of Long-Run Volatility
short: GARCH-MIDAS
when: You want to know whether monthly macroeconomic variables move the long-run level of daily stock-market volatility, beyond the day-to-day GARCH dynamics, and whether that helps forecast monthly variance
data: Daily CRSP value-weighted index returns, 1989-1998 (Ecdat crspday), with monthly U.S. industrial production growth and the monthly change in inflation repeated on each day of the month; 2,507 days in 119 months
tools: Python · OES engine · SciPy
oes: garch_midas
lead: Use this workflow when the question links volatility to the economy: does weak growth or rising inflation make markets more volatile for months at a time? The GARCH-MIDAS model of Engle, Ghysels and Sohn (2013) multiplies a mean-reverting daily GARCH component by a long-run component that is a weighted sum of past monthly values of a driver, with beta-polynomial weights. The workflow tests whether a long-run component is needed, compares realized variance and macro drivers by likelihood and BIC, estimates the chosen model, checks the standardised returns, varies the lags and the weighting scheme, and forecasts monthly variance out of sample.
---

Returns are \(r_{i,t} = \mu + \sqrt{\tau_t g_{i,t}}\,\varepsilon_{i,t}\) on day \(i\) of month \(t\). The short-run component is a unit-mean GARCH(1,1),
\[
g_{i,t} = (1 - \alpha - \beta) + \alpha \frac{(r_{i-1,t} - \mu)^2}{\tau_t} + \beta g_{i-1,t},
\]
and the long-run component is \(\log \tau_t = m + \theta \sum_{k=1}^{K} \varphi_k(\omega_1, \omega_2) X_{t-k}\), with beta weights \(\varphi_k\) that sum to one. \(\theta\) is the effect of the driver; with \(\omega_1 = 1\) the weights decline monotonically. The share of the variance of \(\log(\tau_t g_{i,t})\) explained by \(\log \tau_t\) measures how much of volatility is long-run.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Daily returns with monthly drivers on each day; MIDAS lags; out-of-sample months</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; few months: macro effects will be imprecise</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ARCH LM on daily returns; persistence of monthly log RV; ADF and correlation for each macro driver</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; non-stationary driver: use its change; clustering: GARCH short-run component</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Likelihood-ratio tests of each GARCH-MIDAS against GARCH (Davies caveat); BIC across drivers</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; lowest BIC: chosen driver</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">GARCH(1,1) baseline beside GARCH-MIDAS with each driver; variance ratio</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; theta significant: the driver moves long-run volatility</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Ljung-Box and ARCH of standardised returns; monthly mean of squared standardised returns; Jarque-Bera</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; long-run level left in the residuals: more lags or another driver</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">6, 24 and 36 MIDAS lags; free omega1; half samples</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; stable theta supports the long-run effect</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Monthly variance forecasts for the last 24 months, QLIKE and RMSE, Diebold-Mariano against GARCH</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Trading day (YYYY-MM-DD) |
| `ret` | Daily CRSP value-weighted index return, % |
| `ip_growth` | Monthly industrial production growth, %, repeated on each day of the month |
| `inflation` | Monthly inflation, %, repeated on each day of the month |
| `inflation_change` | Change in monthly inflation from the previous month |

Download the example data, [crsp_macro_daily.csv](examples/crsp_macro_daily.csv), and the replication script, [garch_midas_replication.py](examples/garch_midas_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("crsp_macro_daily.csv").read()
spec = dict(y="ret", x=["ip_growth", "inflation_change"], time="date", k=12, test_months=24)
r = oes.run("garch_midas", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The data are 2,507 daily returns in 119 months. Twelve MIDAS lags mean the first 12 months only start the long-run filter, leaving 107 months to estimate it, and the last 24 months are kept for forecasting. The design table warns that 107 months is a short sample for slow macroeconomic effects. Monthly realized variance, computed from the daily returns, is the benchmark driver; the two macro variables are compared with it.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Daily returns cluster strongly (ARCH LM 224.2), so a GARCH short-run component is needed. Monthly log realized variance is persistent (autocorrelations 0.53, 0.41, 0.29 and 0.36 at 1, 3, 6 and 12 months), which justifies a smooth long-run component. Industrial production growth and the change in inflation are stationary (ADF p = 0.001 and 0.004); inflation itself is not, which is why the example uses its change, as the rule for a non-stationary driver says. Neither macro variable is correlated with next month's volatility.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Only past realized variance improves on GARCH: the likelihood-ratio statistic is 23.9, while industrial production (0.21) and the change in inflation (1.49) add nothing. Because the weight parameter is not identified when theta is zero, the chi-squared p-values are only a guide; BIC, which does not depend on them, ranks the realized-variance driver first (4,823.5 against 4,831.9 for GARCH).
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "MIDAS weights", size=(5, 2.6))
```

<div class="read" markdown="1">
**How to read it**

With realized variance as the driver, theta is 0.80 (s.e. 0.12): a month of high volatility raises the long-run level for the months that follow, with weights that decline over roughly half a year (omega2 = 1.21). The long-run component explains 43 per cent of the variance of log total variance, and the short-run GARCH becomes less persistent (beta 0.84 against 0.89). The macro drivers have imprecise thetas and variance ratios near zero.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Total and long-run volatility", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Standardised returns show no remaining clustering (Ljung-Box of squares p = 0.91, ARCH p = 0.91), and their monthly averages are not autocorrelated (p = 0.78), so the long-run level is captured. The tails are fat (Jarque-Bera 800), so the standard errors are quasi-maximum likelihood and Student-t errors are a natural extension.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Theta stays between 0.60 and 0.81 with 6, 24 or 36 lags and in both halves of the sample, and freeing omega1 leaves the estimates unchanged, so the restricted, declining weights are not a constraint here. Log-likelihoods differ across lag lengths only because longer lags drop more initial months.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

Over 1997-1998, GARCH-MIDAS with realized variance forecasts monthly variance better than GARCH by QLIKE (0.292 against 0.342) and RMSE, though with 24 months the Diebold-Mariano test is only marginal (p = 0.07). The industrial production model forecasts significantly worse than GARCH (p = 0.03), and the inflation model is no better.
</div>

## Paper kit

```python
oes.show(r, "Stage 8, paper kit: Exhibits")
for part, text in oes.tables(r, "Stage 8, paper kit: Text")[0]["rows"]:
    print(part + ":", text, "\n")
oes.show(r, "Stage 8, paper kit: Questions")
```

<div class="write" markdown="1">
**How to write it: results**

We estimate GARCH-MIDAS models (Engle, Ghysels and Sohn 2013) for daily CRSP value-weighted returns, 1989-1998, with 12 monthly lags of a long-run driver. Past realized variance is the only driver that improves on GARCH(1,1) (likelihood ratio 23.9; BIC 4,823.5 against 4,831.9): its effect on long-run volatility is 0.80 (s.e. 0.12), and the long-run component accounts for 43 per cent of the variance of log total variance. Industrial production growth and the change in inflation do not move long-run volatility in this sample. The realized-variance model also has the lowest QLIKE loss for monthly variance in 1997-1998 (0.292 against 0.342 for GARCH, Diebold-Mariano p = 0.07).
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Estimation is deterministic (Nelder-Mead and BFGS from fixed starting values), so no seed is needed; the record gives the versions behind the page.
</div>

## Common mistakes

- Using a non-stationary macro variable (the inflation level, an unemployment rate with a trend) as the driver; the long-run component then picks up the trend.
- Reading the likelihood-ratio p-value as exact; the weight parameter is not identified under the null, so use BIC or a bootstrap as well.
- Comparing log-likelihoods across different MIDAS lag lengths; they use different samples.
- Forgetting the constraint alpha + beta < 1 in the short-run component, or letting the long-run component absorb all the persistence without saying so.
- Claiming macro effects from in-sample fit only; check monthly variance forecasts out of sample.
- Repeating monthly values on each day without lagging them; the long-run component must use months before the current one.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is a long-run component needed at all? | Stage 3 likelihood-ratio tests and BIC. |
| Is the macro driver stationary? | Stage 2 ADF rows. |
| How much of volatility is long-run? | Stage 4 variance ratio. |
| Do the results depend on the number of lags or the weights? | Stage 6. |
| Is the remaining volatility clustering gone? | Stage 5 Ljung-Box and ARCH of standardised returns. |
| Does it forecast better? | Stage 7 QLIKE and Diebold-Mariano. |

**References.** Engle, R. F., Ghysels, E. and Sohn, B. (2013), "Stock Market Volatility and Macroeconomic Fundamentals," *Review of Economics and Statistics* 95(3), 776-797. Ghysels, E., Sinko, A. and Valkanov, R. (2007), "MIDAS Regressions: Further Results and New Directions," *Econometric Reviews* 26(1), 53-90. Conrad, C. and Loch, K. (2015), "Anticipating Long-Term Stock Market Volatility," *Journal of Applied Econometrics* 30(7), 1090-1114. Asgharian, H., Hou, A. J. and Javed, F. (2013), "The Importance of the Macroeconomic Variables in Forecasting Stock Return Variance: A GARCH-MIDAS Approach," *Journal of Forecasting* 32(7), 600-612. Davies, R. B. (1987), "Hypothesis Testing When a Nuisance Parameter Is Present Only under the Alternative," *Biometrika* 74(1), 33-43. Patton, A. J. (2011), "Volatility Forecast Comparison Using Imperfect Volatility Proxies," *Journal of Econometrics* 160(1), 246-256.
