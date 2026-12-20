title: Fiscal Multipliers Workflow (Blanchard-Perotti, Anticipated Shocks, State Dependence)
short: Fiscal multipliers
when: You estimate how much output rises when government purchases rise, and you need to handle anticipation of the shock, the conversion of responses into dollars, instrument strength by horizon and whether the multiplier is larger in slack times
data: U.S. quarterly log real government purchases, taxes and GDP, a 7-quarter moving average of GDP growth and a forecast-error spending shock, 1947-2008 (Auerbach and Gorodnichenko 2012 data as distributed with the R package lpirfs); 248 quarters
tools: Python · OES engine · statsmodels
oes: fiscal_mult
lead: Use this workflow when a paper reports a government-spending multiplier. Recursive VAR shocks (Blanchard and Perotti 2002) may be anticipated (Ramey 2011), log responses converted into dollars with an average Y/G ratio bias the multiplier (Ramey and Zubairy 2018), instruments weaken at long horizons, and the state-dependence results of Auerbach and Gorodnichenko (2012) are disputed. The workflow scales every series by potential output, tests whether the recursive shock is predictable from the anticipated shock, estimates cumulative multipliers by SVAR and by LP-IV for both identifications, reports first-stage F statistics and Anderson-Rubin intervals by horizon, and estimates state-dependent multipliers.
---

With output and purchases divided by potential output (Gordon and Krenn 2010), the cumulative multiplier at horizon \(h\) comes from one regression (Ramey and Zubairy 2018):
\[
\sum_{j=0}^{h} y_{t+j} = \alpha_h + m_h \sum_{j=0}^{h} g_{t+j} + \psi_h(L)\,z_{t-1} + u_{t+h},
\]
with \(\sum g\) instrumented by the fiscal shock. \(m_h\) is the extra output, in dollars, per dollar of extra purchases over \(h\) quarters.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Purchases, GDP, taxes, shock, state; Gordon-Krenn scaling</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the cumulative multiplier is the target</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF; predictability and autocorrelation of the shock; Ramey anticipation test; VAR stability</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; anticipated VAR shock: lead with the news shock</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Trend treatment, anticipation, instrument strength</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; LP-IV with the lead shock; SVAR as the benchmark</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">SVAR with bootstrap bands; LP-IV for both identifications by horizon</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">VAR residual tests; first-stage F by horizon; Anderson-Rubin intervals</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; weak horizons: robust intervals</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Without the Korean War; lags; trend degree; taxes</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">State-dependent multipliers (smooth transition) and the equality test</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Quarter |
| `log_gov` | Log real government purchases (federal, state and local consumption and investment) |
| `log_tax` | Log real government receipts net of transfers |
| `log_gdp` | Log real GDP |
| `gdp_growth_ma7` | 7-quarter moving average of real GDP growth |
| `gov_shock` | Identified government spending shock (forecast-error based; Ramey and Zubairy 2018, supplementary appendix) |

Download the example data, [fiscal_us.csv](examples/fiscal_us.csv), and the replication script, [fiscal_mult_replication.py](examples/fiscal_mult_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("fiscal_us.csv").read()
spec = dict(gov="log_gov", gdp="log_gdp", tax="log_tax", shock="gov_shock", state="gdp_growth_ma7",
            time="date", lags=4, horizon=20, poly=6, gamma=1.5, hac=8, boot=300)
r = oes.run("fiscal_mult", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Every series is divided by potential output from a degree-6 polynomial in log GDP, so multipliers are in dollars without an ex-post Y/G conversion. The average purchases share is 0.178.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Log GDP has a unit root (p = 0.426); scaled by potential, output and purchases are stationary. The anticipated-spending shock is not predictable from lagged macro variables (p = 0.89) and is serially uncorrelated. The Ramey test that the shock predicts the recursive VAR shock gives p = 0.0525, a borderline result: the recursive shock is admissible, but not clearly free of anticipation.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The anticipated shock is a strong enough instrument at every horizon (smallest first-stage F 11.3), so it is the lead specification; Blanchard-Perotti is reported beside it.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Cumulative multiplier", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

The multipliers are below one at every horizon. At two years the SVAR gives 0.429 (90% band -0.04 to 0.83), the recursive LP-IV 0.436 (s.e. 0.295) and the anticipated-shock LP-IV 0.382 (s.e. 0.564). The anticipated-shock estimates are much less precise.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The VAR residuals are white but fat-tailed (the war quarters), which is why bootstrap bands are reported. The anticipated shock's first stage stays above 10 at all horizons (minimum 11.28). The Anderson-Rubin interval at eight quarters runs from -1.02 to 1.45: the data cannot rule out a multiplier of zero or one.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Dropping the Korean War build-up raises the two-year multiplier to 1.044 (recursive) and 1.262 (anticipated), the largest change in the table: the early war years, with large purchases and output held back by controls, pull the estimate down. The lag length, the trend degree and the tax variable move it much less.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "State-dependent", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

With the anticipated shock, the slack-state multiplier is negative and the expansion-state one above one (at eight quarters -1.079 against 1.254, equality p = 0.0887). The difference is significant only within the first year. 18% of quarters have F above 0.8. This is the opposite of Auerbach and Gorodnichenko's finding and in line with Ramey and Zubairy's scepticism; with so few slack quarters the state-specific estimates are fragile.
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

The two-year cumulative multiplier is 0.44 under recursive identification and 0.38 with the anticipated-spending shock, below one in both cases, and the SVAR gives 0.43. Excluding the Korean War raises it to about one. The state-dependent estimates do not show larger multipliers in slack times.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the SVAR bootstrap. Replace the shock with the Ramey military-news series to reproduce the other identification of Ramey and Zubairy (2018).
</div>

## Common mistakes

- Converting log responses into dollars with the sample-average Y/G ratio.
- Using recursive VAR shocks without testing for anticipation.
- Reporting peak multipliers instead of cumulative ones.
- Ignoring instrument strength at long horizons.
- Defining recession states with a smooth-transition index and not checking how few quarters are in the slack state.
- Leaving out the Korean War sensitivity check.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the shock anticipated? | Stage 2 Ramey test. |
| How did you get dollar multipliers? | Stage 1 Gordon-Krenn scaling. |
| Are instruments strong at every horizon? | Stage 5 first-stage F and Anderson-Rubin intervals. |
| Is it driven by the Korean War? | Stage 6. |
| Are multipliers larger in slack? | Stage 7. |
| Do SVAR and LP agree? | Stage 4. |

**References.** Blanchard, O. and Perotti, R. (2002), "An Empirical Characterization of the Dynamic Effects of Changes in Government Spending and Taxes on Output," *Quarterly Journal of Economics* 117(4), 1329-1368. Ramey, V. A. (2011), "Identifying Government Spending Shocks: It's All in the Timing," *Quarterly Journal of Economics* 126(1), 1-50. Auerbach, A. J. and Gorodnichenko, Y. (2012), "Measuring the Output Responses to Fiscal Policy," *American Economic Journal: Economic Policy* 4(2), 1-27. Ramey, V. A. and Zubairy, S. (2018), "Government Spending Multipliers in Good Times and in Bad: Evidence from US Historical Data," *Journal of Political Economy* 126(2), 850-901. Gordon, R. J. and Krenn, R. (2010), "The End of the Great Depression 1939-41: Policy Contributions and Fiscal Multipliers," NBER Working Paper 16380. Jorda, O. (2005), "Estimation and Inference of Impulse Responses by Local Projections," *American Economic Review* 95(1), 161-182. Adammer, P., lpirfs: Local Projections Impulse Response Functions, R package (data set ag_data, source of the data).
