# Lecture 30 — ARIMA Models and Forecasting

## Learning objectives
By the end of this lecture you should be able to:

1. assess stationarity;
2. choose ARIMA orders;
3. check residual autocorrelation;
4. evaluate forecasts out of sample against a benchmark.

## 1. Model
\(\phi(L)(1-L)^dy_t=c+\theta(L)e_t\). Stationarity needs the roots of \(\phi\) outside the unit circle; invertibility needs the same for \(\theta\).

## 2. Workflow
Test for a unit root (ADF has a unit-root null, KPSS a stationary null), difference if needed, compare information criteria, check residuals, then forecast.

## 3. Forecast evaluation
Hold out the end of the sample. Never choose the model on the hold-out period.

```data
n, burn = 320, 100
e = rng.normal(0, 1, n + burn)
dy = np.zeros(n + burn)
for t in range(1, n + burn):
    dy[t] = 0.2 + 0.6 * dy[t - 1] + e[t] + 0.3 * e[t - 1]
df = pd.DataFrame({"t": np.arange(n), "y": 100 + np.cumsum(dy[burn:])})
```

```lab
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.stats.diagnostic import acorr_ljungbox

y = df["y"].to_numpy()
train, test = y[:-24], y[-24:]
print(f"ADF p: level {adfuller(train, regression='ct')[1]:.3f}, difference {adfuller(np.diff(train))[1]:.4f}")
print(f"KPSS p: difference {kpss(np.diff(train), nlags='auto')[1]:.3f}")

fits = {(p, q): ARIMA(np.diff(train), order=(p, 0, q), trend="c").fit()
        for p in range(4) for q in range(4)}
p, q = min(fits, key=lambda k: fits[k].bic)
m = fits[p, q]
print(f"\nBIC choice: ARIMA({p},1,{q})")
print({k: round(float(v), 3) for k, v in zip(m.model.param_names, m.params)})
print(f"Ljung-Box p (lag 12): {acorr_ljungbox(m.resid, lags=[12], model_df=p + q)['lb_pvalue'].iloc[0]:.3f}")

f = train[-1] + np.cumsum(m.forecast(24))
drift = train[-1] + np.diff(train).mean() * np.arange(1, 25)
for name, fc in (("ARIMA", f), ("random walk with drift", drift)):
    print(f"24-step RMSE {name:23s} {np.sqrt(np.mean((test - fc)**2)):.3f}")
one = m.append(np.diff(y)[len(train) - 1:], refit=False).predict(start=len(train) - 1, end=len(y) - 2)
print(f"1-step RMSE: ARIMA {np.sqrt(np.mean((test - (y[-25:-1] + one))**2)):.3f}, "
      f"random walk {np.sqrt(np.mean(np.diff(y)[-24:]**2)):.3f}")
```

<!--LAB-->

**Reading the output.** The data came from an ARIMA(1,1,1), and BIC finds it. The ADF test on the level rejects a unit root only marginally, at about 5%, although the series has one by construction: do not rest the choice of \(d\) on one p-value. A KPSS p-value of 0.1 means "0.1 or larger", the edge of its table. One-step forecasts beat the random walk clearly; over long horizons both forecasts converge towards the drift and the gain disappears.

## Problem set
1. Write the MA(∞) form of an ARMA(1,1).
2. Why difference a unit-root series rather than detrend it?
3. Run a rolling-origin evaluation and a Diebold–Mariano test.

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. \(\psi_0=1\), \(\psi_j=\phi^{j-1}(\phi+\theta)\) for \(j\ge1\).
2. Detrending leaves the stochastic trend, so the residual stays nonstationary.
3. Re-estimate at each origin and test the mean difference of squared errors with a HAC variance.

</details>

## Reading
- Box, Jenkins, Reinsel and Ljung, *Time Series Analysis*.
- Hamilton, *Time Series Analysis*, chapters 3–4.
