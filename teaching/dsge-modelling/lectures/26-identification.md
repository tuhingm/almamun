# Lecture 26 — Identification

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- State what it means for a DSGE parameter to be identified, and distinguish the rank condition from the strength of identification.
- Compute the Jacobian of the autocovariances of the observables with respect to the log-parameters and read its singular values and condition number.
- Read standard errors from the observed information and profile log-likelihoods, and say when a symmetric interval misleads.
- Explain why the output-gap coefficient in the policy rule is weakly identified and what that implies for a question that depends on it.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** Before estimating a DSGE model, which parameters can the data determine, and how sharply?\
**Model:** a small New Keynesian model with interest smoothing and three shocks (below), used for all of Part VII; **data are simulated** from it with known parameters (200 quarters, one seed, drawn after a burn-in).\
**Software:** Python (`est.py`: own solution and own Kalman filter); Dynare 6.0 for the checks and the error messages.\
**Verified in this lecture:** the own likelihood equals Dynare’s; the singular values of the moment Jacobian; the information matrix at two sample sizes; profile likelihoods.

</div>





<div class="remark" markdown="1">

**Story: A map with no names**

The ministry has sent Ayesha a table of numbers, forty years of three series, and one instruction: “estimate the model.” She is about to start when the supervisor asks her a question she cannot answer. “If I change the coefficient on the output gap, does anything in your table change?” She hesitates; she does not like being caught out.

“A little,” she says.

“A little is a matter of how many quarters you have,” he says. “Build the economy yourself, so you know the answer, and ask the data to find it.”

</div>



## Meet the model and the data

Variables are in percent. Inflation \(\pi_t\), the output gap \(x_t\) and the policy rate \(i_t\) obey 

\[\begin{aligned}
\pi_t&=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t+u_t, &
x_t&=\mathbb{E}_tx_{t+1}-(i_t-\mathbb{E}_t\pi_{t+1}-r^n_t),\\
i_t&=\rho_ii_{t-1}+(1-\rho_i)(\phi_\pi\pi_t+\phi_xx_t)+\varepsilon^m_t, &
r^n_t&=\rho_rr^n_{t-1}+\varepsilon^r_t,\quad u_t=\rho_uu_{t-1}+\varepsilon^u_t .
\end{aligned}\]

 Read the first line as the Phillips curve with a cost-push term and the second as the household’s Euler equation. Three shocks, three observed series. The discount factor is fixed at 0.99.

|                      |      |                      |      |                      |       |
|:---------------------|:-----|:---------------------|:-----|:---------------------|:------|
| \(\kappa\)           | 0.17 | \(\phi_\pi\)         | 1.5  | \(\phi_x\)           | 0.125 |
| \(\rho_i\)           | 0.7  | \(\rho_r\)           | 0.8  | \(\rho_u\)           | 0.5   |
| sd \(\varepsilon^r\) | 0.40 | sd \(\varepsilon^u\) | 0.20 | sd \(\varepsilon^m\) | 0.25  |

*Illustrative: true values used to generate the data, not estimates from any economy.* The files are `dynare/est_nk.mod` (Dynare) and `scripts/est.py` (my solution by generalised eigenvalues, from the independent solver of earlier parts).



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** All of Part VII estimates a model on data that it generated itself. That is the best case: the model is correct, the observation equation has no error, and the gap is observed, which it never is in real data. Results show what can go wrong even so. Everything is for one dataset (one seed); a different seed would give different estimates.

</div>



## How we know the likelihood is right

At the true parameters my Kalman likelihood of the 200 observations is \(-354.0935\). Dynare 6.0, with uniform priors on each parameter, reports an initial log posterior of \(-358.3932\); the uniform priors add \(-\sum\log(\text{width})=-4.2996\), so the posterior minus the prior is \(-354.0936\) to four decimals. The two codes agree. (I could not use Dynare’s `evaluate_likelihood`: the 6.0 preprocessor rejected its options in this Octave setup.)

## Moment Jacobian and information

A necessary condition for identification is that the moments the data carry change in independent directions when the parameters change. I stack the autocovariance matrices of the observables for lags 0 to 8 and differentiate with respect to the logarithms of the nine parameters.

| Observables                     | Rank (of 9 parameters) | Smallest singular value | Condition number |
|:--------------------------------|-----------------------:|------------------------:|-----------------:|
| \(\pi,x,i\)                     |                      9 |                  0.0386 |               62 |
| \(\pi,i\)                       |                      9 |                  0.0109 |              236 |
| \(\pi,x,i\) with \(\beta\) free |               10 of 10 |                  0.0296 |               86 |



<div class="remark" markdown="1">

**Read this first**

**Everything is identified in principle; some parameters barely.** With \(\pi,x,i\) observed the Jacobian has full rank (9 of 9) and a condition number of 62. With the gap unobserved the rank is still 9, but the condition number is 236: nominally identified, much worse in strength. The weakest direction is made mostly of phix (weight 0.80) and phipi (weight 0.56). Freeing \(\beta\) as well does not break the rank (condition number 86); I did not investigate why \(\beta\) is separately identified here, in a model where it multiplies only expected inflation.

</div>



| Parameter | True value | Std. error, \(T=200\) (% of value) | Std. error, \(T=5000\) (% of value) |
|:----------|-----------:|-----------------------------------:|------------------------------------:|
| kappa     |       0.17 |                                17% |                                  3% |
| phipi     |        1.5 |                                15% |                                  3% |
| phix      |      0.125 |                                58% |                                 15% |
| rhoi      |        0.7 |                                 4% |                                  1% |
| rhor      |        0.8 |                                 5% |                                  1% |
| rhou      |        0.5 |                                13% |                                  3% |
| sigr      |        0.4 |                                12% |                                  2% |
| sigu      |        0.2 |                                10% |                                  2% |
| sigm      |       0.25 |                                 6% |                                  1% |

*Standard errors from the inverse of the observed information (Hessian of the log-likelihood in logarithms) at the true values, as a percentage of the value.*

![Profile log-likelihoods (others re-optimized) for \(\kappa\) and \(\phi_\pi\) with 200 and 2000 simulated quarters. Dotted: true value; grey: the usual 95% threshold (\(-1.92\)).](../figs/ch26_id_prof.png)



<div class="remark" markdown="1">

**Read this first**

**The coefficient on the gap is weakly identified.** With 200 quarters the standard error of \(\phi_x\) is 58% of its value (and 15% with 5000); that of \(\phi_\pi\) is 15% and of \(\kappa\) 17%. The smallest eigenvalue of the information matrix is 2.8 at \(T=200\) and 41.2 at \(T=5000\).

**The profile is the more honest picture.** At 200 quarters the profile log-likelihood of \(\phi_\pi\) falls by only \(-0.5\) at \(\phi_\pi=1.1\), close to the lower limit for a unique solution: the data do not rule that value out. For \(\kappa\) it falls by \(-20.2\) at 0.04 and \(-50.2\) at 0.70. With 2000 quarters the drops are \(-26.8\) and \(-163.7\). I computed profiles on a coarse grid with a Nelder–Mead optimizer; they are not exact to the last digit.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We check identification by the rank and conditioning of the Jacobian of the autocovariances of the observables (lags 0–8) with respect to the log-parameters, and by the curvature and profile of the likelihood on simulated data from the model at known parameters. All nine parameters are identified in principle; the coefficient on the output gap in the policy rule is weakly identified (standard error 58% of its value with 200 observations).”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A misspelt parameter in `estimated_params`:**

```text
ERROR: v_brk_1.mod: line 21, cols 3-40: Unknown symbol: kapa.
ERRMSG: Dynare: preprocessing failed
```

**2. A prior whose bounds are reversed** (the starting value then lies outside them):

```text
ERRMSG: Initial value(s) of rhoi are outside parameter bounds. Potentially, you should set prior_trunc=0. If you used the mode_file-option, check whether your mode-file is consistent with the priors.
```

**3. An observed variable that does not exist:**

```text
ERROR: v_brk_3.mod: line 18, cols 8-15: Unknown symbol: z.
ERRMSG: Dynare: preprocessing failed
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and look reasonable**

**Silent error 1: reading “full rank” as “identified well.”** The rank is 9 of 9 and the estimation would run, yet the gap coefficient has a standard error of 58% of its value. A rank condition says nothing about how many observations are needed.

**Silent error 2: the Hessian standard error.** It describes the curvature at the true point. At 200 quarters the profile for \(\phi_\pi\) is flat on the side of low values, so a symmetric interval around 1.5 misleads.

**Silent error 3: unobserved gap.** Dropping the gap from the observables raises the condition number from 62 to 236; Dynare will estimate without complaint.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Is the weak identification of \(\phi_x\) a property of the model or of the seed?”* The Hessian is evaluated at the truth with one simulated sample; the Jacobian does not depend on the sample and shows the same weak direction.

2.  *“Does the prior help?”* Lecture 28.

3.  *“What if the model is wrong?”* Lectures 30 and 32.

</div>





<div class="remark" markdown="1">

**Story: What the data can say**

Ayesha hands the supervisor two plots. In one, the likelihood falls off a cliff on either side of the true value of the Phillips-curve slope. In the other, for the response to the gap, it is a plain.

“So the ministry’s question depends on a parameter you cannot find,” he says.

“Not on the one with the cliff,” she says, relieved to have something to hold. “I should check which one the question depends on.” She writes that down.

</div>





<div class="remark" markdown="1">

**Level up**

Everything above relied on one function: the likelihood, computed by the Kalman filter. Lecture 27 opens it up. **Predict:** if the model had two shocks and you tried to observe three series, what would the likelihood be?

</div>

## Problem set
1. In the table of this lecture, the Jacobian has rank 9 of 9 for \(\pi,x,i\) and for \(\pi,i\). Explain why the second case is still much worse, using the condition numbers 62 and 236.
2. The standard error of \(\phi_x\) is 58% of its value at \(T=200\) and 15% at \(T=5000\). Check the ratio against the rule that standard errors fall like \(1/\sqrt{T}\), and say what the answer suggests about how much data a reliable \(\phi_x\) needs.
3. The profile log-likelihood of \(\phi_\pi\) at 200 quarters falls by only 0.5 at \(\phi_\pi=1.1\). Using the 95% threshold of 1.92, say whether 1.1 is rejected and why a symmetric interval \(1.5\pm1.96\times 0.15\times1.5\) misleads.
4. Why can a parameter be identified in principle and still be useless for a policy question? Give the example of this lecture.
5. Run Lab 26.1 and confirm the three rows of the Jacobian table. Then drop \(\pi\) as well (observe only \(i\)) and report what happens to the rank.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The rank counts directions in which the moments change; the condition number (largest over smallest singular value) says how unequal the strengths of those directions are. Dropping the gap leaves the rank unchanged but moves the smallest singular value from 0.0386 to 0.0109, so the weakest direction is about 3.5 times weaker (condition number 236 against 62). Nominal identification can hide a direction that needs far more data.

**2.** The ratio of sample sizes is 25, so \(1/\sqrt{T}\) predicts a fall by a factor of 5. The table shows 58/15 = 3.9, a smaller fall, which is what one expects when the information matrix is not yet in its asymptotic regime for a weakly identified parameter. Even at 5,000 quarters the standard error of \(\phi_x\) is 15% of its value, against 3% for \(\kappa\) and \(\phi_\pi\): a reliable \(\phi_x\) needs far more data than any central bank has.

**3.** A drop of 0.5 is smaller than 1.92, so 1.1 is not rejected: the data cannot tell 1.1 from 1.5. The symmetric interval is \(1.5\pm0.44\), that is 1.06 to 1.94. It happens to cover 1.1 here, but the profile is flat on the low side and steep on the high side, so the true confidence region is asymmetric and the Hessian interval is a poor description of it. The lower edge is also close to the boundary of indeterminacy (\(\phi_\pi=1\) in this model).

**4.** Rank is a property of the map from parameters to moments; usefulness depends on whether the question needs the weak direction. If the question depends on \(\phi_x\), as a rule comparison would, a parameter that is identified in principle but has a standard error of 58% of its value gives an answer the data barely support. The lecture's advice is to check which parameters the question depends on.

**5.** Lab 26.1 prints rank 9 of 9 for \(\pi,x,i\) (smallest singular value 0.0386, condition number 62), 9 of 9 for \(\pi,i\) (0.0109, 236) and 10 of 10 with \(\beta\) free (0.0296, 86). With only \(i\) observed, nine parameters cannot all be identified from a single series' autocovariances in general; running the lab with the observable list `["i"]` shows the rank directly. Report what you find rather than assuming.
</details>

## Computational lab

### Lab 26.1 — Rank, conditioning and standard errors

*Data:* simulated (200 quarters, one seed). *Software:* Python with numpy and scipy. Files `est.py`, `lab26_ident.py`.

1. Read `est.py`: the model solution by generalised eigenvalues and the Kalman likelihood.
2. Run `lab26_ident.py` and reproduce the Jacobian table.
3. Change the observable set and the lag length and record the rank and the condition number.

*Starter*

```python
import numpy as np, est
names = est.NAMES; true = np.array([est.TRUE[k] for k in names])
# TODO: stack the autocovariances of the observables (lags 0..8), differentiate w.r.t. log-parameters
# by central differences, and print rank, smallest singular value and condition number
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab26_ident.py`* is in `code/labs/`. Output:

```text
observables pi, x, i         rank  9 of 9  smallest singular value 0.0386  condition number 62
observables pi, i            rank  9 of 9  smallest singular value 0.0109  condition number 236
pi, x, i with beta free      rank 10 of 10  smallest singular value 0.0296  condition number 86
```

These match the lecture's table. The rank is full in all three cases; the condition number is what distinguishes them. The lab reports ranks and conditioning, not standard errors; the standard errors in the lecture come from the Hessian of the log-likelihood and were computed with the book's scripts.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 26, *Identification*, in *From Decision to Dynamics* (PDF, page 172)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=172) · [Part VII, Estimating the Model](../../../dsge-book/index.html#part-VII)

**Lab files:** [`lab26_ident.py`](../code/labs/lab26_ident.py) · [`est.py`](../code/labs/est.py)

**Run scripts:** [`an_ch26.py`](../code/scripts/an_ch26.py) · [`run_ch26b.m`](../code/scripts/run_ch26b.m)

**DSGE Guide:** [Identification Before Estimation](../../../dsge-guide/identification.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=m-ident">Identification check</a> (DSGE Lab)</p></div>

<!--/course-links-->

## Further reading
- Iskrev, N. (2010), "Local Identification in DSGE Models," *Journal of Monetary Economics*.
- Komunjer, I. and S. Ng (2011), "Dynamic Identification of Dynamic Stochastic General Equilibrium Models," *Econometrica*.
- Canova, F. and L. Sala (2009), "Back to Square One: Identification Issues in DSGE Models," *Journal of Monetary Economics*.
- Qu, Z. and D. Tkachenko (2012), "Identification and Frequency Domain Quasi-Maximum Likelihood Estimation of Linearized DSGE Models," *Quantitative Economics*.
