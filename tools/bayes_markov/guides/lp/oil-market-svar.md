title: Oil-Market SVAR Workflow (Supply, Demand and Risk Shocks; Sign and Elasticity Restrictions)
short: Oil-market SVAR
when: You want to know which shocks move the real price of oil, supply disruptions, global demand, oil-specific (precautionary) demand or geopolitical risk, and how they shaped past episodes
data: Monthly U.S. crude oil production, the Kilian index of global real economic activity, the average crude price deflated by the U.S. CPI and the geopolitical risk index, 1998-2023 (R package fDMA, with the CPI from FRED-MD); 309 months
tools: Python · OES engine · NumPy · SciPy
oes: oil_svar
lead: Use this workflow when a paper decomposes oil-price movements. Kilian (2009) identified supply, aggregate-demand and oil-specific demand shocks recursively; Kilian and Murphy (2012) replaced the timing assumption with sign restrictions and a bound on the short-run supply elasticity. The workflow checks persistence, lag order and stability, draws reduced-form parameters from their posterior and rotations from the Haar measure, keeps the models that satisfy the signs and the elasticity bound, and reports impact responses, the model closest to the median, variance and historical decompositions and robustness.
---

With \(u_t\) the VAR residuals and \(u_t = A_0\,\varepsilon_t\), the impact matrix \(A_0 = P\,Q\) is the Cholesky factor of the residual covariance times an orthogonal matrix \(Q\). Each draw of \(Q\) is kept when the columns of \(A_0\) can be matched to the shocks with the signs in the table of Stage 3 and when, for both demand shocks, the impact response of production divided by that of the price is at most the elasticity bound:
\[
\left|\frac{\partial q_t/\partial\varepsilon^{AD}_t}{\partial p_t/\partial\varepsilon^{AD}_t}\right| \le 0.0258 .
\]

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Production growth, real activity, real price, risk index; lags</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; Kilian ordering, set identification</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">ADF; information criteria; largest root</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; VAR in levels</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Recursive benchmark, sign restrictions, elasticity bound, Bayesian VAR with RWZ rotations</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Impact responses (median, 68% band); responses after 24 months; median-target model</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Ljung-Box, ARCH, Jarque-Bera; acceptance rate</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; low acceptance: wide bands</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Without the bound; fewer lags; before 2020; recursive ordering</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Variance decomposition; historical decomposition; episodes</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `month` | Month |
| `oil_price` | Average spot price of Brent, Dubai and WTI, U.S. dollars per barrel |
| `us_cpi` | U.S. CPI, all items (FRED-MD) |
| `us_crude_kbd` | U.S. field production of crude oil, thousand barrels per day |
| `global_activity` | Index of global real economic activity (Kilian; Federal Reserve Bank of Dallas) |
| `gpr` | Geopolitical risk index (Caldara and Iacoviello 2022) |

Download the example data, [oil_market.csv](examples/oil_market.csv), and the replication script, [oil_svar_replication.py](examples/oil_svar_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("oil_market.csv").read()
spec = dict(production="us_crude_kbd", activity="global_activity", price="oil_price", deflator="us_cpi",
            risk="gpr", time="month", lags=12, horizon=24, draws=300, elasticity=0.0258)
r = oes.run("oil_svar", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The VAR has four variables over 308 months, from 1998-02 to 2023-09, with 12 lags. Production is U.S. production, while the price responds to world supply; that is the main data limitation of this example.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Production growth and the risk index are stationary; real activity and the real price are persistent (ADF p = 0.166 and 0.082) and stay in levels. The information criteria choose 1 or 2 lags, but the workflow keeps 12 to allow slow adjustment, and the largest root is 0.9673, so the VAR is stable.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree lists the signs: a negative supply shock lowers production and activity and raises the price; an aggregate-demand shock raises all three; an oil-specific demand shock raises production and the price but lowers activity; the risk shock raises the risk index and the price.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

278 models out of 900,000 rotations satisfy every restriction. A one-standard-deviation aggregate-demand shock raises the real price by 6.150 per cent on impact, an oil-specific demand shock by 4.841, a supply shock by 2.145 and a risk shock by 1.865. The oil-specific shock lowers the risk index (-11.585), which the restrictions allow.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The residuals are white but heteroskedastic and fat-tailed, as expected with 2008 and 2020 in the sample. The acceptance rate is 0.03%: the elasticity bound is tight for a noisy national production series, so the set of admissible models is small.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

Demand shocks dominate the price in every row: the aggregate-demand share ranges from 0.477 to 0.65. Without the elasticity bound the supply share rises to 0.135 and the risk share to 0.178. The recursive ordering attributes 0.756 to oil-specific demand, showing how much the identification decides the answer.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "Historical decomposition", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

In the median-target model, aggregate and oil-specific demand together explain most of the price variance at 24 months (0.487 and 0.387), and supply 0.04. The 2008 collapse was mainly a demand story (-76.6 of -112.6 log points); the 2014-16 fall was split between aggregate and oil-specific demand; in 2020 risk shocks also mattered (-37.6); and the 2021-22 surge was driven most by geopolitical risk (24.2 of 40.1).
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

Identified by sign restrictions and a bound of 0.0258 on the short-run supply elasticity, demand shocks explain most of the variation in the real price of oil from 1998 to 2023, and supply shocks less than a tenth. Historical decompositions attribute the 2008 collapse to aggregate demand and much of the 2021-22 surge to geopolitical risk.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed fixes the posterior draws and rotations, so the admissible set is reproducible. Replace U.S. production with world production for a closer replication of Kilian and Murphy (2012).
</div>

## Common mistakes

- Treating the median of the admissible responses as one model.
- Reporting only the recursive ordering, which builds in a zero supply response within the month.
- Using nominal instead of real oil prices.
- Dropping the elasticity bound without saying so; it changes the supply share.
- Using a national production series and calling the shock a world supply shock.
- Ignoring a very low acceptance rate.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why sign restrictions? | Stage 3 and the Stage 6 recursive row. |
| How sensitive is it to the elasticity bound? | Stage 6. |
| Is the median a valid model? | Stage 4 median-target model. |
| Which shocks explain the episodes? | Stage 7. |
| Do 2020 months drive the result? | Stage 6. |
| How many models are admissible? | Stage 5 acceptance rate. |

**References.** Kilian, L. (2009), "Not All Oil Price Shocks Are Alike: Disentangling Demand and Supply Shocks in the Crude Oil Market," *American Economic Review* 99(3), 1053-1069. Kilian, L. and Murphy, D. P. (2012), "Why Agnostic Sign Restrictions Are Not Enough: Understanding the Dynamics of Oil Market VAR Models," *Journal of the European Economic Association* 10(5), 1166-1188. Rubio-Ramirez, J. F., Waggoner, D. F. and Zha, T. (2010), "Structural Vector Autoregressions: Theory of Identification and Algorithms for Inference," *Review of Economic Studies* 77(2), 665-696. Fry, R. and Pagan, A. (2011), "Sign Restrictions in Structural Vector Autoregressions: A Critical Review," *Journal of Economic Literature* 49(4), 938-960. Baumeister, C. and Hamilton, J. D. (2015), "Sign Restrictions, Structural Vector Autoregressions, and Useful Prior Information," *Econometrica* 83(5), 1963-1999. Caldara, D. and Iacoviello, M. (2022), "Measuring Geopolitical Risk," *American Economic Review* 112(4), 1194-1225. Drachal, K., fDMA: Dynamic Model Averaging and Dynamic Model Selection for Continuous Outcomes, R package (data set crudeoil, source of the data).
