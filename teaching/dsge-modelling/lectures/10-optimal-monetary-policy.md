# Lecture 10 — Optimal Monetary Policy

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Write the central bank's quadratic loss function with the weight \(\alpha_x=\kappa/\varepsilon\) implied by household utility, and say why the weight is not a free parameter.
- Add a cost-push shock that breaks the divine coincidence and creates a genuine trade-off between inflation and the output gap.
- Derive the optimal targeting rules under discretion, \(\kappa\pi_t+\alpha_xx_t=0\), and under commitment, \(\kappa\pi_t+\alpha_x(x_t-x_{t-1})=0\), and compare the four policies by impact responses and loss.
- Explain the stabilisation bias of discretion and why commitment makes the price level stationary.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** What is the best way for a central bank to respond to a cost-push shock, and does the ability to make binding promises matter?\
**Tools:** Quadratic loss function, targeting rules, Dynare’s `ramsey_model`.\
**Software:** Dynare (`cp_taylor.mod`, `cp_strict.mod`, `cp_disc.mod`, `cp_commit.mod`, `ramsey_commit.mod`).

</div>





<div class="remark" markdown="1">

**Story: The promise**

The bad harvest comes in the autumn. Prices jump, wages lag, and the Governor has a problem she cannot solve with one lever: if she raises the rate to stop prices, output collapses; if she lets prices run, the island pays for it later.

On the night of the announcement, the Governor, who has not slept, makes a promise. *For as long as it takes, I will keep the economy cool, until the price level is back where it was.* She does not like making it, and her hands are cold on the page. But bakers hear it, and they decide to raise their prices a little less. The promise does half the work before she has lifted a finger.

A year later, the harvest is good and the crisis is over. She stands at the window of her office and feels the temptation. *Why keep the economy cool now? Prices have stopped rising. The reason is gone.* She sees, with a clarity she did not want, that every incentive says: break the promise.

She also sees that the bakers, if they could read her mind, would not have believed the promise in the first place.

</div>



## The Governor’s problem: a loss function

A benevolent Governor cares about the welfare of Ayesha’s island. A second-order approximation of the household’s utility around the efficient steady state gives a simple quadratic **loss function** (Rotemberg and Woodford, 1997; Woodford, 2003): 

\[\mathcal{L}=\frac12\,\mathbb{E}_0\sum_{t=0}^\infty\beta^t\Big[\pi_t^2+\alpha_x\,x_t^2\Big],\qquad \alpha_x=\frac{\kappa}{\varepsilon}.\]

 Read it as a sentence: *“The island suffers from inflation, because prices drift apart and loaves are misallocated, and from a gap between output and its efficient level; and the weight on the gap is small, \(\kappa/\varepsilon=0.0286\) when \(\varepsilon=6\).”*

**The shock that creates a dilemma.** With the shocks of Lecture 8, the Governor can have both stable prices and a zero gap: if technology or preferences move, setting \(\pi_t=0\) is feasible *and* gives \(x_t=0\). (This is the “divine coincidence” of Blanchard and Galí, 2007.) To create a genuine trade-off, add a **cost-push shock** \(u_t\) to the Phillips curve: 

\[\pi_t=\beta\,\mathbb{E}_t\pi_{t+1}+\kappa x_t+u_t,\qquad u_t=\rho_u u_{t-1}+\varepsilon^u_t .\]

 This is the bad harvest: a rise in costs that is unrelated to demand. Now stable prices (\(\pi=0\)) require a gap of \(x=-u/\kappa\), a deep recession. We use \(\rho_u=0.5\) and a one-standard-deviation shock of 1%.

## Four policies

1.  **A Taylor rule** with \(\phi_\pi=1.5\) and \(\phi_x=0.125\) (Lecture 8’s benchmark).

2.  **Strict inflation targeting:** \(\pi_t=0\) every period.

3.  **Optimal policy under discretion.** The Governor re-optimizes every period and cannot bind her future self. Taking expectations as given, the first-order condition of minimizing \(\tfrac12(\pi^2+\alpha_x x^2)\) subject to the Phillips curve is 

\[\kappa\,\pi_t+\alpha_x\,x_t=0 .\]

 Read it as: *“lean against inflation by lowering the gap in proportion.”*

4.  **Optimal policy under commitment.** The Governor chooses the whole path once and for all. With a multiplier \(\gamma_t\) on each period’s Phillips curve, the first-order conditions give 

\[\alpha_x\,(x_t-x_{t-1})+\kappa\,\pi_t=0 .\]

 Read it as: *“lean against the *change* in the gap.”* Because \(\pi_t=-(\alpha_x/\kappa)(x_t-x_{t-1})\), adding up gives \(p_t=-(\alpha_x/\kappa)x_t\): the price level is a fixed multiple of the gap. The Governor commits to *bring the price level back*.

**Why this difference matters.** Under discretion, a price rise today is bygones: she accepts the new price level and tries only to control future inflation. Under commitment, she promises to reverse it. Bakers who believe the promise lower their prices today, which eases today’s dilemma.

**Counting.** Each version has four unknowns (\(\pi,x,i,u\)) and four equations: the Phillips curve, the IS curve (which determines \(i\) once \(x\) is known), the shock process, and the policy condition.

```matlab
// cp_commit.mod -- optimal policy under commitment (timeless targeting rule)
var pi x i u;
varexo e_u;
parameters beta kappa epsilon alpha_x rho_u phi_pi phi_x;
beta    = 0.99;
kappa   = 0.25*(1-0.99*0.75)/0.75*2;   // 0.1717, same as nk3.mod
epsilon = 6;
alpha_x = kappa/epsilon;               // loss-function weight on the output gap
rho_u   = 0.5;
phi_pi  = 0;
phi_x   = 0;

model;
  pi = beta*pi(+1) + kappa*x + u;      // Phillips curve with cost-push shock
  x  = x(+1) - (i - pi(+1));           // IS curve
  u  = rho_u*u(-1) + e_u;
  alpha_x*(x - x(-1)) + kappa*pi = 0;           // commitment: look at the CHANGE in the gap
end;

shocks;
  var e_u; stderr 0.01;
end;

check;
stoch_simul(order=1, irf=100, nograph) pi x i u;
```

**Two ways to check.** (1) For discretion, the solution can be found by hand: \(\pi_t=\delta u_t\), \(x_t=-(\kappa/\alpha_x)\delta u_t\) with \(\delta=\alpha_x/\big(\alpha_x(1-\beta\rho_u)+\kappa^2\big)=0.6515\). Dynare’s impact response is \(0.6515\) for inflation and \(-3.9088\) for the gap: the same. (2) For commitment, Dynare has a built-in command, `ramsey_model`, which solves the planner’s problem directly from the loss function (file `ramsey_commit.mod`). Its impact responses (\(0.4649\), \(-2.7896\) and \(0.2837\)) agree with the targeting rule to every digit shown. The two methods are different calculations, so agreement is strong evidence that both are right.



<div class="remark" markdown="1">

**Read this first**

**A note on my own tools.** Dynare also has a `discretionary_policy` command. In my test environment (Dynare 6.0 on Octave) it stopped with an internal error, so I used the hand-derived targeting rule above. If the command works on your installation, run it and compare with the numbers here.

</div>



## Reading the output

![Responses to a 1% cost-push shock under four monetary policies. Inflation and the interest rate are in percent per quarter; the price level is the cumulative sum of inflation (Dynare 6.0).](../figs/ch10_cp_irf.png)

|                            |           |           |          |             |                    |
|:---------------------------|----------:|----------:|---------:|------------:|-------------------:|
|                            | Inflation |       Gap |     Rate | Price level |               Loss |
|                            |  (impact) |  (impact) | (impact) |  (long run) | (after a 1% shock) |
| Taylor rule                |      1.28 | \(-2.05\) |     1.67 |   \(+2.57\) |              1.173 |
| Strict inflation targeting |      0.00 | \(-5.83\) |     2.91 |        0.00 |              0.645 |
| Discretion                 |      0.65 | \(-3.91\) |     2.28 |   \(+1.30\) |              0.573 |
| Commitment                 |      0.46 | \(-2.79\) |     0.28 |        0.00 |              0.380 |

*Inflation, gap and rate in % per quarter; price level in %; loss is \(\tfrac12\sum\beta^t(\pi_t^2+\alpha_x x_t^2)\) in %\(^2\).*



<div class="remark" markdown="1">

**Read this first**

**Reading the table.**

-   **Commitment wins, by a lot.** Its loss is 0.380 against 0.573 for discretion, about a third lower. This gap is the *stabilisation bias* of discretion: with no way to bind her future self, the Governor lets the shock do more damage.

-   **Commitment is front-loaded gently and back-loaded firmly.** The interest-rate rise on impact is tiny (0.28) because she relies on the promise: bakers lower their price increases, and inflation jumps only 0.46. But the gap is more negative later (at quarter 5 it is \(-0.54\) under commitment against \(-0.24\) under discretion): she keeps the economy cool *after* the shock has faded, in order to bring prices back.

-   **Look at the price-level panel.** Under discretion, the price level jumps and stays \(1.3\%\) higher forever. Under the Taylor rule, \(2.6\%\). Only commitment (and strict targeting) returns it to zero.

-   **Strict inflation targeting is not optimal.** Preventing any inflation requires a recession of \(5.8\%\), and the loss is higher than under discretion.

</div>



| Unconditional volatility (% per quarter) | sd(\(\pi\)) | sd(\(x\)) | sd(\(i\)) | Loss per period |
|:-----------------------------------------|------------:|----------:|----------:|----------------:|
| Taylor rule                              |        1.48 |      2.37 |      1.93 |           1.177 |
| Strict inflation targeting               |        0.00 |      6.73 |      3.36 |           0.647 |
| Discretion                               |        0.75 |      4.51 |      2.63 |           0.574 |
| Commitment                               |        0.51 |      4.21 |      1.02 |           0.383 |

The ranking is the same when we average over all shocks, not only after one: commitment, then discretion, then strict targeting, then the benchmark Taylor rule. Note how little the Governor has to *move* the interest rate under commitment (sd 1.02 against 2.63): a credible promise does her work for her.



<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “We compare four monetary policies in response to a one-percent cost-push shock. Under discretion, the central bank sets \(\kappa\pi_t+\alpha_x x_t=0\) each period; under commitment, it follows the timeless-perspective rule \(\alpha_x(x_t-x_{t-1})+\kappa\pi_t=0\), which implies price-level targeting. Commitment reduces the loss by about one third relative to discretion (0.38 against 0.57), because the promise to reverse the price-level rise lowers expected inflation and therefore inflation today.”

</div>





<div class="remark" markdown="1">

**What breaks silently: Three traps in optimal-policy models**

**1. Mixing up the timeless and the time-zero solution.** In the first period of a commitment problem there is no past gap, so \(x_{-1}=0\); the targeting rule above is then identical to the full Ramsey solution, as the agreement with `ramsey_model` shows. If your shock does not start from steady state, they differ.

**2. Forgetting the loss-function weight.** With \(\alpha_x=\kappa/\varepsilon\), the weight is not a free parameter: it comes from the household’s utility. Choosing \(\alpha_x\) “to taste” changes the ranking of policies and the interpretation of welfare.

**3. Reading the optimal rule as a rule the bank follows in practice.** A targeting rule describes the *outcome*; it does not tell the central bank which interest rate to set. In Dynare the interest rate adjusts to make the targeting rule hold. Whether a *simple instrument rule* can imitate it is a separate question; Lecture 11 starts on it.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Is commitment credible? Is there evidence that central banks keep promises of this kind?

2.  Optimal policy assumes the central bank knows the model exactly. What if the model is misspecified? (Lecture 32.)

3.  The loss function is an approximation around an efficient steady state. Does that hold if the steady state is distorted?

4.  Why does your central bank care about the output gap at all? What if it targets inflation only?

5.  The price-level rule requires a deep and prolonged cooling. Would that be politically credible?

</div>





<div class="remark" markdown="1">

**Story: The temptation**

Ayesha reads the table twice. Commitment, 0.38. Discretion, 0.57. She understands the difference, and also what the difference costs: the Governor’s best policy is one she will *want* to abandon.

She writes in her notebook: *“A promise is only worth anything if breaking it is hard.”* Underneath, after a moment, she adds: *“Institutions are how an economy ties its own hands.”*

She thinks about people she knows who have struggled to keep a promise they made in a bad moment, to someone who is no longer around to hold them to it. Perhaps that is why this lecture moves her more than she expected.

</div>





<div class="remark" markdown="1">

**Level up**

The Taylor rule did worst in this lecture, with \(\phi_\pi=1.5\). But a Taylor rule can be more aggressive. Before turning the page, predict: if the Governor responds to inflation much more strongly, say \(\phi_\pi=5\), will the loss under cost-push shocks fall below that of discretion?

</div>

## Problem set
1. Under discretion the Governor takes expectations as given and minimizes \(\pi_t^2+\alpha_xx_t^2\) subject to the Phillips curve. Derive \(\kappa\pi_t+\alpha_xx_t=0\).
2. Guess \(\pi_t=\delta u_t\), \(x_t=-(\kappa/\alpha_x)\delta u_t\) with \(u_t=\rho_uu_{t-1}+\varepsilon_t\) and find \(\delta\). Evaluate it for \(\rho_u=0.5\), \(\beta=0.99\), \(\kappa=0.1717\), \(\varepsilon=6\).
3. Show that the commitment rule \(\kappa\pi_t+\alpha_x(x_t-x_{t-1})=0\) implies \(p_t=-(\alpha_x/\kappa)x_t\), so that the price level is stationary after a transitory shock.
4. Why is strict inflation targeting worse than discretion here, even though it eliminates inflation?
5. Reproduce the lecture's table with Lab 10.1, including the price-level column.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Substituting the Phillips curve with expectations fixed, minimize \(\tfrac12(\pi_t^2+\alpha_xx_t^2)\) over \(x_t\) with \(\pi_t=\kappa x_t+\text{(terms taken as given)}\). The first-order condition is \(\kappa\pi_t+\alpha_xx_t=0\): lean against inflation by a gap of the opposite sign.

**2.** Because the shock is the only state, \(\mathbb{E}_t\pi_{t+1}=\rho_u\delta u_t\). The Phillips curve gives \(\delta u_t=\beta\rho_u\delta u_t-(\kappa^2/\alpha_x)\delta u_t+u_t\), so \(\delta=\alpha_x/[\alpha_x(1-\beta\rho_u)+\kappa^2]\). With \(\alpha_x=0.1717/6=0.0286\) this is \(0.6515\), so a 1% shock raises inflation by 0.65 and lowers the gap by \((\kappa/\alpha_x)\delta=3.91\) percentage points, the numbers in the lecture.

**3.** Cumulating \(\kappa\pi_s=-\alpha_x(x_s-x_{s-1})\) over \(s\le t\) and using \(p_t=\sum_{s\le t}\pi_s\) gives \(\kappa p_t=-\alpha_xx_t\) (with initial values at zero). Since \(x_t\to0\) after the shock, so does \(p_t\): the Governor promises to undo the price rise. The lab's price-level column is 0 for commitment and \(+1.30\) for discretion.

**4.** Keeping inflation at zero after a 1% shock requires a gap of \(-1/\kappa\cdot1=-5.8\%\), a deep recession, and the loss puts weight on the gap: 0.645 against 0.572 for discretion. Strict targeting puts all the weight on inflation, so it is not optimal when \(\alpha_x>0\).

**5.** The lab prints, for a 1% shock, Taylor: inflation 1.28, gap \(-2.05\), rate 1.67, price level 2.57, loss 1.173; strict: 0, \(-5.83\), 2.91, 0, 0.645; discretion: 0.65, \(-3.91\), 2.28, 1.30, 0.572; commitment: 0.46, \(-2.79\), 0.28, 0, 0.380.
</details>

## Computational lab

### Lab 10.1 — Four policies, one shock

*Data:* simulated. *Software:* Octave or MATLAB. Files `cp_policy.m`, `solve_lre.m`, `lre_add.m`.

1. Study how `cp_policy` writes the four policy rows (row 3 of the model).
2. For a 1% cost-push shock, compute the impact responses, the long-run price level (the sum of inflation) and the loss \(\tfrac12\sum\beta^t(\pi_t^2+\alpha_xx_t^2)\).
3. Compute the unconditional standard deviations and the loss per period by iterating the covariance \(\Sigma=P\Sigma P'+QQ'\).

*Starter*

```matlab
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6; H=400;
for kind = {'taylor','strict','disc','commit'}
  [P,Q,info] = cp_policy(kind{1});
  % TODO: z(:,1) = Q*1, iterate z(:,t) = P*z(:,t-1); report pi, x, i on impact, sum of pi, and the loss
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `cp_policy.m`*

```matlab
function [P,Q,info] = cp_policy(kind, phip, phix)
% CP_POLICY  cost-push model of Lecture 10 under four policies: 'taylor','strict','disc','commit'
% variables: pi x i u ; shock e_u (1 unit = 1 percentage point)
global A B C D
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6; rho=0.5; if nargin < 2, phip=1.5; phix=0.125; end
N=4; A=zeros(N); B=zeros(N); C=zeros(N); D=zeros(N,1);
lre_add(1,1,0,1); lre_add(1,1,+1,-beta); lre_add(1,2,0,-kappa); lre_add(1,4,0,-1);   % Phillips curve
lre_add(2,2,0,1); lre_add(2,2,+1,-1); lre_add(2,3,0,1); lre_add(2,1,+1,-1);          % IS
switch kind
  case 'taylor', lre_add(3,3,0,1); lre_add(3,1,0,-phip); lre_add(3,2,0,-phix);
  case 'strict', lre_add(3,1,0,1);
  case 'disc',   lre_add(3,1,0,kappa); lre_add(3,2,0,ax);
  case 'commit', lre_add(3,1,0,kappa); lre_add(3,2,0,ax); lre_add(3,2,-1,-ax);
end
lre_add(4,4,0,1); lre_add(4,4,-1,-rho); D(4)=-1;
[P,Q,info] = solve_lre(A,B,C,D);
end
```

*File `lab10_policy.m`*

```matlab
% Lab 10: four policies after a 1% cost-push shock
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6; H=400;
kinds = {'taylor','strict','disc','commit'}; lab = {'Taylor rule','Strict inflation targeting','Discretion','Commitment'};
printf('%-27s %9s %8s %7s %12s %8s\n','','pi(imp.)','gap','rate','price level','loss');
for k = 1:4
  [P,Q,info] = cp_policy(kinds{k});
  z = zeros(4,H); z(:,1) = Q*1;  for t = 2:H, z(:,t) = P*z(:,t-1); end
  loss = 0; for t = 1:H, loss = loss + beta^(t-1)*0.5*(z(1,t)^2 + ax*z(2,t)^2); end
  printf('%-27s %9.2f %8.2f %7.2f %12.2f %8.3f\n', lab{k}, z(1,1), z(2,1), z(3,1), sum(z(1,:)), loss);
end
printf('\nUnconditional volatility (sd of the shock = 1%%)\n');
printf('%-27s %7s %7s %7s %10s\n','','sd(pi)','sd(x)','sd(i)','loss/period');
for k = 1:4
  [P,Q,info] = cp_policy(kinds{k});
  S = zeros(4); for it = 1:3000, S = P*S*P' + Q*Q'; end
  s = sqrt(diag(S));
  printf('%-27s %7.2f %7.2f %7.2f %10.3f\n', lab{k}, s(1), s(2), s(3), 0.5*(S(1,1)+ax*S(2,2)));
end
```

Output (GNU Octave):

```text
pi(imp.)      gap    rate  price level     loss
Taylor rule                      1.28    -2.05    1.67         2.57    1.173
Strict inflation targeting      -0.00    -5.83    2.91        -0.00    0.645
Discretion                       0.65    -3.91    2.28         1.30    0.572
Commitment                       0.46    -2.79    0.28         0.00    0.380

Unconditional volatility (sd of the shock = 1%)
                             sd(pi)   sd(x)   sd(i) loss/period
Taylor rule                    1.48    2.37    1.93      1.177
Strict inflation targeting     0.00    6.73    3.36      0.647
Discretion                     0.75    4.51    2.63      0.574
Commitment                     0.51    4.21    1.02      0.383
```

The numbers agree with the lecture's table, which was produced with Dynare, to the digits shown (differences of 0.01 are rounding). The ranking is the same under impulse responses and unconditional moments: commitment, discretion, strict targeting, the Taylor rule with \(\phi_\pi=1.5\).
</details>

### Lab 10.2 — Dynare's `ramsey_model`

Run `cp_taylor.mod`, `cp_strict.mod`, `cp_disc.mod`, `cp_commit.mod` and `ramsey_commit.mod`. The last one solves the commitment problem directly from the loss function; its impact responses (0.4649, \(-2.7896\), 0.2837) must match the targeting-rule version `cp_commit.mod`, as in the lecture.

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 10, *Optimal Monetary Policy*, in *From Decision to Dynamics* (PDF, page 60)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=60) · [Part III, The New Keynesian Core](../../../dsge-book/index.html#part-III)

**Dynare models:** [`cp_taylor.mod`](../code/dynare/cp_taylor.mod) · [`cp_strict.mod`](../code/dynare/cp_strict.mod) · [`cp_disc.mod`](../code/dynare/cp_disc.mod) · [`cp_commit.mod`](../code/dynare/cp_commit.mod) · [`ramsey_commit.mod`](../code/dynare/ramsey_commit.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab10_policy.m`](../code/labs/lab10_policy.m) · [`cp_policy.m`](../code/labs/cp_policy.m) · [`solve_lre.m`](../code/labs/solve_lre.m) · [`lre_add.m`](../code/labs/lre_add.m)

**DSGE Guide:** [Optimal Monetary Policy](../../../dsge-guide/optimal.html), the same model as a step-by-step workflow

**Try it in OES:** [DSGE Lab: run a Dynare model online](../../../oes/dsge/index.html)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-cp_taylor">Policy comparison: Taylor rule</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-cp_commit">Policy comparison: commitment</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-cp_disc">Policy comparison: discretion</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-cp_strict">Policy comparison: strict inflation targeting</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-ramsey_commit">Optimal monetary policy under commitment</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=m-ramsey">Optimal policy in a nonlinear model</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=m-disc">Optimal policy without commitment</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/07-monetary-policy.html">Advanced Macroeconomics, Lecture 7: Monetary Policy: Rules, Commitment, and the Effective Lower Bound</a> · <a href="../../monetary-economics/lectures/06-optimal-monetary-policy.html">Monetary Economics, Lecture 6: Optimal Monetary Policy</a></p></div>

<!--/course-links-->

## Further reading
- Rotemberg, J. and M. Woodford (1997), "An Optimization-Based Econometric Framework for the Evaluation of Monetary Policy," *NBER Macroeconomics Annual*.
- Clarida, R., J. Galí and M. Gertler (1999), "The Science of Monetary Policy," *Journal of Economic Literature*.
- Woodford, M. (2003), *Interest and Prices*, ch. 7–8.
- Blanchard, O. and J. Galí (2007), "Real Wage Rigidities and the New Keynesian Model," *Journal of Money, Credit and Banking*.
- Galí, J. (2015), *Monetary Policy, Inflation, and the Business Cycle*, ch. 5.
