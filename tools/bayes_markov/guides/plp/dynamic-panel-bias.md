title: Dynamic Panel Bias Correction Workflow (Nickell, Bias-Corrected LSDV, Half-Panel Jackknife, GMM)
short: Dynamic panel bias
when: You estimate a model with a lagged dependent variable and fixed effects on a short panel, and need to show that the persistence and long-run effects are not driven by the Nickell bias or by weak GMM instruments
data: Employment, wages, capital and output of 140 UK manufacturing firms, 1976-1984 (Arellano and Bond 1991); 1,031 firm-years
tools: Python · OES engine · statsmodels
oes: dyn_bias
lead: Use this workflow when a short dynamic panel has fixed effects. Least-squares dummy variables (LSDV) underestimate persistence when T is small (Nickell 1981), pooled OLS overestimates it, and difference GMM is unreliable when the series are persistent. The workflow measures the bias, checks instrument strength, and puts seven estimators side by side, from analytical, jackknife and bootstrap corrections of LSDV to Anderson-Hsiao and Arellano-Bond, with AR and Hansen tests, the OLS and LSDV bounds, robustness and long-run effects.
---

For \(y_{it} = \rho y_{i,t-1} + x_{it}'\beta + a_i + \varepsilon_{it}\), the within estimator of \(\rho\) has, as \(N\to\infty\) with \(T\) fixed, the bias (Nickell 1981)
\[
\operatorname{plim}(\hat\rho_{FE} - \rho) = -\frac{1+\rho}{T-1}\Bigl(1 - \tfrac{1}{T}\tfrac{1-\rho^T}{1-\rho}\Bigr)\Bigl[1 - \tfrac{2\rho}{(1-\rho)(T-1)}\Bigl(1-\tfrac{1-\rho^T}{T(1-\rho)}\Bigr)\Bigr]^{-1}
\]
in the pure AR(1). The half-panel jackknife removes the \(1/T\) term with \(\hat\rho_{HPJ} = 2\hat\rho - \tfrac12(\hat\rho_{(1)} + \hat\rho_{(2)})\) from the two halves of the panel (Dhaene and Jochmans 2015); the bootstrap correction finds the \(\rho\) whose simulated LSDV estimates average to the observed one (Everaert and Pozzi 2007).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Outcome, its lag, strictly exogenous regressors, time effects</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; OLS and LSDV bound the truth</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Average T; OLS persistence; first stage of y(t-2); residual autocorrelation; CD</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; weak instruments: correct LSDV</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Panel length, instrument strength, error structure</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; bias-corrected LSDV or difference GMM</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Seven estimators side by side</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">AR(1), AR(2), Hansen J, instrument count, Bond bounds</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Instrument lags, time effects, first period, longer units</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Half-life and long-run effects by estimator</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `firm`, `year` | Firm and year |
| `log_emp` | Log employment |
| `log_wage` | Log real wage |
| `log_capital` | Log gross capital |
| `log_output` | Log industry output |

Download the example data, [employment.csv](examples/employment.csv), and the replication script, [dyn_bias_replication.py](examples/dyn_bias_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("employment.csv").read()
spec = dict(y="log_emp", x=["log_wage", "log_capital", "log_output"], unit="firm", time="year",
            time_effects="yes", gmm_lags=4, boot=100)
r = oes.run("dyn_bias", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel has 140 firms with an average of 6.4 years after the lag; the regressors are treated as strictly exogenous and year effects remove common shocks.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

With T = 6.4 the Nickell bias near the LSDV estimate is about -0.268. Employment is very persistent (pooled OLS 0.9342), and the instrument for the differenced lag is weak (first-stage F 0.4544), so difference GMM will be imprecise. The within residuals are correlated with their lag (0.1841 against -0.186 under independence), a warning to check AR(2) after GMM.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Weak instruments make the bias-corrected LSDV the lead estimator; GMM is reported beside it.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Estimates of rho", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Persistence ranges from 0.5336 (LSDV) to 0.9342 (OLS). The AR(1) Nickell formula moves LSDV to 0.9103, but it ignores the regressors and overcorrects. The bootstrap correction, which accounts for them, moves LSDV only to 0.5383: with strong exogenous regressors the bias in \(\rho\) is small. The half-panel jackknife gives 0.8326 and difference GMM 0.8491 (s.e. 0.4329), both noisy.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

AR(2) is not rejected (p = 0.256) and Hansen's J accepts the 14 collapsed instruments (p = 0.255). Both the bias-corrected LSDV and difference GMM lie inside the OLS-LSDV bounds.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Difference GMM moves from 0.7346 to 0.9284 as the instrument lags change, while LSDV stays between 0.514 and 0.5336 across specifications.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The half-life of an employment shock is 1.12 years with the bias-corrected LSDV and 4.24 with difference GMM, and the long-run wage elasticity is -0.977 against -4.264. Which estimator is right decides the economic answer, which is why every one is reported.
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

In 140 firms observed for about six years, pooled OLS and LSDV bound employment persistence between 0.53 and 0.93. The bootstrap bias-corrected LSDV gives 0.54, the half-panel jackknife 0.83 and difference GMM 0.85 with a standard error of 0.43, because lagged levels are weak instruments for these persistent series. The implied long-run wage elasticity ranges from -1.0 to -4.3.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the jackknife bootstrap and the simulations of the bias correction. Use system GMM (the OES model system_gmm) when the persistence is high and initial conditions are plausibly stationary.
</div>

## Common mistakes

- Reporting LSDV persistence from a short panel without a bias correction.
- Using difference GMM when lagged levels barely predict the differences.
- Using too many instruments; collapse them.
- Applying the AR(1) Nickell formula to a model with regressors.
- Ignoring AR(2) and Hansen tests.
- Reporting long-run effects without saying how sensitive they are to rho.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the Nickell bias large? | Stage 2. |
| Are the GMM instruments strong? | Stage 2 first stage and the Stage 5 bounds. |
| Are the instruments valid? | Stage 5 AR(2) and Hansen. |
| How many instruments? | Stage 5. |
| Do estimators agree? | Stage 4 and Stage 7. |
| Are the long-run effects robust? | Stage 7. |

**References.** Nickell, S. (1981), "Biases in Dynamic Models with Fixed Effects," *Econometrica* 49(6), 1417-1426. Anderson, T. W. and Hsiao, C. (1981), "Estimation of Dynamic Models with Error Components," *Journal of the American Statistical Association* 76(375), 598-606. Arellano, M. and Bond, S. (1991), "Some Tests of Specification for Panel Data: Monte Carlo Evidence and an Application to Employment Equations," *Review of Economic Studies* 58(2), 277-297. Kiviet, J. F. (1995), "On Bias, Inconsistency, and Efficiency of Various Estimators in Dynamic Panel Data Models," *Journal of Econometrics* 68(1), 53-78. Everaert, G. and Pozzi, L. (2007), "Bootstrap-Based Bias Correction for Dynamic Panels," *Journal of Economic Dynamics and Control* 31(4), 1160-1184. Dhaene, G. and Jochmans, K. (2015), "Split-Panel Jackknife Estimation of Fixed-Effect Models," *Review of Economic Studies* 82(3), 991-1030. Bond, S. R. (2002), "Dynamic Panel Data Models: A Guide to Micro Data Methods and Practice," *Portuguese Economic Journal* 1(2), 141-162. Roodman, D. (2009), "A Note on the Theory of Too Many Instruments," *Oxford Bulletin of Economics and Statistics* 71(1), 135-158.
