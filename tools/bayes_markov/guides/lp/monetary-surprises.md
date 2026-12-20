title: High-Frequency Monetary Policy Surprises Workflow (Policy Factor, Information Effects, Sign-Restricted Split)
short: Monetary policy surprises
when: You build monetary policy shocks from market moves around central-bank announcements and need to show they are clean policy news rather than information about the economy, and that they are not predictable
data: Thirty-minute surprises in fed funds, eurodollar and Treasury futures, the S&P 500 and the euro around FOMC announcements, 1988-2026 (Jarocinski and Karadi update), with pre-announcement macro data; 385 announcements
tools: Python · OES engine · statsmodels
oes: hf_surprises
lead: Use this workflow when a paper builds high-frequency monetary shocks. Narrow-window surprises in interest-rate futures measure what markets did not expect, but a rate increase that raises stock prices signals good news about the economy, not a tightening (Jarocinski and Karadi 2020), and surprises correlate with public data released before the meeting (Bauer and Swanson 2023). The workflow builds the policy factor, counts factors, measures information effects, tests predictability, splits the factor into monetary policy and central bank information shocks, checks robustness and estimates the yield-curve responses.
---

The policy factor is the first principal component of the rate surprises, scaled to the standard deviation of the longest contract. With \(\text{pc}\) and the stock surprise \(s\), the poor man's decomposition assigns an announcement to monetary policy when \(\text{pc}\cdot s < 0\) and to information otherwise; the median rotation applies the same signs to the covariance of \((\text{pc}, s)\):
\[
\begin{pmatrix}\text{pc}\\ s\end{pmatrix} = A \begin{pmatrix}\varepsilon^{MP}\\ \varepsilon^{CBI}\end{pmatrix},\quad A_{11}>0,\ A_{21}<0,\ A_{12}>0,\ A_{22}>0 .
\]

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Rate surprises, stock surprise, outcomes, predictors, scheduled flag</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the policy factor is the shock</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Loadings; variance share; parallel analysis; correlation and co-movement with stocks; Ljung-Box; predictability; scheduled against unscheduled</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; many same-sign events: split policy from information</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Factor count, information effects, predictability</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; median rotation and poor man&#x27;s split</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Policy factor, MP and CBI shocks, target and path factors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Fit of each contract; adding-up; correlation of the shocks; largest surprises</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Scheduled only, outliers, before 2008, ZLB years, contracts, orthogonalised</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Yield-curve and currency responses; monthly series for a proxy SVAR</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `datetime` | Announcement date and time (Eastern) |
| `FF1` to `FF4`, `MP1` | Fed funds futures surprises (MP1: current-meeting surprise, Gurkaynak, Sack and Swanson 2005) |
| `ED1` to `ED4` | Eurodollar futures surprises (SOFR futures from 2022) |
| `TFUT02` to `TFUT30` | Treasury futures surprises, 2 to 30 years |
| `SP500`, `SP500FUT`, `EUR` | 100 x log change of the S&P 500, its future and the euro |
| `scheduled` | 1 for scheduled FOMC announcements |
| `ip_growth_12m`, `cpi_infl_12m`, `spread_chg_3m` | Pre-announcement macro data (previous month) |

Download the example data, [fomc_surprises.csv](examples/fomc_surprises.csv), and the replication script, [hf_surprises_replication.py](examples/hf_surprises_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("fomc_surprises.csv").read()
spec = dict(time="datetime", rates=["MP1", "FF4", "ED2", "ED3", "ED4"], stock="SP500",
            outcomes=["TFUT02", "TFUT05", "TFUT10", "TFUT30", "EUR"],
            predictors=["ip_growth_12m", "cpi_infl_12m", "spread_chg_3m"], scheduled="scheduled")
r = oes.run("hf_surprises", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

304 of the 385 announcements, from 1990-02-08 to 2026-09-16, have all five rate surprises and the stock surprise; 273 of them are scheduled. These are the contracts Jarocinski and Karadi use for their policy factor.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The first principal component explains 81.4% of the variation, and parallel analysis keeps one factor. On average a tightening lowers stocks (correlation -0.5792), but 35.9% of announcements move rates and stocks in the same direction, which a pure policy shock cannot do. The surprises are serially correlated (Ljung-Box p = 0.005) and predictable from pre-announcement data (p = 0.019), as Bauer and Swanson (2023) report, and unscheduled moves are more volatile.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

One factor is enough, and the share of same-sign events calls for the information split, with orthogonalisation on public data as a robustness row.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

The scaled factor has a standard deviation of 0.0656 percentage points. In the median rotation the monetary policy shock keeps most of the factor (correlation 0.888) and the information shock has a standard deviation of 0.0301. Our factor and shocks reproduce the published Jarocinski-Karadi series: the correlation with their policy factor and with their median-rotation policy shock is above 0.999 over the same 304 announcements.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The factor fits the eurodollar contracts best (R-squared 0.945 for ED2) and the current-meeting surprise least (0.616). The two shocks add up to the factor exactly and are uncorrelated. The largest surprise is the intermeeting cut of 2001-04-18.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The information share of the factor variance stays between 0.187 and 0.232 across samples and constructions, and the orthogonalised factor correlates 0.967 with the baseline, so predictability changes little here.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

A one-point policy factor moves the two-year Treasury future by 0.62 points and the 30-year by 0.192: the effect fades along the curve. The information shock moves short yields slightly more than the policy shock (0.735 against 0.589 for two years). The euro falls 3.542 per cent against the dollar after a policy tightening but only 1.477 after an information shock. The monthly series is ready for a proxy SVAR.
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

The policy factor explains 81% of the variation in five near-term rate surprises around 304 FOMC announcements. In 36% of announcements rates and stocks move in the same direction, and central bank information accounts for about a fifth of the factor's variance. A policy tightening raises the two-year yield by about 0.6 points per point of the factor and strengthens the dollar against the euro; an information shock of the same size moves yields similarly but the currency much less.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic. Use the monthly series from Stage 7 as the external instrument in the OES proxy SVAR or LP-IV workflows.
</div>

## Common mistakes

- Using the raw rate surprise as the policy shock when stocks often move with it.
- Ignoring that surprises are predictable from public data.
- Mixing scheduled and unscheduled announcements without checking.
- Choosing contracts after seeing the results.
- Reporting one rotation as if it were the only model consistent with the signs.
- Aggregating to monthly frequency without zeros in months with no announcement.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is it policy or information? | Stage 2 co-movement and the Stage 4 split. |
| Are the surprises predictable? | Stage 2 and the Stage 6 orthogonalised row. |
| How many factors? | Stage 2 parallel analysis. |
| Do a few events drive it? | Stage 5 largest surprises; Stage 6. |
| Does it match published shocks? | Stage 4 reading. |
| How do other assets respond? | Stage 7. |

**References.** Gurkaynak, R. S., Sack, B. and Swanson, E. T. (2005), "Do Actions Speak Louder Than Words? The Response of Asset Prices to Monetary Policy Actions and Statements," *International Journal of Central Banking* 1(1), 55-93. Jarocinski, M. and Karadi, P. (2020), "Deconstructing Monetary Policy Surprises: The Role of Information Shocks," *American Economic Journal: Macroeconomics* 12(2), 1-43. Bauer, M. D. and Swanson, E. T. (2023), "A Reassessment of Monetary Policy Surprises and High-Frequency Identification," *NBER Macroeconomics Annual* 37, 87-155. Nakamura, E. and Steinsson, J. (2018), "High-Frequency Identification of Monetary Non-Neutrality: The Information Effect," *Quarterly Journal of Economics* 133(3), 1283-1330. Horn, J. L. (1965), "A Rationale and Test for the Number of Factors in Factor Analysis," *Psychometrika* 30(2), 179-185. Jarocinski, M. and Karadi, P., jkshocks_update_fed repository (updated FOMC surprises; source of the data).
