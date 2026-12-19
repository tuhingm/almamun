title: Business-Cycle Regimes Workflow (Markov-Switching Dynamic Factor Model)
short: MS factor model
when: You want recession probabilities from several coincident indicators and need the factor checks, regime-number tests, regime dating against NBER, diagnostics and robustness a business-cycle paper reports
data: U.S. quarterly GDP, consumption, investment and income growth with NBER dates, 1959-2009
tools: Python · OES engine · statsmodels
oes: ms_dfm
lead: Use this guide when you want to date recessions from data. The Markov-switching dynamic factor model of Diebold and Rudebusch (1996), Kim and Nelson (1998) and Chauvet (1998) extracts the common movement of several coincident indicators and lets its mean switch between expansions and recessions. A paper has to show that one factor summarises the indicators, test the number of regimes, report the switching model, classify and date the regimes, compare them with the official chronology and check the result with other factors and specifications. The OES workflow runs this chain with the two-step estimator.
---

## The workflow

Step one estimates a dynamic factor model for the standardised indicators,

\[
x_{it} = \lambda_i f_t + e_{it}, \qquad f_t = \phi_1 f_{t-1} + \phi_2 f_{t-2} + u_t, \qquad e_{it} = \rho_i e_{i,t-1} + \varepsilon_{it}.
\]

Step two fits a Markov-switching autoregression to the smoothed factor, with a mean that depends on a hidden regime \(s_t\):

\[
f_t - \mu_{s_t} = \sum_{j=1}^{p} a_j \left(f_{t-j} - \mu_{s_{t-j}}\right) + \sigma v_t, \qquad \Pr(s_t = j \mid s_{t-1} = i) = p_{ij}.
\]

The low-mean regime is the recession regime. Camacho, Perez-Quiros and Poncela (2018) show that this two-step estimator gives recession probabilities very close to the one-step estimate.

| Variable | Definition |
|---|---|
| `gdp_growth` | real GDP, annualised quarterly growth, % |
| `cons_growth` | real consumption, annualised quarterly growth, % |
| `inv_growth` | real investment, annualised quarterly growth, % |
| `income_growth` | real disposable income, annualised quarterly growth, % |
| `nber_recession` | 1 in NBER recession quarters |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; unit roots; correlations; eigenvalues and Bai-Ng criteria |
| 2. Specification | Dynamic factor model; information criteria for 1 to 3 regimes; linearity test |
| 3. Estimation | Markov-switching AR for the factor; transition probabilities; durations |
| 4. Diagnostics | Regime classification measure; regime dates; residual tests; NBER concordance and turning points |
| 5. Robustness | Principal component; switching variance; no AR terms; GDP alone; three regimes |

## Step 1: pre-tests

```python
import oes_engine as oes

data = open("coincident_us.csv").read()
spec = dict(vars=["gdp_growth", "cons_growth", "inv_growth", "income_growth"], reference="nber_recession", time="date", regimes=2, order=2)
r = oes.run("ms_dfm", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

All four growth rates are stationary. They move together: GDP correlates 0.82 with investment and 0.66 with consumption, while income is the loosest link (0.31 to 0.44). The first eigenvalue explains 62.5 per cent of the variance and is three times the second, which supports one common factor. The Bai-Ng criteria choose three, but with four series they are not reliable, so the workflow follows the business-cycle literature and uses one factor.
</div>

## Step 2: the factor and the number of regimes

```python
oes.show(r, "Step 2")
oes.plot(r, "Common factor", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

All four indicators load significantly on the factor, GDP most (0.94) and income least (0.43). The factor correlates 0.95 with the first principal component. The case for two regimes is not clear-cut. AIC prefers three regimes, BIC one and HQIC is almost tied between one and three. The likelihood-ratio statistic for two regimes against one is 8.6, below the Garcia (1998) 5 per cent critical value of about 14, and the Davies bound gives p = 0.26. Regime-switching tests have low power with a few short recessions in 200 quarters; the paper should say that two regimes are chosen for their economic meaning, and step 4 checks that meaning against NBER dates.
</div>

## Step 3: the switching model

```python
oes.show(r, "Step 3")
oes.plot(r, "Smoothed probability", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

The low regime has a factor mean of -1.84 standard deviations, against +0.21 in the high regime, so it is a recession regime. Expansions are persistent (probability 0.95 of staying, expected duration 19.5 quarters) and recessions are short (0.57, 2.3 quarters). The model spends 10 per cent of the quarters in the recession regime. The factor keeps some autocorrelation within regimes (AR coefficients 0.25 and 0.20).
</div>

## Step 4: classification, dating and NBER

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The regime classification measure is 13, well below the threshold of about 30, so most quarters are assigned to one regime with confidence. The model and NBER agree on 90 per cent of quarters, and the model gives false recession signals in only 3 per cent of expansion quarters. It detects half of the NBER recession quarters. The turning-point table shows why: it finds the 1960, 1973, 1980, 1981 and 2008 recessions within a quarter or two, and the 1970 recession three quarters late, but it misses the mild 1990-91 and 2001 recessions entirely. The residuals are not autocorrelated (p = 0.33) and have no ARCH effects (p = 0.32), but they have fat tails.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

Using the first principal component instead of the factor, dropping the AR terms or using GDP growth alone gives the same picture: a short recession regime and concordance with NBER of 0.90 to 0.93. Letting the variance switch changes the answer completely: the regimes then separate the high-volatility period before 1984 from the Great Moderation (low-regime duration 111 quarters, two switches) and concordance falls to 0.58. A third regime adds a high-growth state and leaves the recession regime almost unchanged. The finding that survives is that the factor identifies the deep postwar recessions but not the mild ones; a paper should keep the variance fixed, or model the volatility break separately, as McConnell and Perez-Quiros (2000) do.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

We extract a common factor from quarterly growth in GDP, consumption, investment and income (1959-2009) with a dynamic factor model and fit a two-regime Markov-switching AR(2) to it. The first factor explains 62.5 per cent of the variance of the indicators. The recession regime has a factor mean 2 standard deviations below the expansion regime and an expected duration of 2.3 quarters, against 19.5 for expansions. The classification is sharp (RCM = 13) and agrees with NBER dates in 90 per cent of quarters with 3 per cent false signals. The model dates the 1960, 1973-75, 1980, 1981-82 and 2008-09 recessions within two quarters but misses the mild 1990-91 and 2001 recessions. A linearity test does not reject one regime (LR = 8.6, Davies p = 0.26), so two regimes are motivated by their economic interpretation. Results are similar with a principal-component factor, without AR terms and for GDP alone; with switching variances the model captures the Great Moderation instead of recessions.
</div>

| Report | What | Where |
|---|---|---|
| Data | Unit roots, correlations, number of factors | Step 1 |
| Specification | Factor loadings, number of regimes, linearity | Step 2 |
| Main result | Switching model, transition probabilities, durations | Step 3 |
| Diagnostics | RCM, dates, residuals, NBER comparison | Step 4 |
| Robustness | Factor estimate, variance, AR terms, GDP alone, 3 regimes | Step 5 |

**References.** Camacho, M., Perez-Quiros, G. and Poncela, P. (2018), "Markov-Switching Dynamic Factor Models in Real Time," *International Journal of Forecasting* 34. Chauvet, M. (1998), "An Econometric Characterization of Business Cycle Dynamics with Factor Structure and Regime Switching," *International Economic Review* 39. Diebold, F. X. and Rudebusch, G. D. (1996), "Measuring Business Cycles: A Modern Perspective," *Review of Economics and Statistics* 78. Garcia, R. (1998), "Asymptotic Null Distribution of the Likelihood Ratio Test in Markov Switching Models," *International Economic Review* 39. Hamilton, J. D. (1989), "A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle," *Econometrica* 57. Kim, C.-J. and Nelson, C. R. (1998), "Business Cycle Turning Points, a New Coincident Index, and Tests of Duration Dependence Based on a Dynamic Factor Model with Regime Switching," *Review of Economics and Statistics* 80. McConnell, M. M. and Perez-Quiros, G. (2000), "Output Fluctuations in the United States: What Has Changed since the Early 1980s?" *American Economic Review* 90.
