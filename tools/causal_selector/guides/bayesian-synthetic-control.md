title: Bayesian Synthetic Control (Spike-and-Slab Donor Selection)
short: Bayesian synthetic control
when: You have one treated unit, many possible comparison units and a short pre-treatment period, and you want a counterfactual with posterior uncertainty and automatic donor selection, as in the ECB's evaluation of the Recovery and Resilience Facility
data: Cigarette sales per capita in 37 US states, 1963-1992; California's Proposition 99 tobacco control programme from 1989
tools: Python · OES engine · NumPy
oes: bayes_scm
lead: Use this guide when you evaluate a policy that hit one country, region or state, such as a reform, a fiscal programme or an EU fund, and you have more potential comparison units than pre-treatment years. Zorell and Zwick (ECB Working Paper 3212, 2026) estimate such counterfactuals by regressing the treated unit on the donors with a spike-and-slab prior: each donor is in or out with some probability, the weights are not forced to be positive or to sum to one, and the posterior gives credible intervals for the effect in every period. The OES workflow checks pre-treatment trends, estimates the Bayesian synthetic control next to the classic one, runs placebo tests on every donor, checks the pre-treatment residuals, and re-runs the model with other priors, donor pools and pre-periods.
---

## The model and the prior

In the pre-treatment years the treated unit's outcome is regressed on the donors' outcomes:

\[
y_t = \alpha + x_t'\beta + \varepsilon_t,\qquad \varepsilon_t\sim N(0,\sigma^2_\varepsilon),
\]

and the counterfactual after treatment is \(\tilde y_t=\alpha+x_t'\beta\), so the effect is \(\tau_t=y_t-\tilde y_t\). Each donor has an inclusion indicator \(\phi_j\sim\text{Bernoulli}(\pi_j)\) (the spike); included coefficients get a Zellner g-prior \(\beta_\phi\mid\sigma^2\sim N(0,\sigma^2 g(X_\phi'X_\phi)^{-1})\) (the slab); and \(1/\sigma^2\sim\text{Gamma}(\rho/2,\ \rho(1-R^2)s_y^2/2)\), where \(R^2\) is the fit expected a priori and \(\rho\) its weight in observations. Following the paper, the defaults are \(\pi_j=0.5\), \(R^2=0.85\) and \(\rho=10\); OES sets \(g\) to the number of pre-treatment years (a unit-information prior). The sampler integrates \(\beta\) and \(\sigma^2\) out to draw the inclusion indicators (a collapsed Gibbs sampler, as in Brodersen et al. 2015), then draws \(\beta\), \(\sigma^2\) and the predictive counterfactual.

| Symbol | Variable | Definition |
|---|---|---|
| \(y_t\) | `packs` (California) | Cigarette packs sold per capita |
| \(x_t\) | `packs` (36 donor states) | Same, in states without a large tobacco programme or tax increase |
| Treatment | `prop99` | 1 for California from 1989 |

| Step | What it runs |
|---|---|
| 1. Pre-tests | Descriptives; differential pre-treatment trend |
| 2. Specification | Donor pool, prior, draws |
| 3. Estimation | Effect by year with credible intervals; donor inclusion probabilities; placebo tests; fit and classic synthetic control |
| 4. Diagnostics | Panel residual tests; pre-treatment residuals of the synthetic control |
| 5. Robustness | Prior fit, prior sparsity, without the top donor, shorter pre-period |

<div class="write" markdown="1">
**How to write it: the model**

We estimate the effect of California's Proposition 99 (1989) on cigarette sales per capita with a Bayesian synthetic control (Zorell and Zwick 2026). California's sales in 1963-1988 are regressed on those of 36 donor states without large tobacco programmes or cigarette-tax increases, using a spike-and-slab prior that selects donors (prior inclusion probability 0.5, Zellner g-prior) and a prior R-squared of 0.85 for the noise variance. The counterfactual for 1989-1992 is the posterior predictive distribution of this regression. We compare it with the classic synthetic control, whose weights are non-negative and sum to one, and assess it with placebo tests on every donor state.
</div>

## Step 1: pre-tests

```python
import oes_engine as oes            # the engine is the folder oes/engine of this website

data = open("prop99.csv").read()
spec = dict(outcome="packs", treat="prop99", unit="state", time="year")
r = oes.run("bayes_scm", data, spec)
oes.summary(r)
oes.show(r, "Step 1")
```

<div class="read" markdown="1">
**How to read it**

The panel has 37 states and 30 years. Before 1989, California's sales fell faster than the donors' average, by 1.7 packs a year more (t = -10.0). Parallel trends fail, so a difference-in-differences comparison with the average state would be biased, and a synthetic control that matches California's own path is needed.
</div>

## Step 2: specification

The donor pool drops the states that had large tobacco programmes or cigarette-tax increases of 50 cents or more in 1989-2000 (Massachusetts, Arizona, Florida, Maryland, Michigan, New Jersey, New York and Washington, and the District of Columbia), following Abadie, Diamond and Hainmueller (2010). With 36 donors and 26 pre-treatment years an unrestricted regression is not identified, which is what the spike-and-slab prior solves. The sampler takes 3,000 draws after 500 burn-in sweeps, and the intervals are 90%, as in the paper.

## Step 3: estimation

```python
oes.show(r, "California: effect")
oes.show(r, "California: donors")
oes.show(r, "California: placebo")
oes.show(r, "California: fit")
oes.plot(r, ncols=1, size=(6.5, 3))
```

<div class="read" markdown="1">
**How to read it**

The Bayesian synthetic control fits California closely before 1989 (R-squared 0.99, root mean squared error 1.3 packs) with 8.6 donors on average. Illinois enters with probability 0.88; no other donor exceeds 0.5. After 1989 California sells fewer packs than its counterfactual in every year: 6.8 fewer in 1989, rising to 9.2 fewer in 1992, and 7.8 fewer on average. The 90% interval for the average effect runs from -20.1 to 4.7, so it includes zero, and the posterior probability of a positive effect is 0.12. The placebo tests agree that four post-treatment years are not enough to separate the effect from noise: 43% of donor states have a post/pre error ratio at least as large as California's. The classic synthetic control gives a larger average gap (-14.5 packs) but fits the pre-period less well (root mean squared error 4.3).
</div>

## Step 4: diagnostics

```python
oes.show(r, "Step 4")
```

<div class="read" markdown="1">
**How to read it**

The two-way fixed-effects residuals of the whole panel are strongly autocorrelated and cross-sectionally dependent (Pesaran CD = 77.5), which is why a unit-by-unit counterfactual is preferred to a pooled regression. California's own pre-treatment residuals from the synthetic control are white noise (Ljung-Box p = 0.93) and normal (Jarque-Bera p = 0.91), so the counterfactual leaves no persistent component unexplained.
</div>

## Step 5: robustness

```python
oes.show(r, "Step 5")
```

<div class="read" markdown="1">
**How to read it**

The average effect stays between -7.8 and -8.7 packs with a looser prior fit (prior R-squared 0.6), a sparser prior (inclusion probability 0.25) and without Illinois, the most important donor. With the first five years dropped it grows to -12.7. The sparser prior gives the narrowest interval (-16.3 to 0.3, posterior probability of a positive effect 0.05). Every specification points to a fall in sales, but none gives a 90% interval that excludes zero over only four post-treatment years.
</div>

## Write the results

<div class="write" markdown="1">
**How to write it: results**

The Bayesian synthetic control matches California's cigarette sales closely before Proposition 99 (pre-treatment R-squared 0.99). In 1989-1992 sales were on average 7.8 packs per capita below the counterfactual (90% credible interval -20.1 to 4.7; posterior probability of a negative effect 0.88), and 9.2 packs below it in 1992. The classic synthetic control gives a larger gap of 14.5 packs. Placebo tests on 36 donor states do not single out California (p = 0.43), and the estimate is between -7.8 and -12.7 packs under other priors, without the main donor and with a shorter pre-period. Four post-treatment years are too few for a sharp conclusion; a longer post-period would be needed.
</div>

| Report | What | Where |
|---|---|---|
| Data | Pre-treatment trends | Step 1 |
| Specification | Donor pool, prior | Step 2 |
| Main result | Effect by year; donors; placebos; classic comparison | Step 3 |
| Diagnostics | Panel and pre-treatment residuals | Step 4 |
| Robustness | Priors, donors, pre-period | Step 5 |

**Validation.** The paper's institutional-quality data and the R implementation it builds on were not available here, so the OES sampler was checked in two ways. On a problem small enough to enumerate every donor subset, the sampler's inclusion probabilities matched the exact posterior to within 0.005. In 60 simulated panels with a known effect of -5, the average estimated effect was off by 0.02 on average, and the 90% intervals contained the true effect in every sample (they are conservative because they are predictive intervals).

**References.** Zorell, N. and Zwick, C. (2026), "Assessing the Impact of the EU's Recovery and Resilience Facility on Institutional Quality: A Bayesian Synthetic Control Approach," ECB Working Paper 3212. Brodersen, K. H., Gallusser, F., Koehler, J., Remy, N. and Scott, S. L. (2015), "Inferring Causal Impact Using Bayesian Structural Time-Series Models," *Annals of Applied Statistics* 9(1). Abadie, A., Diamond, A. and Hainmueller, J. (2010), "Synthetic Control Methods for Comparative Case Studies," *Journal of the American Statistical Association* 105. George, E. I. and McCulloch, R. E. (1993), "Variable Selection via Gibbs Sampling," *Journal of the American Statistical Association* 88.
