title: Panel VECM Workflow (Panel Unit Roots, Larsson-Lyhagen-Lothgren Rank Test, Breitung Two-Step Long Run)
short: Panel VECM
when: You have a long panel of countries or firms, the variables look non-stationary, and you want to know whether they share a long-run relation, how large it is and which variable adjusts
data: Investment and saving as shares of GDP for 24 OECD countries, 1970-2019 (Penn World Table 10.01, CC BY 4.0; saving is one minus the consumption and government shares); 1,200 country-years
tools: Python · OES engine · statsmodels
oes: pvecm
lead: Use this workflow for the Feldstein-Horioka question and any other long-run relation in a long panel: do investment and saving move together in the long run, and how closely? The workflow tests each variable for a unit root country by country and combines the p-values, tests the cointegration rank with Johansen trace statistics by unit combined across the panel, estimates a panel VECM with country-specific loadings and dynamics and a common long-run coefficient (Breitung's two-step estimator), compares it with pooled DOLS and the mean group, and checks which variable does the adjusting.
---

For each unit \(i\) the vector \(y_{it} = (I_{it}, S_{it})'\) follows
\[
\Delta y_{it} = \alpha_i\,(\beta' y_{i,t-1} + c_i) + \sum_{j=1}^{p_i-1} \Gamma_{ij}\,\Delta y_{i,t-j} + \varepsilon_{it}, \qquad \beta = (1, -b)',
\]
so \(b\) is the long-run coefficient on saving, common to all units, while the loadings \(\alpha_i\), the constants \(c_i\) and the short-run terms differ. Feldstein and Horioka read \(b = 1\) as capital immobility and \(b = 0\) as perfect mobility. The panel rank statistic of Larsson, Lyhagen and Lothgren (2001) standardises the average Johansen trace statistic:
\(\Upsilon = \sqrt{N}\,(\overline{LR} - E[Z_k]) / \sqrt{\operatorname{Var}[Z_k]}\).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Balanced panel; long-run relation normalised on investment</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; is there a common long run?</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Fisher and Choi unit-root tests by level and difference; panel rank tests; CD</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; rank 1: a panel VECM</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Lags by BIC per unit; pooled versus unit-specific long run</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Mean group, Breitung two-step and pooled DOLS; loadings</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">CD on residuals; serial correlation; Hausman-type test; weak exogeneity</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Halves of the sample; one more lag; demeaned data; leave one country out</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Country betas, loadings and half-lives; tests of b = 1 and b = 0</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `country` | Country |
| `isocode` | ISO code |
| `year` | Year |
| `investment` | Gross capital formation, percent of GDP (PWT `csh_i` x 100) |
| `saving` | 100 x (1 - household consumption share - government consumption share) |

Download the example data, [saving_investment_oecd.csv](examples/saving_investment_oecd.csv), and the replication script, [pvecm_replication.py](examples/pvecm_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("saving_investment_oecd.csv").read()
spec = dict(y="investment", x=["saving"], unit="country", time="year", max_lag=3)
r = oes.run("pvecm", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel is balanced: 24 countries over 50 years, 1970 to 2019, long enough to run Johansen tests country by country. The long-run relation is normalised on investment, with a constant restricted to the cointegrating space because shares of GDP have no trend.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Saving behaves like an I(1) series: the Fisher test does not reject a unit root in levels (p = 0.054), while differences are clearly stationary. Investment is mixed: the Fisher test rejects in levels (107.37, p < 0.001), which it does if only some countries are stationary. The panel rank statistic rejects rank 0 (3.49, p = 0.0002) and not rank 1 (p = 0.74), and the Fisher-Johansen combination agrees; only 3 of the 24 countries reject on their own, which is why pooling matters. The CD statistic of 21.25 shows strong common shocks.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree keeps rank 1 and flags the mixed unit-root evidence for investment: a stationary variable in some countries adds a trivial cointegrating vector, so the rank result has to be read with care. One lag in levels is enough for the median country.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The pooled long-run coefficient on saving is small: 0.114 (s.e. 0.065) by Breitung's estimator and 0.143 (s.e. 0.111) by pooled DOLS. The mean group is -0.387 with a large standard error (0.351), pulled by a few countries with huge unit betas; the median is 0.072. Investment adjusts to the long-run gap (mean loading -0.192, significant in 17 countries); the saving loading has the wrong sign on average, so saving widens the gap slightly.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Residual correlation across countries remains (CD 19.99), no country shows residual autocorrelation, and the Hausman-type test does not reject pooling (p = 0.147). Both loadings are significant on average, so neither variable is weakly exogenous.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The coefficient is unstable: 0.040 for 1970-1994 and -6.16 for 1995-2019, where 25 years per country give the unit Johansen estimates too little to work with. One more lag gives 0.519, demeaning the data to remove common shocks gives 0.203, and leaving out one country moves it between -0.048 and 0.302.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Long-run coefficient", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The country table shows why the mean group is noisy: Australia and France have betas near -5.4 and -5.9 with tiny loadings. One-for-one co-movement is rejected decisively (t = -13.70) and the pooled coefficient is only marginally different from zero (p = 0.078): in this sample investment and saving are loosely linked in the long run, and deviations close with a median half-life of 2.7 years.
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

The panel rank tests find one long-run relation between investment and saving across 24 OECD countries, but the pooled long-run coefficient is only 0.11 (s.e. 0.07), far below one, and it moves with the sample period and the lag length. Investment, not saving, adjusts to deviations, which close with a median half-life of under three years.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

No random numbers are used, so the results are exactly reproducible. The trace distribution's moments and quantiles are stored in the engine (simulated once, see the note in Stage 2).
</div>

## Common mistakes

- Treating a combined unit-root rejection as proof that every unit is stationary; the Fisher test rejects if any unit is.
- Ignoring cross-section dependence when combining unit tests; the CD test shows whether that is safe.
- Reading the mean group of unit Johansen betas as robust when a few units have near-zero loadings.
- Pooling the short-run dynamics as well as the long run.
- Reporting only the pooled beta without the sub-sample and lag-length checks.
- Calling the saving share national saving when it is built from PPP expenditure shares.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Are the series I(1)? | Stage 2 unit-root tests. |
| Is there cointegration in the panel? | Stage 2 rank tests. |
| Does cross-section dependence drive the results? | Stage 2 and Stage 5 CD tests, Stage 6 demeaned rerun. |
| Why pool the long run? | Stage 5 Hausman-type test. |
| Which variable adjusts? | Stage 4 loadings and Stage 5 weak-exogeneity rows. |
| Is the coefficient stable? | Stage 6 sub-samples and leave-one-out range. |

**References.** Feldstein, M. and Horioka, C. (1980), "Domestic Saving and International Capital Flows," *Economic Journal* 90(358), 314-329. Johansen, S. (1991), "Estimation and Hypothesis Testing of Cointegration Vectors in Gaussian Vector Autoregressive Models," *Econometrica* 59(6), 1551-1580. Larsson, R., Lyhagen, J. and Lothgren, M. (2001), "Likelihood-Based Cointegration Tests in Heterogeneous Panels," *Econometrics Journal* 4(1), 109-142. Breitung, J. (2005), "A Parametric Approach to the Estimation of Cointegration Vectors in Panel Data," *Econometric Reviews* 24(2), 151-173. Maddala, G. S. and Wu, S. (1999), "A Comparative Study of Unit Root Tests with Panel Data and a New Simple Test," *Oxford Bulletin of Economics and Statistics* 61(S1), 631-652. Choi, I. (2001), "Unit Root Tests for Panel Data," *Journal of International Money and Finance* 20(2), 249-272. Kao, C. and Chiang, M.-H. (2000), "On the Estimation and Inference of a Cointegrated Regression in Panel Data," *Advances in Econometrics* 15, 179-222. MacKinnon, J. G., Haug, A. A. and Michelis, L. (1999), "Numerical Distribution Functions of Likelihood Ratio Tests for Cointegration," *Journal of Applied Econometrics* 14(5), 563-577. Feenstra, R. C., Inklaar, R. and Timmer, M. P. (2015), "The Next Generation of the Penn World Table," *American Economic Review* 105(10), 3150-3182 (PWT 10.01, source of the data).
