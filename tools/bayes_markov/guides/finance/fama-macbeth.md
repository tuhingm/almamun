title: Fama-MacBeth Workflow (Two-Pass Risk Premia, Shanken Standard Errors and Pricing-Error Tests)
short: Fama-MacBeth
when: You want to know whether factors such as the market, size, value and momentum are priced in the cross-section of returns, how large their premia are, and whether a model leaves pricing errors
data: Monthly returns of 30 US portfolios (9 size-value, 9 size-momentum and 12 industry portfolios) and the Fama-French market, size, value and momentum factors, February 1959 to March 2017 (Ken French's data library via the Python package linearmodels)
tools: Python · OES engine · numpy
oes: fmb
lead: Use this workflow to estimate factor risk premia from a cross-section of test assets. It checks that the betas differ across assets (otherwise a premium is not identified) and that the factors are not collinear, estimates betas by time-series regressions and premia by monthly cross-sectional regressions (Fama and MacBeth 1973), corrects the standard errors for estimated betas (Shanken 1992), compares nested models by pricing-error tests and cross-sectional R2 with a bootstrap interval, tests whether traded factors price themselves, varies the second-pass estimator, the betas, the period and the assets, and reports the largest pricing errors and the t > 3 hurdle for new factors.
---

First, regress each asset's excess return on the factors over the whole sample, \(R^e_{it} = a_i + \beta_i' f_t + \varepsilon_{it}\). Second, in each month regress the cross-section of excess returns on the estimated betas, \(R^e_{it} = \gamma_{0t} + \hat\beta_i'\lambda_t + \alpha_{it}\); the premium is \(\hat\lambda = \frac{1}{T}\sum_t \hat\lambda_t\) with variance \(\widehat{\text{Var}}(\lambda_t)/T\) (Fama and MacBeth 1973). Because the betas are estimated, Shanken (1992) multiplies the cross-sectional part of the variance by \(1 + \lambda'\Sigma_f^{-1}\lambda\) and adds \(\Sigma_f/T\). For a traded factor the model implies \(\lambda = E[f]\) and \(\gamma_0 = 0\); testing these restrictions is a stronger check than a high cross-sectional R2 (Lewellen, Nagel and Shanken 2010).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">30 test assets, 4 factors, excess returns, 698 months</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; nested models: CAPM, three factors, four factors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Betas equal across assets; spread of betas; factor correlations</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; all factors identified</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Shanken correction; full-sample or rolling betas; OLS or GLS</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; full-sample betas, OLS, Shanken errors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Premia and t-statistics for the three models</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Pricing-error tests; premia against factor means; cross-sectional R2</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">GLS, rolling betas, halves, worst-priced assets dropped</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Largest pricing errors; annual premia and the t &gt; 3 hurdle</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `month` | Month (1959-02 to 2017-03) |
| `MktRF`, `SMB`, `HML`, `Mom` | Market excess return, size, value and momentum factors (decimal monthly returns) |
| `RF` | One-month Treasury bill rate |
| `S1V1` ... `S5V5` | Portfolios sorted on size (1 small to 5 big) and book-to-market (1 growth to 5 value); quintiles 1, 3 and 5 |
| `S1M1` ... `S5M5` | Portfolios sorted on size and past returns (1 losers to 5 winners) |
| `NoDur` ... `Other` | Twelve industry portfolios |

Download the example data, [us_portfolios_macro.csv](examples/us_portfolios_macro.csv), and the replication script, [fmb_replication.py](examples/fmb_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("us_portfolios_macro.csv").read()
assets = ["S1V1", "S1V3", "S1V5", "S3V1", "S3V3", "S3V5", "S5V1", "S5V3", "S5V5", "S1M1", "S1M3", "S1M5", "S3M1", "S3M3", "S3M5",
          "S5M1", "S5M3", "S5M5", "NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq", "Telcm", "Utils", "Shops", "Hlth", "Money", "Other"]
spec = dict(time="month", assets=assets, rf="RF", factors=["MktRF", "SMB", "HML", "Mom"], rolling=60)
r = oes.run("fmb", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The 30 test assets mix size-value, size-momentum and industry portfolios, so they are not all sorted on the characteristics behind the factors. Returns are in excess of the bill rate. The workflow compares the CAPM, the three-factor model and the four-factor model with momentum.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Betas differ significantly across the 30 assets for every factor (Wald statistics from 562 for the market to 16743 for size, against a critical value of 42.6), so every premium is identified. Market betas vary least (s.d. 0.12) and size betas most (0.51). The largest correlation between factors is 0.29.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The Shanken term c = 0.067 inflates the variance of the premia by almost 7%, so Shanken standard errors are reported next to the Fama-MacBeth ones. The baseline uses full-sample betas and an OLS second pass; rolling betas and GLS follow in Stage 6.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

In the CAPM the market premium is negative and insignificant (-0.00266 a month) and the constant is large (0.00901, t = 3.86): the market beta does not explain these returns. Adding size and value makes the market premium significantly negative. With momentum the market premium becomes 0.00091, close to zero, value earns 0.00272 a month (Shanken t = 2.38) and momentum 0.00787 (Shanken t = 4.90); the constant falls to 0.00502.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Predicted against realised mean excess returns (full model)", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

All three models leave significant pricing errors (chi-square 180.4, 156.0 and 123.6), but the four-factor model leaves the smallest. In the four-factor model every traded factor's premium is consistent with its mean return (largest |t| 1.57), while the CAPM and three-factor models fail this check for the market. The cross-sectional R2 rises from 0.035 to 0.239 to 0.70, with a bootstrap 90% interval of 0.51 to 0.77 for the four-factor model.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Momentum stays priced with a GLS second pass (t = 4.89), with rolling 60-month betas (t = 3.69), in both halves of the sample (t = 4.78 and 2.50) and without the six worst-priced assets (t = 3.81). Value is weaker: significant with GLS and rolling betas but not in either half on its own (t = 1.74 and 1.27). The market premium is never significant.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The worst-priced asset is the small-growth portfolio S1V1, which earns 3.06% a year against 7.95% predicted, the well-known small-growth anomaly; small winners (S1M5) earn more than predicted and small losers (S1M1) less. Annualised, momentum earns 9.45% a year and is the only factor whose Shanken t-statistic clears the hurdle of 3 proposed by Harvey, Liu and Zhu (2016).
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

Fama-MacBeth regressions on 30 size-value, size-momentum and industry portfolios from 1959 to 2017 price momentum at 0.79% a month (Shanken t = 4.90) and value at 0.27% (t = 2.38), while the market premium is close to zero. The four-factor model raises the cross-sectional R2 from 0.04 for the CAPM to 0.70 and is the only model whose premia match the factors' mean returns, but it still leaves significant pricing errors (chi-square 123.6), concentrated in small growth stocks.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap interval for the R2 resamples months 200 times with seed 1973; everything else is deterministic.
</div>

## Common mistakes

- Reporting Fama-MacBeth standard errors without the Shanken correction for estimated betas.
- Judging a model by its cross-sectional R2 alone; test the pricing errors and the traded-factor restrictions.
- Using test assets sorted on the same characteristics as the factors only.
- Estimating a premium for a factor that no asset loads on differently (a weak factor).
- Forgetting that a new factor needs a higher t-statistic after so many have been tried.
- Mixing raw and excess returns between the time-series and cross-sectional passes.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are the errors corrected for estimated betas? | Stage 4 Shanken t. |
| Is any factor weak? | Stage 2. |
| Do traded factors price themselves? | Stage 5. |
| Does the result depend on assets, betas or period? | Stage 6. |
| Which assets are mispriced? | Stage 7. |

**References.** Fama, E. F. and MacBeth, J. D. (1973), "Risk, Return, and Equilibrium: Empirical Tests," *Journal of Political Economy* 81(3), 607-636. Shanken, J. (1992), "On the Estimation of Beta-Pricing Models," *Review of Financial Studies* 5(1), 1-33. Cochrane, J. H. (2005), *Asset Pricing*, revised ed., Princeton University Press. Jagannathan, R. and Wang, Z. (1998), "An Asymptotic Theory for Estimating Beta-Pricing Models Using Cross-Sectional Regression," *Journal of Finance* 53(4), 1285-1309. Kleibergen, F. (2009), "Tests of Risk Premia in Linear Factor Models," *Journal of Econometrics* 149(2), 149-173. Lewellen, J., Nagel, S. and Shanken, J. (2010), "A Skeptical Appraisal of Asset Pricing Tests," *Journal of Financial Economics* 96(2), 175-194. Harvey, C. R., Liu, Y. and Zhu, H. (2016), "... and the Cross-Section of Expected Returns," *Review of Financial Studies* 29(1), 5-68. Fama, E. F. and French, K. R. (1993), "Common Risk Factors in the Returns on Stocks and Bonds," *Journal of Financial Economics* 33(1), 3-56. Carhart, M. M. (1997), "On Persistence in Mutual Fund Performance," *Journal of Finance* 52(1), 57-82. French, K. R., Data Library (via the Python package linearmodels, data set french, source of the data).
