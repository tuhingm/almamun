title: Systemic Risk Workflow (CoVaR and Delta-CoVaR by Quantile Regression, Marginal Expected Shortfall)
short: Systemic risk
when: You want to rank institutions or sectors by how much they add to the tail risk of a system, and you need to know whether the ranking is robust and how it relates to simpler measures such as VaR and beta
data: Monthly returns of the 12 Fama-French industry portfolios and the market, March 1959 to March 2017, with the lagged Treasury bill rate, term spread and Aaa spread from FRED-MD as state variables (Ken French's data library via the Python package linearmodels; FRED-MD via the R package BVAR)
tools: Python · OES engine · numpy · statsmodels
oes: sysrisk
lead: Use this workflow to measure contributions to systemic risk. It tests the system's tails and volatility clustering and whether state variables move its lower quantile, chooses between static and state-dependent CoVaR, estimates Delta-CoVaR for each institution by quantile regressions (Adrian and Brunnermeier 2016) beside marginal expected shortfall (Acharya et al. 2017), market beta and own VaR, backtests the tail models, bootstraps the ranking, varies the tail level, the state variables and the period, and compares the measures with each other.
---

CoVaR is the value at risk of the system conditional on an institution being in distress. With quantile regressions at level \(q\), \(X^{sys}_t = \alpha + \beta X^i_t + \gamma' M_{t-1}\) and \(X^i_t = \alpha_i + \gamma_i' M_{t-1}\), the contribution of institution \(i\) is \(\Delta CoVaR^i_t = \hat\beta\,(VaR^i_{q,t} - VaR^i_{0.5,t})\): how much the system's VaR falls when \(i\) moves from its median to its own VaR (Adrian and Brunnermeier 2016). Marginal expected shortfall, \(MES^i = -E[X^i \mid X^{sys} \le VaR^{sys}_q]\), measures the reverse direction, the institution's loss when the system is in its worst periods (Acharya et al. 2017). SRISK combines MES with leverage and market value (Brownlees and Engle 2017); it needs balance-sheet data and is not computed here.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">System, 12 sectors, state variables, 5% tail</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; about 34 tail months</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Jarque-Bera; clustering of squared returns; state variables in the tail; tail correlations</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; fat tails, clustering, states not significant</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Static or state-dependent; Delta-CoVaR and MES</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; static Delta-CoVaR</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Delta-CoVaR, MES, beta and own VaR for each sector</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Exceedance independence; quantile crossing; distress backtest; bootstrap ranking</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">1% tail, state variables added, halves, MES at 10%</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Rank correlations between measures; Delta-CoVaR of finance over time</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `month` | Month (1959-02 to 2017-03; the first month is lost to the lag of the states) |
| `MktRF` | Market excess return (the system) |
| `NoDur`, `Durbl`, `Manuf`, `Enrgy`, `Chems`, `BusEq`, `Telcm`, `Utils`, `Shops`, `Hlth`, `Money`, `Other` | Industry portfolio returns: non-durables, durables, manufacturing, energy, chemicals, business equipment, telecoms, utilities, retail, health, finance, other |
| `RF` | Bill rate, subtracted from the industry returns |
| `tbill`, `term`, `aaa_ff` | Bill rate, term spread and Aaa spread over the federal funds rate (percent), lagged one month |

Download the example data, [us_portfolios_macro.csv](examples/us_portfolios_macro.csv), and the replication script, [sysrisk_replication.py](examples/sysrisk_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("us_portfolios_macro.csv").read()
spec = dict(time="month", market="MktRF", institutions=["NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq", "Telcm", "Utils",
            "Shops", "Hlth", "Money", "Other"], rf="RF", states=["tbill", "term", "aaa_ff"], focus="Money", q=0.05, boot=100)
r = oes.run("sysrisk", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The system is the US stock market and the institutions are 12 industry portfolios, with finance (Money) followed over time. At the 5% level about 34 of the 697 months lie in the tail, enough for quantile regressions but not for much more. SRISK is listed as not computed, because it needs market values of equity and debt.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Market returns have fat tails (Jarque-Bera 135.7) and volatility clusters (Ljung-Box on squared returns 41.5), but the three lagged state variables do not move the market's 5% quantile significantly (Wald p = 0.17). Industry correlations with the market fall by 0.20 in the worst months; the table notes that truncation lowers correlations mechanically, so this is not evidence of weaker tail dependence.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

Because the state variables do not shift the tail, the tree chooses static Delta-CoVaR and brings the states back as a robustness check. Delta-CoVaR (contribution) and MES (exposure) are both reported, since they answer different questions.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Manufacturing has the largest Delta-CoVaR, 7.29% a month: when it moves from its median to its 5% VaR, the market's 5% VaR worsens by that much. Chemicals (6.76%), other (6.70%) and finance (6.66%) follow closely; utilities contribute least (4.48%). MES ranks differently: business equipment (11.68%), durables (11.48%) and other (11.27%) lose most when the market crashes.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "Delta-CoVaR with 90% bootstrap band (loss, % per period)", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Exceedances of the market's 5% VaR cluster (Christoffersen LR 18.4), as expected with a static model and volatility clustering. No fitted quantiles cross. In each sector's distress months the market falls below its fitted conditional 5% quantile 11% of the time, above the 5% target: the tail model is too optimistic exactly when a sector is in trouble. Manufacturing ranks first in only 42% of 100 bootstrap resamples, so the top of the ranking is uncertain, although the overall order is fairly stable (average rank correlation 0.78).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The ranking changes with the specification: with the state variables finance ranks first (rank correlation with the baseline 0.91), at the 1% level health does (0.73, but with about 6 tail months), and the two halves of the sample put non-durables and other first. MES with the worst 10% of months keeps business equipment first (rank correlation with baseline MES 0.95).
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Delta-CoVaR of Money in rolling 120-period windows (loss, %)", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Own VaR says almost nothing about systemic contribution (rank correlation with Delta-CoVaR 0.126), the point Adrian and Brunnermeier stress. MES is almost a monotone function of market beta (0.979), as Benoit et al. (2017) show, while Delta-CoVaR is only moderately related to beta (0.531). The rolling windows show how finance's contribution has moved over the decades.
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

Among 12 US industry portfolios from 1959 to 2017, manufacturing, chemicals and finance contribute most to the market's tail risk, with Delta-CoVaR between 6.7% and 7.3% a month, while utilities contribute least (4.5%). The top of the ranking is fragile: manufacturing ranks first in 42% of bootstrap resamples, and finance ranks first once lagged interest-rate spreads condition the tails. Marginal expected shortfall ranks sectors almost exactly by market beta (rank correlation 0.98), whereas own VaR is unrelated to systemic contribution (0.13).
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The bootstrap resamples months 100 times with seed 2016. Quantile regressions are deterministic.
</div>

## Common mistakes

- Ranking institutions by their own VaR and calling it systemic risk.
- Reading MES as a contribution to system risk: it measures exposure and tracks beta.
- Presenting a ranking without its bootstrap uncertainty.
- Estimating 1% quantiles from a few hundred observations.
- Comparing correlations in the tail with full-sample correlations without the truncation correction.
- Calling sector portfolios institutions without saying what failure would mean.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the ranking robust? | Stages 5 and 6. |
| Why not VaR or beta? | Stage 7. |
| Do state variables matter? | Stages 2 and 6. |
| Is the tail model adequate? | Stage 5 backtests. |
| What about SRISK? | Stage 1: needs balance-sheet data. |

**References.** Adrian, T. and Brunnermeier, M. K. (2016), "CoVaR," *American Economic Review* 106(7), 1705-1741. Acharya, V. V., Pedersen, L. H., Philippon, T. and Richardson, M. (2017), "Measuring Systemic Risk," *Review of Financial Studies* 30(1), 2-47. Brownlees, C. and Engle, R. F. (2017), "SRISK: A Conditional Capital Shortfall Measure of Systemic Risk," *Review of Financial Studies* 30(1), 48-79. Benoit, S., Colliard, J.-E., Hurlin, C. and Pérignon, C. (2017), "Where the Risks Lie: A Survey on Systemic Risk," *Review of Finance* 21(1), 109-152. Koenker, R. and Bassett, G. (1978), "Regression Quantiles," *Econometrica* 46(1), 33-50. Christoffersen, P. F. (1998), "Evaluating Interval Forecasts," *International Economic Review* 39(4), 841-862. Longin, F. and Solnik, B. (2001), "Extreme Correlation of International Equity Markets," *Journal of Finance* 56(2), 649-676. Forbes, K. J. and Rigobon, R. (2002), "No Contagion, Only Interdependence: Measuring Stock Market Comovements," *Journal of Finance* 57(5), 2223-2261. Danielsson, J., James, K. R., Valenzuela, M. and Zer, I. (2016), "Model Risk of Risk Models," *Journal of Financial Stability* 23, 79-91.
