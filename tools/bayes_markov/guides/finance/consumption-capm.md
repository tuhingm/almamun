title: Consumption CAPM Workflow (Euler-Equation GMM, Identification-Robust Sets and the Hansen-Jagannathan Bound)
short: Consumption CAPM
when: You want to test the consumption-based asset pricing model, estimate risk aversion from Euler equations, and show how large the equity premium puzzle is in your data
data: Monthly real returns of 9 US size-value portfolios, the market and the Treasury bill, February 1959 to March 2017, with growth of real personal consumption expenditure and PCE inflation from FRED-MD (Ken French's data library via the Python package linearmodels; FRED-MD via the R package BVAR)
tools: Python · OES engine · numpy · scipy
oes: ccapm
lead: Use this workflow to confront the power-utility consumption model with returns. It checks the time-series properties of consumption growth, its correlation with returns and whether consumption risk differs across assets (otherwise risk aversion is not identified), estimates the time discount factor and risk aversion by two-step GMM with lagged instruments (Hansen and Singleton 1982), builds identification-robust S-sets for risk aversion (Stock and Wright 2000), estimates a linearised consumption SDF and compares it with the CAPM by the Hansen-Jagannathan distance, finds the smallest risk aversion that satisfies the Hansen-Jagannathan bound, and repeats the analysis with quarterly and annual consumption.
---

With power utility the stochastic discount factor is \(m_{t+1} = \beta (C_{t+1}/C_t)^{-\gamma}\), and every real gross return satisfies the Euler equation \(E_t[m_{t+1} R_{t+1}] = 1\) (Lucas 1978; Breeden 1979). Multiplying by instruments known at \(t\) gives unconditional moments for GMM (Hansen and Singleton 1982). Any valid SDF must satisfy the Hansen-Jagannathan bound \(\sigma(m)/E(m) \ge |E(R^e)|/\sigma(R^e)\) for every excess return (Hansen and Jagannathan 1991): with smooth consumption only a very large \(\gamma\) produces a volatile enough SDF, the equity premium puzzle of Mehra and Prescott (1985). The Hansen-Jagannathan distance measures the largest pricing error of a misspecified SDF per unit of payoff norm and allows models to be compared on the same scale (Hansen and Jagannathan 1997).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">9 portfolios, market, bill; real returns; consumption growth</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; 698 months</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Autocorrelation of consumption; correlation with the market; spread in consumption risk; maximum Sharpe ratio</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; weak link to returns</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Is gamma identified; nonlinear or linear model; weighting; instruments</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; robust S-sets next to GMM</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Hansen-Singleton GMM; S-set; linear consumption and market SDFs</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">J test; S test; HJ distances; smallest gamma meeting the HJ bound</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Quarterly and annual consumption, without 2008-2009, halves</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">The equity premium puzzle in numbers</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `month` | Month (1959-02 to 2017-03) |
| `S1V1` ... `S5V5` | Size-value portfolio returns (decimal, nominal) |
| `MktRF`, `RF` | Market excess return and one-month bill rate |
| `cons_growth` | Change in the log of real personal consumption expenditure (FRED-MD DPCERA3M086SBEA) |
| `inflation` | Change in the log of the PCE price index, used to deflate returns |

Download the example data, [us_portfolios_macro.csv](examples/us_portfolios_macro.csv), and the replication script, [ccapm_replication.py](examples/ccapm_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("us_portfolios_macro.csv").read()
spec = dict(time="month", assets=["S1V1", "S1V3", "S1V5", "S3V1", "S3V3", "S3V5", "S5V1", "S5V3", "S5V5"], rf="RF", market="MktRF",
            consumption="cons_growth", inflation="inflation", lags=3)
r = oes.run("ccapm", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Returns are deflated by PCE inflation, because the Euler equation holds for real returns. Real consumption grows 3.2% a year with a standard deviation of only 1.8%, the smoothness at the heart of the puzzle.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Monthly consumption growth is negatively autocorrelated (-0.16), a sign of measurement and aggregation error, so the weighting matrix is HAC and the instruments are dated before the return. Consumption growth is barely correlated with the market excess return (0.09). Consumption covariances do differ across the nine portfolios (Wald p = 0.003), so the cross-section carries some information about gamma. The test assets reach a monthly Sharpe ratio of 0.32, 1.10 a year: any valid SDF must be at least that volatile relative to its mean.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

With a correlation of 0.09 the tree treats gamma as weakly identified and reports the identification-robust S-set beside GMM. Both the nonlinear Euler equations and a linear SDF are estimated, and the HJ distance compares models on a common scale.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Hansen-Singleton GMM with the bill and the market gives a time discount factor of 1.027 and risk aversion of 12.4 (s.e. 2.73). The excess-return Euler equations of the nine portfolios tell a different story: the S statistic falls as gamma rises and the 95% S-set runs from 344 to the end of the grid at 400. The linear consumption SDF needs b = 155.5 (s.e. 70.3), a risk aversion in the hundreds, against b = 3.07 for the market SDF.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Hansen-Jagannathan bound: s.d./mean of the SDF against gamma", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The J test rejects the Hansen-Singleton model (J = 32.3 with 6 degrees of freedom). The HJ distances of the consumption and market SDFs are almost equal (0.297 and 0.293) and both are rejected. Meeting the Hansen-Jagannathan bound takes a risk aversion of at least 54, far above the values of about 10 usually considered plausible.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Lower-frequency consumption helps: b falls from 155.5 with monthly data to 92.6 with quarterly sums and 48.4 with December-to-December annual growth, and the annual S-set widens to 70 to 400. Only the annual version gives a positive cross-sectional R2 (0.327); the monthly and quarterly R2 are negative because the linear SDF has no free intercept. Dropping 2008 and 2009 or splitting the sample does not rescue the monthly model.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The market equity premium is 6.2% a year. With a consumption standard deviation of 1.8% and a correlation of 0.09, the lognormal approximation needs a risk aversion of 251 to explain it, and the HJ bound alone needs at least 54: the equity premium puzzle of Mehra and Prescott (1985) in these data.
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

The power-utility consumption model fails on US data from 1959 to 2017. Hansen-Singleton GMM gives a risk aversion of 12.4 but is rejected by the J test (J = 32.3, 6 degrees of freedom), and the identification-robust S-set from nine size-value portfolios contains only values above 344. Meeting the Hansen-Jagannathan bound requires a risk aversion of at least 54, and the lognormal approximation implies 251 for the market premium. With December-to-December annual consumption the model fits better (cross-sectional R2 0.33), as Jagannathan and Wang (2007) found.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The weighted chi-square p-values of the HJ distance are simulated with seed 1982 (5,000 draws); everything else is deterministic. GMM uses Nelder-Mead minimisation from beta = 0.998 and gamma = 2 with a Newey-West weighting matrix (3 lags).
</div>

## Common mistakes

- Using nominal returns in a real Euler equation.
- Reporting a GMM estimate of gamma without asking whether it is identified.
- Using instruments dated at the same time as consumption growth, which time aggregation makes endogenous.
- Reading a high cross-sectional R2 of a linear SDF without checking its intercept and pricing errors.
- Comparing models by J statistics computed with different weighting matrices; use the HJ distance.
- Ignoring the frequency of consumption data, which changes the answer.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is gamma identified? | Stages 2 and 4. |
| Does the model fit? | Stage 5. |
| Is it the frequency of consumption data? | Stage 6. |
| How big is the puzzle? | Stage 7 and the HJ bound chart. |
| Which SDF prices the assets better? | Stage 5 HJ distances. |

**References.** Lucas, R. E. (1978), "Asset Prices in an Exchange Economy," *Econometrica* 46(6), 1429-1445. Breeden, D. T. (1979), "An Intertemporal Asset Pricing Model with Stochastic Consumption and Investment Opportunities," *Journal of Financial Economics* 7(3), 265-296. Hansen, L. P. (1982), "Large Sample Properties of Generalized Method of Moments Estimators," *Econometrica* 50(4), 1029-1054. Hansen, L. P. and Singleton, K. J. (1982), "Generalized Instrumental Variables Estimation of Nonlinear Rational Expectations Models," *Econometrica* 50(5), 1269-1286. Mehra, R. and Prescott, E. C. (1985), "The Equity Premium: A Puzzle," *Journal of Monetary Economics* 15(2), 145-161. Breeden, D. T., Gibbons, M. R. and Litzenberger, R. H. (1989), "Empirical Tests of the Consumption-Oriented CAPM," *Journal of Finance* 44(2), 231-262. Hansen, L. P. and Jagannathan, R. (1991), "Implications of Security Market Data for Models of Dynamic Economies," *Journal of Political Economy* 99(2), 225-262. Hansen, L. P. and Jagannathan, R. (1997), "Assessing Specification Errors in Stochastic Discount Factor Models," *Journal of Finance* 52(2), 557-590. Jagannathan, R. and Wang, Z. (1996), "The Conditional CAPM and the Cross-Section of Expected Returns," *Journal of Finance* 51(1), 3-53. Stock, J. H. and Wright, J. H. (2000), "GMM with Weak Identification," *Econometrica* 68(5), 1055-1096. Jagannathan, R. and Wang, Y. (2007), "Lazy Investors, Discretionary Consumption, and the Cross-Section of Stock Returns," *Journal of Finance* 62(4), 1623-1661. Cochrane, J. H. (2005), *Asset Pricing*, revised ed., Princeton University Press.
