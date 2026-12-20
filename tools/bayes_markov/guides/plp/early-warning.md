title: Early-Warning System for Crises Workflow (Signals, Logit, Thresholds, AUROC, Out of Sample)
short: Crisis early warning
when: You build indicators that warn of banking, currency or debt crises and need to show how well they discriminate, where to set the alarm and whether they would have worked in real time
data: Annual panel of 183 countries, 1970-2017: start years of systemic banking crises (Laeven and Valencia 2020, via the R package stevedata) and macro indicators from the Penn World Table 10.01; 8,028 country-years
tools: Python · OES engine · statsmodels
oes: ews
lead: Use this workflow for an early-warning paper. Crises are rare, so hit rates at a 0.5 cut-off mean nothing; post-crisis years contaminate the tranquil sample; thresholds should reflect how the policymaker weighs missed crises against false alarms; and in-sample fit overstates real-time performance. The workflow builds the pre-crisis target, evaluates each indicator with the signals approach and AUROC, combines them in a composite, a pooled logit and a ridge logit, checks discrimination and calibration, chooses thresholds from the policymaker's loss, and evaluates the model out of sample.
---

The target is \(C_{it} = 1\) if a crisis starts in \(t+1,\dots,t+h\). With missed-crisis rate \(T_1\) and false-alarm rate \(T_2\) at a threshold, the policymaker's loss is \(L(\theta) = \theta T_1 + (1-\theta) T_2\) and the usefulness of a model is \(U = \min(\theta, 1-\theta) - L(\theta)\), the loss saved relative to ignoring it (Alessi and Detken 2011; Sarlin 2013). The AUROC summarises discrimination over all thresholds; 0.5 is a coin flip.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Crisis starts, indicators, warning horizon, post-crisis exclusion, theta</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; pre-crisis target</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Univariate signals, AUROC with DeLong intervals, VIF, events per indicator</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; few events: penalise</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Combine indicators; penalisation; fixed effects; threshold rule</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; pooled logit with clustered errors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Signal composite, pooled logit, ridge logit</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">AUROC of each model; Hosmer-Lemeshow calibration; ROC curve</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Other horizons, post-crisis years kept, subsamples, leave one indicator out, conditional logit</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Loss-based thresholds and usefulness; recursive out-of-sample AUROC; latest warnings</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `country`, `isocode`, `year` | Country and year |
| `banking_crisis_start` | 1 in the first year of a systemic banking crisis (Laeven and Valencia 2020) |
| `gdp_growth`, `gdp_growth_3y` | Real GDP growth, one year and average over three years, percent |
| `inv_share`, `inv_boom` | Investment share of GDP and its three-year change, percentage points |
| `cons_share_chg` | Three-year change in the consumption share |
| `net_exports` | Exports plus imports shares (imports negative), percent of GDP |
| `price_level_dev` | Log consumption price level relative to its previous five-year mean, x 100 (overvaluation) |
| `xr_depr` | Log change of the exchange rate per U.S. dollar, x 100 |

Download the example data, [banking_crises_panel.csv](examples/banking_crises_panel.csv), and the replication script, [ews_replication.py](examples/ews_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("banking_crises_panel.csv").read()
spec = dict(unit="country", time="year", crisis="banking_crisis_start",
            x=["gdp_growth_3y", "inv_boom", "cons_share_chg", "net_exports", "price_level_dev", "xr_depr"],
            horizon=2, exclude_after=2, theta=0.5, oos_from=2000)
r = oes.run("ews", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel has 183 countries and 146 crisis starts. With a two-year warning window and the crisis year and two following years removed, 286 observations are pre-crisis.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Each indicator alone discriminates weakly. The best are slow growth (AUROC 0.601) and depreciation (0.6); the investment boom is no better than chance (0.511). Depreciation has the lowest noise-to-signal ratio (0.54). Collinearity is low (largest VIF 2.9) and there are 47.7 events per indicator, so an unpenalised logit is safe.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree pools the countries in a logit with clustered errors; a conditional logit would drop every country without a crisis, so it is a robustness row.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

Slower growth (coefficient -0.262, p < 0.001) and an overvalued price level (0.192, p = 0.014) raise the crisis probability; a one-standard-deviation fall in growth raises it by about one percentage point. The pseudo R-squared is 0.031: crises remain hard to predict.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
oes.plot(r, "ROC", size=(5, 4))
```

<div class="read" markdown="1">
**How to read it**

In sample the logit's AUROC is 0.651 (95% CI 0.619 to 0.683) and the signal composite's 0.683. Hosmer-Lemeshow rejects calibration (p = 0.007), so the probabilities rank countries but are not frequencies.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Discrimination barely changes with the horizon or with post-crisis years kept. It is higher within each half of the sample (0.692 before 1994 and 0.732 from 1994) than pooled, a sign that the relations shift over time. Depreciation and the price level matter most: dropping either lowers the AUROC the most.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

With equal weights on missed crises and false alarms the model signals 58% of crises with a 35% false-alarm rate, a usefulness of 0.1147. Out of sample from 2000 it fails: the recursive AUROC is 0.42 (95% CI 0.362 to 0.478), worse than chance, because the in-sample relations did not hold after 2000.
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

Slow growth, an overvalued price level and depreciation signal banking crises two years ahead, but weakly: the pooled logit reaches an in-sample AUROC of 0.65, and with equal loss weights it signals 58% of crises at a 35% false-alarm rate. Out of sample from 2000 the model ranks countries worse than chance (AUROC 0.42), so these broad macro indicators are not a usable warning system on their own; credit and asset-price gaps are the natural next step.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the cross-validation folds of the ridge logit. Use the same spec with currency or debt crisis starts to build other warning systems.
</div>

## Common mistakes

- Keeping crisis and post-crisis years in the tranquil sample.
- Reporting a hit rate at a 0.5 cut-off for a rare event.
- Choosing the threshold without a loss function.
- Judging the model only in sample.
- Using a fixed-effects logit that drops every unit without a crisis.
- Reading uncalibrated probabilities as frequencies.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is there post-crisis bias? | Stage 1 and the Stage 6 row that keeps those years. |
| How was the threshold chosen? | Stage 7 loss table. |
| Does it work out of sample? | Stage 7. |
| Are the probabilities calibrated? | Stage 5. |
| Is it overfitted? | Stage 2 events per indicator; Stage 4 ridge logit. |
| Which indicator matters? | Stage 2 signals and the Stage 6 leave-one-out rows. |

**References.** Kaminsky, G. L. and Reinhart, C. M. (1999), "The Twin Crises: The Causes of Banking and Balance-of-Payments Problems," *American Economic Review* 89(3), 473-500. Bussiere, M. and Fratzscher, M. (2006), "Towards a New Early Warning System of Financial Crises," *Journal of International Money and Finance* 25(6), 953-973. Alessi, L. and Detken, C. (2011), "Quasi Real Time Early Warning Indicators for Costly Asset Price Boom/Bust Cycles," *European Journal of Political Economy* 27(3), 520-533. Sarlin, P. (2013), "On Policymakers' Loss Functions and the Evaluation of Early Warning Systems," *Economics Letters* 119(1), 1-7. DeLong, E. R., DeLong, D. M. and Clarke-Pearson, D. L. (1988), "Comparing the Areas under Two or More Correlated Receiver Operating Characteristic Curves," *Biometrics* 44(3), 837-845. Laeven, L. and Valencia, F. (2020), "Systemic Banking Crises Database II," *IMF Economic Review* 68(2), 307-361. Feenstra, R. C., Inklaar, R. and Timmer, M. P. (2015), "The Next Generation of the Penn World Table," *American Economic Review* 105(10), 3150-3182. Miller, S., stevedata, R package (data set SBCD, source of the crisis dates).
