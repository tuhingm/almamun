# Lecture 29 — Habit and Indexation

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Write the habit and indexation equations and show that they reduce to the baseline when \(h=\gamma=0\).
- Estimate the extended model on simulated data and read standard errors and profile likelihoods for the new parameters.
- Measure what ignoring the inertia costs, with a likelihood-ratio statistic and a comparison of the parameters the simpler model reports.
- Recognise three silent mistakes in extending a `.mod` file: a line that does nothing, a wrong lead and a missing denominator.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If the economy has inertia that the three-equation model lacks, can we estimate it, and what does ignoring it cost?\
**Model and data:** the Lecture 26 model with two added parameters; 200 quarters of data simulated from *this* model (a new seed, not the Lecture 26 data).\
**Software:** Python (own solver, filter, optimizer); Dynare 6.0 for the likelihood and impulse responses.\
**Verified in this lecture:** likelihood and impulse responses against Dynare; the equations against my own parsing of the `.mod` file; three mistakes that run silently.

</div>





<div class="remark" markdown="1">

**Story: Why does it take so long?**

“Your model forgets the past,” says the supervisor, impatient with it, as one is with a friend’s bad habit. “Inflation depends on expected inflation and nothing else. In the data it comes back slowly, as if people remembered.”

Ayesha looks at the second panel of her figure. “Two ways to remember, then. Households that get used to what they consumed last quarter. Firms that, when they cannot reoptimize, follow last quarter’s inflation.”

“Each is one number. Can the data tell them apart?” His eyes are bright.

</div>



## The idea and the equations

I add two parameters to the model of Lecture 26. In the Phillips curve, firms that cannot reoptimize raise prices with last quarter’s inflation, with weight \(\gamma\); in the IS curve, households form a habit with strength \(h\). The two linearised equations I use are the standard forms in the literature on habit and indexation (Fuhrer 2000; Christiano, Eichenbaum and Evans 2005): 

\[\begin{aligned}
\pi_t&=\frac{\gamma}{1+\beta\gamma}\pi_{t-1}+\frac{\beta}{1+\beta\gamma}E_t\pi_{t+1}+\frac{\kappa}{1+\beta\gamma}x_t+u_t,\\
x_t&=\frac{h}{1+h}x_{t-1}+\frac{1}{1+h}E_tx_{t+1}-\frac{1-h}{1+h}\big(i_t-E_t\pi_{t+1}-r^n_t\big).
\end{aligned}\]

 With \(\gamma=h=0\) both reduce to Lecture 26. I did *not* derive these two equations from the households’ and firms’ first-order conditions in this course, and the exact form of the \(\kappa\) and interest-rate coefficients depends on modelling choices (for instance how habit enters the output gap); I take them as given. The remaining equations, the calibration and the shocks are as in Lecture 26, with true \(h=0.5\) and \(\gamma=0.5\). These values are illustrative.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** This is not a Smets–Wouters model; it has no capital, no wage rigidity and no investment, and I do not estimate on any real data. All claims are about what the method recovers when the truth is known.

</div>



## How we know the code is right

1.  **Likelihood against Dynare 6.0.** My log-likelihood at the true parameters is \(-259.2934\); adding the uniform-prior constant \(-4.2484\) gives \(-263.5417\). Dynare’s initial log posterior is \(-263.5417\).

2.  **Impulse responses against Dynare.** For the three shocks and 20 quarters, my solution differs from Dynare’s by at most 5e-11.

3.  **Equations against the `.mod` file.** My transcription of the equations into matrices could differ from the file. So I also parsed the `.mod` text with the independent parser used in earlier chapters, solved that, and compared: the largest difference is 9e-16.

## Estimation

I maximize the likelihood of the extended model (all 11 parameters, in logs) starting from the truth, using Nelder–Mead followed by BFGS (10 seconds). Starting from the truth is an advantage a real study does not have. Standard errors come from the numerical Hessian.

| Parameter |  True |   MLE | Std. error (% of value) | Truth within 90% |
|:----------|------:|------:|------------------------:|-----------------:|
| kappa     |  0.17 | 0.164 |                     26% |              yes |
| phipi     |   1.5 | 1.710 |                     12% |              yes |
| phix      | 0.125 | 0.094 |                     82% |              yes |
| rhoi      |   0.7 | 0.702 |                      4% |              yes |
| rhor      |   0.8 | 0.788 |                      6% |              yes |
| rhou      |   0.5 | 0.493 |                     19% |              yes |
| sigr      |   0.4 | 0.411 |                     18% |              yes |
| sigu      |   0.2 | 0.198 |                      9% |              yes |
| sigm      |  0.25 | 0.259 |                      5% |              yes |
| h         |   0.5 | 0.456 |                     12% |              yes |
| gam       |   0.5 | 0.337 |                     30% |              yes |

All 11 of 11 true values lie within a 90% band of the estimate. The weakest parameters are \(\phi_x\) (standard error 82% of its value, as in Lecture 26) and \(\gamma\) (30%); \(h\) is better pinned down (12%). The Hessian condition number in log-parameters is 1950.

![Profile log-likelihood of \(h\) and \(\gamma\) (other parameters re-optimized); dotted line: the truth; grey line: \(-1.92\).](../figs/ch29_hab_prof.png)

The profiles tell the same story. Pushing \(h\) to \(0.02\) costs \(-23.0\) log-likelihood points; pushing \(\gamma\) to \(0.02\) costs \(-6.4\), to \(0.98\) costs \(-11.0\). The habit is sharply identified in this sample, the indexation less so.

## What does ignoring the inertia cost?

Fitting the Lecture 26 model (no habit, no indexation) to the same data gives a maximized log-likelihood of \(-280.68\), against \(-254.1945\) for the extended model. The likelihood-ratio statistic is 53.0 for two extra parameters; the usual \(\chi^2(2)\) \(p\)-value is 0.000 (below the printed precision). That test is asymptotic and I did nothing to check its size in 200 observations. In this sample, with data that come from the larger model, the answer is not surprising. The baseline model also reports different parameters: slope \(\kappa=\)0.259 against the truth \(0.17\), persistence of the cost-push shock 0.701 against \(0.5\). The simpler model pushes the missing inertia into the shocks. Lecture 32 returns to this.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We extend the baseline with habit formation in consumption and indexation of prices to past inflation, in the standard linearised forms. Both parameters are identified in a simulation exercise at \(T=200\): profile likelihoods drop by \(-23.0\) (habit) and \(-6.4\) (indexation) at the lower boundary. The likelihood and impulse responses agree with Dynare 6.0 to 5e-11.”*

</div>



## Why did it break?

### Loud error {#loud-error .unnumbered}

A misspelt parameter in the Phillips curve is caught before anything runs:

```text
ERROR: v_brk_1.mod: line 7, cols 75-78: Unknown symbol: gama
ERRMSG: Dynare: preprocessing failed
```

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Three mistakes that return a number**

**1. The line that does nothing.** I set `h=1;` in the parameter block of the `.mod` file and ran it. No error, no warning, and the initial log posterior moved by \(-0.0513\), which is the change in the prior constant from widening the upper bound of \(h\) from 0.95 to 1.0 (that change is \(\log 0.95=\)\(-0.0513\)); the likelihood itself did not move to four decimals. My explanation is that the `estimated_params` block gives its own initial value (0.5) which overrides the assignment. I infer that the line I thought I had changed never took effect; I did not test the other possibility directly.

**2. A lead of two periods.** Writing `pi(+2)` for `pi(+1)` in the IS curve makes Dynare add an auxiliary variable and add one equation, with no message about the change of meaning. The initial log posterior moves by \(-11.63\) points.

**3. Forgetting a denominator.** If the slope in the Phillips curve is entered without dividing by \(1+\beta\gamma\), at the true parameters the log-likelihood falls by \(-8.80\). Mistakes in the coefficients of an equation do not stop the solver. A coefficient swap in the IS curve (forward and backward weights exchanged) costs \(-177.09\), and setting \(h=\gamma=0\) (the baseline model with the other parameters unchanged) costs \(-64.39\).

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Are the equations the right ones?”* They are standard forms, not derived here. A different habit specification gives a different coefficient on the interest rate.

2.  *“One seed?”* Yes. The profile for \(\gamma\) is the one I would least trust to repeat across samples.

3.  *“Does the identification survive real data?”* I cannot say; the data are simulated from the model.

</div>





<div class="remark" markdown="1">

**Story: The second panel**

Ayesha puts the profile for \(\gamma\) beside the one for \(h\). One falls like a cliff on both sides. The other is a shallow bowl.

“Say which is which,” says the supervisor, gravely, “and do not tell the minister the bowl is a cliff.”

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 28 prediction.** Both new parameters are identified in this sample, \(h\) well and \(\gamma\) only moderately (standard errors 12% and 30%). The standard errors of the old parameters are not directly comparable to Lecture 26, which used a different dataset. **Predict:** Lecture 30 asks whether the extra two parameters are worth having. With a likelihood-ratio statistic of 53.0 on two parameters, will the marginal-likelihood comparison agree?

</div>

## Problem set
1. Set \(h=\gamma=0\) in the two equations and show that you recover the Lecture 26 model. Then show that the coefficient on lagged inflation in the Phillips curve is \(\gamma/(1+\beta\gamma)\), and compute it for \(\gamma=0.5\), \(\beta=0.99\).
2. The standard errors in the table are 12% (\(h\)) and 30% (\(\gamma\)). Which parameter does the profile likelihood say is better pinned down, and by how much does the likelihood fall at the boundary for each?
3. The baseline fitted to the same data has log-likelihood \(-280.68\) against \(-254.1945\). Compute the likelihood-ratio statistic and say why the \(p\)-value of 0.000 should not be taken literally in 200 observations.
4. The simpler model reports \(\kappa=0.259\) and \(\rho_u=0.701\), against truths of 0.17 and 0.5. In words, where does the missing inertia go?
5. Run Lab 29.1 and reproduce the likelihood at the truth, the two maximized likelihoods and the likelihood-ratio statistic.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** With \(\gamma=0\) the Phillips curve becomes \(\pi_t=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t+u_t\); with \(h=0\) the IS curve becomes \(x_t=\mathbb{E}_tx_{t+1}-(i_t-\mathbb{E}_t\pi_{t+1}-r^n_t)\). The coefficient on \(\pi_{t-1}\) is \(0.5/(1+0.99\times0.5)=0.5/1.495=0.334\).

**2.** \(h\) is better pinned down: its standard error is 12% of its value against 30% for \(\gamma\). The profile falls by 23.0 when \(h\) is pushed to 0.02, and by only 6.4 (to 0.02) and 11.0 (to 0.98) for \(\gamma\). So habit is sharply identified in this sample and indexation less so.

**3.** \(2\times(-254.1945+280.68)=52.97\approx53.0\), for two extra parameters. The \(\chi^2(2)\) \(p\)-value is below printed precision, but the \(\chi^2\) approximation is asymptotic, and the lecture did nothing to check its size at \(T=200\); the conclusion that the extended model fits far better is not in doubt, the exact \(p\)-value is.

**4.** The baseline has to explain persistence in inflation and output with the only persistent objects it has: the shocks. It raises \(\rho_u\) (0.701 against 0.5) and the slope \(\kappa\) (0.259 against 0.17, though the true slope is also divided by \(1+\beta\gamma\), so the comparison is not like for like). It also lowers the standard deviation of the natural-rate shock (0.251 against 0.4).

**5.** The lab prints \(-259.2934\) at the truth, \(-280.68\) for the baseline (with \(\kappa=0.259\) and \(\rho_u=0.701\)), \(-254.1945\) for the extended model with \(h=0.456\) and \(\gamma=0.337\), and a statistic of 53.0. All match the lecture.
</details>

## Computational lab

### Lab 29.1 — Habit, indexation and the cost of leaving them out

*Data:* simulated, `code/data/hab_data.csv`. *Software:* Python with numpy and scipy; about 20 seconds. Files `est.py`, `est2.py`, `own_solver.py`, `lab29_habit.py`.

1. Read `mats2` in `est2.py` and match it to the two equations.
2. Run `lab29_habit.py`.
3. Fix \(\gamma=0\) only and report the loss in log-likelihood; do the same for \(h=0\).

*Starter*

```python
import numpy as np, est, est2
d = np.loadtxt('../data/hab_data.csv', delimiter=',', skiprows=1)
# TODO: maximize est2.loglik2 over log-parameters, with (h, gamma) free and with both fixed at zero
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
log-likelihood of the extended model at the true parameters: -259.2934
baseline (h = gamma = 0) maximized log-likelihood: -280.68
baseline estimates: kappa 0.259 (true 0.17), rho_u 0.701 (true 0.5)
extended maximized log-likelihood: -254.1945; h = 0.456, gamma = 0.337
likelihood-ratio statistic for two extra parameters: 53.0
```

The output equals the lecture's numbers. The maximization starts from the truth, an advantage a real study does not have.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 29, *Habit and Indexation*, in *From Decision to Dynamics* (PDF, page 183)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=183) · [Part VII, Estimating the Model](../../../dsge-book/index.html#part-VII)

**Lab files:** [`lab29_habit.py`](../code/labs/lab29_habit.py) · [`est.py`](../code/labs/est.py) · [`est2.py`](../code/labs/est2.py) · [`own_solver.py`](../code/labs/own_solver.py)

**Run scripts:** [`an_ch29.py`](../code/scripts/an_ch29.py) · [`run_ch29.m`](../code/scripts/run_ch29.m)

**DSGE Guide:** [Medium-Scale New Keynesian Model](../../../dsge-guide/medium.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-est_hab_irf">New Keynesian model with habit and indexation</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=medium">Build your own: medium-scale New Keynesian</a> (Model Maker)</p></div>

<!--/course-links-->

## Further reading
- Fuhrer, J. (2000), "Habit Formation in Consumption and Its Implications for Monetary-Policy Models," *American Economic Review*.
- Christiano, L., M. Eichenbaum and C. Evans (2005), "Nominal Rigidities and the Dynamic Effects of a Shock to Monetary Policy," *Journal of Political Economy*.
- Smets, F. and R. Wouters (2007), "Shocks and Frictions in US Business Cycles," *American Economic Review*.
