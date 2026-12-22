title: Long-Run and Max-Share SVAR Workflow
short: Max-share SVAR
when: You want the shock that drives a variable in the long run or at business-cycle horizons, identified by long-run restrictions, the maximum share of forecast-error variance, or as a news shock
data: U.S. quarterly GDP growth, unemployment and inflation, 1959-2009
tools: Python · OES engine
oes: maxshare_svar
lead: Use this guide when the shock you care about is defined by what it does to one variable: the only shock with a permanent effect on output (Blanchard and Quah 1989), the shock that explains most of output's forecast-error variance over ten years (Uhlig 2004; Francis et al. 2014), or a news shock that moves productivity only with a delay (Barsky and Sims 2011). The OES workflow runs the pre-tests, the VAR, all three identifications, diagnostics and robustness to the horizon, the lags and the subsample. The guide identifies the main driver of U.S. output.
---

## The workflow

The reduced-form VAR has residuals \(u_t\) with covariance \(\Sigma = CC'\) (Cholesky). Any structural shock is \(\varepsilon_t = \gamma' C^{-1}u_t\) for a unit vector \(\gamma\), with impact \(b = C\gamma\). The max-share shock solves

\[
\max_{\gamma'\gamma = 1}\ \frac{\sum_{h=0}^{K} \left(e_1'\Psi_h C\gamma\right)^2}{\sum_{h=0}^{K} e_1'\Psi_h\Sigma\Psi_h' e_1},
\]

the share of the forecast-error variance of the target (variable 1) at horizon \(K\). The solution is the eigenvector of \(\sum_h (\Psi_h C)'e_1e_1'(\Psi_h C)\) with the largest eigenvalue. The news shock adds \(\gamma_1 = 0\), so it has no impact effect on the target. The long-run shock is the only one with a permanent effect on the target. When the target enters in growth rates, the workflow cumulates its responses and shares the variance of its level.

| Symbol | Variable | Definition |
|---|---|---|
| target | `gdp_growth` | real GDP growth, annualised % |
| | `unemp` | unemployment rate, % |
| | `inflation` | GDP deflator inflation, annualised % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots; Johansen test when two or more variables are I(1) |
| 2. Specification | Lag-order selection |
| 3. Estimation | Responses with bootstrap bands; variance shares; the shock series |
| 4. Diagnostics | Residual tests; stability |
| 5. Robustness | Other identifications, share horizons, lags and subsamples |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("us_macro.csv").read()
spec = dict(vars=["gdp_growth", "unemp", "inflation"], target="gdp_growth", identification="maxshare",
            cumulate="yes", share_horizon=40, time="date", lags=4, horizon=40, boot=200, level="90")
r = oes.run("maxshare_svar", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

GDP growth and inflation are stationary. The ADF test does not reject a unit root in unemployment, while KPSS does not reject stationarity; unemployment is persistent but bounded, and it enters in levels as in Blanchard and Quah (1989). With only one I(1) variable there is no cointegration test to run.
</div>

## Step 2: lag order

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

AIC and HQIC choose 3 lags and BIC 2. We use 4, one year of quarterly dynamics, and check 2 and 8 in step 5.
</div>

## Step 3: the identified shock

```python
oes.show(r, "Step 3")
oes.plot(r, "Response of", ncols=3, size=(3.4, 2.5))
```

<div class="read" markdown="1">
**How to read it**

The shock that explains the most of the forecast-error variance of the level of GDP over ten years raises GDP by 1.9 per cent on impact and by 3.6 per cent after two years, and the effect is permanent (2.5 per cent after ten years, 90% band 1.5 to 4.8). Unemployment falls by 0.24 points after two years. Inflation falls by 1.3 points on impact, so the shock behaves like a supply shock: output up, prices down. It explains 84 per cent of the variance of GDP at ten years, 30 per cent of unemployment and 26 per cent of inflation.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The residuals show no autocorrelation (portmanteau p = 0.95). Unemployment and inflation residuals have ARCH effects and fat tails, which the wild bootstrap allows for. The largest root is 0.92, so the VAR is stable and the long-run restriction is well defined.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The long-run (Blanchard-Quah) shock gives almost the same answer as the max-share shock: 1.7 per cent on impact, 3.4 after two years and 2.6 after ten, explaining 80 per cent of GDP's variance. This agreement is what Francis et al. (2014) predict when the max-share horizon is long. Share horizons of 20 and 80 quarters and 2 or 8 lags change the numbers little. The news shock, with no impact effect, explains only 57 per cent, so most of the long-run driver moves GDP immediately. The two subsamples differ on impact: before 1984 the shock moves GDP almost only with a delay, after 1984 it moves it at once, while after two years the effect is about 3.4 to 3.9 per cent in both.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We identify the main long-run driver of U.S. output in a VAR(4) of GDP growth, unemployment and inflation (1959Q2-2009Q3) as the shock that maximizes the share of the forecast-error variance of the level of GDP over 40 quarters (Uhlig 2004; Francis et al. 2014). The shock raises GDP by 1.9 per cent on impact and 3.6 per cent after two years, lowers unemployment by 0.24 points and inflation by 1.3 points, and explains 84 per cent of the variance of GDP at ten years. The long-run restriction of Blanchard and Quah (1989) gives nearly the same shock (80 per cent of the variance). Results are robust to the share horizon and the lag order; the impact response is smaller before 1984.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, cointegration | Step 1 |
| VAR | Lag order | Step 2 |
| Main result | Responses, variance shares, shock series | Step 3 |
| Diagnostics | Residual tests, stability | Step 4 |
| Robustness | Long-run vs max-share vs news, horizons, lags, subsamples | Step 5 |

**References.** Barsky, R. B. and Sims, E. R. (2011), "News Shocks and Business Cycles," *Journal of Monetary Economics* 58. Blanchard, O. J. and Quah, D. (1989), "The Dynamic Effects of Aggregate Demand and Supply Disturbances," *American Economic Review* 79. Francis, N., Owyang, M. T., Roush, J. E. and DiCecio, R. (2014), "A Flexible Finite-Horizon Alternative to Long-Run Restrictions with an Application to Technology Shocks," *Review of Economics and Statistics* 96. Uhlig, H. (2004), "Do Technology Shocks Lead to a Fall in Total Hours Worked?" *Journal of the European Economic Association* 2.
