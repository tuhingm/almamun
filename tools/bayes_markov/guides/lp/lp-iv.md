title: LP-IV and Smooth Local Projections Workflow
short: LP-IV and smooth LP
when: You estimate impulse responses by local projections with an instrument and want the chain a paper needs, including smoothed responses and a VAR comparison
data: U.S. monthly macro data and monetary policy surprises, 1990-2019
tools: Python · OES engine
oes: lp_iv
lead: Use this guide when you estimate dynamic causal effects with local projections, with or without an instrument. Local projections are flexible but noisy at long horizons. The OES workflow adds what referees ask for: unit-root checks, the first-stage F at every horizon, the smooth local projection of Barnichon and Brownlees (2019) with a cross-validated penalty, residual checks, and robustness to lag augmentation, the lag order, the reduced form and a VAR that uses the instrument internally. The guide traces the response of consumer prices to the federal funds rate, instrumented by monetary policy surprises.
---

## The workflow

At each horizon \(h\) the LP-IV is the 2SLS regression

\[
y_{t+h} = \alpha_h + \beta_h x_t + \gamma_h' w_t + e_{t+h}, \qquad x_t \text{ instrumented by } z_t,
\]

where \(w_t\) holds lags of all variables. The smooth local projection writes \(\beta_h = \sum_k b_k B_k(h)\) with cubic B-splines \(B_k\) and estimates all horizons jointly with the penalty \(\lambda\sum (\Delta^2 b_k)^2\), which shrinks the response towards a straight line. \(\lambda\) is chosen by blocked cross-validation over time.

| Symbol | Variable | Definition |
|---|---|---|
| \(y\) | `log_cpi` | 100 × log consumer price index |
| \(x\) | `ffr` | federal funds rate, % |
| \(z\) | `mp_shock` | monetary policy surprise |
| controls | `log_ip`, `credit_spread` | industrial production, credit spread (12 lags each) |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots |
| 2. Specification | VAR lag criteria; first-stage F by horizon |
| 3. Estimation | LP-IV responses; smooth LP; the cross-validation curve |
| 4. Diagnostics | Band widths; residual autocorrelation at h = 0 |
| 5. Robustness | Lag augmentation, other lags, reduced form, internal-instrument VAR |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("monetary_proxy.csv").read()
spec = dict(y="log_cpi", shock="ffr", instrument="mp_shock", controls=["log_ip", "credit_spread"],
            time="date", lags=12, horizon=36)
r = oes.run("lp_iv", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Prices and industrial production are I(1); the funds rate and the credit spread are borderline. Local projections in levels remain valid with unit roots when an extra lag is added (Montiel Olea and Plagborg-Møller 2021), which step 5 checks.
</div>

## Step 2: instrument strength at every horizon

```python
oes.show(r, "Step 2")
```

<div class="read" markdown="1">
**How to read it**

The HAC first-stage F is 32.6 at horizon 0 and stays above 15 at every horizon, so the instrument is strong throughout. A strong instrument at short horizons does not guarantee one at long horizons, because the sample shrinks and the HAC bandwidth grows; this table is the check.
</div>

## Step 3: LP-IV and the smooth local projection

```python
oes.show(r, "Step 3", rows=13)
oes.plot(r, "Smooth local projection", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

A 1-point rise in the funds rate lowers the CPI, but the LP-IV path is jagged: -0.9 per cent after two months, -0.2 after eight, -1.7 after a year, and significant at 5 per cent only at 22 and 23 months. Cross-validation picks an interior penalty (\(\lambda\) = 3.9). The smooth response is a steady decline: -0.5 per cent after six months, -1.1 per cent after a year and -2.2 per cent after three years, with bands that are about 5 per cent narrower on average. The smooth path is the one to report as the shape of the response, with the LP-IV path as the evidence that the shape is not imposed.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The horizon-0 residuals show no autocorrelation (Ljung-Box p = 0.61), so 12 lags are enough. The smooth response peaks at the last horizon, which says the price level is still falling three years after the shock.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
oes.plot(r, "Local projection and VAR", ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

Lag augmentation changes little (-1.8 per cent after a year, against -1.7). With 2 or 16 lags the response is smaller after a year but reaches -1.9 and -1.1 per cent at three years. The reduced form, the response to the surprise itself, has the same shape. The VAR with the instrument ordered first is the outlier: it shows prices rising from four months on. Plagborg-Møller and Wolf (2021) show that LP and VAR estimate the same response in population; in samples a VAR with few lags imposes dynamics that can miss slow responses, which is a reason to prefer the local projection here.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We estimate the response of consumer prices to the federal funds rate by local projections, instrumenting the funds rate with high-frequency policy surprises (1990-2019, 12 lags of prices, the funds rate, industrial production and the credit spread). The instrument is strong at every horizon (HAC first-stage F between 16 and 33). A 1 percentage point increase in the funds rate lowers the price level by 1.1 per cent after a year and 2.2 per cent after three years in the smooth local projection of Barnichon and Brownlees (2019), with the penalty chosen by cross-validation. The unsmoothed LP-IV responses have the same sign at almost all horizons but are significant only around two years. The results hold with lag augmentation and other lag orders; a VAR with the instrument ordered first gives a weaker and partly positive price response.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots | Step 1 |
| Instrument | First-stage F at each horizon | Step 2 |
| Main result | LP-IV and smooth LP responses, CV curve | Step 3 |
| Diagnostics | Band widths, residual autocorrelation | Step 4 |
| Robustness | Lag augmentation, lags, reduced form, VAR | Step 5 |

**References.** Barnichon, R. and Brownlees, C. (2019), "Impulse Response Estimation by Smooth Local Projections," *Review of Economics and Statistics* 101. Jordà, Ò. (2005), "Estimation and Inference of Impulse Responses by Local Projections," *American Economic Review* 95. Montiel Olea, J. L. and Plagborg-Møller, M. (2021), "Local Projection Inference Is Simpler and More Robust Than You Think," *Econometrica* 89. Montiel Olea, J. L. and Pflueger, C. (2013), "A Robust Test for Weak Instruments," *Journal of Business and Economic Statistics* 31. Plagborg-Møller, M. and Wolf, C. K. (2021), "Local Projections and VARs Estimate the Same Impulse Responses," *Econometrica* 89. Stock, J. H. and Watson, M. W. (2018), "Identification and Estimation of Dynamic Causal Effects in Macroeconomics Using External Instruments," *Economic Journal* 128.
