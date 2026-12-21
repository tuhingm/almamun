title: Return Predictability Workflow (Stambaugh Bias, Amihud-Hurvich, IVX and Out-of-Sample R2)
short: Return predictability
when: You want to test whether a persistent variable, such as an interest rate, a spread or a valuation ratio, predicts stock returns, and you need inference that does not over-reject when the predictor is close to a unit root
data: Monthly US data, February 1959 to March 2017: the market excess return of Fama and French and the Treasury bill rate, the term spread, the Aaa spread over the federal funds rate and inflation from FRED-MD (Ken French's data library via the Python package linearmodels, and the FRED-MD vintage of the R package BVAR)
tools: Python · OES engine · numpy · statsmodels
oes: predret
lead: Use this workflow for predictive regressions of returns on lagged variables. It measures the persistence of each predictor and the correlation of its innovations with returns, corrects the OLS slope for small-sample bias (Stambaugh 1999; Amihud and Hurvich 2004), tests predictability with the IVX Wald test of Kostakis, Magdalinos and Stamatogiannis (2015), which is valid whatever the degree of persistence, checks residuals and stability, varies the sample and the IVX tuning, and evaluates recursive out-of-sample forecasts by R2_OS, the Clark-West test and the utility gain of a mean-variance investor.
---

In the predictive system \(r_{t+1} = \mu + \beta x_t + u_{t+1}\), \(x_{t+1} = \theta + \rho x_t + v_{t+1}\), OLS estimates \(\beta\) with bias \(E[\hat\beta - \beta] = (\sigma_{uv}/\sigma_v^2) E[\hat\rho - \rho] \approx -(\sigma_{uv}/\sigma_v^2)(1 + 3\rho)/T\) (Stambaugh 1999), and when \(\rho\) is near one the t-statistic is not normal. Amihud and Hurvich (2004) add a reduced-bias estimate of the innovation \(v_t\) to the regression. The IVX estimator instruments \(x_t\) with a filtered version of its own changes, \(\tilde z_t = R_{nz}\tilde z_{t-1} + \Delta x_t\) with \(R_{nz} = 1 - 1/T^{0.95}\), which is less persistent than \(x_t\) and gives a Wald statistic that is chi-square under the null for stationary, near-unit-root and unit-root predictors alike (Kostakis, Magdalinos and Stamatogiannis 2015).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Excess return, four predictors, 1959 to 2017; out of sample from 1980</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; 697 monthly regressions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">AR(1) persistence and ADF of each predictor; innovation correlations</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; three near-unit-root predictors, small correlations</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">OLS, bias corrections, IVX; out-of-sample check</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; IVX for inference</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Slopes by OLS, Stambaugh, Amihud-Hurvich and IVX; joint tests</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Ljung-Box, ARCH, split-sample stability</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Halves of the sample, IVX tuning, quarterly data</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">R2_OS, Clark-West, utility gain</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `month` | Month (1959-02 to 2017-03) |
| `MktRF`, `SMB`, `HML`, `Mom`, `RF` | Fama-French market excess return, size, value and momentum factors and the one-month Treasury bill rate (decimal returns) |
| `NoDur` ... `Other` | Twelve industry portfolio returns |
| `S1V1` ... `S5V5`, `S1M1` ... `S5M5` | Size-value and size-momentum portfolio returns |
| `tbill` | Three-month Treasury bill rate (percent a year) |
| `term` | Ten-year Treasury yield minus the bill rate (percentage points) |
| `aaa_ff` | Moody's Aaa corporate yield minus the federal funds rate (percentage points) |
| `inflation`, `cons_growth`, `ip_growth` | Monthly change in the log of the PCE price index, of real consumption and of industrial production |

Download the example data, [us_portfolios_macro.csv](examples/us_portfolios_macro.csv), and the replication script, [predret_replication.py](examples/predret_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("us_portfolios_macro.csv").read()
spec = dict(time="month", returns="MktRF", predictors=["tbill", "term", "aaa_ff", "inflation"], oos_start="1980-01", gamma=3)
r = oes.run("predret", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Next month's market excess return is regressed on four predictors known this month. The sample runs from 1959-02 to 2017-03 (698 months), and out-of-sample forecasts start in 1980-01.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The bill rate is almost a random walk (AR coefficient 0.9915, half-life 81 months), and the term and Aaa spreads are also highly persistent (0.958 and 0.968). The correlations between return and predictor innovations are small (from -0.14 for the bill rate to 0.06), so the Stambaugh bias will be small even though OLS t-tests remain unreliable. Inflation is much less persistent (0.712).
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Three of the four predictors are near a unit root, so the tree replaces OLS t-tests by IVX inference and reports the two bias-corrected slopes; the out-of-sample check follows in Stage 7.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The bias corrections barely move the slopes (the bill rate from -0.00089 to -0.00097), as the small innovation correlations predicted. IVX rejects the null of no predictability for the Aaa spread (p = 0.006), the term spread (p = 0.040) and inflation (p = 0.041), but not for the bill rate (p = 0.070). The ARCH effects in Stage 5 matter: with the heteroskedasticity-robust middle matrix, an extension of this workflow, only the two spreads stay significant, and the joint IVX test goes from p = 0.042 to p = 0.142.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The residuals are not autocorrelated (Ljung-Box p = 0.52) but show strong volatility clustering (ARCH p = 0.001), which is why the robust columns of Stage 4 are the safer reading. The split-sample test does not reject equal slopes in the two halves (p = 0.38).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The evidence comes from the first half of the sample: from 1959 to 1988 every predictor is significant (the Aaa spread at p = 0.001), while from 1988 to 2017 none is (all p above 0.74). The IVX tuning (exponent 0.9 or 0.99) hardly matters, and with quarterly returns only the Aaa spread remains significant (p = 0.038).
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Cumulative squared-error advantage over the historical mean (rising = predictor better)", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Out of sample, from 1980-02, no predictor beats the historical mean in squared error: R2_OS ranges from -0.57% for the Aaa spread to 0.05% for inflation, and the kitchen-sink model loses 3.03%. The Clark-West tests are not significant (largest t 1.27). A mean-variance investor would still have gained between 0.86% and 1.64% a year from the single predictors, because timing gains show up in utility before they show up in squared errors.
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

Interest-rate spreads predict the US market excess return in sample: the IVX Wald test, which is robust to the persistence of the predictors, rejects no predictability for the Aaa-federal funds spread (p = 0.006) and the term spread (p = 0.040). The evidence is concentrated before 1988, and out of sample from 1980 no predictor beats the historical mean (R2_OS at most 0.05%), although timing on the spreads would have raised a mean-variance investor's certainty-equivalent return by 1.2 to 1.6 percent a year.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic (no random draws); seed 2008 is recorded but not used. The data combine Ken French's portfolio returns and the 2023-10 vintage of FRED-MD, merged by month.
</div>

## Common mistakes

- Using OLS t-statistics for highly persistent predictors.
- Reporting a bias-corrected slope without saying how large the innovation correlation is.
- Ignoring conditional heteroskedasticity in monthly returns.
- Claiming predictability from in-sample tests alone, without out-of-sample evidence.
- Searching over many predictors and reporting the best one without adjustment.
- Not checking whether the evidence comes from one subperiod.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are the t-statistics inflated by persistence? | Stage 4 IVX. |
| Is heteroskedasticity handled? | Stage 5 ARCH test and the robust IVX columns. |
| Does it hold in both halves? | Stage 6. |
| Does it work out of sample? | Stage 7. |
| Is it economically meaningful? | Stage 7 utility gain. |

**References.** Stambaugh, R. F. (1999), "Predictive Regressions," *Journal of Financial Economics* 54(3), 375-421. Amihud, Y. and Hurvich, C. M. (2004), "Predictive Regressions: A Reduced-Bias Estimation Method," *Journal of Financial and Quantitative Analysis* 39(4), 813-841. Kostakis, A., Magdalinos, T. and Stamatogiannis, M. P. (2015), "Robust Econometric Inference for Stock Return Predictability," *Review of Financial Studies* 28(5), 1506-1553. Campbell, J. Y. and Yogo, M. (2006), "Efficient Tests of Stock Return Predictability," *Journal of Financial Economics* 81(1), 27-60. Welch, I. and Goyal, A. (2008), "A Comprehensive Look at the Empirical Performance of Equity Premium Prediction," *Review of Financial Studies* 21(4), 1455-1508. Campbell, J. Y. and Thompson, S. B. (2008), "Predicting Excess Stock Returns Out of Sample: Can Anything Beat the Historical Average?" *Review of Financial Studies* 21(4), 1509-1531. Clark, T. E. and West, K. D. (2007), "Approximately Normal Tests for Equal Predictive Accuracy in Nested Models," *Journal of Econometrics* 138(1), 291-311. Newey, W. K. and West, K. D. (1987), "A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix," *Econometrica* 55(3), 703-708. French, K. R., Data Library (via the Python package linearmodels, data set french); McCracken, M. W. and Ng, S. (2016), FRED-MD (via the R package BVAR).
