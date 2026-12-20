# Lecture 34 — Regimes and Changing Variance

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Write a two-regime model for the standard deviation of a shock and the Markov chain that drives it, and compute the long-run share of each regime.
- Explain the Hamilton–Kim filter with collapsing and why it is an approximation in general.
- Read the Monte Carlo: no bias in the policy coefficient, but standard errors that understate the spread.
- Recognise five silent mistakes: a transposed transition matrix, indistinguishable regimes, label switching, choosing the regime after seeing the data, and wrong persistence.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If the variance of the policy shock is sometimes much larger than usual, does an estimator that assumes a constant variance get the policy-rule coefficient wrong, and what does a regime-switching estimator add?\
**Model:** the small New Keynesian model of Part VII, with the standard deviation of the policy shock switching between two values according to a two-state Markov chain.\
**Software:** Python, own code (Kalman filter, regime filter, simulation). Dynare 6.0 has no regime-switching estimation for DSGE models in the setup I used, so none is run here; I did not test its Markov-switching tools.\
**Verified in this lecture:** five checks (below); seven mistakes (two loud, five silent).

</div>





<div class="remark" markdown="1">

**Story: The loud months**

“Look at this stretch,” says the supervisor, and taps the chart of the policy rate. Ayesha leans in. For years the line barely moves, and then, for a few quarters, it lurches. “Your model says every quarter’s surprise is drawn from the same distribution.”

Ayesha feels her certainty slip, and with it a small cold flare of irritation, at the chart, at herself. “Those quarters are not like the others. Someone was frightened.”

“Then what does a model that assumes calm do with fright?” The supervisor is almost smiling. “Find out. And do not tell me what you expect. Tell me what you see.”

</div>



## The idea

In Part VII the policy shock had one standard deviation. Here it has two: \(\sigma_m=0.25\) in a calm regime and \(\sigma_m=0.75\) in a turbulent one. The regime follows a Markov chain: calm stays calm with probability 0.97, turbulence stays turbulent with probability 0.90 (so it lasts ten quarters on average), and the long-run share of turbulent quarters is 23.1%. The other shocks and all the other parameters are as in Lecture 27. Nothing about the model’s structure changes; only the variance of one shock does.

*Why this is harder than it looks.* The model’s states depend on past shocks, and past shocks came from past regimes. The exact likelihood mixes over all regime paths, \(2^T\) of them. The standard remedy, due to Hamilton (1989) for observed series and extended to state-space models by Kim and Nelson (1999), is to run the Kalman filter once for each regime at each date and to *collapse* the two resulting guesses into one by weighting with the regime probabilities. That is an approximation. I implemented it myself (a one-step collapse); it is not Dynare’s.

*The experiment.* I simulate 30 samples of 300 quarters, each with its own regime path. For each I estimate \(\kappa\), \(\phi_\pi\) and the shock standard deviation(s) twice: once assuming a constant variance (one \(\sigma_m\)) and once with the regime filter and the true transition probabilities (two \(\sigma_m\)’s). The other parameters are fixed at their true values, and the transition probabilities are taken as known. This is a simplification: estimating them as well would, I expect, make the regime-switching results look worse, but I did not run it.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** One shock changes variance; the others do not. The regime is persistent but independent of the state of the economy. The transition matrix is known. No stochastic volatility with a continuous process (which needs a particle filter or a similar method; none is built here). No regime-dependent *coefficients* (a switching Taylor rule), which is a different and harder problem and which I did not run. Only 30 samples: the frequency statistics below have Monte Carlo error of the order of five to eight percentage points.

</div>



## How we know the numbers are right

1.  **Equal regimes collapse to the constant-variance filter.** If the two standard deviations are equal, the regime filter must return the ordinary Kalman log likelihood. It does, to 2e-13 (on a sample of 300 quarters).

2.  **Exact against approximate.** For a short sample of 10 quarters I enumerated all \(2^{10}\) regime paths, ran a Kalman filter on each and summed the weighted likelihoods. The collapsed filter agrees to 2e-15. That is more than I expected from an approximation. I believe it is because here the three observed series reveal the model’s states exactly (three shocks, three series, no measurement error), so the two guesses being collapsed coincide; I did not test a case with fewer series than shocks, where I would expect a gap.

3.  **Ordering of likelihoods at the truth.** Knowing the regime path should do at least as well as filtering it, which should do better than ignoring regimes. On the first sample the log likelihood is \(-587.4\) (regime known), \(-613.0\) (filtered) and \(-770.0\) (constant variance at the true calm value, which is not the best constant value, so it overstates the gap).

4.  **The simulator.** In a sample of 20,000 quarters the share of turbulent quarters is 23.8%, against 23.1% computed from the transition matrix.

5.  **The constant-variance estimate of the standard deviation.** The average over samples is 0.41; the root of the long-run average variance is 0.42. They agree as they should.

## Reading the output

|                                                | Constant variance | Markov switching |
|:-----------------------------------------------|------------------:|-----------------:|
| Mean estimate of \(\phi_\pi\) (truth 1.5)      |             1.518 |            1.506 |
| Std. dev. across samples                       |             0.108 |            0.091 |
| Mean reported standard error                   |             0.065 |            0.056 |
| Share of 95% intervals containing 1.5          |               73% |              80% |
| Mean estimate of shock std. (true 0.25 / 0.75) |              0.41 |      0.25 / 0.72 |

![Left: the true regime (grey) and the filtered probability of turbulence (blue) in one sample. Right: estimates of \(\phi_\pi\) across 30 samples under the two methods.](../figs/ch34_ms_fig.png)

**The answer to Lecture 33’s question: no bias that I can detect.** The average constant-variance estimate of \(\phi_\pi\) is 1.518 and the regime-switching one is 1.506, against a truth of 1.5. The Monte Carlo standard error of an average is about 0.020, so neither differs from the truth by more than that. Of \(\kappa\) the averages are 0.170 and 0.169 (truth 0.17).

**What changes is the uncertainty.** The estimates spread more under constant variance (standard deviation 0.108) than under regime switching (0.091), and the standard errors that the constant-variance estimator reports (0.065 on average) understate the actual spread. The nominal 95% intervals contain the truth in 73% of the samples. The regime-switching intervals do better but not well (80%, with 0.056 average reported standard error against a spread of 0.091). I do not know how much of that last shortfall is the small number of samples, how much the use of numerical second derivatives of an approximate likelihood, and how much 300 quarters being short. I only report the gap.

**The regimes are found.** With the true parameters, the filter’s probability of turbulence averages 0.76 in the 56 turbulent quarters and 0.09 in the calm ones; classifying by probability above one half gets 93% of quarters right, 84% of the turbulent ones. The regime-switching estimates of the two standard deviations average 0.25 and 0.72 (truth 0.25 and 0.75). The constant-variance estimate sits between them, at 0.41, which describes neither regime.

**Fit.** The regime filter raises the maximised log likelihood by 47.0 on average, at the price of one extra parameter.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“In 30 simulated samples of 300 quarters, in which the standard deviation of the policy shock switched between 0.25 and 0.75 with a persistent Markov chain, the estimate of the policy-rule coefficient averaged 1.518 under a constant-variance likelihood and 1.506 under a regime-switching likelihood (truth 1.5), so I find no evidence of bias. The constant-variance estimator’s reported standard error (0.065) understated the sampling spread (0.108), and its nominal 95% intervals covered the truth in 73% of samples. The regime-switching intervals covered in 80%. These results are for one shock, a known transition matrix and simulated data.”*

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

A transition matrix whose rows do not sum to one:

```text
ValueError: transition matrix rows must sum to one: row sums are [1.  0.9]
```

Regime-dependent shock matrices of different sizes, which stops the filter:

```text
LinAlgError: Singular matrix
```

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Five mistakes that return an answer**

Changes are to the log likelihood of the first sample at the true parameters (\(-613.0\)).

**1. A transposed transition matrix.** Rows of the matrix are “from”, columns “to”. Using the transpose, renormalised so that its rows sum to one, the log likelihood changes by \(-11.8\). There is no error message.

**2. Regimes that are not distinguished.** With equal standard deviations the filtered probability of turbulence stays at its prior; it ranges only from 0.23 to 0.23. Any “estimate” of the transition matrix from such a fit is not informed by the data.

**3. Labels.** Swapping which regime is called “calm” together with the transition matrix gives the same likelihood to 1e-13. The likelihood does not know which regime is high, so an estimator has to impose an ordering, and I did in the Monte Carlo (turbulent standard deviation above calm). Without it, averages across samples mix the two labellings.

**4. Picking the regime after looking at the data.** Using, at each date, the regime whose filtered probability exceeds one half (which was computed after seeing that date’s data) in place of the mixture gives a log likelihood that is \(+26.9\) higher. This is not a better fit; it is a likelihood that has seen the answer, and it would favour the regime-switching model in any comparison.

**5. Wrong persistence.** With a turbulent regime that lasts two quarters instead of ten (transition probability 0.5), the log likelihood falls by \(-12.1\). This is what a likelihood comparison could detect; the estimates of \(\phi_\pi\) I did not check under it.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Why is the regime-switching interval not at 95%?”* I do not know. Candidate explanations are in the text; I did not separate them.

2.  *“Is this stochastic volatility?”* No. It has two discrete levels. Continuous stochastic volatility needs a nonlinear filter that I did not build.

3.  *“Does the Taylor rule also change across regimes?”* Not here. If it did, a constant-coefficient estimator would, I expect, be biased, but that is a conjecture and not a result of this lecture.

4.  *“Would this work on real data?”* I did not use any. The regimes would have to be identified from the series themselves, and the transition probabilities estimated.

</div>





<div class="remark" markdown="1">

**Story: The storm and the clear sky**

Ayesha spreads the two histograms on the table and feels, to her surprise, relief: the policy coefficient did not move. Then she looks at the intervals and her relief curdles. “The estimate is right, and the error bar is a lie,” she says.

“Which of the two do you worry about more?” asks the supervisor.

“The error bar. Nobody checks it, and the ministry reads it.” She is a little angry now, with the model, with herself for trusting a number’s decimals. “I will say so, plainly.”

The supervisor nods. There is warmth in it. “That is the sentence that gets a paper trusted.”

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 33 prediction.** No: the policy coefficient was not biased, but the reported uncertainty was too small. **Predict:** Lecture 35 solves a model with a neural network instead of a perturbation. If the network is trained on a model for which the exact answer is known, how large an error would you accept before you called the solution wrong, and would you notice the error in a policy function or only in an impulse response?

</div>

## Problem set
1. Calm stays calm with probability 0.97 and turbulence stays turbulent with probability 0.90. Compute the long-run share of turbulent quarters and the expected length of turbulence.
2. The constant-variance estimate of the shock standard deviation is 0.41 while the true values are 0.25 and 0.75. Show that 0.41 is close to the root of the long-run average variance.
3. In the Monte Carlo the mean estimate of \(\phi_\pi\) is 1.518 (constant variance) and 1.506 (regime switching), with a Monte Carlo standard error of about 0.020. Is either biased? What does change?
4. A likelihood computed with the regime chosen after seeing the data is higher by 26.9. Why is this not a better fit?
5. Run Lab 34.1 and report the checks.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The long-run share follows from detailed balance. With \(p_{CT}=0.03\) and \(p_{TC}=0.10\), \(\pi_T=0.03/(0.03+0.10)=0.231\), that is 23.1%. Turbulence lasts \(1/(1-0.90)=10\) quarters on average.

**2.** The long-run average variance is \(0.769\times0.25^2+0.231\times0.75^2=0.0481+0.1299=0.178\), whose square root is 0.42, close to the estimated 0.41. The constant-variance estimate describes neither regime.

**3.** The differences from the truth (0.018 and 0.006) are within one Monte Carlo standard error (0.020), so no bias is detected in either. What changes is the uncertainty: the standard deviation across samples is 0.108 (constant) against 0.091 (switching), and the constant-variance estimator's reported standard error (0.065) understates its actual spread; its 95% intervals cover the truth in 73% of samples, and the regime-switching intervals in 80%.

**4.** The filtered probability at date \(t\) uses date \(t\)'s data. Choosing the regime by it and then evaluating the density of the same data lets the likelihood see the answer. It would favour the regime-switching model in any comparison. The correct likelihood weights the regimes by their probabilities.

**5.** Lab 34.1 prints (for its own simulated sample, seed 100): equal regimes agree with the Kalman likelihood to four decimals (\(-669.7500\) both); regime known \(-513.7\) > filtered \(-532.9\) > constant variance \(-669.7\); the transposed matrix changes the likelihood by \(-15.0\); a two-quarter turbulence by \(-3.4\). The lecture's numbers (\(-613.0\), \(-11.8\), \(-12.1\)) are for its first sample (a different draw), so only the ordering and the pattern, not the values, should be compared. In this sample only 15.0% of quarters are turbulent, against 23.1% in the long run; that is sampling variation in one draw of 300 quarters.
</details>

## Computational lab

### Lab 34.1 — A regime filter and five ways to break it

*Data:* simulated by `ms.py`. *Software:* Python with numpy. Files `est.py`, `ms.py`, `lab34_regimes.py`.

1. Read `loglik_ms`: it runs the Kalman step once per regime, weights by the regime probabilities and collapses.
2. Run the lab.
3. Swap the labels of the two regimes together with the transition matrix and confirm the likelihood does not change.

*Starter*

```python
import numpy as np, est, ms
p = dict(est.TRUE); Z = est.Zmat(["pi", "x", "i"])
P, Qs = ms.mats_reg(p, ms.SIG); Y, S = ms.simulate(p, 300, 100)
# TODO: log-likelihood with the regime known, filtered, and ignored; then the effect of a transposed matrix
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
long-run share of turbulent quarters from the transition matrix: 23.1%; in this sample: 15.0%
equal regimes: regime filter -669.7500, Kalman -669.7500
log-likelihood: regime known -513.7 | filtered -532.9 | constant variance -669.7
filtered probability of turbulence: 0.55 in turbulent quarters, 0.06 in calm ones; 91% classified correctly
transposed matrix: change -15.0
turbulence lasting two quarters (stay prob 0.5): change -3.4
```

The 30-sample Monte Carlo of the lecture (`mc34.py`, a long optimisation, not run here) was not rerun; its table is quoted from the lecture. Dynare has no regime-switching estimation for DSGE models in the setup the book used.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 34, *Regimes and Changing Variance*, in *From Decision to Dynamics* (PDF, page 207)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=207) · [Part VIII, Beyond the Basic Model](../../../dsge-book/index.html#part-VIII)

**Lab files:** [`lab34_regimes.py`](../code/labs/lab34_regimes.py) · [`ms.py`](../code/labs/ms.py) · [`est.py`](../code/labs/est.py)

**Run scripts:** [`an_ch34.py`](../code/scripts/an_ch34.py)

**Try it in OES:** [Markov-switching autoregression (Hamilton)](../../../oes/index.html#ms_ar) · [Markov-switching regression](../../../oes/index.html#ms_reg) · [Stochastic-volatility VAR (SV-VAR)](../../../oes/index.html#svvar)

</div>

## Further reading
- Hamilton, J. (1989), "A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle," *Econometrica*.
- Kim, C.-J. and C. Nelson (1999), *State-Space Models with Regime Switching*, MIT Press.
- Sims, C. and T. Zha (2006), "Were There Regime Switches in U.S. Monetary Policy?" *American Economic Review*.
- Justiniano, A. and G. Primiceri (2008), "The Time-Varying Volatility of Macroeconomic Fluctuations," *American Economic Review*.
