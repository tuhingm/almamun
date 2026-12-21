title: Structural Gravity Workflow (PPML with Exporter-Year, Importer-Year and Pair Fixed Effects)
short: Structural gravity
when: You have bilateral trade flows over years and want the effect of a trade agreement, a border or distance, estimated the way the trade literature now expects
data: Trade among 69 countries, including domestic sales, in 1986, 1990, 1994, 1998, 2002 and 2006, with distance, contiguity, language, colonial ties and regional trade agreements (the applications data of Yotov, Piermartini, Monteiro and Larch 2016, from the R package tradepolicy)
tools: Python · OES engine · numpy
oes: gravity
lead: Use this workflow for any gravity question: the trade effect of an agreement, the cost of a border, the distance elasticity. It tests why OLS on logs is unreliable, estimates PPML with exporter-year and importer-year fixed effects for multilateral resistance and pair fixed effects for the endogeneity of the policy, adds leads and lags, separates the international border with domestic flows, checks the PPML adding-up property and resolves the distance puzzle.
---

Structural gravity (Anderson and van Wincoop 2003) says \(X_{ij,t} = \exp(\pi_{i,t} + \chi_{j,t} + \beta' \text{costs}_{ij,t})\varepsilon_{ij,t}\): exports from \(i\) to \(j\) depend on bilateral trade costs relative to the exporter's outward and the importer's inward multilateral resistance, which exporter-year and importer-year fixed effects absorb. Santos Silva and Tenreyro (2006) show that OLS on \(\ln X\) is inconsistent when the variance of the errors depends on the regressors and drops zero flows; Poisson pseudo-maximum likelihood (PPML) is consistent under much weaker conditions. Pair fixed effects absorb time-invariant trade costs and the unobserved reasons why some pairs sign agreements (Baier and Bergstrand 2007).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Exporter, importer, year; domestic flows; bilateral costs; policy</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the trade effect of agreements</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Zeros; Park-type test; RESET</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; PPML, not OLS on logs</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Multilateral resistance; pair fixed effects; domestic flows; leads and lags</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Six-column gravity table</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Strict exogeneity; phasing-in; total effect; adding-up</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">OLS with pair FE, international only, clustering, later years</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Distance elasticity by year (distance puzzle)</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `exporter`, `importer`, `year` | Country codes and year; rows with exporter = importer are domestic sales |
| `trade` | Nominal trade flow, as given in the WTO guide data |
| `dist` | Population-weighted distance (internal distance for domestic rows) |
| `cntg`, `lang`, `clny` | Contiguity, common language, colonial relationship |
| `rta` | Both countries in a regional trade agreement |
| `rta_lead4`, `rta_lag4`, `rta_lag8`, `rta_lag12` | The agreement dummy four years ahead and four, eight and twelve years back |

Download the example data, [gravity_agtpa.csv](examples/gravity_agtpa.csv), and the replication script, [gravity_replication.py](examples/gravity_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("gravity_agtpa.csv").read()
spec = dict(exporter="exporter", importer="importer", time="year", trade="trade", distance="dist", gravity=["cntg", "lang", "clny"],
            policy="rta", leads=["rta_lead4"], lags=["rta_lag4", "rta_lag8", "rta_lag12"])
r = oes.run("gravity", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel has 28,566 flows among 69 countries in six years, four years apart so that trade can adjust; 414 rows are domestic sales. The policy of interest is membership of a regional trade agreement.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

8.8% of international flows are zero and would be lost on a log scale. The Park-type test rejects the log-linear model: the log squared residuals rise with the log fitted values with a slope of 1.75, not 2 (t = -47.9), so OLS on logs is inconsistent. The RESET test does not reject the exponential mean of PPML (p = 1.00).
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree chooses PPML, exporter-year and importer-year fixed effects for multilateral resistance, pair fixed effects because countries sign agreements with natural partners, domestic flows with an international-border dummy, and a lead and three lags of the agreement dummy.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

OLS on logs finds no effect of agreements (-0.008) and a distance elasticity of -1.22. PPML gives a distance elasticity of -0.82 and an agreement effect of 0.19; adding domestic flows gives an international border effect of -2.90. With pair fixed effects the agreement coefficient rises to 0.567 (s.e. 0.081), a 76% increase in trade between members. With leads and lags the contemporaneous effect is 0.20 and the lags add 0.43, 0.17 and 0.12; with international border-by-year effects the lagged effects shrink to 0.30, 0.07 and 0.00.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The lead of the agreement dummy is significant in column 5 (t = 2.56), which signals anticipation or reverse causality; once border-by-year effects capture globalisation in column 6, the lead falls to 0.013. The lags are jointly significant (Wald 213), so the effect builds over time, and the total effect including lags is 0.93 (s.e. 0.06), a 152% increase. PPML reproduces every exporter-year total exactly, confirming convergence.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

OLS on logs with pair fixed effects gives 0.25. PPML with pair fixed effects on international flows only gives -0.05, which shows how much domestic flows matter for identifying agreement effects when the panel is short. Clustering by exporter raises the standard error from 0.081 to 0.103, and dropping 1986 gives 0.42.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Distance elasticity by year", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

With international flows only the distance elasticity barely moves, from -0.86 in 1986 to -0.84 in 2006: the distance puzzle. With domestic flows and a border dummy it falls from -0.98 to -0.67, the resolution proposed by Yotov (2012).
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

PPML estimates with exporter-year, importer-year and pair fixed effects and domestic flows put the trade effect of regional agreements at 0.57 log points (s.e. 0.08), rising to 0.93 once phasing-in over twelve years is counted. OLS on logs, which the Park-type test rejects, finds no effect, and the distance elasticity falls over time only when domestic flows are included.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

Nothing is random (seed 2016 labels the run). The data are the applications file of the WTO guide distributed with tradepolicy, restricted to four-year intervals as in the guide. PPML uses iteratively reweighted least squares with accelerated alternating projections for the fixed effects.
</div>

## Common mistakes

- Estimating gravity by OLS on logs and dropping zero flows.
- Leaving out exporter-year and importer-year fixed effects (multilateral resistance).
- Treating agreements as exogenous without pair fixed effects.
- Using consecutive years, which leaves no time for trade to adjust.
- Reading partial effects as general-equilibrium effects.
- Leaving out domestic flows and then puzzling over a constant distance effect.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why PPML? | Stage 2. |
| Is multilateral resistance controlled? | Stage 3. |
| Is the policy endogenous? | Stages 4 and 5. |
| How large is the total effect? | Stage 5. |
| Is there a distance puzzle? | Stage 7. |

**References.** Anderson, J. E. and van Wincoop, E. (2003), "Gravity with Gravitas: A Solution to the Border Puzzle," *American Economic Review* 93(1), 170-192. Santos Silva, J. M. C. and Tenreyro, S. (2006), "The Log of Gravity," *Review of Economics and Statistics* 88(4), 641-658. Baier, S. L. and Bergstrand, J. H. (2007), "Do Free Trade Agreements Actually Increase Members' International Trade?" *Journal of International Economics* 71(1), 72-95. Yotov, Y. V. (2012), "A Simple Solution to the Distance Puzzle in International Trade," *Economics Letters* 117(3), 794-798. Yotov, Y. V., Piermartini, R., Monteiro, J.-A. and Larch, M. (2016), *An Advanced Guide to Trade Policy Analysis: The Structural Gravity Model*, WTO and UNCTAD. Fally, T. (2015), "Structural Gravity and Fixed Effects," *Journal of International Economics* 97(1), 76-85. Correia, S., Guimarães, P. and Zylkin, T. (2020), "Fast Poisson Estimation with High-Dimensional Fixed Effects," *Stata Journal* 20(1), 95-115. Vargas Sepulveda, M., tradepolicy: Replication of An Advanced Guide To Trade Policy Analysis, R package (data set agtpa_applications, source of the data).
