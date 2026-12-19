title: Threshold Cointegration Workflow (Enders-Siklos and Hansen-Seo)
short: Threshold cointegration
when: Two I(1) series share a long-run relation but may adjust to it at different speeds above and below equilibrium, or only when the gap is large, and you need the full chain of tests a paper reports
data: U.S. monthly 1-year and 10-year Treasury yields (McCulloch-Kwon), 1946-1991
tools: Python · OES engine · statsmodels
oes: tar_coint
lead: Use this guide when linear cointegration may be too simple: prices that fall slower than they rise, or interest rates that adjust only when the spread is unusually wide. Enders and Siklos (2001) test cointegration with asymmetric adjustment in the residual; Hansen and Seo (2002) test a linear VECM against a two-regime threshold VECM. A paper has to show unit roots and linear cointegration first, then the threshold tests with valid critical values, the regime estimates, diagnostics and robustness. The OES workflow runs this chain.
---

## The workflow

Enders-Siklos start from the Engle-Granger residual \(\hat e_t\):

\[
\Delta \hat e_t = \rho_1 I_t \hat e_{t-1} + \rho_2 (1 - I_t)\hat e_{t-1} + \sum_j \beta_j \Delta \hat e_{t-j} + u_t ,
\]

with \(I_t = 1\) when \(\hat e_{t-1} \ge \tau\) (TAR) or \(\Delta \hat e_{t-1} \ge \tau\) (momentum TAR). \(\Phi\) tests \(\rho_1 = \rho_2 = 0\) and an F test checks symmetry \(\rho_1 = \rho_2\). Hansen-Seo estimate a VECM whose coefficients change when the error-correction term \(w_{t-1} = \beta' y_{t-1}\) crosses \(\gamma\), and test linearity with a SupLM statistic and a fixed-regressor bootstrap.

| Variable | Definition |
|---|---|
| `r120` | 10-year (120-month) Treasury yield, % |
| `r12` | 1-year (12-month) Treasury yield, % |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots |
| 2. Specification | Lag choice; Engle-Granger and Johansen tests |
| 3. Estimation | Enders-Siklos TAR and M-TAR (fixed and consistent thresholds); Hansen-Seo SupLM test and threshold VECM |
| 4. Diagnostics | Residual tests of the TVECM and of the best Enders-Siklos model |
| 5. Robustness | Lags, trimming, subsamples |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("irates.csv").read()
spec = dict(y="r120", x="r12", time="month", lags=2, trim=0.10, boot=200, sims=500)
r = oes.run("tar_coint", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Both yields are I(1): the ADF tests do not reject a unit root in levels (p = 0.55 and 0.33) and reject it in differences. The 10-year yield averages 6.2 per cent and the 1-year 5.5 per cent over the 531 months.
</div>

## Step 2: linear cointegration

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

AIC prefers long lags and BIC 2; the workflow uses 2 lags of the differences, and step 5 checks 1, 3 and 4. Linear cointegration is clear: the Engle-Granger test rejects no cointegration (p = 0.002), and the Johansen trace test finds one relation (37.7 against a 5 per cent value of 15.5 for r = 0, and 2.5 against 3.8 for r ≤ 1). The question is whether the adjustment is symmetric.
</div>

## Step 3: threshold tests and estimates

```python
oes.show(r, "Step 3")
oes.plot(r, "Error-correction term", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

All four Enders-Siklos models reject no cointegration: \(\Phi\) ranges from 10.3 to 15.0 against simulated 5 per cent values of 6.1 to 7.5. With the threshold fixed at zero, symmetry is not rejected (p = 0.09 for TAR and 0.20 for M-TAR). With consistent thresholds it is rejected (p = 0.003 and 0.001), and the M-TAR with a threshold of -0.15 has the lowest AIC. In that model the spread closes faster after it has been falling (\(\rho_2 = -0.15\)) than after it has been rising (\(\rho_1 = -0.04\)). The Hansen-Seo SupLM statistic is 38.7 with a bootstrap p-value of 0.105, so the threshold VECM is not significant at conventional levels. In its estimates the 10-year yield error-corrects strongly only in the regime with a large error-correction term (15 per cent of months, coefficient -0.47).
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The residuals have fat tails and strong ARCH effects, typical of interest rates and especially of 1979-1982. The 1-year yield equation and the M-TAR residual still show autocorrelation with 2 lags, which argues for more lags in a final model. The White standard errors and the bootstrap in step 3 already allow for heteroskedasticity.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The M-TAR adjustment pattern holds with 1, 3 and 4 lags (\(\rho_2\) between -0.15 and -0.16, \(\rho_1\) between -0.03 and -0.04) and in both halves of the sample. The SupLM statistic rises with more lags, and the estimated Hansen-Seo threshold moves between the two halves and with 5 per cent trimming, so the threshold location is not well pinned down. The robust findings are cointegration and faster closing of the spread after falls; a sharp two-regime VECM is not clearly supported.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The 1-year and 10-year U.S. Treasury yields (monthly, 1946-1991) are I(1) and cointegrated (Engle-Granger p = 0.002; Johansen trace 37.7). Enders-Siklos tests reject no cointegration in all four TAR and M-TAR specifications (\(\Phi\) between 10.3 and 15.0, simulated p < 0.01). Symmetric adjustment is rejected when the threshold is estimated consistently: in the preferred M-TAR model the spread closes at 15 per cent a month after it has been falling and at 4 per cent after it has been rising (symmetry F = 10.8, p = 0.001). The pattern is robust to the lag length and holds in both halves of the sample. The Hansen-Seo test does not reject a linear VECM against a two-regime threshold VECM (SupLM = 38.7, bootstrap p = 0.105).
</div>

| Report | What | Where |
|---|---|---|
| Data | Descriptives, unit roots | Step 1 |
| Linear benchmark | Lags, Engle-Granger, Johansen | Step 2 |
| Main result | Enders-Siklos tests, SupLM, TVECM | Step 3 |
| Diagnostics | Residual tests | Step 4 |
| Robustness | Lags, trimming, subsamples | Step 5 |

**References.** Chan, K. S. (1993), "Consistency and Limiting Distribution of the Least Squares Estimator of a Threshold Autoregressive Model," *Annals of Statistics* 21. Enders, W. and Siklos, P. L. (2001), "Cointegration and Threshold Adjustment," *Journal of Business and Economic Statistics* 19. Hansen, B. E. and Seo, B. (2002), "Testing for Two-Regime Threshold Cointegration in Vector Error-Correction Models," *Journal of Econometrics* 110. Balke, N. S. and Fomby, T. B. (1997), "Threshold Cointegration," *International Economic Review* 38.
