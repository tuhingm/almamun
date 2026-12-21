"""ARIMA Models and Forecasting - Econometrics, lecture 9. Data are synthetic (seed 2026030)."""
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
df = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "lec09-time-series-arima-models.csv")
np.set_printoptions(precision=3, suppress=True)
pd.set_option("display.width", 100)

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
