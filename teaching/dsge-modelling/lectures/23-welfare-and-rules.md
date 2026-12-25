# Lecture 23 — Welfare and Rules

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Compute the household's own lifetime welfare from a second-order solution of the sticky-price model written in levels, and compare it with the quadratic loss of Lecture 10.
- Explain the roles of price dispersion, the steady-state distortion and risk in a welfare calculation.
- Read a table that ranks rules by loss and by welfare cost, and say when the rankings agree.
- State how the approximation error of the quadratic loss grows with the size of the shocks.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** Lecture 10 ranked monetary rules with a quadratic loss function. If we compute the household’s own lifetime utility from a second-order solution, do we get the same ranking?\
**Model:** the sticky-price economy of Lecture 10 written in levels (Calvo pricing, price dispersion, log utility), with a cost-push shock and a Taylor rule; once with an efficient steady state and once with a distorted one.\
**Data:** none; calibration only, illustrative. **Software:** Dynare 6.0 on Octave (`nkw.mod`), order 2 with pruning.\
**Verified in this lecture:** agreement with the numbers of Lecture 10, an analytic quadratic loss, a simulation of the pruned solution, and a closed-form steady state.

</div>





<div class="remark" markdown="1">

**Story: Two ways to count a loss**

The Governor has read Lecture 10. “You told me a Taylor rule with a strong response to inflation does well,” she says. “Your loss function is an approximation. Is it an approximation of the thing I care about, or of something else?”

Ayesha says what she has. “The loss is what you get from the household’s utility if you expand it to second order around an efficient steady state. If the steady state is efficient it is the same thing, to second order. If it is not, I do not know.”

“Then find out,” says the Governor, a little sharply, “before I lend my name to a rule.” Ayesha feels the weight of it and swallows.

</div>



## Meet the rule-maker

**The household** has utility \(\log C_t-N_t^{1+\varphi}/(1+\varphi)\) with \(\varphi=1\). **Bakers** reset prices with probability \(1-\theta\) each quarter (Calvo), so relative prices drift apart and *price dispersion* \(\Delta_t\) wastes labour. **The Governor** follows \(R_t=\beta^{-1}\pi_t^{\phi_\pi}(Y_t/\bar Y)^{\phi_x}\). A **cost-push wedge** \(u_t=\rho_uu_{t-1}+\varepsilon_t\), with \(\rho_u=0.5\) and standard deviation \(1\%\), raises bakers’ marginal cost without changing real resources, so that it does not move the efficient allocation. This is the shock of Lecture 10, now inside a model with a full set of equations.

## The problem written out, and read back

With technology fixed at one, and writing \(\epsilon=6\) for the elasticity of substitution, the equations are 

\[\begin{aligned}
\tfrac1{C_t}&=\beta R_t\,\mathbb{E}_t\tfrac{1}{C_{t+1}\pi_{t+1}}, & Y_t&=N_t/\Delta_t,\qquad C_t=Y_t,\\
mc_t&=(1-\tau)\,C_tN_t^{\varphi},\\
F^1_t&=mc_t\,e^{u_t/\lambda}\,\tfrac{Y_t}{C_t}+\beta\theta\,\mathbb{E}_t\pi_{t+1}^{\epsilon}F^1_{t+1}, &
F^2_t&=\tfrac{Y_t}{C_t}+\beta\theta\,\mathbb{E}_t\pi_{t+1}^{\epsilon-1}F^2_{t+1},\\
p^*_t&=\tfrac{\epsilon}{\epsilon-1}\,F^1_t/F^2_t, & 1&=\theta\pi_t^{\epsilon-1}+(1-\theta)(p^*_t)^{1-\epsilon},\\
\Delta_t&=(1-\theta)(p^*_t)^{-\epsilon}+\theta\pi_t^{\epsilon}\Delta_{t-1}, &
W_t&=\log C_t-\tfrac{N_t^{1+\varphi}}{1+\varphi}+\beta\mathbb{E}_tW_{t+1}.
\end{aligned}\]

 Read the pricing pair as: *“a baker who can reset today looks at costs now and in all the future quarters in which the price may still be stuck, and marks up the weighted average.”* \(\tau\) is an employment subsidy. With \(\tau=1-(\epsilon-1)/\epsilon\) the average markup is exactly offset, and the steady state is **efficient**: \(C=N=1\). With \(\tau=0\) the steady state is **distorted**: output is too low by the markup. The variable \(W_t\) is lifetime utility, defined recursively so that Dynare can compute its mean.



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** The cost-push wedge is a modelling device, not a measured shock: here it is a wedge in the pricing equation that costs no real resources. A shock with 1% standard deviation in the Phillips curve is large by the standards of data on inflation, and is used because it is Lecture 10’s. Welfare is that of a representative household; nothing here says who gains and who loses, which Lecture 33 will.

</div>



## The count and the calibration

There are 14 endogenous variables (\(C,N,Y,\Delta,\pi,p^*,R,F^1,F^2,W,u,mc\), and \(\log\pi\) and \(\log Y\) for reporting) and 14 equations: the Euler equation, production, the resource constraint, marginal cost, two pricing equations, the reset price, the price index, dispersion, the rule, lifetime utility, the shock, and the two definitions. There is one shock.

|                     |        |                       |                 |
|:--------------------|:-------|:----------------------|:----------------|
| \(\beta\)           | 0.99   | \(\theta\)            | 0.75            |
| \(\varphi\)         | 1      | \(\epsilon\)          | 6               |
| \(\rho_u\)          | 0.5    | sd of \(\varepsilon\) | 1%              |
| \(\phi_\pi,\phi_x\) | varied | \(\tau\)              | efficient, or 0 |

*Illustrative calibration, the standard one of this course. Rates are quarterly.*

## The Dynare file

```matlab
// nkw.mod -- nonlinear New Keynesian model with Calvo pricing and a cost-push (markup) shock,
// written in levels so that welfare can be computed at second order.
var C N Y Delta pi pstar R F1 F2 W u mcr lpi xg;
varexo e_u;
parameters beta phi theta epsl rho_u tau phipi phix lam Mbar Yss;

beta  = 0.99;
phi   = 1;
theta = 0.75;
epsl  = 6;
rho_u = 0.5;
tau   = 1 - (epsl-1)/epsl;      // employment subsidy that removes the markup distortion (efficient steady state)
phipi = 1.5;
phix  = 0.125;
lam   = (1-theta)*(1-beta*theta)/theta;
Mbar  = epsl/(epsl-1);
Yss   = (1/((1-tau)*Mbar))^(1/(1+phi));

model;
  1/C = beta*R/(C(+1)*pi(+1));                                   // Euler equation
  Y = N/Delta;                                                   // production (technology = 1) with price dispersion
  C = Y;                                                         // resource constraint
  mcr = (1-tau)*C*N^phi;                                         // real marginal cost (after subsidy)
  F1 = mcr*exp(u/lam)*Y/C + beta*theta*pi(+1)^epsl*F1(+1);                  // pricing: numerator (cost-push wedge exp(u/lam) on marginal cost)
  F2 = Y/C + beta*theta*pi(+1)^(epsl-1)*F2(+1);                  // pricing: denominator
  pstar = Mbar*F1/F2;                                            // optimal reset price
  1 = theta*pi^(epsl-1) + (1-theta)*pstar^(1-epsl);              // price index
  Delta = (1-theta)*pstar^(-epsl) + theta*pi^epsl*Delta(-1);     // price dispersion
  R = (1/beta)*pi^phipi*(Y/Yss)^phix;                            // Taylor rule
  W = log(C) - N^(1+phi)/(1+phi) + beta*W(+1);                   // lifetime utility
  u = rho_u*u(-1) + e_u;
  lpi = log(pi);
  xg  = log(Y);
end;

steady_state_model;
  N = (1/((1-tau)*Mbar))^(1/(1+phi));
  Y = N; C = N; Delta = 1; pi = 1; pstar = 1; R = 1/beta; u = 0;
  mcr = (1-tau)*C*N^phi;
  F1 = mcr*Y/C/(1-beta*theta);
  F2 = Y/C/(1-beta*theta);
  W = (log(C) - N^(1+phi)/(1+phi))/(1-beta);
  lpi = 0; xg = log(Y);
end;

shocks;
  var e_u; stderr 0.01;
end;

check;
stoch_simul(order=2, pruning, irf=0, nograph) lpi xg W C N;
```

The steady state is given in closed form in the `steady_state_model` block. Two commands do the new work. `pruning` keeps the second-order simulation stable (Lecture 22). The command `stoch_simul(order=2, pruning, …)` with a variable list prints the *theoretical* means and variances of the pruned system, among them the mean of \(W\).

### How we know the model is right {#how-we-know-the-model-is-right .unnumbered}

| Check                       | (1.5, 0.125) |      (5, 0) |     (10, 0) |
|:----------------------------|-------------:|------------:|------------:|
| Sim. mean \(W\) (T=100,000) |  \(-50.846\) | \(-50.371\) | \(-50.373\) |
| Theory mean \(W\)           |  \(-50.846\) | \(-50.371\) | \(-50.373\) |

1.  **The first-order solution is Lecture 10’s.** For the benchmark rule (\(\phi_\pi=1.5,\phi_x=0.125\)) the impact response of inflation to a one-point cost-push shock is 1.2826 and of the gap \(-2.0522\); the table of Lecture 10 gives 1.28 and \(-2.05\). The standard deviations are 1.48% and 2.37% (Lecture 10: 1.48 and 2.37), and the loss with Lecture 10’s weights is 1.177 (Lecture 10: 1.177). Two different files, the same numbers.

2.  **A closed-form steady state.** For \(\tau=0\) the labour supply and the Phillips curve give \(N=((\epsilon-1)/\epsilon)^{1/(1+\varphi)}=(5/6)^{1/2}\), which is 0.9128709292; Dynare gives 0.9128709292.

3.  **Simulation against theory.** I simulated the pruned second-order solution for 100000 quarters. The mean of \(W\) from the simulation equals the theoretical mean to within 0.000 for the three rules in the table, and the simulated standard deviations of inflation and of output are within 0.2% and 0.2% of the theoretical ones.

4.  **An analytic benchmark for the welfare cost.** In the efficient case the second-order welfare cost should be close to \(\tfrac12\big[(\epsilon/\lambda)\mathrm{var}(\pi)+(1+\varphi)\mathrm{var}(x)\big]\), with \(\lambda=(1-\theta)(1-\beta\theta)/\theta\), evaluated at the first-order variances (Woodford, 2003). The ratio of the two across the 11 rules in the next section lies between 1.005 and 1.036.

I did not write a hand-linearised second derivation of this model beyond the comparison with Lecture 10’s.

## Reading the output

| \(\phi_\pi\) | \(\phi_x\) | sd \(\pi\) (%) | sd \(x\) (%) | Ch. 10 loss (\(\%^2\)) | Welfare cost (% of \(C\)) | \(E[C]\) | \(W-\bar W\), distorted |
|-------------:|-----------:|---------------:|-------------:|-----------------------:|--------------------------:|---------:|------------------------:|
|          1.1 |          0 |           1.62 |         1.95 |                  1.373 |                     0.992 |   0.9888 |                  -1.012 |
|         1.25 |          0 |           1.51 |         2.27 |                  1.220 |                     0.881 |   0.9904 |                  -0.896 |
|          1.5 |          0 |           1.36 |         2.72 |                  1.032 |                     0.744 |   0.9924 |                  -0.751 |
|            2 |          0 |           1.13 |         3.40 |                  0.806 |                     0.578 |   0.9950 |                  -0.573 |
|            3 |          0 |           0.85 |         4.23 |                  0.615 |                     0.439 |   0.9978 |                  -0.416 |
|            5 |          0 |           0.56 |         5.07 |                  0.526 |                     0.372 |   0.9999 |                  -0.332 |
|           10 |          0 |           0.31 |         5.82 |                  0.532 |                     0.374 |   1.0013 |                  -0.318 |
|          1.5 |      0.125 |           1.48 |         2.37 |                  1.177 |                     0.849 |   0.9910 |                  -0.860 |
|          1.5 |        0.5 |           1.71 |         1.71 |                  1.498 |                     1.083 |   0.9883 |                  -1.096 |
|          1.5 |          1 |           1.86 |         1.24 |                  1.760 |                     1.274 |   0.9867 |                  -1.279 |
|            3 |      0.125 |           0.97 |         3.88 |                  0.684 |                     0.489 |   0.9967 |                  -0.474 |

*Rules in order: the \(\phi_x=0\) rules first, then the rules with a response to the gap. “Welfare cost” is the permanent percentage of consumption that would make the household as well off as in the efficient steady state without shocks, per quarter, computed from the second-order mean of \(W\) as \(\exp\big((1-\beta)(\bar W-E[W])\big)-1\). The last column is \(E[W]\) minus the deterministic steady-state value of \(W\) in the distorted economy.*

![Left: the cost of the rule, from the second-order solution and from the quadratic loss. Middle: welfare relative to the best rule on the grid, efficient and distorted steady states. Right: mean consumption. Dynare 6.0.](../figs/ch23_wf_cost.png)



<div class="remark" markdown="1">

**Read this first**

**The ranking is the same, in an efficient economy.** By Lecture 10’s loss the order of the \(\phi_x=0\) rules, best first, is \(\phi_\pi=5,10,3,2,1.5,1.25,1.1\). By second-order welfare it is the same. The welfare cost falls from 0.744% of consumption at \(\phi_\pi=1.5\) to 0.372% at 5. The quadratic loss gives 0.368% at 5. The two agree to within a few percent of the cost, as the analytic argument says they should.

**But the best rules are a near tie, and the answer is sensitive.** At \(\phi_\pi=5\) and 10 the costs are 0.372% and 0.374%: the difference in \(E[W]\) is \(+0.0019\) utils, half a percent of the cost itself. In the efficient economy 5 beats 10 at every shock size I tried (0.25%, 1%, 3%); the gap grows from \(+0.00012\) to \(+0.00188\) to \(+0.01695\) utils.

**In the distorted economy the ranking changes.** With \(\tau=0\) the sample of rules has the same variances (the first-order dynamics are the same) and so the quadratic loss ranks them as before. Second-order welfare puts \(\phi_\pi=10\) *above* 5 (difference \(-0.0145\) utils for 5 minus 10). A loss function that looks only at the variances of inflation and the gap cannot see this: it does not know that a more volatile economy with dispersion in prices also produces less on average. In the distorted economy the mean of \(\log Y\) is \(-9.92\)% at \(\phi_\pi=1.5\), \(-9.25\)% at 5 and \(-9.16\)% at 10 (percent, \(\phi_x=0\)): it rises with \(\phi_\pi\). This is consistent with the story in the text, but I did not decompose the effect.

**Mean consumption is the wrong yardstick.** In the efficient economy \(E[C]\) keeps rising with \(\phi_\pi\) (0.9999 at 5 against 1.0013 at 10) while welfare peaks at 5, because hours also rise. A ranking by average consumption would choose the wrong rule.

</div>





<div class="remark" markdown="1">

**Read this first**

**Size of the shock.**

| Shock sd | \(\phi_\pi\) | \(\phi_x\) | Quadratic loss (% of \(C\)) | Second-order welfare cost (% of \(C\)) | Ratio |
|---------:|-------------:|-----------:|----------------------------:|---------------------------------------:|------:|
|    0.25% |          1.5 |      0.125 |                      0.0514 |                                 0.0529 | 1.028 |
|    0.25% |            5 |          0 |                      0.0230 |                                 0.0232 | 1.009 |
|    0.25% |           10 |          0 |                      0.0233 |                                 0.0233 | 1.003 |
|    1.00% |          1.5 |      0.125 |                      0.8228 |                                 0.8494 | 1.032 |
|    1.00% |            5 |          0 |                      0.3679 |                                 0.3719 | 1.011 |
|    1.00% |           10 |          0 |                      0.3721 |                                 0.3738 | 1.005 |
|    3.00% |          1.5 |      0.125 |                      7.4050 |                                 7.9092 | 1.068 |
|    3.00% |            5 |          0 |                      3.3109 |                                 3.3973 | 1.026 |
|    3.00% |           10 |          0 |                      3.3490 |                                 3.4148 | 1.020 |

For \(\phi_\pi=5\) the ratio of the second-order cost to the quadratic loss is 1.009, 1.011 and 1.026 at the three shock sizes: the approximation is good, and gets worse as the shock grows. The ranking of 5 above 10 is unchanged.

</div>



## How to write it



<div class="remark" markdown="1">

**How to write it**

*“We rank simple monetary rules by the household’s lifetime utility, computed as the mean of a recursively defined welfare variable from a second-order, pruned solution, and report the cost as the permanent percentage of consumption that would make the household indifferent. In an economy with an efficient steady state the ranking coincides with that of the quadratic loss function (best at \(\phi_\pi=5\) among rules with \(\phi_x=0\), with a welfare cost of 0.372% of consumption per quarter). With a distorted steady state the quadratic loss and welfare disagree on the ranking of the two strongest rules. We did not compute optimal policy under commitment or discretion at second order.”*

</div>



## Why did it break?



<div class="remark" markdown="1">

**What breaks silently: Loud errors, with the real messages**

**1. A misspelt option** (`prunning`):

```text
ERROR: v_brk_1.mod: line 51, cols 22-29: syntax error, unexpected NAME
ERRMSG: Dynare: preprocessing failed
```

**2. A missing bracket:**

```text
ERROR: v_brk_2.mod: line 28, col 59: syntax error, unexpected ';', expecting COMMA or ')'
ERRMSG: Dynare: preprocessing failed
```

**3. The shock’s equation deleted:**

```text
ERROR: e_u not used in model block. To bypass this error, use the `nostrict` option. This may lead to crashes or unexpected behavior.
ERRMSG: Dynare: preprocessing failed
```

</div>





<div class="remark" markdown="1">

**What breaks silently: Silent errors, which solve and look reasonable**

**Silent error 1: welfare from a first-order solution.** Ask for order 1 and the mean of \(W\) is the deterministic steady-state value, \(-50.0\), for every rule: the differences are 0.000000, so every rule ties. The solution is correct; it simply cannot rank anything. Dynare prints no warning.

**Silent error 2: the cost-push shock in the wrong place.** My first version of the file put the wedge in the reset-price equation of this quarter, \(p^*_t=\frac{\epsilon}{\epsilon-1}e^{u_t/\lambda}F^1_t/F^2_t\), and not in the marginal cost inside the discounted sum. It solved. The model was fine by the checks of Dynare, and the ranking even came out the same (best rule \(\phi_\pi=\) 5); but the standard deviation of inflation was 3.75% against 1.48%, and the welfare cost of the benchmark rule 5.172% against 0.849%. The comparison with Lecture 10 is the check that caught it.

**Silent error 3: forgetting the subsidy.** With \(\tau=0\) left in place, everything solves and the best rule on the grid moves from 5 to 10. Whether that is an error depends on which economy one meant to study. The reader of the paper cannot tell unless the steady state is reported.

**Silent error 4: ranking by mean consumption**, as above.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Is the ranking by welfare conditional on the initial state?”* I report the unconditional mean. The cost of the transition from the deterministic steady state is a different object (Schmitt-Grohé and Uribe, 2007) and I did not compute it.

2.  *“Why simple rules? What about optimal policy?”* Lecture 10 solves optimal policy by a linear-quadratic method. Computing it at second order would require a Ramsey solution with a distorted steady state, which I did not do.

3.  *“Is the shock realistic?”* No: it is large and illustrative; the table of shock sizes is there for that reason.

4.  *“Why is the efficient steady state needed?”* For the loss function to approximate welfare. The comparison with the distorted case is the evidence in this lecture, for one model.

5.  *“How big is the near tie compared with parameter uncertainty?”* Very small; I would not report a preference between 5 and 10 in the efficient case.

</div>





<div class="remark" markdown="1">

**Story: A rule written in the margin**

Ayesha brings the Governor a table with two columns that agree except in one place. The Governor reads it twice, and her shoulders ease.

“So the old ranking was right,” she says.

“It was right where the old approximation applies,” says Ayesha. “Where it does not, it can be wrong. The difference is small here. I would not promise it is small elsewhere.”

“And the rate?” asks the Governor. “Responding five times to inflation means the rate moves five times as much. What does it do when it hits zero?”

Ayesha does not have the answer, and the Governor’s worry is catching. She writes it down.

</div>





<div class="remark" markdown="1">

**Level up**

Every rule in this lecture lets the interest rate go below zero, as far as the equations take it. Lecture 24 adds the constraint \(R_t\geq 1\). **Predict:** will the rule with \(\phi_\pi=5\) still be better than the rule with \(\phi_\pi=1.5\) when the rate cannot fall below zero?

</div>

## Problem set
1. Explain why second-order accuracy is needed for welfare: why does a first-order solution give the same expected utility for every rule?
2. In the table, the welfare cost (% of consumption) falls from 0.992 at \(\phi_\pi=1.1\) to 0.372 at \(\phi_\pi=5\) and then rises to 0.374 at \(\phi_\pi=10\). Compare with the quadratic loss in Lecture 10 and state whether the ranking is the same.
3. At a shock standard deviation of 1%, the ratio of the second-order welfare cost to the quadratic loss is 1.032 for \(\phi_\pi=1.5\) and 1.005 for \(\phi_\pi=10\). At 3% it is 1.068 and 1.020. What does this say about the quadratic approximation?
4. Explain why \(E[C]\) rises with \(\phi_\pi\) (0.9888 at 1.1 to 1.0013 at 10) and why a rule with \(E[C]\) above one can still be worse in welfare.
5. In the distorted steady state (\(\tau=0\)), why is the welfare ranking not necessarily the same as in the efficient one?

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Expected utility depends on the mean of the variables, and risk shifts the mean at second order. A first-order solution has the same mean (the steady state) for every rule, so it cannot distinguish rules by welfare; the effect of variances on welfare appears only at second order.

**2.** The welfare cost 0.992, 0.881, 0.744, 0.578, 0.439, 0.372, 0.374 follows the quadratic loss 1.373, 1.220, 1.032, 0.806, 0.615, 0.526, 0.532 (\(\phi_x=0\)); both have a minimum between \(\phi_\pi=5\) and 10 and are higher at 10 than at 5. The ranking of the rules in the table is the same.

**3.** The quadratic loss is a good approximation for small shocks (ratio 1.005 to 1.032 at 1%) and gets worse as shocks grow (up to 1.068 at 3%), and is worse for the weaker rule. The ranking was unchanged in the lecture, but the level of the welfare cost is understated by up to about 7% at 3%.

**4.** A stronger response to inflation lowers price dispersion and inflation variance, which raises average consumption (\(E[C]\) up to 1.0013 at \(\phi_\pi=10\)), but a rule that makes the output gap very variable lowers welfare through the effect of hours variance. This is why the welfare cost has a minimum at an intermediate \(\phi_\pi\) even though \(E[C]\) keeps rising.

**5.** In a distorted steady state the first-order terms of welfare do not vanish and the quadratic loss ceases to approximate welfare. The table's last column (\(W-\bar W\), distorted) is a second-order result for a distorted economy; the lecture shows the ranking for the rules tabulated is unchanged but does not claim it holds in general.
</details>

## Computational lab

### Lab 23.1 — Welfare from a second-order solution

*Software:* MATLAB or Octave with Dynare 6. File `nkw.mod`.

1. Run `nkw.mod` at `order=2` with `pruning` for a grid of \((\phi_\pi,\phi_x)\) and compute the unconditional mean of the household's lifetime utility \(W\) (as a recursive variable in the model).
2. Convert the difference into a welfare cost in % of consumption.
3. Compare with the quadratic loss of Lecture 10.

*Starter*

```matlab
dynare nkw noclearall
% oo_.mean contains the mean of each variable listed in stoch_simul (order 2 adds the risk correction)
% TODO: for each (phi_pi, phi_x): W_mean = oo_.mean(strmatch('W', M_.endo_names, 'exact'))
% TODO: welfare cost in % of C = 100*(1 - exp((1-beta)*(W - Wbar)))   (log utility)
```

<details class="solution" markdown="1"><summary>Expected results</summary>

Reported in Lecture 23 (Dynare 6.0 on Octave, order 2, pruned; shock sd 1%; efficient steady state unless noted):

| \(\phi_\pi\) | \(\phi_x\) | sd \(\pi\) | sd \(x\) | Lect. 10 loss | Welfare cost (% \(C\)) | \(E[C]\) | \(W-\bar W\), distorted |
|---|---|---:|---:|---:|---:|---:|---:|
| 1.1 | 0 | 1.62 | 1.95 | 1.373 | 0.992 | 0.9888 | −1.012 |
| 1.5 | 0 | 1.36 | 2.72 | 1.032 | 0.744 | 0.9924 | −0.751 |
| 3 | 0 | 0.85 | 4.23 | 0.615 | 0.439 | 0.9978 | −0.416 |
| 5 | 0 | 0.56 | 5.07 | 0.526 | 0.372 | 0.9999 | −0.332 |
| 10 | 0 | 0.31 | 5.82 | 0.532 | 0.374 | 1.0013 | −0.318 |
| 1.5 | 0.125 | 1.48 | 2.37 | 1.177 | 0.849 | 0.9910 | −0.860 |
| 1.5 | 1 | 1.86 | 1.24 | 1.760 | 1.274 | 0.9867 | −1.279 |

Ratio of the second-order welfare cost to the quadratic loss: 1.028 (shock sd 0.25%), 1.032 (1%), 1.068 (3%) for \((1.5,0.125)\); 1.009, 1.011, 1.026 for \((5,0)\); 1.003, 1.005, 1.020 for \((10,0)\). A simulation of 100,000 periods reproduces the theoretical mean of \(W\) (\(-50.846\), \(-50.371\), \(-50.373\) for the three rules checked).
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 23, *Welfare and Rules*, in *From Decision to Dynamics* (PDF, page 152)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=152) · [Part VI, Solving the Model Well](../../../dsge-book/index.html#part-VI)

**Dynare models:** [`nkw.mod`](../code/dynare/nkw.mod) · [all models by lecture](../index.html#dynare-models)

**Run scripts:** [`an_ch23.py`](../code/scripts/an_ch23.py) · [`run_ch23.m`](../code/scripts/run_ch23.m) · [`run_ch23a.m`](../code/scripts/run_ch23a.m) · [`run_ch23b.m`](../code/scripts/run_ch23b.m) · [`run_ch23c.m`](../code/scripts/run_ch23c.m) · [`run_ch23d.m`](../code/scripts/run_ch23d.m) · [`run_ch23e.m`](../code/scripts/run_ch23e.m) · [`run_ch23f.m`](../code/scripts/run_ch23f.m)

**DSGE Guide:** [Higher-Order Solutions and Welfare](../../../dsge-guide/higher.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=m-osr">Optimal simple rule</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../monetary-economics/lectures/07-policy-rules-frameworks.html">Monetary Economics, Lecture 7: Policy Rules and Frameworks</a></p></div>

<!--/course-links-->

## Further reading
- Schmitt-Grohé, S. and M. Uribe (2007), "Optimal Simple and Implementable Monetary and Fiscal Rules," *Journal of Monetary Economics*.
- Kim, J. and S. Kim (2003), "Spurious Welfare Reversals in International Business Cycle Models," *Journal of International Economics*.
- Benigno, P. and M. Woodford (2005), "Inflation Stabilization and Welfare: The Case of a Distorted Steady State," *Journal of the European Economic Association*.
- Woodford, M. (2003), *Interest and Prices*, ch. 6.
