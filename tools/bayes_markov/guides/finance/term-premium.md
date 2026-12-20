title: The Term Premium (Adrian-Crump-Moench Affine Model)
short: Term premium (ACM)
when: You want to split long-term interest rates into expected future short rates and a term premium, test whether the price of interest-rate risk varies over time, and report a decomposition that a referee can check
data: U.S. zero-coupon Treasury yields at 10 maturities from 1 to 120 months (McCulloch-Kwon), monthly, 1946-1991; 531 months
tools: Python · OES engine · NumPy
oes: acm_tp
lead: Use this workflow when the question is why long rates move: does a rise in the 10-year yield mean markets expect higher policy rates, or do they demand more compensation for holding duration risk? Adrian, Crump and Moench (2013) estimate a Gaussian affine term-structure model in three linear regressions, with no numerical optimisation: a VAR of yield factors, a regression of excess bond returns on factor innovations and lagged factors, and a cross-sectional regression that recovers the market prices of risk. The workflow checks the factor structure, chooses the number of factors, estimates the prices of risk, decomposes yields, checks pricing errors and stability, and tests the decomposition across factors, curve methods and samples.
---

The factors \(X_t\) (principal components of yields) follow \(X_{t+1} = \mu + \Phi X_t + v_{t+1}\). One-month excess returns on bonds of maturity \(n\) satisfy
\[
rx^{(n-1)}_{t+1} = \beta^{(n-1)\prime}(\lambda_0 + \lambda_1 X_t) - \tfrac12\left(\beta^{(n-1)\prime}\Sigma\beta^{(n-1)} + \sigma^2\right) + \beta^{(n-1)\prime} v_{t+1} + e^{(n-1)}_{t+1},
\]
so a regression of returns on \(v_{t+1}\) and \(X_t\) identifies \(\beta\), and then \(\lambda_0\) and \(\lambda_1\). The fitted yields and the yields priced with \(\lambda = 0\) (risk-neutral expectations) give the term premium as their difference.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Yields and maturities; interpolated curve (PCHIP); maturities of the excess returns</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a 3-factor curve cannot carry more than 3 pricing factors: interpolate the observed yields</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Unit roots of yields; principal-component shares; Wald test that prices of risk do not vary (lambda_1 = 0)</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; persistent yields: VAR in levels; lambda_1 not zero: time-varying term premium</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Number of factors by variance share, yield and return pricing errors</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the ACM benchmark is five</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Prices of risk lambda_0 and lambda_1; row-wise Wald tests; decomposition of yields by maturity</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; rows with lambda_1 = 0 rejected keep time-varying prices</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Yield pricing errors by maturity; eigenvalues of the physical and risk-neutral dynamics</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; persistent errors suggest a missing factor</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">3 and 4 factors, linear interpolation, Nelson-Siegel curve, half samples</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; a premium that keeps its level and path is robust</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Share of yield changes due to the term premium; correlation with the slope; the path of the 10-year premium</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `month` | Month |
| `r1` ... `r120` | Zero-coupon yield at 1, 2, 3, 5, 6, 11, 12, 36, 60 and 120 months, % a year |

Download the example data, [irates.csv](examples/irates.csv), and the replication script, [acm_tp_replication.py](examples/acm_tp_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("irates.csv").read()
spec = dict(yields=["r1", "r2", "r3", "r5", "r6", "r11", "r12", "r36", "r60", "r120"],
            maturities="", time="month", factors=5)
r = oes.run("acm_tp", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The ten yields (1 to 120 months, 531 months from 1946 to 1991) are interpolated to every monthly maturity with a shape-preserving cubic, and one-month excess returns are formed at twelve maturities from 6 to 120 months. A Nelson-Siegel curve fits the observed yields with an RMSE of 13 basis points, but it has only three factors and so cannot support a five-factor model; it is kept for robustness.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

All yields are I(1) by ADF and KPSS, so the factor VAR is estimated in levels, as ACM do. The first principal component (level) explains 98.9 per cent of yield variance, the second (slope) 1.1 per cent and the third (curvature) 0.05 per cent. The Wald test rejects constant prices of risk overwhelmingly. Its size, 4.3 million, reflects the interpolated curve: excess returns are almost exactly spanned by the factor innovations, so the residual variance is tiny. Read it as a strong rejection, not as a precise statistic.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Three factors explain 99.99 per cent of yield variance but leave return pricing errors of 16 basis points a month; five factors cut them to 5 basis points and the yield fitting error to 6.5. The tree keeps five factors, the ACM benchmark, and estimates time-varying prices of risk.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Every row of lambda_1 is significantly different from zero, so each factor's price of risk moves with the state of the curve. On average the 10-year yield (6.13 per cent fitted) consists of 5.14 per cent of expected short rates and a term premium of 0.99 percentage points, with a standard deviation of 1.34. The premium rises with maturity, from 0.58 at one year.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "120-month yield", size=(7, 2.8))
```

<div class="read" markdown="1">
**How to read it**

Pricing errors are small at long maturities (about 3 basis points at 7 to 10 years) and larger at 6 months (16 basis points, with a mean of -14), where the interpolated curve is least smooth. The errors are persistent at every maturity, a common finding that suggests the curve has structure beyond five factors. The physical VAR is stationary (largest eigenvalue 0.993), while the risk-neutral dynamics have a root of 1.000, the usual pattern: under the risk-neutral measure shocks are expected to last longer.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The full-sample 10-year term premium hardly changes with three or four factors, with linear interpolation or with a Nelson-Siegel curve (means 0.78 to 1.01, correlations with the baseline above 0.99). The half samples tell a different story: estimated on 1946-1968 alone the premium averages -0.12 and moves against the baseline (correlation -0.93), while on 1969-1991 it averages 1.68. The decomposition is robust to modelling choices but not to the sample period, which a paper must report.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The term premium accounts for 38 per cent of the variance of monthly changes in the 10-year yield, the rest coming from expected short rates, and it is higher when the yield curve is steep (correlation 0.40). At the end of the sample, February 1991, the 10-year premium is 2.06 percentage points.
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

We decompose U.S. Treasury yields (monthly, 1946-1991) with the five-factor affine model of Adrian, Crump and Moench (2013), estimated by three linear regressions. Prices of risk vary significantly with the factors. The 10-year term premium averages 0.99 percentage points (s.d. 1.34) and explains 38 per cent of the variance of monthly changes in the 10-year yield; it is higher when the curve is steep. The estimates are insensitive to the number of factors and to the interpolation method, but the premium estimated on 1946-1968 alone is close to zero, so the average premium is a feature of the post-1969 period.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The ACM estimator is a sequence of closed-form regressions, so the results are deterministic and no seed is needed.
</div>

## Common mistakes

- Fitting a three-factor Nelson-Siegel curve and then estimating more than three pricing factors from it; the extra factors are zero and the prices of risk blow up.
- Reading the term premium as observed; it is model-dependent, so show how it changes with the number of factors and the sample.
- Interpreting huge Wald statistics as precision; with interpolated yields the returns are nearly spanned by the factors.
- Ignoring persistent pricing errors at the short end, where interpolation and money-market effects matter most.
- Comparing term premia across studies that use different maturities for the excess returns or different short rates.
- Using the risk-neutral yield as a forecast of the future short rate without saying it comes from the same model.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| How many factors, and why? | Stage 3 variance shares and pricing errors. |
| Are prices of risk time-varying? | Stage 2 joint Wald test and the Stage 4 row tests. |
| How well does the model fit the curve? | Stage 5 pricing errors by maturity. |
| Is the term premium robust? | Stage 6 factors, interpolation, curve model and half samples. |
| Are the dynamics stable? | Stage 5 eigenvalues. |
| How much of the long rate's movement is premium? | Stage 7 variance share. |

**References.** Adrian, T., Crump, R. K. and Moench, E. (2013), "Pricing the Term Structure with Linear Regressions," *Journal of Financial Economics* 110(1), 110-138. McCulloch, J. H. and Kwon, H.-C. (1993), "U.S. Term Structure Data, 1947-1991," Ohio State University Working Paper 93-6 (source of the data). Kim, D. H. and Wright, J. H. (2005), "An Arbitrage-Free Three-Factor Term Structure Model and the Recent Behavior of Long-Term Yields and Distant-Horizon Forward Rates," Federal Reserve Board FEDS Working Paper 2005-33. Joslin, S., Singleton, K. J. and Zhu, H. (2011), "A New Perspective on Gaussian Dynamic Term Structure Models," *Review of Financial Studies* 24(3), 926-970. Cochrane, J. H. and Piazzesi, M. (2005), "Bond Risk Premia," *American Economic Review* 95(1), 138-160. Litterman, R. and Scheinkman, J. (1991), "Common Factors Affecting Bond Returns," *Journal of Fixed Income* 1(1), 54-61.
