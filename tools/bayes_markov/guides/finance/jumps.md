title: Jump Detection in Asset Prices (Barndorff-Nielsen-Shephard and Lee-Mykland)
short: Jump detection
when: You want to know whether prices jump, on which days, how much of total variance jumps contribute, and whether jump days can be forecast, with tests a finance referee accepts
data: SPY (S&P 500 ETF) daily realized measures from 5-minute returns, 2014-2019 (R package highfrequency); 1,495 trading days
tools: Python · OES engine · statsmodels
oes: jumps
lead: Use this workflow when the distinction between continuous price moves and discrete jumps matters: for risk measures, option pricing, or the volatility models that use the jump component. Realized variance captures both; bipower variation captures only the continuous part, so their difference, scaled by its standard error, tests for a jump within the day (Barndorff-Nielsen and Shephard 2006, in the ratio form of Huang and Tauchen 2005). Lee and Mykland (2008) test each return against its local volatility instead. The workflow counts jumps against the number expected by chance, measures their share of variance, checks the decomposition, and asks whether jump days are predictable.
---

On each day the ratio statistic is
\[
z_t = \frac{(RV_t - BPV_t)/RV_t}{\sqrt{\theta\, M^{-1} \max\!\left(1, IQ_t / BPV_t^2\right)}}, \qquad \theta = \tfrac{\pi^2}{4} + \pi - 5,
\]
with \(M\) intraday returns and \(IQ_t\) a jump-robust estimate of integrated quarticity. Under no jumps \(z_t\) is standard normal, so a one-sided test at level \(\alpha\) flags a jump day. Significant jumps are \(J_t = \max(RV_t - BPV_t, 0)\) on flagged days and zero otherwise; the continuous part is \(C_t = RV_t - J_t\). With many days, the count of rejections has to be compared with \(\alpha\) times the number of days.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Daily RV, BPV and quarticity; intraday returns per day; significance level; Lee-Mykland window</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; false jump days expected = alpha x days: choose a small alpha</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">BNS ratio test day by day with a binomial count test; Lee-Mykland on daily returns; agreement; clustering of jump days</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; more jump days than chance: decompose RV; clustering: model jump arrival</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Jump-robust measure (BPV, MedRV as a check); decomposition into continuous and jump parts</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; HAR-CJ for volatility, logit for jump days</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Jump days and jump share by year; size and sign of jumps</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; report counts with their false-positive benchmark</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">MedRV in place of BPV; mean z on non-jump days; jumps against volatility level</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; count depends on the estimator: report both</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Alpha from 0.05 to 0.0001; Lee-Mykland windows; no quarticity adjustment; half samples</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; count above the false-positive count at every alpha: strong evidence</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Logit of a jump tomorrow in and out of sample (AUC, Brier); HAR-CJ against HAR</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Trading day |
| `rv5` | Realized variance from 5-minute log returns |
| `bpv5` | Bipower variation |
| `medrv5` | MedRV (robustness) |
| `medrq5` | MedRQ, jump-robust integrated quarticity |
| `close` | Closing price (daily returns for Lee-Mykland) |

Download the example data, [spy_realized.csv](examples/spy_realized.csv), and the replication script, [jumps_replication.py](examples/jumps_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("spy_realized.csv").read()
spec = dict(rv="rv5", bpv="bpv5", iq="medrq5", price="close", medrv="medrv5", time="date",
            m=78, alpha=0.001, k=16, window=750)
r = oes.run("jumps", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

With 1,495 days and alpha = 0.001, about 1.5 days would be flagged by chance even if the price never jumped; that number is the benchmark for every count that follows. The realized measures use 78 five-minute returns a day, and the Lee-Mykland window of 16 days is the value Lee and Mykland recommend for daily data.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The BNS test flags 24 jump days (1.6 per cent) against 1.5 expected by chance; the binomial probability of so many false rejections is essentially zero, so jumps are present. Lee-Mykland flags 8 days, none of them the same: it looks at close-to-close moves, including overnight gaps, while BNS looks for jumps within the trading day. Jump days cluster (Ljung-Box 23.9, p = 0.008). The raw share of RV - BPV in total variance is 7.8 per cent, but RV is below BPV on 26 per cent of days, which shows how much of that raw share is noise.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree decomposes realized variance into continuous and jump parts with significant jumps only, uses bipower variation as the jump-robust measure (MedRV is the Stage 5 check), and sends the clustering result to a forecasting model of jump arrival.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Continuous and jump", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Counting only significant jumps, jumps contribute 0.95 per cent of total variance, far less than the raw 7.8 per cent. Jump days are most frequent in 2015 and 2019 (8 each) and absent in 2018, a year of high continuous volatility (13.7 per cent annualised). The average jump moves the price by about 0.47 per cent, and only a third of jump days have negative returns.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

With MedRV in place of bipower variation the count rises to 53, of which 19 coincide with the BPV days, so the number of jump days depends on the jump-robust estimator and both counts belong in a paper. The mean of z on non-jump days is 0.60 rather than zero, a sign that microstructure noise inflates RV relative to BPV at the 5-minute frequency. Jump arrival is not related to the level of continuous volatility (correlation 0.05, p = 0.07).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The evidence for jumps holds at every level: 248 days at 5 per cent against 75 false positives, 88 at 1 per cent against 15, and 11 at 0.01 per cent against 0.1. The jump share of variance moves less than the count (0.7 to 4.4 per cent). Dropping the quarticity adjustment more than triples the count, which is why the adjustment matters. Lee-Mykland counts fall as the window lengthens.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

In sample, a negative return today raises the odds of a jump tomorrow (coefficient 0.98, p = 0.045), but the fit is weak (pseudo R-squared 0.03). Out of sample the logit has no skill: the AUC is 0.30 and the Brier score is no better than the unconditional jump rate. Separating jumps does not improve one-day volatility forecasts either (HAR-CJ QLIKE 0.289 against 0.276 for the HAR, p = 0.26). Jumps are real but hard to predict in this sample.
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

Using 5-minute SPY returns (2014-2019), the Barndorff-Nielsen-Shephard ratio test at the 0.1 per cent level identifies 24 jump days, against 1.5 expected by chance, and the excess holds at every significance level. Significant jumps account for about 1 per cent of total price variance. The count is sensitive to the jump-robust estimator (53 days with MedRV), and the Lee-Mykland test on daily returns flags a different set of days, reflecting overnight moves. Jump days cluster in time but neither a logit model nor the HAR-CJ decomposition forecasts them out of sample.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic. The realized measures were computed by the highfrequency package from 5-minute SPY returns; the record lists the engine and package versions.
</div>

## Common mistakes

- Reporting the number of jump days without the number expected by chance; with a thousand days and alpha = 0.05 you expect fifty false jumps.
- Using max(RV - BPV, 0) on every day as the jump component; noise makes it positive on many days without jumps.
- Leaving out the quarticity adjustment, or estimating quarticity with a measure that is not jump-robust.
- Treating BNS and Lee-Mykland as the same test; one is about the trading day, the other about each return relative to local volatility.
- Ignoring microstructure noise at high sampling frequencies; check whether z is centred on non-jump days.
- Judging jump forecasts by in-sample fit alone.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| How many jump days would you find by chance? | Stage 1 and the Stage 2 binomial test. |
| Is the jump count robust to the significance level? | Stage 6 alpha rows. |
| Which jump-robust variance did you use, and does it matter? | Stage 3 tree and the Stage 5 MedRV row. |
| How much of variance is due to jumps? | Stage 4 by year and in total. |
| Is microstructure noise a problem? | Stage 5 mean of z on non-jump days. |
| Are jumps predictable? | Stage 7 logit, AUC and HAR-CJ comparison. |

**References.** Barndorff-Nielsen, O. E. and Shephard, N. (2006), "Econometrics of Testing for Jumps in Financial Economics Using Bipower Variation," *Journal of Financial Econometrics* 4(1), 1-30. Huang, X. and Tauchen, G. (2005), "The Relative Contribution of Jumps to Total Price Variance," *Journal of Financial Econometrics* 3(4), 456-499. Lee, S. S. and Mykland, P. A. (2008), "Jumps in Financial Markets: A New Nonparametric Test and Jump Dynamics," *Review of Financial Studies* 21(6), 2535-2563. Andersen, T. G., Bollerslev, T. and Diebold, F. X. (2007), "Roughing It Up: Including Jump Components in the Measurement, Modeling, and Forecasting of Return Volatility," *Review of Economics and Statistics* 89(4), 701-720. Andersen, T. G., Dobrev, D. and Schaumburg, E. (2012), "Jump-Robust Volatility Estimation Using Nearest Neighbor Truncation," *Journal of Econometrics* 169(1), 75-93. Boudt, K., Kleen, O. and Sjoerup, E. (2022), "Analyzing Intraday Financial Data in R: The highfrequency Package," *Journal of Statistical Software* 104(8) (source of the data).
