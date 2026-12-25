# Lecture 33 — Heterogeneous Households

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Describe a one-asset heterogeneous-household model in the sequence space and state what each block takes in and returns.
- Verify such a model by collapsing it to the representative-agent case and comparing with Dynare.
- Read the steady state (18% at the borrowing limit, quarter-one marginal propensity to consume 0.139) and the response to a policy shock against the representative-agent model.
- Explain, with the lecture's decomposition, why a long peg has a larger effect here than in the representative-agent model, and why a response past a pole is not interpreted.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** If households differ in income and wealth, and some are close to their borrowing limit, does a change in the policy rate move aggregate spending by more or by less than in the representative-agent model, and what happens to the forward-guidance puzzle of Lecture 11?\
**Model:** one liquid asset in fixed supply, five income states, a borrowing limit of zero, the sticky-price block and Taylor rule of Part III, and a fixed supply of government bonds.\
**Software:** Python, own code (endogenous-grid household problem, sequence-space Jacobians by finite differences, linear and nonlinear equilibrium); Dynare 6.0 for the representative-agent comparison and perfect-foresight checks.\
**Verified in this lecture:** six checks (below); seven mistakes (two loud, five silent).

</div>





<div class="remark" markdown="1">

**Story: The woman at the market, again**

“In Lecture 20 you met a woman who spends what she earned that week,” says the Governor. She is smiling, but there is an edge to it: she does not like being unsure. “Your representative household never does. Put her in the model.”

Ayesha is nervous, and excited, in equal measure. “I have to put in a lot of households, not one. Some have savings and some have none, and each one’s income moves around.”

“And then?”

“And then I find out whether the promises you make about the future reach her.”

</div>



## The idea

The representative household looks only at the interest rate: if it is low for a long time, it spends more now, and the longer the promise the stronger the effect (the puzzle of Lecture 11). A household with a borrowing limit and an uncertain income has other things to think about: her income today, and how much she can borrow against tomorrow. This model lets us ask what that does.

*Households.* A continuum, each with income \(e_i Z_t\), where \(e_i\) follows a five-state Markov chain (persistence 0.95, standard deviation of log income 0.5, Rouwenhorst discretisation) and \(Z_t\) is aggregate after-tax income. Preferences are CRRA with \(\sigma=2\). They save in one asset with ex-post real return \(r_t\), subject to \(a\ge0\). The problem is solved by the endogenous-grid method (Carroll 2006).

*Everything else.* Output equals consumption, \(Y_t=C_t\); income is distributed in proportion to \(e_i\); the government keeps a fixed stock of bonds \(B\) and taxes \(T_t=r_tB\), so \(Z_t=Y_t-r_tB\). The Phillips curve is \(\pi_t=\beta\pi_{t+1}+\kappa x_t\) with \(x_t=Y_t-1\) and \(\kappa=0.1\), \(\beta=0.995\), and the rule is \(i_t=1.5\pi_t+0.125x_t+\nu_t\). The real rate that households earn is \(r_t=i_{t-1}-\pi_t\). The Phillips curve is taken as given here: I did not derive it from a labour-supply decision in this lecture.

*The sequence-space method.* The household block is a function from the paths of \(r\) and \(Z\) to the paths of aggregate consumption and assets. I compute its Jacobians directly: for each date \(s\) I perturb \(r_s\) (or \(Z_s\)) by \(10^{-4}\), and compute the policy functions backwards and the distribution forwards. This takes seconds here. The market for bonds must clear every period, which gives a linear system in the path of output. Auclert, Bardóczy, Rognlie and Straub (2021) show how to get the same Jacobians much more cheaply with the “fake news” algorithm; I did not implement that.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** One asset, so no distinction between liquid and illiquid wealth, which Kaplan, Moll and Violante (2018) show matters a great deal for who responds. No investment, no capital, no wage rigidity, no unemployment risk that rises in recessions. Income is proportional to aggregate output for everyone, which is a strong assumption and, as the results below suggest, a consequential one. All parameters are illustrative; none comes from data.

</div>



| Steady state of the heterogeneous economy                              |  Value |
|:-----------------------------------------------------------------------|-------:|
| Interest rate \(r\) (quarterly)                                        |  0.005 |
| Bonds \(B\) (quarters of output)                                       |    2.5 |
| Calibrated discount factor \(\beta\)                                   | 0.9669 |
| Share of households at the borrowing limit (%)                         |     18 |
| Marginal propensity to consume out of a one-off income gain: quarter 1 |  0.139 |
| Marginal propensity to consume, first four quarters                    |  0.294 |

## How we know the numbers are right

1.  **The steady state clears both markets.** End-of-period assets equal bonds, 2.5000 against 2.5, and consumption equals output, 1.000000. The discount factor that does this is 0.9669, below the \(1/(1+r)\) of the representative household, as precautionary saving requires. Mass at the top of the asset grid is 3e-102.

2.  **Collapse to the representative agent.** With a single income state, the discount factor \(\beta=1/(1+r)\) and all assets equal to \(B\), the heterogeneous-agent code must reproduce the representative-agent model. I compared its response of output to a policy shock with Dynare 6.0’s impulse responses for the same equations: the largest difference is 7e-04 (percentage points) for output and 1e-04 for inflation. In the table below the impact on output is \(-0.188\)% against \(-0.189\)%.

3.  **The representative-agent solution in the sequence space.** My own sequence-space version of that model differs from Dynare’s impulse responses by 4e-11, and from Dynare’s perfect-foresight solution for a one-quarter shock at five dates by at most 1e-11–1e-11. For a peg of the Lecture 11 kind, with Lecture 11’s parameters, it gives 0.54, 1.47 and 7.84% for two, four and eight quarters, the figures in Lecture 11’s table.

4.  **Goods-market clearing.** I solved only for bond-market clearing. By Walras’ law consumption should then equal output: the residual is 6e-08.

5.  **The Jacobian against the steady state.** Summing a row of the Jacobian of consumption with respect to income gives the response to a permanent rise: 1.012; recomputing the steady state with income higher by \(10^{-4}\) gives 1.013.

6.  **Linear against nonlinear.** I solved the full nonlinear transition by Newton’s method, using the linear solution’s Jacobian as the iteration matrix. For the 25bp shock the peak of the output response differs from the linear one by 0.10%; for ten times the shock by 2.87%, and for forty times by 3.87%. The nonlinear paths converged in 2, 7 and 7 iterations to residuals of 3e-12, 2e-11 and 2e-11.

## Reading the output

| 25bp (quarterly) policy shock, persistence 0.5 | RANK (Dynare) | HANK, one income state | HANK, five income states |
|:-----------------------------------------------|--------------:|-----------------------:|-------------------------:|
| Impact on output (%)                           |    \(-0.189\) |             \(-0.188\) |               \(-0.193\) |
| Impact on inflation (%)                        |    \(-0.038\) |                 -0.037 |               \(-0.050\) |
| Peak output response (%)                       |    \(-0.189\) |                 -0.188 |               \(-0.193\) |
| Sum of output over 20 quarters (%)             |     \(-0.38\) |                  -0.38 |                \(-0.50\) |

![Left: output after a 25bp policy-rate rise with persistence 0.5. Middle: output gap today when the rate is held 25bp below normal for \(H\) quarters (logarithmic scale; HANK is not shown at \(H=16\) for a reason given below). Right: spending after a one-off income gain.](../figs/ch33_hank_fg.png)

**The spending channel.** After a one-off income gain, a household in the model spends 0.139 of it in the first quarter and 0.294 within a year, compared with a few per cent for the representative household. That is the sense in which these households are not the representative one.

**The standard policy shock.** The impact on output is \(-0.193\)% against \(-0.189\)% for the representative agent; the sum of output over twenty quarters is \(-0.50\) against \(-0.38\). The heterogeneous economy responds a little more on impact and noticeably more cumulatively. Inflation moves by \(-0.050\)% against \(-0.038\)%.

**Forward guidance, experiment 1 (an announced one-quarter cut).**

| Quarters ahead of the cut | RANK: output today (%) | HANK: output today (%) | HANK / RANK | RANK: output in the cut quarter (%) | HANK: output in the cut quarter (%) |
|:--------------------------|-----------------------:|-----------------------:|------------:|------------------------------------:|------------------------------------:|
| 0                         |                  0.110 |                  0.113 |        1.02 |                               0.110 |                               0.113 |
| 4                         |                  0.048 |                  0.051 |        1.07 |                               0.110 |                               0.099 |
| 8                         |                 -0.002 |                  0.006 |       -2.64 |                               0.110 |                               0.098 |
| 12                        |                 -0.031 |                 -0.020 |        0.65 |                               0.110 |                               0.098 |
| 16                        |                 -0.039 |                 -0.029 |        0.74 |                               0.110 |                               0.098 |

A cut announced for a later quarter has almost no effect on today’s output in either model, because the Taylor rule leans against it (Lecture 11, experiment 1). The ratio of the two responses is not informative where the representative-agent response is close to zero (at eight quarters it is \(-2.64\)).

**Forward guidance, experiment 2 (a peg).** Lecture 11’s strong promise: the rate is held 25bp (quarterly) below normal for \(H\) quarters and the Taylor rule returns afterwards.

| Quarters of peg \(H\) | RANK: output gap today (%) | HANK: output gap today (%) | HANK / RANK |
|:----------------------|---------------------------:|---------------------------:|------------:|
| 1                     |                       0.12 |                       0.14 |        1.08 |
| 2                     |                       0.26 |                       0.30 |        1.16 |
| 4                     |                       0.56 |                       0.73 |        1.29 |
| 8                     |                       1.60 |                       2.75 |        1.72 |
| 12                    |                       3.99 |                      12.34 |        3.09 |
| 16                    |                       9.71 |                    -171.27 |      -17.64 |

Here the result is the opposite of what I wrote in an earlier version of Lecture 11. The effect in the heterogeneous-agent model is *larger* than in the representative-agent model, not smaller: by 1.29 times at four quarters, 1.72 at eight and 3.09 at twelve. At sixteen quarters the linear solution gives \(-171.27\)% in HANK; this is not a response I interpret. The system there is badly conditioned (the condition number of the matrix I invert grows from about \(10^3\) at eight quarters to about \(10^4\) at sixteen) and the sign change tells me the linear solution has passed a pole. A different finite-difference step (10\(^{-5}\) instead of 10\(^{-4}\)) gave the same answer, so it is not noise in the Jacobian. The representative-agent peg grows by about 1.25 per extra quarter between eight and sixteen quarters.

**Why, so far as I can tell.** I fed the representative-agent economy’s own path of real rates and incomes to the heterogeneous households (a partial-equilibrium calculation, not the equilibrium). For \(H=8\) their consumption response today is \(+1.78\)%, made up of \(+0.77\)% from the real-rate path and \(+1.01\)% from the income path, against \(+1.60\)% for the representative household. Households with a high marginal propensity to consume respond to income gains as well as to the rate. Because income here is proportional to output for everyone, the boom raises incomes and spending again; this feedback is stronger than any dampening of the response to distant rates. I did *not* test whether the response to the interest rate alone is weaker, since the decomposition mixes the two; I also did not test other fiscal arrangements, income that is less cyclical, or unemployment risk that rises in recessions, which are the ingredients the literature (for example McKay, Nakamura and Steinsson 2016) stresses. So the claim I can make is limited: **in this simplest heterogeneous-agent model, the forward-guidance puzzle is not cured and is, if anything, stronger.** Lecture 11’s statement has been corrected accordingly.

## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We solve a one-asset heterogeneous-agent New Keynesian model in the sequence space with an endogenous-grid household problem and a fixed supply of government bonds. With a single income state the model reproduces the representative-agent model to 7e-04 percentage points in Dynare 6.0. With five income states, a quarter-one marginal propensity to consume of 0.139 and 18% of households at the borrowing limit, the output response to a 25bp policy shock is \(-0.193\)% on impact, against \(-0.189\)% in the representative-agent model, and a rate peg of eight quarters raises output today by 1.72 times as much. In this model, with income proportional to aggregate output and a constant stock of bonds, heterogeneity does not attenuate forward guidance.”*

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

```text
ERROR: v_brk_6.mod: line 8, cols 18-22: Unknown symbol: sigma
ERRMSG: Dynare: preprocessing failed
```

A misspelt parameter in the representative-agent file. In the heterogeneous-agent code, asking for bonds that the households cannot hold (400 against about 2.5 at this interest rate) stops the search for the discount factor:

```text
ERRMSG: ValueError: f(a) and f(b) must have different signs
```

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Five mistakes that return an answer**

Changes are to the impact response of output to the 25bp shock (\(-0.193\)%).

**1. Wrong timing of the real rate.** Using \(r_t=i_t-\pi_{t+1}\) instead of \(i_{t-1}-\pi_t\) for the return on assets already held: the impact becomes \(-0.151\)%, \(-22\)% different. The code runs and clears the market.

**2. Forgetting the tax on interest income.** Leaving out \(T_t=r_tB\) (households keep the interest on the government’s bonds but are not taxed to pay it): the impact becomes \(-0.369\)%, \(+91\)% different.

**3. An asset grid that is too small.** Capping assets at 6 instead of 60 puts 16.1% of households at the top node, changes the calibrated discount factor to 0.9747 (from 0.9669) and the first-quarter marginal propensity to consume to 0.098 (from 0.139), a large change in the household block. The impact on output changes by only \(-3\)%, so this mistake is invisible in the headline response and visible in the household’s behaviour.

**4. A short horizon.** Truncating the Jacobians at 40 quarters instead of 250 changed the path of output after the 25bp shock by 0.1% of its peak and the sixteen-quarter announcement by nothing at the precision shown (\(-0.029\) against \(-0.029\)). I expected more; for these shocks it did not matter, so I report it as harmless here.

**5. Believing a response that has passed a pole.** The sixteen-quarter peg above. The code returns a number.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Why is income proportional to output?”* It is the simplest closure and I did not vary it. It drives the result, as I understand it, and a countercyclical fiscal response or countercyclical income risk could reverse the sign. I did not test either.

2.  *“Is the calibration plausible?”* It is illustrative. The marginal propensity to consume (0.294 within a year) is of the order found in the empirical literature, I believe, but I have not checked it against estimates.

3.  *“Why one asset?”* For tractability. Lecture 11’s mention of constrained households is about liquid wealth and I did not model the distinction.

4.  *“Does the answer survive nonlinearity?”* For the 25bp shock, yes (within 0.10%). For long pegs I did not solve the nonlinear model.

</div>





<div class="remark" markdown="1">

**Story: The answer the Governor did not want**

Ayesha brings the Governor the table. She watches the Governor’s face fall, a little, then set. “So the promise is stronger, not weaker,” says the Governor. “I had hoped for the other answer.”

“So had I,” says Ayesha, and it costs her something to say it; she had told the supervisor months ago that this lecture would rescue the model. “The woman at the market spends what she earns, and when everyone’s earnings rise, she spends more. The model does not let anyone lean against that.”

The Governor is quiet for a long moment. Then, slowly, she begins to laugh. “Write it down,” she says. “Plainly. That is more use to me than the answer I wanted.”

</div>





<div class="remark" markdown="1">

**Level up**

**Answer to the Lecture 32 prediction.** In this model a given rate cut changes aggregate consumption slightly more than in the representative-agent model on impact (\(-0.193\)% against \(-0.189\)%) and clearly more over twenty quarters. **Predict:** Lecture 34 lets the economy switch between regimes and lets the variance of shocks change over time. If the variance of the policy shock doubles in some periods, will a linear estimator that assumes constant variance get the policy coefficient wrong?

</div>

## Problem set
1. The calibrated discount factor is 0.9669, below \(1/(1+r)=0.9950\). Explain why precautionary saving requires this, with bonds in fixed supply.
2. For a 25bp shock with persistence 0.5 the output impact is \(-0.189\)% (RANK) and \(-0.193\)% (HANK), but the 20-quarter sum is \(-0.38\) against \(-0.50\). Explain why the two models look similar on impact and differ cumulatively.
3. For a peg of 8 quarters the output gap today is 1.60% (RANK) and 2.75% (HANK). The lecture's partial-equilibrium decomposition gives \(+1.78\%\) = \(+0.77\%\) (real-rate path) \(+1.01\%\) (income path). Explain the income channel and why it makes HANK larger.
4. At 16 quarters the linear HANK response is \(-171.27\)%. Why is it not interpreted, and what would you do next?
5. Run Lab 33.1 and report the discount factor, the share at the limit and the two marginal propensities to consume.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** With uninsurable income risk and a borrowing limit, households save to buffer against bad draws. For the bond market to clear at \(r=0.005\) with only 2.5 quarters of output in bonds, households must be less patient than \(1/(1+r)\); otherwise they would demand more bonds than exist. The lab's steady state has assets 2.5000 and consumption 1.000000.

**2.** On impact, the response is dominated by the interest-rate path, which works much as in the representative-agent model. The heterogeneous households' high marginal propensity to consume (0.139 in the first quarter, 0.294 within a year) amplifies the later income response (lower output lowers income, which lowers spending), so the effect accumulates: \(-0.50\) against \(-0.38\).

**3.** In HANK a household's consumption responds to the path of its income as well as to the real rate. A promised low rate raises output, which raises income, which raises spending by high-MPC households, which raises output again. The representative household has a MPC of a few per cent and responds almost only to the rate. Here income is proportional to output for everyone, which makes the income channel strong; the lecture notes that other fiscal or income-risk assumptions could reverse the sign and that it did not test them.

**4.** The matrix that is inverted to find the equilibrium path is badly conditioned (condition number growing from about \(10^3\) at 8 quarters to \(10^4\) at 16): the response has passed a pole of the linear system, and a number that large and of the wrong sign is not a response of the economy. Next steps: solve the nonlinear model for that peg, try other closures of income and taxes, and report the response only where the system is well conditioned.

**5.** Lab 33.1 prints a discount factor of 0.9669, 18% at the borrowing limit, a quarter-one MPC of 0.139 and 0.294 over four quarters. These match the lecture's table.
</details>

## Computational lab

### Lab 33.1 — The household block of a small HANK

*Data:* none (illustrative calibration). *Software:* Python with numpy and scipy; about 5 seconds. Files `hank.py`, `lab33_hank.py`.

1. Read `Household.step_back` (endogenous grid) and `calibrate` (a search for the discount factor that clears the bond market).
2. Run the lab and read the steady state.
3. Change the bond supply \(B\) to 1.0 and to 4.0, recalibrate, and report how the share at the limit and the MPC change.

*Starter*

```python
import numpy as np, hank
hh = hank.Household(sigma=2.0, ne=5, rho=0.95, sd=0.5, na=100, amax=60.0, r=0.005)
# TODO: calibrate beta so that end-of-period assets equal B, then the Jacobian of consumption to income
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
calibrated discount factor 0.9669  (representative household: 0.9950)
end-of-period assets 2.5000 (target 2.5); consumption 1.000000 (output 1)
share of households at the borrowing limit: 18%
marginal propensity to consume: quarter 1 0.139, first four quarters 0.294
```

The lab covers the household block and the spending channel only. The equilibrium (the bond-market clearing system, the peg experiments and the nonlinear check) is in the book's `an_ch33.py`, which needs the Jacobians the book stored and which are not in this folder, so those tables are quoted from the lecture and not reproduced here. In an earlier attempt to check the lecture's "row of the Jacobian sums to the permanent response" statement, my own quick calculation gave a different number, so I do not repeat that check here.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 33, *Heterogeneous Households*, in *From Decision to Dynamics* (PDF, page 202)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=202) · [Part VIII, Beyond the Basic Model](../../../dsge-book/index.html#part-VIII)

**Lab files:** [`lab33_hank.py`](../code/labs/lab33_hank.py) · [`hank.py`](../code/labs/hank.py)

**Run scripts:** [`an_ch33.py`](../code/scripts/an_ch33.py) · [`run_ch33.m`](../code/scripts/run_ch33.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-rank_fg">Representative-agent counterpart of HANK</a> (DSGE Lab) · <a href="../../../oes/hank/index.html">HANK Lab</a> · <a href="../../../oes/dsge/index.html#model=m-hank">HANK: many different households</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/12-heterogeneous-agents.html">Advanced Macroeconomics, Lecture 12: Heterogeneous-Agent Macroeconomics and Incomplete Markets</a> · <a href="../../advanced-macroeconomics/lectures/13-hank-distribution.html">Advanced Macroeconomics, Lecture 13: HANK Models: Distribution Dynamics and Aggregate Transmission</a> · <a href="../../monetary-economics/lectures/12-hank-monetary-transmission.html">Monetary Economics, Lecture 12: HANK and Monetary Transmission</a></p></div>

<!--/course-links-->

## Further reading
- Auclert, A., B. Bardóczy, M. Rognlie and L. Straub (2021), "Using the Sequence-Space Jacobian to Solve and Estimate Heterogeneous-Agent Models," *Econometrica*.
- Kaplan, G., B. Moll and G. Violante (2018), "Monetary Policy According to HANK," *American Economic Review*.
- McKay, A., E. Nakamura and J. Steinsson (2016), "The Power of Forward Guidance Revisited," *American Economic Review*.
- Carroll, C. (2006), "The Method of Endogenous Gridpoints for Solving Dynamic Stochastic Optimization Problems," *Economics Letters*.
