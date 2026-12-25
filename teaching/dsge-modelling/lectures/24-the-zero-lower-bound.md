# Lecture 24 — The Zero Lower Bound

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Explain why a linear model with a Taylor rule breaks down when the interest rate cannot go below zero.
- Solve a piecewise-linear model by guess-and-verify (the logic of Occbin) and compare it with the linear solution.
- Describe how the number of quarters at the bound and the size of the output gap grow with the size of the shock.
- Compare policy rules under a binding bound and explain why a stronger response to inflation matters more once the bound binds.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** What happens to a Taylor rule, and to the ranking of rules in Lecture 23, when the interest rate cannot go below zero?\
**Model:** the three-equation model of Lecture 8 with a negative shock to the natural rate, solved as a piecewise-linear model with Dynare’s `occbin` (`zlb.mod`); a second, nonlinear file (`nkw_zlb.mod`) for the steady states.\
**Data:** none; calibration only, illustrative. **Software:** Dynare 6.0 on Octave; Python for an independent solver.\
**Verified in this lecture:** agreement of Occbin with my own solver in 16 cases, the absence of any difference when the bound does not bind, and a second steady state found two ways.

</div>





<div class="remark" markdown="1">

**Story: The rate that cannot fall**

It is the winter of a bad harvest and no one on the island wants to borrow. The Governor has cut the rate to the floor. “There is no lower,” she says, gripped by a helpless frustration. “A coin in a drawer pays nothing, and so will not pay less.”

“Then your rule is asking for something it cannot have,” says Ayesha. “It says: lower again. And the bakers know you cannot.”

“What do they do?”

“They expect the winter to be longer than the rule said.” She does not yet know how much longer, or how much worse, and the not knowing makes her uneasy. That is the work of this lecture.

</div>



## Meet the Governor at the floor

The Governor follows the rule of Lecture 8, \(i_t=\phi_\pi\pi_t+\phi_xx_t\), *unless* that would take the net rate below zero. The household’s Euler equation and the bakers’ Phillips curve are the same as before. The shock is a fall in the **natural rate** \(r^n_t\), that is, a rise in households’ desire to save, with \(r^n_t=\rho_rr^n_{t-1}+\varepsilon_t\) and \(\rho_r=0.85\).

## The problem written out, and read back

In deviations from the steady state, with \(\bar\imath=1/\beta-1=\) 1.01% per quarter (4.04% annualised, that is \(\times4\)) the steady-state net rate: 

\[\begin{aligned}
\pi_t&=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t, &
x_t&=\mathbb{E}_tx_{t+1}-(i_t-\mathbb{E}_t\pi_{t+1}-r^n_t),\\
i_t&=\max\{-\bar\imath,\ \phi_\pi\pi_t+\phi_xx_t\}, &
r^n_t&=\rho_rr^n_{t-1}+\varepsilon_t .
\end{aligned}\]

 Read the max as: *“follow the rule unless the rule says to pay people less than nothing; then set the rate at zero.”* Occbin solves this by treating the model as two linear models, one for each regime (“rule” and “bound”), and finding the dates at which the economy moves between them, under the assumption that no further shocks arrive. Written as Dynare code, the two regimes are two versions of one equation, labelled with tags.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** The Occbin solution assumes that after the shock nobody expects another one: it is a perfect-foresight path through the regimes, not an expectation over shocks. That means no precautionary behaviour about hitting the bound again, which a fully stochastic nonlinear solution (Lecture 25) would include. The model has no feedback from the bound to the natural rate, and the shocks are of a size chosen to bind, not estimated.

</div>



## The count and the calibration

There are 4 variables (\(\pi,x,i,r^n\)) and 4 equations, one shock, and the two regimes differ only in the third equation. The calibration is that of Lecture 8 (\(\beta=0.99\), \(\theta=0.75\), \(\varphi=1\), \(\phi_\pi=1.5\), \(\phi_x=0.125\), \(\kappa=2\lambda\)), with \(\rho_r=0.85\). Rates are quarterly.

## The Dynare file

```matlab
// zlb.mod -- three-equation New Keynesian model with a zero lower bound, solved with Occbin (piecewise linear)
var pi x i rn;
varexo e_r;
parameters beta sigma phi theta lambda kappa phi_pi phi_x rho_r ibar;

beta   = 0.99;
sigma  = 1;
phi    = 1;
theta  = 0.75;
lambda = (1-theta)*(1-beta*theta)/theta;
kappa  = lambda*(sigma+phi);
phi_pi = 1.5;
phi_x  = 0.125;
rho_r  = 0.85;
ibar   = 1/beta - 1;        // steady-state net interest rate per quarter (1.01%)

model;
  [name='Phillips curve']
  pi = beta*pi(+1) + kappa*x;
  [name='IS curve']
  x = x(+1) - (1/sigma)*(i - pi(+1) - rn);
  [name='Taylor rule', relax='ZLB']
  i = phi_pi*pi + phi_x*x;
  [name='Taylor rule', bind='ZLB']
  i = -ibar;
  [name='Natural rate']
  rn = rho_r*rn(-1) + e_r;
end;

steady_state_model;
  pi = 0; x = 0; i = 0; rn = 0;
end;

shocks;
  var e_r; stderr 0.01;
end;

occbin_constraints;
name 'ZLB'; bind i < -ibar; relax i > -ibar;
end;

stoch_simul(order=1, irf=0, nograph, noprint) pi x i rn;

shocks(surprise);
var e_r;
periods 1;
values -0.02;
end;
occbin_setup(simul_periods=40);
occbin_solver;
```

Three things are new. The equation for \(i\) appears twice, tagged with the same `name` and with `relax` and `bind`. The block `occbin_constraints` says when each applies. The shock is a `shocks(surprise)` block placed *before* `occbin_setup`: in Dynare 6.0, with the order reversed, the shock is not picked up and the solver returns a path of zeros without any message (I found this in the first test; it is silent error 1 below).

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                               | What it tests                                                                     | Result                        |
|:------------------------------------|:----------------------------------------------------------------------------------|:------------------------------|
| Occbin against own solver, 16 cases | largest gap in trough of \(\pi\) and \(x\)                                        | 4e-13                         |
| Regime sequence                     | binding quarters equal in own solver and Occbin                                   | 16 of 16                      |
| Uniqueness                          | only one consistent regime sequence in own solver                                 | 16 of 16                      |
| No binding, no difference           | Occbin and linear at shocks of \(-0.2\) and \(-0.5\) pp                           | 0e+00                         |
| Steady states, two ways             | Dynare from different guesses versus closed form: \(Y,\Delta,N\) at \(\pi=\beta\) | \(-0.327\)%, 1.00287, 0.99959 |
| Steady-state residuals              | static model at both steady states                                                | 5e-09                         |

1.  **An independent solver.** For a given number \(H\) of binding quarters, the model is linear and can be solved by one matrix inversion over 400 quarters; I then check that the rule would indeed have wanted a rate below the floor in the first \(H\) quarters and not afterwards. Searching over \(H\) gives the same number of binding quarters as Occbin in 16 of 16 cases, with the troughs of inflation and the gap equal to within 4e-13, and in each case exactly one consistent \(H\) (16 of 16). This is a re-implementation of what Occbin does, so it checks Occbin’s code and not the idea.

2.  **No binding, no difference.** For shocks of \(-0.2\) and \(-0.5\) points the rate never reaches the floor, and Occbin and the linear solution agree exactly (difference 0e+00).

3.  **Steady states** are checked in the last section.

In an earlier test on the desktop, a different way of imposing a bound (a mixed-complementarity formulation) did not make the bound bind in a toy example; I did not investigate and do not use it here.

## Reading the output

| Shock (pp, qtr) | annualised | Quarters at bound | Rate, linear (%) | Gap, linear (%) | Gap, Occbin (%) | Inflation, linear (%) | Inflation, Occbin (%) | Ratio of gaps |
|----------------:|-----------:|------------------:|-----------------:|----------------:|----------------:|----------------------:|----------------------:|--------------:|
|            -0.2 |       -0.8 |                 0 |        \(-0.36\) |       \(-0.20\) |       \(-0.20\) |             \(-0.22\) |             \(-0.22\) |           1.0 |
|            -0.5 |       -2.0 |                 0 |        \(-0.89\) |       \(-0.51\) |       \(-0.51\) |             \(-0.55\) |             \(-0.55\) |           1.0 |
|            -1.0 |       -4.0 |                 4 |        \(-1.79\) |       \(-1.02\) |       \(-3.02\) |             \(-1.11\) |             \(-1.69\) |           3.0 |
|            -1.5 |       -6.0 |                 7 |        \(-2.68\) |       \(-1.53\) |       \(-9.59\) |             \(-1.66\) |             \(-4.66\) |           6.3 |
|            -2.0 |       -8.0 |                 8 |        \(-3.57\) |       \(-2.04\) |      \(-21.22\) |             \(-2.21\) |            \(-10.14\) |          10.4 |
|            -3.0 |      -12.0 |                11 |        \(-5.36\) |       \(-3.06\) |      \(-61.94\) |             \(-3.32\) |            \(-29.87\) |          20.2 |

*Rule \(\phi_\pi=1.5,\phi_x=0.125\), \(\rho_r=0.85\). Shock in percentage points of the natural rate per quarter; “annualised” is \(\times4\). Troughs in per cent. The last column is the ratio of the Occbin trough of the gap to the linear one.*

![A fall of 2 points per quarter in the natural rate. Dashed: the linear solution, in which the rate may go below zero. Solid: Occbin. The dotted line in the right panel is the bound. Dynare 6.0.](../figs/ch24_zl_irf.png)



<div class="remark" markdown="1">

**Read this first**

**Small shocks do not bind.** At \(-0.2\) and \(-0.5\) points the rate stays above the floor and the two solutions are the same.

**Larger shocks bind, and the cost grows faster than the shock.** A fall of \(-4\) points annualised (1 point per quarter) holds the rate at the floor for 4 quarters; the gap falls by \(-3.02\)% against \(-1.02\)% in the linear solution, a ratio of 3.0. At 2 points the bound binds for 8 quarters and the gap falls by \(-21.22\)% against \(-2.04\)%, a ratio of 10.4; inflation falls by \(-10.14\)% per quarter against \(-2.21\)%. At 3 points the bound binds for 11 quarters and the ratio is 20.2. The linear solution would have the rate fall to \(-3.57\)% at 2 points. These magnitudes are properties of this small model, a persistent shock and no mechanism that dampens a deflationary spiral, and should not be read as a forecast; I made no attempt to calibrate them to any economy.

**Why the amplification?** In the model the bakers and households know the rate will stay at the floor for a while, so expected inflation falls, the real rate rises, and the fall in output feeds back on inflation. I did not decompose the effect into its parts.

**Persistence matters more than size.** With the shock at \(-1\) point and persistence 0.7 the bound binds for 1 quarter and the gap falls by \(-1.24\)% against \(-1.15\)% in the linear solution; with persistence 0.9 it binds for 8 quarters and the gap falls by \(-8.59\)% against \(-0.85\)%.

</div>



## Does the ranking of rules survive?

The question left open at the end of Lecture 23 was whether a strong response to inflation still pays when the rate cannot fall. The table gives, for each rule, the discounted loss of Lecture 10, \(\tfrac12\sum_t\beta^t(\pi_t^2+\alpha_xx_t^2)\) with \(\alpha_x=\kappa/\epsilon\), along the path after one shock, computed with the linear solution and with Occbin (in \(\%^2\), that is \(10^{-4}\) in decimals squared).

| Shock (pp) | \(\phi_\pi\) | Quarters at bound | Rate, linear (%) | Gap, Occbin (%) | Loss, linear (\(10^{-4}\)) | Loss, Occbin (\(10^{-4}\)) | Ratio |
|-----------:|-------------:|------------------:|-----------------:|----------------:|---------------------------:|---------------------------:|------:|
|         -1 |          1.5 |                 4 |        \(-1.79\) |       \(-3.02\) |                       2.20 |                       3.52 |   1.6 |
|         -1 |            3 |                 2 |        \(-1.30\) |       \(-0.78\) |                       0.31 |                       0.36 |   1.2 |
|         -1 |            5 |                 1 |        \(-1.16\) |       \(-0.36\) |                       0.09 |                       0.10 |   1.1 |
|         -1 |           10 |                 1 |        \(-1.08\) |       \(-0.16\) |                       0.02 |                       0.02 |   1.1 |
|         -2 |          1.5 |                 8 |        \(-3.57\) |      \(-21.22\) |                       8.81 |                      99.96 |  11.4 |
|         -2 |            3 |                 6 |        \(-2.59\) |       \(-8.09\) |                       1.25 |                      11.54 |   9.3 |
|         -2 |            5 |                 6 |        \(-2.32\) |       \(-5.54\) |                       0.37 |                       4.46 |  12.0 |
|         -2 |           10 |                 5 |        \(-2.15\) |       \(-4.17\) |                       0.08 |                       2.02 |  24.9 |



<div class="remark" markdown="1">

**Read this first**

**The stronger rule is better, and by more than the linear solution says.** At a shock of 2 points the loss under \(\phi_\pi=1.5\) is 99.96 against 4.46 under \(\phi_\pi=5\): the strong rule’s loss is lower by a factor of 22. The linear solutions give a factor of 24. At 1 point the factor is 35 with Occbin and 24 in the linear solution. Even the strong rule hits the bound, for 6 quarters at 2 points, but for fewer quarters than the weak rule (8). I did not decompose why. The answer to the question of Lecture 23 is therefore yes, for this shock and this model.

**What this does not show.** It is the loss from one shock at one date, not an unconditional welfare, and not a comparison in the stochastic model of Lecture 23, where the bound would also change average outcomes. A response to the gap helps too: with \(\phi_\pi=1.5\) and \(\phi_x=0\) the bound binds for 9 quarters and the loss is 144.1, with \(\phi_x=0.5\) for 7 quarters and the loss is 43.9, against 99.96 with \(\phi_x=0.125\).

</div>



## A second steady state

Lecture 11 asked whether nonlinearities such as the bound could create new indeterminacy. Occbin cannot answer, because it linearises around one steady state. Here is what a nonlinear look at the *steady states* says. With the rule \(R=\max\{1,\beta^{-1}\pi^{\phi_\pi}(Y/\bar Y)^{\phi_x}\}\) in the model of Lecture 23 (file `nkw_zlb.mod`, with Calvo pricing in levels), the Euler equation in steady state is \(1=\beta R/\pi\). There are two solutions. One is the target: \(\pi=1\), \(R=1/\beta\). The other has the bound binding, \(R=1\), and so \(\pi=\beta\): inflation of \(-1.000\)% per quarter (\(-4.00\)% annualised), and the rule indeed asks for a rate below one there (the rule’s value is 0.9946).



<div class="remark" markdown="1">

**Read this first**

**Two ways to find it.** The closed form follows from the pricing equations: given \(\pi\), the price index gives the reset price, then dispersion \(\Delta\), marginal cost, and hours. At \(\pi=\beta\) it gives \(Y=\) 0.99673, \(\Delta=\) 1.00287, \(N=\) 0.99959. Dynare, started from five different guesses of \(\pi\) with no steady-state block, converges to the target in 3 of them and to the second steady state in 2, with the values 0.99959 for \(N\) and 1.00287 for \(\Delta\), and a residual of 5e-09 or smaller. Output at the second steady state is \(-0.327\)% below the target.

**What this does and does not show.** The Taylor principle does not rule out a second steady state in which the bound binds forever with persistent deflation. I did not study whether that point is locally determinate, or whether the economy could be led there by beliefs; I show only that it exists.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We solve the model with an occasionally binding zero lower bound using the piecewise-linear method of Guerrieri and Iacoviello (2015), implemented in Dynare’s `occbin`, and verify it against an independent solver. For a fall of 2 points per quarter in the natural rate (persistence 0.85) the bound binds for 8 quarters and the trough of the output gap is \(-21.22\)% against \(-2.04\)% in the linear solution. Occbin assumes no further shocks after the first; we do not report results of a stochastic simulation. Under the standard calibration the model also has a second steady state with inflation of \(-1.000\)% per quarter.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A `relax` tag without a `name` tag:**

```text
ERROR: v_brk_2.mod: line 22, col 3 - line 23, col 26: An equation with a 'bind' or 'relax' tag must have a 'name' tag
ERRMSG: Dynare: preprocessing failed
```

**2. The constraint named differently in the model and in the block** (`’zlb’` against `’ZLB’`):

```text
ERROR: v_brk_3.mod: line 38, col 1 - line 40, col 4: No equation has been declared for constraint 'zlb'
ERRMSG: Dynare: preprocessing failed
```

**3. A missing semicolon in the constraint block:**

```text
ERROR: v_brk_4.mod: line 39, cols 28-32: syntax error, unexpected RELAX
ERRMSG: Dynare: preprocessing failed
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors: Dynare finishes, and gives no path or a wrong one**

**Silent error 1: the surprise shock declared after `occbin_setup`.** Dynare 6.0 solved without complaint; every variable was zero in every quarter, because the shock sequence had been read before the shock was declared. The cure is to put the `shocks(surprise)` block before `occbin_setup`.

**Silent error 2: a simulation window shorter than the episode.** With `simul_periods=5` and a shock that binds for 8 quarters, the solver returned a path of 5 quarters, all at the bound; error flag 0. A reader who counts the quarters at the bound would conclude 5. The trough of the gap (\(-21.22\)%) is correct because it occurs early.

**Silent error 3: no path, and no message.** Three variants gave no path but no error message either: Dynare prints nothing and stores an error code in `oo_.occbin.simul.error_flag`. The bound set at the steady-state rate (“`bind i < 0; i = 0`”) gave code 311; the bound condition shifted slightly from the equation that is imposed (`bind i < -ibar-0.001`) gave 313; and a block with no `relax` expression gave 313. From the Dynare source, 311 means “did not converge” and 313 an infinite loop of guessed regimes. I did not investigate the third case further.

**Silent error 4: forgetting the bound altogether.** The linear solution solves, and passes every check of Part II; at a shock of 2 points it says the gap falls by \(-2.04\)% and the rate to \(-3.57\)%, when the bound would hold it at 1.01\(\,\)% below its steady state. Only the sign of the rate is a clue.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Occbin assumes no future shocks. Does it matter?”* It does if the probability of hitting the bound again is not small; the stochastic nonlinear solution of Lecture 25 would answer that, for a smaller model.

2.  *“Are the magnitudes credible?”* No claim is made. They are large because the shock is persistent and the model has no damping mechanism.

3.  *“What about forward guidance and asset purchases at the bound?”* Lecture 11 computed the first; at the bound it changes, and I did not redo it.

4.  *“Is the second steady state relevant?”* I show that it exists, not that it matters.

5.  *“Why not solve the nonlinear model globally?”* That is Lecture 25’s method, on a smaller model.

</div>





<div class="remark" markdown="1">

**Story: The longer winter**

Ayesha puts two lines on the whiteboard: the winter the rule promised and the winter the bound allows. The second is longer and deeper.

“So the straight line was too kind,” says the Governor.

“About a shock this size, in a model this small,” says Ayesha. “I would not carry the number across the sea. I would carry the shape.”

“And the second steady state?”

“It exists. Whether the island can fall into it is a question I cannot answer yet.” The Governor looks at the whiteboard for a long time, frowning, and Ayesha sees that she is afraid. “Write that down,” she says, “in the report. Plainly.”

</div>





<div class="remark" markdown="1">

**Level up**

Occbin assumes the shock is a surprise and the rest of the future is certain. A global solution lets the household worry about the bound before it binds. Lecture 25 builds one in Python for a model with a known exact answer. **Predict:** will a global method beat second-order perturbation by a lot, or a little, in the Brock–Mirman model of Lecture 22?

</div>

## Problem set
1. In the three-equation model with \(\rho_r=0.85\) and a negative natural-rate shock, the linear solution has the policy rate \(-0.89\%\) after a \(-0.5\) pp shock and \(-1.79\%\) after \(-1.0\) pp. The steady-state net rate is \(1/\beta-1=1.01\%\) per quarter. At what shock size does the bound first bind, in the linear solution?
2. Explain why the gap under Occbin is \(-3.02\%\) for a \(-1\) pp shock, three times the linear gap of \(-1.02\%\), although the shock is only twice the \(-0.5\) pp shock that does not bind.
3. Describe the guess-and-verify algorithm: what is guessed, how is it checked, and when does it stop?
4. For a \(-2\) pp shock, the loss under Occbin is 99.96 at \(\phi_\pi=1.5\) and 2.02 at \(\phi_\pi=10\) (\(\times10^{-4}\)). Explain how a more aggressive rule reduces the damage from the bound.
5. Reproduce the table of Lecture 24 with Lab 24.1.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The linear rate scales with the shock: \(-0.89\%\) at \(-0.5\) pp, so the rate hits \(-1.01\%\) at about \(-0.5\times1.01/0.89=-0.57\) pp. Below this size the bound binds (for \(-0.5\) pp the Occbin and linear results are identical, as in the table, and for \(-1.0\) pp the bound binds for 4 quarters).

**2.** When the bound binds, the central bank cannot cut the rate, so the real rate is higher than it should be; the gap falls, expected inflation falls, and the real rate rises further. This feedback is nonlinear: the number of quarters at the bound rises from 4 to 7 to 8 to 11 as the shock grows, and the gap grows far more than the shock (\(-9.59\%\) at \(-1.5\) pp, \(-21.22\%\) at \(-2\) pp).

**3.** Guess the set of periods at the bound (for instance the periods where the linear rule would give a rate below the bound); solve the linear system treating the rate as fixed at the bound in those periods and as the Taylor rule in others; check whether the Taylor-rule rate is below the bound in exactly the guessed periods; update and repeat until the set stops changing. The lab's loop does exactly this.

**4.** With a stronger response to inflation, the central bank leaves the bound sooner (5 quarters at \(\phi_\pi=10\) against 8 at 1.5) and the fall in expected inflation is smaller, which limits the real-rate increase; the loss is then much smaller.

**5.** The lab prints the same rows as the lecture's table, with the same number of quarters at the bound (0, 0, 4, 7, 8, 11).
</details>

## Computational lab

### Lab 24.1 — The zero lower bound by guess-and-verify

*Data:* simulated. *Software:* Octave or MATLAB.

1. Solve the linear model after a negative natural-rate shock.
2. Guess the bound periods from the sign of the linear rate, solve the piecewise problem, update the guess, repeat until it is stable.
3. Report quarters at the bound, the rate, gap and inflation in both solutions for shocks of \(-0.2,-0.5,-1,-1.5,-2,-3\) pp.

*Starter*

```matlab
beta=0.99; sigma=1; phi=1; theta=0.75; phip=1.5; phix=0.125; rho=0.85; T=80;
lambda=(1-theta)*(1-beta*theta)/theta; kappa=lambda*(sigma+phi); ibar=1/beta-1;
% unknowns: pi_1..pi_T, x_1..x_T. Rows: Phillips curve; IS curve with either the rule or i = -ibar.
% TODO: function solve_path(shock, bound) -> pi, x, i ; loop: bound = (phip*pi + phix*x < -ibar) until it stops changing
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab24_zlb.m`*

```matlab
% Lab 24: zero lower bound by guess-and-verify (the piecewise-linear logic of Occbin), own code, no Dynare
beta=0.99; sigma=1; phi=1; theta=0.75; phip=1.5; phix=0.125; rho=0.85;
lambda=(1-theta)*(1-beta*theta)/theta; kappa=lambda*(sigma+phi); ibar=1/beta-1; T=80;
function [pi_,x,i,bound] = solve_path(shock, bound, beta, kappa, sigma, phip, phix, rho, ibar, T)
  n = 2*T; M = zeros(n); rhs = zeros(n,1);                 % unknowns pi_1..pi_T, x_1..x_T
  for t = 1:T
    rn = shock*rho^(t-1);
    r = 2*t-1;                                             % Phillips curve
    M(r,t) = 1; M(r,T+t) = -kappa; if t < T, M(r,t+1) = -beta; end
    r = 2*t;                                               % IS curve with i_t substituted
    M(r,T+t) = 1; if t < T, M(r,T+t+1) = -1; M(r,t+1) = -1/sigma; end
    % x_t - x_{t+1} + (i_t - pi_{t+1} - rn)/sigma = 0
    if bound(t)
      rhs(r) = -(-ibar - rn)/sigma;                        % i_t = -ibar
    else
      M(r,t) = M(r,t) + phip/sigma; M(r,T+t) = M(r,T+t) + phix/sigma; rhs(r) = rn/sigma;
    end
  end
  z = M\rhs; pi_ = z(1:T); x = z(T+1:end);
  i = phip*pi_ + phix*x; i(bound) = -ibar;
end
printf('%8s %8s %6s | %9s %9s %10s | %9s %10s\n','shock','annual','qtrs','rate lin','gap lin','gap Occbin','pi lin','pi Occbin');
for s = [-0.2 -0.5 -1 -1.5 -2 -3]
  sh = s/100;
  [pl,xl,il] = solve_path(sh, false(T,1), beta,kappa,sigma,phip,phix,rho,ibar,T);
  b = (il < -ibar);
  for it = 1:200
    [po,xo,io,b0] = solve_path(sh, b, beta,kappa,sigma,phip,phix,rho,ibar,T);
    bn = (phip*po + phix*xo < -ibar);
    if all(bn == b), break; end
    b = bn;
  end
  printf('%8.1f %8.1f %6d | %9.2f %9.2f %10.2f | %9.2f %10.2f\n', s, 4*s, sum(b), 100*il(1), 100*xl(1), 100*xo(1), 100*pl(1), 100*po(1));
end
```

Output (GNU Octave):

```text
shock   annual   qtrs |  rate lin   gap lin gap Occbin |    pi lin  pi Occbin
    -0.2     -0.8      0 |     -0.36     -0.20      -0.20 |     -0.22      -0.22
    -0.5     -2.0      0 |     -0.89     -0.51      -0.51 |     -0.55      -0.55
    -1.0     -4.0      4 |     -1.79     -1.02      -3.02 |     -1.11      -1.69
    -1.5     -6.0      7 |     -2.68     -1.53      -9.59 |     -1.66      -4.66
    -2.0     -8.0      8 |     -3.57     -2.04     -21.22 |     -2.21     -10.14
    -3.0    -12.0     11 |     -5.36     -3.06     -61.94 |     -3.32     -29.87
```

These are the lecture's numbers for the Occbin solution of `zlb.mod` (for example, gap \(-3.02\%\) and inflation \(-1.69\%\) for the \(-1\) pp shock, with 4 quarters at the bound). Writing the algorithm yourself is a useful independent check of Occbin: the lecture's own checks find gaps of order \(10^{-13}\) between Occbin and an independent solver in 16 cases.
</details>

### Lab 24.2 — Occbin in Dynare

Run `zlb.mod` with `occbin_setup` and `occbin_solver`. Compare with Lab 24.1, then run `nkw_zlb.mod` to find the two steady states (the target steady state and the deflationary steady state at \(\pi=\beta\)) and verify that output at the second one is 0.327% lower than at the first, as the lecture reports.

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 24, *The Zero Lower Bound*, in *From Decision to Dynamics* (PDF, page 158)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=158) · [Part VI, Solving the Model Well](../../../dsge-book/index.html#part-VI)

**Dynare models:** [`zlb.mod`](../code/dynare/zlb.mod) · [`nkw_zlb.mod`](../code/dynare/nkw_zlb.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab24_zlb.m`](../code/labs/lab24_zlb.m)

**Run scripts:** [`an_ch24.py`](../code/scripts/an_ch24.py) · [`run_ch24.m`](../code/scripts/run_ch24.m) · [`run_ch24a.m`](../code/scripts/run_ch24a.m) · [`run_ch24b.m`](../code/scripts/run_ch24b.m) · [`run_ch24c.m`](../code/scripts/run_ch24c.m) · [`run_ch24d.m`](../code/scripts/run_ch24d.m)

**DSGE Guide:** [The Zero Lower Bound with OccBin](../../../dsge-guide/zlb.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=m-zlb">Zero lower bound</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/07-monetary-policy.html">Advanced Macroeconomics, Lecture 7: Monetary Policy: Rules, Commitment, and the Effective Lower Bound</a> · <a href="../../monetary-economics/lectures/10-zlb-unconventional-policy.html">Monetary Economics, Lecture 10: The Zero Lower Bound and Unconventional Policy</a></p></div>

<!--/course-links-->

## Further reading
- Eggertsson, G. and M. Woodford (2003), "The Zero Bound on Interest Rates and Optimal Monetary Policy," *Brookings Papers on Economic Activity*.
- Guerrieri, L. and M. Iacoviello (2015), "OccBin: A Toolkit for Solving Dynamic Models with Occasionally Binding Constraints Easily," *Journal of Monetary Economics*.
- Christiano, L., M. Eichenbaum and S. Rebelo (2011), "When Is the Government Spending Multiplier Large?," *Journal of Political Economy*.
- Benhabib, J., S. Schmitt-Grohé and M. Uribe (2001), "The Perils of Taylor Rules," *Journal of Economic Theory*.
