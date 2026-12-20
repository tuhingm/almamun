title: Cointegration with Multiple Structural Breaks (Maki and Kejriwal-Perron)
short: Cointegration with breaks
when: Two or more I(1) series look tied together in the long run, but the tie may have shifted at dates you do not know, and you need the tests, the break dates and regime-specific long-run coefficients a paper reports
data: Annual real S&P composite price and dividend index (Shiller), 1871-2022, in logs; 152 years
tools: Python · OES engine · NumPy
oes: coint_breaks
lead: Use this workflow when a long-run relation may have changed: a price-dividend relation across monetary regimes, money demand after financial innovation, energy demand after a policy reform. Engle-Granger and Johansen tests lose power, and can reject cointegration outright, when the cointegrating vector shifts. Gregory and Hansen (1996) allow one shift; Maki (2012) allows up to five at unknown dates; Kejriwal and Perron (2010) test how many breaks the long-run coefficients have. The nine-stage workflow runs these tests in order, picks the break structure, estimates regime-specific long-run elasticities by dynamic OLS and checks the result.
---

The workflow starts from the static long-run regression \(y_t = \mu_j + \beta_j' x_t + u_t\) for observations in regime \(j\), where the regimes are separated by unknown break dates. Cointegration means \(u_t\) is stationary. Maki's statistic is the smallest ADF t-statistic on \(\hat u_t\) over break dates found one at a time; it is compared with critical values that depend on the number of regressors, the maximum number of breaks and the break model (level shift, level shift with trend, regime shift, regime shift with trend). Kejriwal-Perron type sup-F and sequential tests then ask how many breaks the long-run coefficients really have, using dynamic OLS so that the F statistics are valid with endogenous I(1) regressors.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Is the question a long-run relation that may have shifted? Sample length, regimes of at least 15% of T</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; too few observations per regime: lower the maximum number of breaks</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF, PP, KPSS on levels and differences; Engle-Granger; Gregory-Hansen; Maki models 0-3; sup-F, UDmax and sequential F on the DOLS regression</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; not all I(1): stop, cointegration does not apply; no test rejects: no long-run relation</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Which Maki model rejects; number of breaks by sequential F (BIC and LWZ shown)</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the sequential tests decide the number of breaks; the first rejecting model in the order regime shift, level shift, regime shift with trend, level shift with trend gives the break structure</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Dynamic OLS without breaks (baseline) and with regime-specific coefficients; Wald test of equal slopes</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; slopes differ: report regime-specific elasticities</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">ADF on the final residual; Ljung-Box, Jarque-Bera, ARCH; CUSUM</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; residual not clearly stationary or CUSUM crosses: treat estimates as descriptive or allow more breaks</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Other Maki models, trimming, ADF lag rule, maximum breaks, DOLS leads and lags, shorter samples</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a result that survives most rows is robust</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Speed of adjustment and half-life in each regime; charts of the fit and the regime coefficients</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, engine and package versions</span></div></div>

| Variable | Definition |
|---|---|
| `year` | Calendar year |
| `log_real_price` | Log of the annual mean of the real S&P composite price index |
| `log_real_dividend` | Log of the annual mean of real dividends on the index |

Download the example data, [stock_dividends.csv](examples/stock_dividends.csv), and the replication script, [coint_breaks_replication.py](examples/coint_breaks_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("stock_dividends.csv").read()
spec = dict(y="log_real_price", x=["log_real_dividend"], time="year", max_breaks=3, trim=0.15,
            lag_rule="tsig", max_lags=8, leads=2, model="auto")
r = oes.run("coint_breaks", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The question is whether real stock prices and real dividends share a long-run relation and whether it shifted. With 152 annual observations, three breaks and 15 per cent trimming, every regime has at least 22 years. The design table warns that three breaks leave about 38 years per regime, so the regime-specific elasticities will be less precise than the full-sample one.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Both series are I(1): the ADF tests do not reject a unit root in levels (p = 0.94 and 0.95 with a constant) and reject it in differences, and KPSS rejects stationarity in levels. Engle-Granger rejects no cointegration at 5 per cent (statistic -3.57, p = 0.026). Gregory-Hansen finds cointegration with one regime shift in 1992 (-5.78 against -4.95), and three of the four Maki models reject no cointegration with up to three breaks; the regime-shift model gives -6.24 against a 5 per cent value of -5.70. The break tests on the dynamic OLS regression reject a stable cointegrating vector (sup-F(1) = 7.19 against 5.85, UDmax = 7.19), but the sequential test of a second break given one does not reject (2.30 against 4.57).
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree follows the pre-tests: all variables are I(1), cointegration holds with and without breaks, and the regime-shift model is the first that rejects. The sequential tests choose one break in the long-run coefficients; BIC would take three and LWZ two, which is why Bai and Perron (2003) prefer the sequential procedure. The estimator is dynamic OLS with regime-specific constant and slope.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Without breaks the long-run elasticity of prices with respect to dividends is 1.64 (HAC s.e. 0.08). With the break the dynamic OLS places in 1996, the elasticity is 1.42 (0.09) from 1871 to 1995 and 0.78 (0.17) from 1996 to 2022, and the constant rises from 2.43 to 4.53. The Wald test rejects equal slopes (12.4, p < 0.001): the relation shifted toward a higher price level that tracks dividends less closely.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Equilibrium error", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The diagnostics do not let the result off lightly. The ADF statistic on the final residual is -4.61 against a guide value of -4.90, so the break-adjusted error is not clearly stationary at 5 per cent, and the CUSUM path crosses its bound (ratio 1.15). The residuals are autocorrelated and heteroskedastic, which the HAC errors allow for, and close to normal (Jarque-Bera p = 0.44). Together these say the one-break model captures the main shift but not all the instability in a century and a half of data.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Cointegration with breaks survives most variations: the regime-shift statistic stays below its critical value with 10 or 20 per cent trimming, with the AIC and BIC lag rules, with two or four breaks, and in both shortened samples. The 1990s break appears in nearly every row (1992 to 1997), while the earlier dates move between 1895 and 1974. The post-1996 elasticity stays between 0.72 and 0.86 for one to three DOLS leads and lags. Only the regime shift with trend model fails to reject.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Long-run coefficient", size=(5, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Deviations from the long-run relation close at about 23 per cent a year in both regimes (half-life about 2.7 years), so the break changed the level and slope of the relation rather than how fast prices return to it. The adjustment coefficient in the short second regime is imprecise (s.e. 0.15).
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

Real stock prices and real dividends (annual, 1871-2022) are I(1) and cointegrated once a structural break is allowed. Maki's (2012) test with a regime shift rejects no cointegration (-6.24 against a 5 per cent critical value of -5.70), and Kejriwal-Perron type tests on the dynamic OLS regression point to one break, dated 1996 (sup-F(1) = 7.19). The long-run elasticity of prices with respect to dividends falls from 1.42 (s.e. 0.09) before the break to 0.78 (0.17) after it, and the difference is significant (Wald 12.4, p < 0.001). Break-adjusted residual tests are borderline, so we read the post-1996 regime as a shift in valuation levels rather than a fully stable new equilibrium.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic, so no seed is needed. The record gives the engine version, the example file and the package versions; the script reproduces every table. The page's numbers come from running exactly this code.
</div>

## Common mistakes

- Testing cointegration with Engle-Granger or Johansen alone when the sample spans a century: a shifting vector makes them lose power, and a rejection or non-rejection can both mislead.
- Using Engle-Granger critical values for a residual from a regression with breaks; the break dates are estimated, so the Maki or Gregory-Hansen tables apply.
- Counting breaks with BIC alone; it over-fits breaks in levels regressions. Use the sequential F tests and report the criteria beside them.
- Running the break F tests on a static OLS regression; with endogenous I(1) regressors the F statistics need dynamic OLS (or FM-OLS) to have their tabulated distributions.
- Reading the Maki break dates as the dates of the long-run shift; they are the dates that minimise the ADF statistic and can differ from the dates that minimise the sum of squared residuals.
- Reporting regime-specific elasticities without testing that they differ, or without saying how many observations each regime has.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are the variables I(1)? | Stage 2 unit-root table (ADF, PP and KPSS). |
| Why not a standard cointegration test? | Stage 2: Engle-Granger beside Gregory-Hansen and four Maki models. |
| How did you choose the number of breaks? | Stage 2 sequential F and Stage 3 criteria. |
| Do the long-run coefficients really change? | Stage 4 Wald test of equal slopes. |
| Is the equilibrium error stationary after the breaks? | Stage 5 residual ADF and CUSUM. |
| Do the break dates depend on your choices? | Stage 6 rows for models, trimming, lag rules and samples. |

**References.** Maki, D. (2012), "Tests for Cointegration Allowing for an Unknown Number of Breaks," *Economic Modelling* 29(5), 2011-2015. Kejriwal, M. and Perron, P. (2010), "Testing for Multiple Structural Changes in Cointegrated Regression Models," *Journal of Business and Economic Statistics* 28(4), 503-522. Gregory, A. W. and Hansen, B. E. (1996), "Residual-Based Tests for Cointegration in Models with Regime Shifts," *Journal of Econometrics* 70(1), 99-126. Bai, J. and Perron, P. (2003), "Computation and Analysis of Multiple Structural Change Models," *Journal of Applied Econometrics* 18(1), 1-22. Saikkonen, P. (1991), "Asymptotically Efficient Estimation of Cointegration Regressions," *Econometric Theory* 7(1), 1-21. Stock, J. H. and Watson, M. W. (1993), "A Simple Estimator of Cointegrating Vectors in Higher Order Integrated Systems," *Econometrica* 61(4), 783-820. Shiller, R. J., stock market data used in *Irrational Exuberance* (annual means of the monthly series). Note: the Maki critical values are those transcribed in the R package makicoint; the Kejriwal-Perron type critical values are simulated by the engine (T = 400, 2,000 replications) and are not the published tables.
