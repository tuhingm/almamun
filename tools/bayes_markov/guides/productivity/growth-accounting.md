title: Growth and Development Accounting Workflow (TFP, Hall-Jones Levels, Success Measures)
short: Growth accounting
when: You split output growth into capital, human capital and productivity, or ask how much of the income gap between countries is due to factors rather than productivity
data: Penn World Table 10.01: real GDP, capital, employment, hours, human capital, labour share and PPP output and capital for 103 countries, 1960-2019; 5,804 country-years
tools: Python · OES engine · pandas
oes: growth_acc
lead: Use this workflow for growth or development accounting. The residual depends on the factor shares, the treatment of human capital and hours, and whether capital deepening induced by productivity is credited to capital or to productivity; level comparisons need PPP prices. The workflow tests the shares and the balanced-growth facts, runs growth accounting by decade and country, development accounting in levels with Caselli's success measures, compares the residual with a published TFP series, and reports every alternative choice.
---

With \(Y = A K^{\alpha}(hL)^{1-\alpha}\), output per worker grows as
\[
\Delta \ln \frac{Y}{L} = \alpha\,\Delta\ln\frac{K}{L} + (1-\alpha)\,\Delta \ln h + \Delta \ln A ,
\]
with \(\alpha\) the time-varying (Tornqvist) capital share. In levels, Hall and Jones (1999) write \(y = (K/Y)^{\alpha/(1-\alpha)}\, h\, \tilde A\), which credits capital accumulation induced by productivity to productivity, and Caselli (2005) measures \(\text{success} = \operatorname{var}(\ln y_{KH})/\operatorname{var}(\ln y)\) with \(y_{KH} = k^{\alpha}h^{1-\alpha}\).

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Output, capital, labour, human capital, labour share, hours, PPP levels</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; growth and level accounting</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Range and trend of the labour share; ADF on K/Y; co-movement of capital and TFP; hours coverage</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; trending shares: Tornqvist</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">Shares, human capital, K/Y form, levels</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Decades; fastest and slowest countries; Hall-Jones ratios; success measures</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Correlation with published TFP; persistence; extreme years</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Constant alpha, no human capital, hours, K/Y form</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Success over time; beta convergence of output and TFP</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, replication script, package versions</span></div></div>

| Variable | Definition (Penn World Table 10.01) |
|---|---|
| `country`, `isocode`, `year` | Country and year |
| `rgdpna` | Real GDP at constant national prices |
| `rnna` | Capital stock at constant national prices |
| `emp`, `avh` | Persons engaged; average annual hours |
| `hc` | Human capital index (years of schooling and returns to education) |
| `labsh` | Share of labour compensation in GDP |
| `cgdpo`, `cn` | Output-side real GDP and capital stock at current PPPs |
| `pop` | Population |
| `rtfpna` | TFP at constant national prices (2017 = 1), for the comparison |

Download the example data, [pwt_growth.csv](examples/pwt_growth.csv), and the replication script, [growth_acc_replication.py](examples/growth_acc_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("pwt_growth.csv").read()
spec = dict(unit="country", time="year", output="rgdpna", capital="rnna", labor="emp", human_capital="hc",
            labor_share="labsh", hours="avh", output_level="cgdpo", capital_level="cn",
            benchmark="United States of America", level_year=2019, tfp_check="rtfpna")
r = oes.run("growth_acc", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The panel covers 103 countries from 1960 to 2019 with at least 40 years each. Shares come from the labour share, human capital from the PWT index, and levels from PPP output and capital.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

The labour share ranges from 0.09 to 0.90, so some countries have implausible shares, and it trends in 77 of 103 countries, which is why the shares vary over time. K/Y is stationary in only 10 of 103 countries: capital deepening is persistent. Capital deepening and TFP growth are uncorrelated (0.0002). Hours cover 47.7% of the observations.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree uses Tornqvist shares, includes human capital, keeps the K/Y form as a robustness row and adds development accounting because PPP levels are available.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
```

<div class="read" markdown="1">
**How to read it**

For the median country, TFP growth was strong in the 1960s (1.73 of 3.4 per cent a year) and close to zero after 1970; capital deepening contributed more than productivity in every later decade. Taiwan and Korea combine fast capital deepening and TFP growth; Kuwait and Qatar have negative TFP growth. In 2019 factors explain only 27% of the variance of log output per worker (success1 = 0.271): the 90/10 ratio is 15.9 for output per worker but 4.5 for the factor-only prediction.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

The residual correlates 0.9889 with the growth of the PWT TFP index, so the accounting reproduces the published series. TFP growth has little persistence (median autocorrelation 0.223); 90 country-years exceed 15 per cent in absolute value, mostly oil exporters and crisis years, which are better read as data breaks.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The TFP contribution depends on the choices: 0.14 points a year with Tornqvist shares and human capital, 0.37 with a constant share of one third, 0.59 without human capital, and 0.32 in the K/Y form.
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
```

<div class="read" markdown="1">
**How to read it**

The share of income dispersion explained by factors fell from 0.46 in 1960 to 0.275 in 2010 while dispersion rose. Poorer countries grew faster in output per worker (slope -0.617) and in TFP (-0.388), but the speed of catch-up is slow (0.0062 a year).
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

For the median country, output per worker grew 1.64 per cent a year from 1960 to 2019, of which TFP contributed 0.14 points; capital deepening was the main source after 1970. In levels, factors explain about a quarter of the cross-country variance of output per worker in 2019, down from almost half in 1960, so productivity differences account for most of the income gap.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The workflow is deterministic. Set level_year to compare other years or benchmark to change the reference country.
</div>

## Common mistakes

- Using a constant capital share of one third without checking the labour share.
- Leaving schooling out and calling the residual productivity.
- Comparing levels at national prices instead of PPP.
- Reading TFP as technology; it also contains mismeasured inputs, markups and utilisation.
- Ignoring extreme residual years in oil exporters.
- Mixing growth accounting (over time) and development accounting (across countries) conclusions.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Why these shares? | Stage 2 and the Stage 6 constant-share row. |
| Is TFP measured well? | Stage 5 comparison with PWT. |
| Should induced capital count as TFP? | Stage 6 K/Y form. |
| Factors or productivity in levels? | Stage 4 success measures and Stage 7. |
| Are poorer countries catching up? | Stage 7 convergence table. |
| Do outliers drive the medians? | Stage 5 extreme years. |

**References.** Solow, R. M. (1957), "Technical Change and the Aggregate Production Function," *Review of Economics and Statistics* 39(3), 312-320. Hall, R. E. and Jones, C. I. (1999), "Why Do Some Countries Produce So Much More Output per Worker than Others?" *Quarterly Journal of Economics* 114(1), 83-116. Caselli, F. (2005), "Accounting for Cross-Country Income Differences," in Aghion, P. and Durlauf, S. (eds.), *Handbook of Economic Growth* 1A, 679-741. Klenow, P. J. and Rodriguez-Clare, A. (1997), "The Neoclassical Revival in Growth Economics: Has It Gone Too Far?" *NBER Macroeconomics Annual* 12, 73-103. Feenstra, R. C., Inklaar, R. and Timmer, M. P. (2015), "The Next Generation of the Penn World Table," *American Economic Review* 105(10), 3150-3182 (Penn World Table 10.01, source of the data).
