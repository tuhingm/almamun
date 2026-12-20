title: Bayesian Stochastic Volatility with Leverage
short: SV with leverage
when: You want the persistence of volatility, the leverage effect and the path of volatility with credible bands from daily returns, estimated as a latent process rather than a GARCH recursion, and a fair comparison with GARCH
data: SPY (S&P 500 ETF) daily closing prices, 2014-2019, with 5-minute realized variance as the benchmark (R package highfrequency); 1,494 returns
tools: Python · OES engine · NumPy · SciPy
oes: sv_leverage
lead: Use this workflow when volatility is the object of interest and you want it as a latent process with its own shocks. In the stochastic volatility model log variance follows an AR(1), and the leverage version lets return shocks and volatility shocks be correlated, so a falling price raises volatility. The likelihood has no closed form, so the model is estimated by MCMC with the mixture approximation of Omori, Chib, Shephard and Nakajima (2007). The workflow checks the returns, estimates SV with and without leverage beside GARCH and GJR-GARCH, checks convergence, varies priors and seeds, and compares one-step-ahead variance forecasts against realized variance.
---

The model for demeaned returns \(y_t\) (in per cent) is
\[
y_t = e^{h_t/2}\varepsilon_t, \qquad h_{t+1} = \mu + \phi(h_t - \mu) + \sigma\eta_t, \qquad \operatorname{corr}(\varepsilon_t, \eta_t) = \rho .
\]
\(\phi\) measures persistence, \(\sigma\) the volatility of volatility, and \(\rho < 0\) is the leverage effect. The sampler writes \(\log y_t^2\) as \(h_t\) plus a ten-component normal mixture, draws the mixture indicators, then draws \((\mu, \phi, \sigma, \rho)\) by Metropolis-Hastings with the volatility path integrated out, and finally the whole path at once from its Gaussian conditional. Integrating out the path is what makes the parameter draws mix well.

<div class="flow9" style="display:grid;gap:4px;margin:18px 0 22px" aria-label="Flow of the nine-stage test chain"><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 1. Research question and data</b><br><span style="font-size:13.5px">Returns from prices; realized variance as a benchmark; draws, burn-in, seed</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; realized variance available: use it to judge the volatility paths</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 2. Pre-estimation tests</b><br><span style="font-size:13.5px">Ljung-Box of returns, ARCH LM, Jarque-Bera, Engle-Ng sign bias</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; clustering: model volatility; asymmetry: estimate the leverage correlation</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 3. Model selection</b><br><span style="font-size:13.5px">SV with leverage by MCMC; GARCH and GJR-GARCH as likelihood benchmarks</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; the leverage model is the main specification</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 4. Estimation</b><br><span style="font-size:13.5px">Posterior means, sd and 90% intervals of mu, phi, sigma, rho; SV without leverage; GARCH estimates</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; compare persistence across models</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 5. Post-estimation diagnostics</b><br><span style="font-size:13.5px">Effective sample size, split R-hat, Geweke z, acceptance rate; standardised returns</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; poor mixing: more draws; tails or clustering left: Student-t errors</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 6. Robustness</b><br><span style="font-size:13.5px">Flatter and tighter priors, another seed, half samples</span><br><span style="font-size:12.5px;color:var(--muted)">&#8594; posterior means that move little relative to their sd are robust</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 7. Extensions and interpretation</b><br><span style="font-size:13.5px">Particle-filter one-step variance against GARCH, QLIKE vs realized variance, predictive log-likelihood; half-life</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 8. Paper kit</b><br><span style="font-size:13.5px">Exhibits, method, results and limitations paragraphs, referee questions</span></div><div style="text-align:center;color:var(--navy);line-height:1">&#8595;</div><div style="border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:9px;padding:8px 12px;background:#fff"><b style="color:var(--navy)">Stage 9. Reproducibility</b><br><span style="font-size:13.5px">Example data, seed, replication script, package versions</span></div></div>

| Variable | Definition |
|---|---|
| `date` | Trading day |
| `close` | Closing price of SPY |
| `rv5` | Realized variance from 5-minute returns (benchmark only) |

Download the example data, [spy_realized.csv](examples/spy_realized.csv), and the replication script, [sv_leverage_replication.py](examples/sv_leverage_replication.py). The script runs the whole chain and saves every table as JSON.

## Research question and data design

```python
import oes_engine as oes

data = open("spy_realized.csv").read()
spec = dict(price="close", rv="rv5", time="date", draws=3000, burn=1000, seed=2007,
            phi_a=5, sigma_scale=1)
r = oes.run("sv_leverage", data, spec)
oes.summary(r)
oes.show(r, "Stage 1")
```

<div class="read" markdown="1">
**How to read it**

The workflow builds 1,494 daily percentage returns from SPY closing prices, removes their mean, and keeps 3,000 MCMC draws after a burn-in of 1,000 with seed 2007. Realized variance is not used in estimation; it serves only as the benchmark that the volatility paths are judged against in Stage 7.
</div>

## Pre-estimation tests

```python
oes.show(r, "Stage 2")
```

<div class="read" markdown="1">
**How to read it**

Returns have no predictable mean (Ljung-Box p = 0.30), strong volatility clustering (ARCH LM 214.6) and fat tails (kurtosis 6.2). The Engle-Ng sign-bias test strongly rejects a symmetric response to news (116.3, p < 0.001), so the leverage correlation is needed.
</div>

## Model selection

```python
oes.show(r, "Stage 3")
```

<div class="read" markdown="1">
**How to read it**

The tree selects SV with leverage, estimated by MCMC because the likelihood of a latent volatility model has no closed form. GARCH(1,1) and GJR-GARCH are the likelihood-based benchmarks: GJR is GARCH's answer to the same asymmetry.
</div>

## Estimation

```python
oes.show(r, "Stage 4")
oes.plot(r, "Smoothed volatility", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Log variance is persistent (phi = 0.927, 90 per cent interval 0.910 to 0.942), volatility of volatility is 0.38, and the leverage correlation is strongly negative (rho = -0.71, interval -0.79 to -0.62). Without leverage the persistence and volatility of volatility hardly change. The GJR model agrees on the asymmetry: all of the news effect loads on negative shocks (alpha = 0, gamma = 0.33), and its log-likelihood is 43 points above GARCH's.
</div>

## Post-estimation diagnostics

```python
oes.show(r, "Stage 5")
```

<div class="read" markdown="1">
**How to read it**

Geweke z statistics and split R-hat are fine for every parameter and the acceptance rate is 0.23. The effective sample size of rho is 98 out of 3,000 draws, below the threshold the workflow uses, so its posterior sd is less precise than the others; Stage 6 repeats the run with another seed. The standardised returns still have fat tails (Jarque-Bera 22.1) and some clustering left (Ljung-Box of squares 44.5), which points to Student-t errors as the next extension.
</div>

## Robustness

```python
oes.show(r, "Stage 6")
```

<div class="read" markdown="1">
**How to read it**

The posterior means move little under a flatter persistence prior, a much tighter volatility-of-volatility prior and another seed (phi 0.925 to 0.931, rho -0.70 to -0.72). A tight prior centred on zero pulls rho only to -0.64, so the data, not the prior, carry the leverage effect. The leverage correlation is weaker in 2017-2019 (-0.56) than in 2014-2016 (-0.78).
</div>

## Extensions and interpretation

```python
oes.show(r, "Stage 7")
oes.plot(r, "One-step-ahead volatility", size=(7, 2.6))
```

<div class="read" markdown="1">
**How to read it**

Scored against realized variance, the one-step SV-leverage variance from the particle filter has the lowest QLIKE (0.325) and beats GJR-GARCH (0.344, DM p = 0.012), GARCH (0.376) and SV without leverage (0.378). Its predictive log-likelihood is also the highest (-1,527.8 against -1,587.2 for GJR). A volatility shock to log variance has a half-life of about 9 days, and the posterior probability that rho is negative is 1.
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

SPY daily returns (2014-2019) show strong volatility clustering and an asymmetric response to news (Engle-Ng sign-bias test 116.3, p < 0.001). A stochastic volatility model with leverage, estimated by MCMC, gives a persistence of 0.927 (90 per cent credible interval 0.910-0.942) and a leverage correlation of -0.71 (-0.79 to -0.62); the estimates are robust to the priors and to the seed. One-step-ahead variance forecasts from the model beat GARCH and GJR-GARCH when scored against 5-minute realized variance (QLIKE 0.325 against 0.344 for GJR, Diebold-Mariano p = 0.012). Standardised returns keep fat tails, which suggests Student-t errors.
</div>

## Reproducibility

```python
oes.show(r, "Stage 9, reproducibility: Reproducibility record")
for (line,) in oes.tables(r, "Stage 9, reproducibility: Replication script")[0]["rows"]:
    print(line)
```

<div class="read" markdown="1">
**How to read it**

The seed (2007) fixes every MCMC draw and the particle filter, so the page's numbers reproduce exactly with the same package versions. Another seed changes the posterior means in the third decimal (Stage 6).
</div>

## Common mistakes

- Fitting SV by quasi-maximum likelihood on log squared returns and reading the standard errors as exact; the log chi-squared error is far from normal, which is why the mixture approximation exists.
- Sampling the volatility path one day at a time; the chain mixes so slowly that the posterior looks precise but is not. Draw the path in one block and integrate it out for the parameters.
- Reporting posterior means without effective sample sizes or a second seed.
- Comparing SV and GARCH by in-sample fit only; compare one-step predictive densities or forecasts scored against realized variance.
- Forgetting the prior on phi: with short samples a prior that rules out values near one changes the half-life of volatility.
- Ignoring the tails: leverage SV with normal errors can leave fat-tailed standardised returns.

## Referee checklist

| Question a referee will ask | Where the workflow answers it |
|---|---|
| Is the leverage effect real or imposed by the prior? | Stage 6 tight prior centred on zero. |
| Has the sampler converged? | Stage 5 ESS, R-hat and Geweke rows; Stage 6 second seed. |
| Why SV and not GARCH? | Stage 7 QLIKE against realized variance and predictive log-likelihood. |
| How persistent is volatility? | Stage 4 phi and the Stage 7 half-life. |
| Are the residual tails modelled? | Stage 5 Jarque-Bera of standardised returns. |
| Is the effect stable over the sample? | Stage 6 half samples. |

**References.** Omori, Y., Chib, S., Shephard, N. and Nakajima, J. (2007), "Stochastic Volatility with Leverage: Fast and Efficient Likelihood Inference," *Journal of Econometrics* 140(2), 425-449. Kim, S., Shephard, N. and Chib, S. (1998), "Stochastic Volatility: Likelihood Inference and Comparison with ARCH Models," *Review of Economic Studies* 65(3), 361-393. Jacquier, E., Polson, N. G. and Rossi, P. E. (2004), "Bayesian Analysis of Stochastic Volatility Models with Fat-Tails and Correlated Errors," *Journal of Econometrics* 122(1), 185-212. Hosszejni, D. and Kastner, G. (2021), "Modeling Univariate and Multivariate Stochastic Volatility in R with stochvol and factorstochvol," *Journal of Statistical Software* 100(12) (the mixture constants used here are those of stochvol). Glosten, L. R., Jagannathan, R. and Runkle, D. E. (1993), "On the Relation between the Expected Value and the Volatility of the Nominal Excess Return on Stocks," *Journal of Finance* 48(5), 1779-1801. Engle, R. F. and Ng, V. K. (1993), "Measuring and Testing the Impact of News on Volatility," *Journal of Finance* 48(5), 1749-1778. Patton, A. J. (2011), "Volatility Forecast Comparison Using Imperfect Volatility Proxies," *Journal of Econometrics* 160(1), 246-256.
