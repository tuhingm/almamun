title: Fiscal Reaction Function and Debt Sustainability Workflow (Bohn Test, Fiscal Fatigue, Fiscal Space)
short: Fiscal sustainability
when: You ask whether a government's primary balance responds to debt strongly enough to keep debt stable, whether the response fades at high debt, and how debt will evolve
data: U.S. federal primary balance, debt held by the public, revenue, outlays and net interest as a share of GDP, fiscal years 1984-2025 (Congressional Budget Office), with an output gap from FRED real GDP; 42 years
tools: Python · OES engine · statsmodels
oes: fiscal_react
lead: Use this workflow for a debt-sustainability paper. Unit-root tests on debt are weak and say little about solvency; Bohn (1998) showed that a positive response of the primary balance to lagged debt is a sufficient condition. The workflow tests debt stationarity and the revenue-spending link, estimates static, dynamic and cubic reaction functions with cyclical controls, tests for nonlinearity and a debt threshold, decomposes past debt changes, computes the debt limit and fiscal space of Ghosh et al. (2013), and projects debt with a stochastic fan chart.
---

The reaction function is
\[
pb_t = c + \rho\, d_{t-1} + \alpha\, \text{gap}_t + \beta\, \text{gvar}_t + \varepsilon_t ,
\]
and debt follows \(d_t = \frac{1+i_t}{1+g_t} d_{t-1} - pb_t + \text{sfa}_t\). If \(\rho > 0\) the primary balance rises as debt rises, which keeps the debt ratio from exploding when the interest-growth differential is not too large.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Primary balance, debt, interest rate, growth, cyclical controls</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; Bohn regression and the debt identity</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF and KPSS on debt; revenue-outlay cointegration; RESET; threshold sup-F</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; nonlinear or threshold: report the regimes</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Persistence, nonlinearity, threshold, HAC inference</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; dynamic Bohn regression</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Static, dynamic and cubic reaction functions; threshold regimes; Bohn&#x27;s one-sided test</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Breusch-Godfrey, Jarque-Bera, CUSUM, Cook&#x27;s distance</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; influential years are dropped in Stage 6</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Without influential years and controls; trend; halves</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Debt decomposition, debt limit and fiscal space, deterministic and stochastic projections</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `fiscal_year` | U.S. federal fiscal year |
| `primary_balance` | (Budget balance + net interest) / GDP, percent |
| `debt` | Debt held by the public / GDP, percent |
| `balance`, `revenue`, `outlays`, `net_interest` | Percent of GDP |
| `eff_interest_rate` | Net interest / debt at the end of the previous year, percent |
| `nominal_growth` | Growth of nominal GDP, percent |
| `output_gap` | HP cycle of log real GDP averaged over the fiscal year (FRED-QD), percent |
| `temp_spending` | HP cycle of primary outlays / GDP |

Download the example data, [us_fiscal_cbo.csv](examples/us_fiscal_cbo.csv), and the replication script, [fiscal_react_replication.py](examples/fiscal_react_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("us_fiscal_cbo.csv").read()
spec = dict(primary_balance="primary_balance", debt="debt", interest="eff_interest_rate", growth="nominal_growth",
            gap="output_gap", gvar="temp_spending", revenue="revenue", outlays="outlays", time="fiscal_year",
            horizon=10, sims=2000, boot=499, hac=2)
r = oes.run("fiscal_react", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

Net interest is reported from 1992 and the output gap ends in 2023, so the reaction function uses 31 years, 1993 to 2023, and warns that the nonlinear tests have little power. The projections start from debt of 99.0 per cent of GDP in 2025.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Debt has a unit root (ADF p = 0.966, KPSS rejects stationarity) and its change is stationary. Revenue and outlays do not cointegrate (p = 0.054) and revenue does not move one for one with outlays. RESET does not reject linearity (p = 0.134), but the threshold test finds a split at debt of 47.9 per cent (bootstrap p = 0.002).
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The balance is persistent, so the dynamic model with the lagged balance leads; the cubic and threshold versions are kept for the debt limit.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The static response to debt is -0.0872 (HAC s.e. 0.0253): the balance fell as debt rose, the opposite of Bohn's condition, and the one-sided test cannot reject \(\rho \le 0\) (p = 0.9997). Temporary spending lowers the balance (-1.2061 per point). The threshold regimes tell a different story: within each regime \(\rho\) is positive (0.0738 below 47.9 and 0.0407 above), so the negative pooled slope comes from the shift between the low-debt surplus years and the high-debt years after 2008, not from a negative response within either period.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The residuals are autocorrelated (Breusch-Godfrey p < 0.001), so HAC errors and the dynamic model are needed. 2021 is the most influential year (Cook's distance 0.5319).
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Dropping 2021 or the controls leaves \(\rho\) negative. Adding a linear trend turns it positive and significant (0.0563, p = 0.0051), and so does the first half of the sample (0.058): the negative pooled slope reflects a downward drift in the balance over 30 years rather than a policy that lets deficits respond positively to debt.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Debt projections", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

From 2018 to 2025 debt rose 23.31 points although the interest-growth effect lowered it by 23.39 points; primary deficits added 41.6 points. With recent interest below growth (2.66 against 7.41 per cent), the cubic response meets the stabilising line at 65.6 per cent of GDP, below today's 99.0. The baseline projection reaches 113.6 per cent in ten years, and the 80% band runs from 96.2 to 127.0.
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

Over 1993 to 2023 the U.S. federal primary balance did not rise with debt: the static Bohn coefficient is -0.087 (HAC s.e. 0.025). The response is positive within the low-debt and high-debt regimes and once a trend is allowed, so the sign of the pooled estimate is driven by the shift in the balance after 2008. Debt rose by 23 points from 2018 to 2025 despite a favourable interest-growth differential, and the median projection reaches 111 per cent of GDP in ten years.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the threshold bootstrap and the fan chart. The same spec runs on any country with these ratios; longer histories make the nonlinear tests informative.
</div>

## Common mistakes

- Reading a unit root in debt as proof of unsustainability.
- Estimating the Bohn regression without cyclical and temporary-spending controls.
- Pooling regimes with different balance levels and reading the pooled slope as the policy response.
- Computing a debt limit without saying which interest-growth differential it assumes.
- Projecting debt without uncertainty.
- Treating a backward-looking reaction function as a guarantee for the future.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Does the balance respond to debt? | Stage 4 Bohn test. |
| Is the response driven by the cycle? | Stage 4 controls and Stage 6 rows. |
| Is there fiscal fatigue or a threshold? | Stage 2 tests; Stage 4 cubic and regimes. |
| Are crisis years driving the result? | Stage 5 influence and Stage 6. |
| What explains past debt changes? | Stage 7 decomposition. |
| How much fiscal space is left? | Stage 7 debt limit. |

**References.** Bohn, H. (1998), "The Behavior of U.S. Public Debt and Deficits," *Quarterly Journal of Economics* 113(3), 949-963. Hamilton, J. D. and Flavin, M. A. (1986), "On the Limitations of Government Borrowing: A Framework for Empirical Testing," *American Economic Review* 76(4), 808-819. Hakkio, C. S. and Rush, M. (1991), "Is the Budget Deficit Too Large?" *Economic Inquiry* 29(3), 429-445. Ghosh, A. R., Kim, J. I., Mendoza, E. G., Ostry, J. D. and Qureshi, M. S. (2013), "Fiscal Fatigue, Fiscal Space and Debt Sustainability in Advanced Economies," *Economic Journal* 123(566), F4-F30. Hansen, B. E. (2000), "Sample Splitting and Threshold Estimation," *Econometrica* 68(3), 575-603. Congressional Budget Office, eval-projections repository (actual outlays, revenues, deficits and debt; source of the data).
