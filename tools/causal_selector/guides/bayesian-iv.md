title: Bayesian IV with a Flat Prior on Instrument Strength
short: Bayesian IV
when: Your instruments may be weak and you want a posterior and credible interval that widen honestly when the first stage is uninformative, as in the ECB's new Bayesian IV method
data: US quarterly data, 1959Q4-2009Q3 (200 quarters): consumption growth, the ex-post real Treasury-bill rate and their second lags
tools: Python · OES engine · NumPy
oes: bayes_iv
lead: Use this guide when you estimate a macro relationship by instrumental variables with lagged instruments, such as an Euler equation, a Phillips curve or a Taylor rule, and the first-stage F is low. Giannone, Lenza and Primiceri (ECB Working Paper 3189, 2026) show that the usual flat prior on the first-stage coefficients quietly assumes strong instruments when there are several of them, so the posterior is as overconfident as 2SLS. Their prior is flat on the concentration parameter instead, and the resulting credible interval behaves like the weak-instrument-robust conditional likelihood ratio set. The OES workflow tests the series and the first stage, estimates the Bayesian IV next to 2SLS, LIML and the robust sets, checks the IV residuals and the instruments, and re-runs the model without each instrument and on parts of the sample.
---

## The model and the prior

The structural equation and the first stage are

\[
y = x\beta + \delta v + \varepsilon ,\qquad x = Z\pi + v ,
\]

where \(\delta\) captures the endogeneity (the first-stage shock \(v\) also moves \(y\)). Instrument strength is measured by the concentration parameter \(\mu^2=\pi'Z'Z\pi/\sigma_v^2\), and \(\mu^2/k\) is roughly what the first-stage F estimates. A flat prior on \(\pi\) is the same as the prior \(\mu^2\sim\gamma^2\chi^2_k\) with a very large \(\gamma^2\): it puts almost all its mass on strong instruments, more so the more instruments there are. The prior of Giannone, Lenza and Primiceri is flat on \(\mu^2\) instead:

\[
p(\pi\mid\sigma_v^2)\propto\left(\frac{\pi'Z'Z\pi}{\sigma_v^2}\right)^{-(k-2)/2}\left(\frac{1}{\sigma_v^2}\right)^{k/2}.
\]

With two instruments it is flat in \(\pi\); with more it shrinks \(\pi\) toward zero; with one it moves mass away from zero. For \(k>2\) it is a normal prior on \(\pi\) with a flat hyperprior on its scale \(\gamma^2\), and the Gibbs sampler of the paper's Appendix B draws \(\beta,\delta\), the variances, \(\pi\) and \(\gamma^2\) in turn. The posterior is always proper.

| Symbol | Variable | Definition |
|---|---|---|
| \(y\) | `cons_growth` | Real consumption growth, annualised % |
| \(x\) | `real_rate` | Ex-post real three-month Treasury-bill rate, % |
| \(Z\) | `inflation_l2`, `cons_growth_l2`, `income_growth_l2` | Second lags of inflation, consumption growth and income growth |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots; first-stage relevance (each instrument, joint F, robust F, Stock-Yogo value) |
| 2. Specification | Instruments, controls, draws |
| 3. Estimation | Bayesian IV under both priors; 2SLS, LIML, Anderson-Rubin and CLR sets; instrument strength; endogeneity; MCMC checks |
| 4. Diagnostics | Sargan, Durbin-Wu-Hausman and residual tests of the IV equation |
| 5. Robustness | Without each instrument; trimmed samples and halves |

<div class="write" markdown="1">
**How to write it: the model**

We estimate the elasticity of intertemporal substitution (EIS) from the log-linear consumption Euler equation, regressing quarterly US consumption growth on the ex-post real Treasury-bill rate, 1959Q4-2009Q3. Because the real rate is correlated with the expectational error, we instrument it with second lags of inflation, consumption growth and income growth (Yogo 2004). As these instruments are known to be weak for the EIS, we report the Bayesian IV estimator of Giannone, Lenza and Primiceri (2026), whose prior is flat on the concentration parameter, alongside 2SLS, LIML and the weak-instrument-robust Anderson-Rubin and conditional likelihood ratio confidence sets.
</div>

## Step 1: pre-tests

```python
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("euler.csv").read()
spec = dict(outcome="cons_growth", treat="real_rate", instruments=["inflation_l2", "cons_growth_l2", "income_growth_l2"], time="date")
r = oes.run("bayes_iv", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

Consumption growth and the real rate are stationary, so the equation is estimated in growth rates and levels of the rate. No single instrument is significant in the first stage (t-statistics of -0.75, 1.29 and 1.11), and the joint F is 2.15 (p = 0.095), with a heteroskedasticity-robust F of 1.81. Both are far below the Stock-Yogo value of 22.3 for three instruments. The instruments are weak, which is the case this method is built for.
</div>

## Step 2: specification

One endogenous regressor, three instruments and no controls beyond the constant (controls would be partialled out with flat priors). The sampler takes 10,000 draws after 2,000 burn-in, and the intervals are equal-tailed 95% credible intervals.

## Step 3: estimation

```python
oes.show(r, "Effect of")
oes.show(r, "Instrument strength")
oes.show(r, "Endogeneity")
oes.show(r, "MCMC")
oes.plot(r, ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

2SLS gives an EIS of 1.72 with a Wald interval from 0.24 to 3.20, which looks precise. The weak-instrument-robust sets disagree: the conditional likelihood ratio set runs from 1.08 to infinity, and the Anderson-Rubin set is unbounded on both sides. The Bayesian IV with a flat prior on instrument strength agrees with the robust sets: its posterior median is 2.35 and its 95% interval runs from 1.06 to 13.95, a long right tail where 2SLS reports precision. The naive flat prior on the first-stage coefficients gives a much narrower interval (0.96 to 5.22), because it assumes strong instruments. The posterior median of the concentration parameter is 4.7 (\(\mu^2/k\) = 1.6), confirming that the data say little about instrument strength. The posterior of \(\delta\) lies well below zero, so the real rate is endogenous.
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The Sargan test does not reject the validity of the instruments (2.44, p = 0.29), and the Durbin-Wu-Hausman test rejects exogeneity of the real rate (t = -4.12), so instrumenting is needed. The IV residuals are strongly autocorrelated (Ljung-Box 164.8), non-normal and heteroskedastic. The Bayesian IV likelihood assumes serially uncorrelated, homoskedastic errors, so a paper should say so and treat the interval as a guide to identification strength rather than as exact.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The posterior median stays between 1.8 and 2.4 without any one instrument and without the first or last 20 quarters, and the lower end of the interval stays near 1. The upper end moves a lot (from 6.7 to 207), as it should when identification is weak. The second half of the sample gives a smaller EIS (0.93) with a slightly stronger first stage (F = 4.9). The robust conclusion is that the data exclude an EIS near zero but cannot bound it from above.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The instruments are weak: the first-stage F statistic is 2.15, well below the Stock-Yogo critical value. The 2SLS estimate of the EIS is 1.72 (95% interval 0.24 to 3.20), but this interval is not reliable with weak instruments. The Bayesian IV estimator of Giannone, Lenza and Primiceri (2026), with a flat prior on the concentration parameter, gives a posterior median of 2.35 and a 95% credible interval from 1.06 to 13.95, in line with the conditional likelihood ratio set (1.08 to infinity). The data therefore rule out a small EIS but do not bound it from above. The lower bound is stable across instrument sets and subsamples.
</div>

| Report | What | Where |
|---|---|---|
| Data | Stationarity; first-stage strength | Step 1 |
| Specification | Instruments, prior, draws | Step 2 |
| Main result | Posterior of the EIS next to 2SLS, LIML, AR and CLR | Step 3 |
| Diagnostics | Overidentification, endogeneity, residuals | Step 4 |
| Robustness | Instrument sets and subsamples | Step 5 |

**Validation.** The paper's Angrist-Krueger data could not be loaded here, so the OES code was checked on the paper's simulation designs. With ten irrelevant instruments (experiment 1), 2SLS intervals contained the true value in 38% of 200 samples and the naive Bayesian intervals in 49%, while the flat-prior-on-strength intervals contained it in 100% and were very wide, as in the paper. With weak random first stages (experiment 2) coverage was 96% against 75% for 2SLS, and with strong instruments the posterior median matched 2SLS.

**References.** Giannone, D., Lenza, M. and Primiceri, G. E. (2026), "Bayesian Inference in IV Regressions," ECB Working Paper 3189. Andrews, D. W. K., Moreira, M. J. and Stock, J. H. (2006), "Optimal Two-Sided Invariant Similar Tests for Instrumental Variables Regression," *Econometrica* 74(3). Stock, J. H. and Yogo, M. (2005), "Testing for Weak Instruments in Linear IV Regression," in *Identification and Inference for Econometric Models*. Yogo, M. (2004), "Estimating the Elasticity of Intertemporal Substitution When Instruments Are Weak," *Review of Economics and Statistics* 86(3).
