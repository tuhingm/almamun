# Lecture 28 — Bayesian Estimation

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Write the posterior kernel and explain why a sampler needs only the kernel, not the normalising constant.
- Read prior and posterior side by side and judge how much the data moved each parameter.
- Run a random-walk Metropolis sampler, tune its step to an acceptance rate near 25%, and use \(\hat R\) and the effective sample size to decide whether the chains can be used.
- Recognise four silent mistakes in Bayesian estimation, including a tight wrong prior that drags other parameters.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** Given the likelihood of Lecture 27 and what we believed before seeing the data, what do we believe afterwards, and how do we know the computer’s answer is the right one?\
**Model and data:** those of Lectures 26–27 (simulated from a known model, 200 quarters, one seed).\
**Software:** Python (own random-walk Metropolis sampler); Dynare 6.0 for the posterior kernel, the mode and the prior error messages.\
**Verified in this lecture:** kernel and mode against Dynare; convergence of four chains; coverage of the truth; four mistakes that run silently.

</div>





<div class="remark" markdown="1">

**Story: The prior is written down first**

“Before you look at the data,” says the supervisor, “write what you believe about each of the nine numbers. A range, not a point.”

Ayesha hesitates, then writes, with a little nervous pride: inflation response around 1.5, give or take a quarter; the slope of the Phillips curve around 0.2, with a wide shoulder. “And the data may overrule me?” she asks, half afraid.

“That is the arrangement. The more the data say, the less your prior matters. Where they say little, your prior is most of the answer, so make sure you could defend it.”

</div>



## The idea and the equations

Bayes’ rule says the posterior is proportional to the likelihood times the prior, \(p(\theta\mid d)\propto p(d\mid\theta)\,p(\theta)\). I call the logarithm of the right-hand side the *posterior kernel*. It is not a probability, because it is not normalised, but it is all a sampler needs.

The sampler is random-walk Metropolis–Hastings. From the current draw \(\theta\) propose \(\theta^\ast=\theta+\) a random step, and accept with probability \(\min\{1,\exp(\text{kernel}(\theta^\ast)-\text{kernel}(\theta))\}\); otherwise repeat \(\theta\). I propose steps in the logarithm of the parameters, with a covariance equal to the inverse Hessian at the mode, scaled by \(2.38^2/9\) and a tuning factor. Priors (Table in the calibration box below): \(\kappa\sim\Gamma(0.2,0.1)\), \(\phi_\pi\sim N(1.5,0.25)\), \(\phi_x\sim\Gamma(0.2,0.15)\), the three persistences beta, the three standard deviations gamma. These are illustrative: they are not estimated from anything.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** The prior on \(\phi_x\) is centred at 0.2 and the true value is 0.125; I chose this on purpose, so that the prior is not exactly right. The prior on \(\phi_\pi\) is centred on the truth, which flatters the estimate. A real prior is never centred on an unknown truth.

</div>



## How we know the draws are right

1.  **The kernel against Dynare 6.0.** At my posterior mode the log kernel is \(-343.6247\). Dynare’s `estimation(mode_compute=0, mh_replic=0)` evaluated at the same point reports \(-343.6247\).

2.  **The mode against Dynare’s own optimizer.** Starting Dynare’s `mode_compute=4` from the true values, it converges to my mode; the largest difference over the nine parameters is 2e-05. Two different optimizers and two different codes reaching the same point is evidence that the kernel has no coding error *and* that the mode is not a local accident.

3.  **Convergence of the chain.** Four chains of 9000 retained draws each after 3000 discarded, acceptance 26%, 157 seconds in all. The largest \(\hat R\) is 1.003 and the smallest effective sample size is 898, for `phix`.

4.  **Does the posterior contain the truth?** The 90% intervals contain the true value in 9 of 9 parameters. With one dataset this is a consistency check, not a calibration test: nine hits in nine is better than I would expect on average.

5.  **Laplace approximation, for later.** Dynare reports a Laplace log marginal data density of \(-366.720\). Lecture 30 compares it with mine.

| Parameter |  True | Prior mean |   MLE | Post. mode | Post. mean | 90% interval     | Contains truth | \(\hat R\) |  ESS |
|:----------|------:|-----------:|------:|-----------:|-----------:|:-----------------|---------------:|-----------:|-----:|
| kappa     |  0.17 |      0.200 | 0.186 |      0.190 |      0.192 | 

\[0.149, 0.238\]

 |            yes |      1.001 | 1077 |
| phipi     |   1.5 |      1.500 | 1.335 |      1.425 |      1.434 | 

\[1.163, 1.721\]

 |            yes |      1.001 | 1275 |
| phix      | 0.125 |      0.200 | 0.283 |      0.230 |      0.213 | 

\[0.088, 0.354\]

 |            yes |      1.001 |  898 |
| rhoi      |   0.7 |      0.600 | 0.699 |      0.698 |      0.692 | 

\[0.645, 0.739\]

 |            yes |      1.003 | 1173 |
| rhor      |   0.8 |      0.700 | 0.756 |      0.759 |      0.752 | 

\[0.687, 0.817\]

 |            yes |      1.001 | 1206 |
| rhou      |   0.5 |      0.500 | 0.488 |      0.490 |      0.487 | 

\[0.386, 0.588\]

 |            yes |      1.001 | 1155 |
| sigr      |   0.4 |      0.300 | 0.483 |      0.473 |      0.479 | 

\[0.397, 0.567\]

 |            yes |      1.000 | 1251 |
| sigu      |   0.2 |      0.300 | 0.210 |      0.213 |      0.218 | 

\[0.183, 0.255\]

 |            yes |      1.001 | 1163 |
| sigm      |  0.25 |      0.300 | 0.270 |      0.267 |      0.269 | 

\[0.245, 0.295\]

 |            yes |      1.000 | 1231 |

![Prior, posterior from the four chains, and true value for each parameter (simulated data).](../figs/ch28_by_post.png)

## Reading the output

For \(\kappa\) and the three standard deviations the posterior mean, the mode and the maximum likelihood estimate agree to two decimals: the data dominate the prior. For \(\phi_x\) they do not: the prior mean is 0.2, the maximum likelihood estimate 0.283, the posterior mean 0.213 and the truth 0.125. The posterior standard deviation is 0.080 against a prior standard deviation of 0.150: the data narrowed the belief by roughly a half, no more. This matches Lecture 26, where the weakest direction was \(\phi_x/\phi_\pi\). The posterior is, for this parameter, partly the prior.

The log-likelihood at the true parameters is \(-354.09\), at the mode \(-349.86\) and at the maximum likelihood estimate \(-349.65\). The data fit the estimates better than they fit the truth, as they must in any single sample.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“Priors are stated in Table X and are illustrative. We draw from the posterior with four chains of random-walk Metropolis–Hastings, with acceptance near 25%, \(\hat R<1.01\) and effective sample sizes above 800 for every parameter. Our posterior kernel and mode agree with Dynare 6.0 to four decimals and to 2e-05 respectively. For the output-gap coefficient the posterior is only partly informed by the data; see the comparison with the prior.”*

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

Priors that are impossible are refused before anything runs:

```text
ERRMSG: Beta prior (for rhoi). Given the declared prior expectation, prior lower and upper bounds, the prior std. has to be smaller than 0.489898.
```

The first is a beta prior whose standard deviation exceeds what a beta with that mean can have; the second a gamma with a negative mean (from a sign typo).

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Four mistakes in the sampler or the prior that return a table**

**1. Steps too small.** Scaling the proposal down gives an acceptance rate of 91%, which looks wonderful. \(\hat R\) is 2.12, the effective sample size 26 and the \(\phi_\pi\) mean 1.25, against 1.434 from the good run. The chain has barely moved.

**2. Steps too large.** Acceptance of 0.5%, \(\hat R\) 1.22, effective sample size 44, \(\phi_\pi\) mean 1.46. The mean happens to look fine; the diagnostics say not to trust it.

**3. One short chain, no burn-in.** The first 300 draws of one chain give a \(\phi_\pi\) mean of 1.489, compared with 1.434. A single chain gives no \(\hat R\) at all.

**4. A tight, wrong prior.** A prior on \(\kappa\) of \(\Gamma(0.6,0.05)\) moves the posterior mode to \(\kappa=\)0.385, \(\phi_x=\)0.060 and \(\phi_\pi=\)1.859: the tight prior drags the parameters it does not mention, because the likelihood trades them off (Lecture 26). I report modes here, not full posteriors.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“How sensitive is this to the prior?”* For \(\phi_x\), visibly; for the others, not at the precision shown. Silent error 4 is the extreme case. I ran one alternative prior, not a full sensitivity analysis.

2.  *“Is one seed enough?”* No. Everything here is one simulated dataset. A repeated-sample study would give the frequency with which 90% intervals cover; I did not run it.

3.  *“Why not Dynare’s own sampler?”* I used Dynare for the kernel and the mode and my own sampler for the draws; I did not compare draws with Dynare’s Metropolis.

</div>





<div class="remark" markdown="1">

**Story: What the data said**

Ayesha puts the figure on the supervisor’s desk: nine panels, a dashed line for the prior and a solid one for the posterior. Eight of them have moved away from the prior and gathered round a value. The ninth has moved a little, and she feels a pang of disappointment.

“That is the output-gap coefficient,” he says, kindly. “Say so, and say it first.”

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 27 prediction.** For \(\phi_x\) the posterior mean (0.213) lies between the prior mean (0.2) and the maximum likelihood estimate (0.283), as does the \(\phi_\pi\) mean (1.434) between 1.335 and 1.5. Neither is close to the truth for \(\phi_x\). **Predict:** Lecture 29 adds habit and indexation to the model. Will the extra parameters be better identified or worse?

</div>

## Problem set
1. At the posterior mode the log kernel is \(-343.6247\), and Dynare gives \(-343.6247\). Why is agreement of the kernel at one point a useful test of the code?
2. For \(\phi_x\) the prior mean is 0.2 and the standard deviation 0.15; the posterior standard deviation is 0.080. By what factor did the data narrow the belief, and what does the lecture conclude about \(\phi_x\)?
3. The 90% posterior intervals contain the truth for 9 of 9 parameters. Explain why this is a consistency check and not a calibration test.
4. A prior on \(\kappa\) of \(\Gamma(0.6,0.05)\) moves the mode to \(\kappa=0.385\), \(\phi_x=0.060\), \(\phi_\pi=1.859\). Explain why parameters not mentioned in the prior move.
5. Run Lab 28.1. Report the acceptance rate and \(\hat R\) at each step size, and decide whether the posterior from the short chains in the lab should be used.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The kernel is the log likelihood plus the log prior. If both programs return the same number at the same point, the solution, the filter and the prior are all coded the same way. It does not test the sampler, which needs its own diagnostics.

**2.** The belief narrowed from 0.150 to 0.080, a factor of about 1.9, less than half of the original uncertainty. For \(\phi_x\) the data narrowed the belief by roughly a half and no more, so the posterior is partly the prior; this matches the weak direction of Lecture 26.

**3.** One dataset and nine intervals cannot test calibration, which is a statement about the frequency of coverage across many datasets. Nine hits in nine is consistent with a working posterior but a good deal better than 90% intervals promise on average (about 8.1 expected), so it is a sanity check.

**4.** The likelihood trades parameters off: a higher \(\kappa\) can be partly offset by a lower \(\phi_x\) and a higher \(\phi_\pi\) (the weak direction of Lecture 26), so a tight prior on \(\kappa\) pulls those parameters even though the prior says nothing about them. The lecture reports modes, not full posteriors, for this experiment.

**5.** In the run reported below, a step of 0.02 times the scale gives 81% acceptance and \(\hat R\) up to 1.66; a step of 0.10 gives 26% acceptance and \(\hat R\) up to 1.25 with a smallest effective sample size of 27; the lab's four chains of 3,000 draws (2,000 after burn-in) are too short. The sampler is tuned to about 25% but not converged, so this lab's intervals should not be used for inference. The book's longer runs reach \(\hat R\le1.003\) and effective sample sizes above 898. The diagnostics are doing their job: a tuned acceptance rate is not convergence.
</details>

## Computational lab

### Lab 28.1 — Random-walk Metropolis, tuned and diagnosed

*Data:* simulated (`code/data/est_data.csv`). *Software:* Python with numpy and scipy; about 2.5 minutes on one core. Files `est.py`, `lab28_mcmc.py`.

1. Read `lab28_mcmc.py`: the posterior kernel, the proposal, \(\hat R\) and the effective sample size.
2. Run it and read the three step sizes.
3. Increase the number of draws until \(\hat R<1.01\) for every parameter. Report how many it took.

*Starter*

```python
import numpy as np, est
# TODO: random-walk Metropolis from several dispersed starts; acceptance by step size;
# R-hat across chains and effective sample size by autocorrelation
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab28_mcmc.py`* is in `code/labs/`. It takes about 2.5 minutes. Output from the run used for this page:

```text
posterior mode: [0.192 1.417 0.233 0.695 0.756 0.486 0.475 0.215 0.269]
proposal scale 0.02: acceptance  81%, max R-hat 1.660, min ESS    15
proposal scale 0.10: acceptance  26%, max R-hat 1.254, min ESS    27
param      true post mean   post sd       90% interval    R-hat
kappa     0.170     0.184     0.025   [ 0.144,  0.228]    1.055
phipi     1.500     1.368     0.199   [ 1.126,  1.780]    1.165
phix      0.125     0.296     0.058   [ 0.194,  0.384]    1.087
rhoi      0.700     0.703     0.030   [ 0.655,  0.755]    1.254
rhor      0.800     0.765     0.039   [ 0.697,  0.824]    1.146
rhou      0.500     0.478     0.052   [ 0.393,  0.560]    1.047
sigr      0.400     0.475     0.043   [ 0.403,  0.545]    1.064
sigu      0.200     0.215     0.019   [ 0.184,  0.245]    1.017
sigm      0.250     0.273     0.015   [ 0.250,  0.300]    1.011
```

The step of 0.10 gives an acceptance near 25%, but \(\hat R\) is above 1.01 for most parameters and the smallest effective sample size is 27: the chains are too short, and the intervals above are not trustworthy. This is the lesson: tuning the acceptance rate is not convergence. The lab's priors and chains are its own and differ from the book's Dynare run, so its numbers differ from the lecture's table.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 28, *Bayesian Estimation*, in *From Decision to Dynamics* (PDF, page 179)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=179) · [Part VII, Estimating the Model](../../../dsge-book/index.html#part-VII)

**Lab files:** [`lab28_mcmc.py`](../code/labs/lab28_mcmc.py) · [`est.py`](../code/labs/est.py)

**Run scripts:** [`an_ch28.py`](../code/scripts/an_ch28.py) · [`run_ch28a.m`](../code/scripts/run_ch28a.m) · [`run_ch28b.m`](../code/scripts/run_ch28b.m)

**DSGE Guide:** [Bayesian Estimation of a New Keynesian Model](../../../dsge-guide/estimation.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=m-as">Bayesian estimation: small New Keynesian model</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../statistics/lectures/06-bayesian-inference.html">Statistics, Lecture 6: Bayesian Inference, Conjugacy, and Posterior Computation</a> · <a href="../../advanced-macroeconomics/lectures/11-dsge-estimation.html">Advanced Macroeconomics, Lecture 11: DSGE Estimation: Likelihood, Bayesian Inference, and Model Evaluation</a> · <a href="../../monetary-economics/lectures/13-bayesian-estimation.html">Monetary Economics, Lecture 13: Bayesian Estimation of Monetary DSGE Models</a></p></div>

<!--/course-links-->

## Further reading
- An, S. and F. Schorfheide (2007), "Bayesian Analysis of DSGE Models," *Econometric Reviews*.
- Herbst, E. and F. Schorfheide (2015), *Bayesian Estimation of DSGE Models*, Princeton University Press.
- Roberts, G., A. Gelman and W. Gilks (1997), "Weak Convergence and Optimal Scaling of Random Walk Metropolis Algorithms," *Annals of Applied Probability*.
- Gelman, A. and D. Rubin (1992), "Inference from Iterative Simulation Using Multiple Sequences," *Statistical Science*.
