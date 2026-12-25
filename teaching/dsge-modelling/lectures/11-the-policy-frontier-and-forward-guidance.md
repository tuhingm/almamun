# Lecture 11 — The Policy Frontier and Forward Guidance

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Trace the policy frontier: how the loss under a Taylor rule falls as \(\phi_\pi\) rises, where it bottoms out, and how it compares with discretion and commitment.
- Compute forward guidance as a promise about the future path of the rate, and describe the pattern of the output gap and inflation today.
- Explain the forward-guidance puzzle: why the effect of a peg on today's output grows explosively with its length in the standard model.
- Show how discounting the Euler equation (\(m<1\)) tames the puzzle, and say what that assumption changes.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How well can a simple rule imitate optimal policy, and what happens when the central bank promises to keep rates low for a long time?\
**Tools:** The inflation–output volatility frontier, news shocks, and a perfect-foresight interest-rate peg.\
**Software:** Dynare (`cp_taylor.mod`, `fg_base.mod`, `peg_template.mod`).

</div>





<div class="remark" markdown="1">

**Story: The Governor’s dial**

The Governor keeps a dial on her desk, labelled *how hard to fight inflation*. Turn it down and prices wander. Turn it up and the economy pays in lost output. There is no setting at which both are good, only a choice of which to sacrifice, and by how much. The Governor turns it back and forth with a tired, worried look, the look of someone who will be blamed whichever way it points.

Ayesha draws the dial as a curve, one point for every setting. She expects to find a clean U-shape, with an obvious best choice at the bottom. She finds something both simpler and stranger.

</div>



## The policy frontier

With cost-push shocks, any monetary policy makes a pair: how volatile inflation is, and how volatile the output gap is. Turning the Taylor rule’s \(\phi_\pi\) from \(1.05\) to \(30\) (with \(\phi_x=0\)) traces a **frontier**: low inflation volatility costs high output volatility, and vice versa. I computed each point by running Dynare and reading the theoretical standard deviations.

![Unconditional volatilities under a cost-push shock for Taylor rules with different \(\phi_\pi\), and for strict inflation targeting, discretion and commitment (Dynare 6.0).](../figs/ch11_frontier.png)

| \(\phi_\pi\) (\(\phi_x=0\)) | sd(\(\pi\)) | sd(\(x\)) | Loss per period |
|----------------------------:|------------:|----------:|----------------:|
|                        1.05 |        1.66 |      1.83 |           1.433 |
|                         1.5 |        1.36 |      2.72 |           1.032 |
|                           2 |        1.13 |      3.40 |           0.806 |
|                           3 |        0.85 |      4.24 |           0.615 |
|                           5 |        0.56 |      5.07 |       **0.526** |
|                          10 |        0.31 |      5.83 |           0.532 |
|                          30 |        0.11 |      6.41 |           0.593 |
|                  Discretion |        0.75 |      4.51 |           0.574 |
|                  Commitment |        0.51 |      4.21 |       **0.383** |



<div class="remark" markdown="1">

**Read this first**

**The answer to the Level-up question.** Yes. A simple Taylor rule with \(\phi_\pi=5\) and no gap response has a loss of 0.526, *below* discretion (0.574). A bank that commits to a firm, simple rule can do better than a bank that re-optimizes every period. The best simple rule on this grid sits near \(\phi_\pi=5\) to \(10\).

**But no simple rule reaches commitment.** The star in the figure lies below the whole Taylor frontier: loss 0.383 against 0.526. The gain comes from the *history dependence* of the optimal rule, the feature that the Taylor rule, which looks only at today’s variables, cannot imitate.

**Caution.** This frontier is for cost-push shocks only. With technology or demand shocks, a very strong response to inflation can be costly. Always evaluate a rule against the full set of shocks in your model.

</div>



## Forward guidance: promises about the future path of rates

Central banks that cannot lower today’s rate further (Lecture 24 treats this “zero lower bound” case) may try **forward guidance**: announcing that rates will stay low for a long time. In the model, agents are forward-looking, so a promise about next year’s rate should affect today’s spending. How much?

### Experiment 1: an announced one-off cut

Suppose the Governor announces, today, a one-percentage-point (annualised) cut in the policy rule to take place \(h\) quarters ahead, with the Taylor rule otherwise unchanged. In Dynare this is a **news shock**: an equation \(v_t=\varepsilon_{0,t}+\varepsilon_{2,t-2}+\varepsilon_{4,t-4}+\dots\) delays the shock’s arrival.

| Quarters ahead \(h\) | Output gap today (%) | Inflation today (ann. pp) | Policy rate today (ann. pp) |
|---------------------:|---------------------:|--------------------------:|----------------------------:|
|              0 (now) |            \(+0.18\) |                 \(+0.12\) |                   \(-0.72\) |
|                    2 |            \(+0.07\) |                 \(+0.25\) |                   \(+0.41\) |
|                    4 |             \(0.00\) |                 \(+0.26\) |                   \(+0.39\) |
|                    8 |            \(-0.05\) |                 \(+0.14\) |                   \(+0.19\) |
|                   12 |            \(-0.03\) |                 \(+0.03\) |                   \(+0.02\) |
|                   16 |            \(-0.01\) |                 \(-0.02\) |                   \(-0.04\) |



<div class="remark" markdown="1">

**Read this first**

**A muted promise.** A cut announced two or more quarters ahead has *almost no* effect on the output gap today, and a cut at eight quarters even gives a slightly negative gap. The reason is the Taylor rule itself: the promised cut raises inflation expectations, inflation rises today, and the rule tightens the nominal rate (the rate today *rises* by 0.4 for a cut at \(h=2\) and \(h=4\)). The Governor’s own reaction function cancels her promise. A promise delivers more only if she tells the bakers she will *not* lean against the effect it creates.

</div>



### Experiment 2: a peg

So let the Governor promise something stronger: *the nominal rate will be held one percentage point (annualised) below normal for the next \(H\) quarters, regardless of what inflation and output do*; after that, the Taylor rule returns. I solved this with Dynare’s perfect-foresight solver, switching the rule off for \(H\) quarters with a deterministic indicator.

```matlab
// peg_template.mod -- forward guidance as a rate peg: i is held 1pp (annualised) below normal for H quarters
var pi x i;
varexo peg;
parameters beta kappa phi_pi phi_x m;
beta   = 0.99;
kappa  = 0.25*(1-0.99*0.75)/0.75*2;
phi_pi = 1.5;
phi_x  = 0.125;
m      = 1;           // 1 = standard Euler equation; try 0.85, 0.7, 0.5

model;
  pi = beta*pi(+1) + kappa*x;
  x  = m*x(+1) - (i - pi(+1));
  i  = (1-peg)*(phi_pi*pi + phi_x*x) + peg*(-0.0025);   // peg = 1: rate fixed at -0.25pp per quarter
end;

initval;
  pi = 0; x = 0; i = 0; peg = 0;
end;
steady;

shocks;
  var peg; periods 1:8; values 1;   // change 8 to the number of quarters H
end;

perfect_foresight_setup(periods=120);
perfect_foresight_solver;
```

![Left: output gap on impact when the policy rate is held 1 percentage point (annualised) below normal for \(H\) quarters, in the standard model and with discounted Euler equations. Right: the path of the output gap for \(H=8\) (Dynare 6.0 perfect-foresight solver).](../figs/ch11_fg_puzzle.png)

| Output gap on impact (%)          | \(H=1\) |    2 |    4 |    8 |   12 |   16 |   20 |
|:----------------------------------|--------:|-----:|-----:|-----:|-----:|-----:|-----:|
| Standard Euler equation (\(m=1\)) |    0.25 | 0.54 | 1.47 | 7.84 | 40.1 |  205 | 1045 |
| Discounted, \(m=0.85\)            |    0.25 | 0.51 | 1.20 | 5.06 | 20.6 | 83.2 |  337 |
| Discounted, \(m=0.7\)             |    0.25 | 0.47 | 0.98 | 3.34 | 11.0 | 36.4 |  120 |
| Discounted, \(m=0.5\)             |    0.25 | 0.42 | 0.75 | 2.00 | 5.28 | 13.9 | 36.5 |
| Inflation, standard (ann. pp)     |    0.17 | 0.54 | 2.17 | 14.8 | 79.7 |  411 | 2101 |



<div class="remark" markdown="1">

**Read this first**

**The forward guidance puzzle.** In the standard model, holding the rate low for 8 quarters lifts today’s output gap by 7.8% and inflation by 14.8 percentage points (annualised). Holding it for 16 quarters gives 205%. Each extra quarter of the promise multiplies the effect by about \(1.5\). This is absurd: no central bank has seen an effect of this size, and it is what the literature calls the **forward guidance puzzle** (Del Negro, Giannoni and Patterson, 2012; Carlstrom, Fuerst and Paustian, 2015).

**Why it happens.** With the rate fixed, nothing in the model leans against the boom. Higher inflation does not raise the nominal rate, so the real rate falls further; the output gap rises today because it will rise tomorrow; and each quarter’s boom feeds the previous one. Looking backward from the end of the peg, the economy is on an explosive path.

**A cure.** Replacing the Euler equation by \(x_t=m\,\mathbb{E}_t x_{t+1}-(i_t-\mathbb{E}_t\pi_{t+1})\) with \(m<1\) (a *discounted* Euler equation, as in McKay, Nakamura and Steinsson, 2016, and Gabaix, 2020) damps the effect. At \(m=0.5\) the 16-quarter peg gives \(13.9\%\) instead of \(205\%\). But the growth is still explosive, only slower. And the right value of \(m\) is not obvious: it would reflect, for example, households that face borrowing constraints (Part VIII) or that look ahead only a few periods.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “In the standard New Keynesian model, forward guidance is implausibly powerful: holding the nominal rate one point below normal for eight quarters raises the output gap by 7.8 percent and annualised inflation by 14.8 points on impact, and the effect grows by roughly 50 percent for each additional quarter of the promise. We therefore also report results with a discounted Euler equation (\(m=0.5\)–\(0.85\)), which reduces the eight-quarter effect to between 2.0 and 5.1 percent.”

</div>





<div class="remark" markdown="1">

**What breaks silently: Two things that look like bugs but are not**

**1. Absurdly large responses.** A 200% output gap is not an error in your code. It is the model telling you that the assumption carrying all the weight (rational expectations over a long horizon, with the rate pegged) is not credible. When a result is implausible, do not fix it by tweaking the code; ask which assumption delivers it.

**2. Off-by-one in the timing of a perfect-foresight run.** In a model with no lagged variables, Dynare’s first column of `oo_.endo_simul` is period 1, not an initial condition. I read the wrong column on my first attempt and found that a one-quarter peg had “no effect.” Always print a few columns of the simulation and compare them with the shock path before reading off numbers.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Is a long-horizon promise about the rate credible to households and firms? Is there evidence on how it affects expectations?

2.  How do you separate forward guidance that signals the central bank’s *plans* (Odyssean) from guidance that reveals its *view of the economy* (Delphic)? (Campbell et al., 2012.)

3.  How does the result depend on the discount parameter \(m\), and what microfoundation supports your value?

4.  Would a model with heterogeneous households and borrowing constraints deliver weaker effects?

</div>





<div class="remark" markdown="1">

**Story: A number that cannot be right**

She runs the peg for twenty quarters and the screen prints a number with four digits. She laughs out loud, alone in the lab, then calls Rafi at midnight to tell him.

“Of course it’s absurd,” he says, half asleep. “Everyone finds it. It’s one of the most famous embarrassments in the field.”

She finds she is not discouraged. She has just learned that a model can be wrong in an instructive way, that the failure points to a missing ingredient, and that economists have a name for this failure and have spent years on it. It is a way of feeling less alone.

</div>





<div class="remark" markdown="1">

**Level up**

One proposed cure for the puzzle is to make households *different* from one another: some are constrained, some are not. In Part VIII you will meet the heterogeneous-agent New Keynesian (HANK) model. **Correction made in the final version:** an earlier draft said that in HANK the forward guidance effect shrinks. Lecture 33 builds the simplest HANK and finds that, in it, a long peg has a *larger* effect than in the representative-agent model; whether the effect shrinks depends on features that the simplest version does not have. Before then, Part IV opens the economy to the rest of the world.

</div>

## Problem set
1. In the cost-push model of Lecture 10, \(\phi_\pi=5\) gives a loss of 0.526 and \(\phi_\pi=30\) gives 0.593. Explain why the loss is not monotone in \(\phi_\pi\), and why no Taylor rule reaches the commitment loss of 0.383.
2. Iterating the IS curve forward, \(x_t=-\sum_{j\ge0}(i_{t+j}-\mathbb{E}_t\pi_{t+j+1}-r^n_{t+j})\). Use this to explain why a promise about rates far in the future moves today's output gap.
3. In the model with a discounted Euler equation \(x_t=m\,\mathbb{E}_tx_{t+1}-(i_t-\mathbb{E}_t\pi_{t+1})\), show that the weight on a rate cut \(j\) periods ahead is multiplied by \(m^j\). Why is the response to a long peg so much smaller for \(m=0.5\) than for \(m=1\) in the lecture's table?
4. A one-off announced cut \(h\) quarters ahead has a large effect on inflation today but a small effect on output (see the table). Give the economic reason.
5. Reproduce the frontier and the peg table with Labs 11.1 and 11.2.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** A very aggressive rule keeps inflation almost at zero but at the price of a large gap: sd(\(x\)) rises from 5.07 at \(\phi_\pi=5\) to 6.41 at \(\phi_\pi=30\), and the gap term in the loss outweighs the fall in inflation variance. A Taylor rule reacts only to current inflation and the gap; the commitment solution makes the rate depend on the *history* of the gap (it responds to \(x_t-x_{t-1}\)), which a rule on current variables cannot copy.

**2.** The gap today is minus the sum of all future real-rate gaps. Every future rate cut that is believed lowers today's real-rate path, so it raises demand today even though nothing has happened yet. A promise 12 quarters ahead enters with the same weight as a cut today.

**3.** Iterating \(x_t=m\mathbb{E}_tx_{t+1}-(\cdot)\) forward gives \(x_t=-\sum_jm^j(i_{t+j}-\mathbb{E}_t\pi_{t+j+1})\). With \(m<1\), distant promises are discounted geometrically, so a cut 16 quarters ahead counts for \(0.5^{16}\) of a cut today. For a 20-quarter peg the response is 36.5 for \(m=0.5\) against 1045 for \(m=1\). It still grows with \(H\) in the table, because inflation feeds back through the Phillips curve; discounting slows the growth but does not remove it.

**4.** The table shows inflation today rising (0.25 and 0.26 pp at \(h=2\) and 4) while the output gap is small and turns slightly negative for \(h\ge8\). Higher expected inflation raises today's inflation through the Phillips curve, and the Taylor rule responds by raising the policy rate today (\(+0.41\) and \(+0.39\) pp), which offsets the demand effect of the promised cut.

**5.** Lab 11.1 prints the Taylor-rule rows 1.433, 1.032, 0.806, 0.615, 0.526, 0.532, 0.593 against discretion 0.574 and commitment 0.383. Lab 11.2 prints the table of impact gaps: for \(m=1\), 0.25, 0.54, 1.47, 7.84, 40.1, 205, 1045 for \(H=1,2,4,8,12,16,20\).
</details>

## Computational lab

### Lab 11.1 — The policy frontier

*Data:* simulated. *Software:* Octave or MATLAB. Files `cp_policy.m` (extended to take \(\phi_\pi,\phi_x\)), `solve_lre.m`, `lre_add.m`.

1. For \(\phi_x=0\) and \(\phi_\pi\in\{1.05,1.5,2,3,5,10,30\}\) compute sd(\(\pi\)), sd(\(x\)) and the loss per period under the Taylor rule.
2. Add discretion and commitment, and find the \(\phi_\pi\) that minimizes the loss on this grid.

*Starter*

```matlab
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6;
for pp = [1.05 1.5 2 3 5 10 30]
  [P,Q,info] = cp_policy('taylor', pp, 0);
  % TODO: iterate S = P*S*P' + Q*Q' to convergence; print sd(pi), sd(x), 0.5*(S(1,1)+ax*S(2,2))
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab11_frontier.m`*

```matlab
% Lab 11a: the policy frontier. Taylor rules with phi_x = 0 against discretion and commitment
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; ax=kappa/6;
printf('%-12s %8s %8s %12s\n','phi_pi','sd(pi)','sd(x)','loss/period');
function [sp,sx,L] = vol(P,Q,ax)
  S = zeros(4); for it = 1:4000, S = P*S*P' + Q*Q'; end
  sp = sqrt(S(1,1)); sx = sqrt(S(2,2)); L = 0.5*(S(1,1)+ax*S(2,2));
end
for pp = [1.05 1.5 2 3 5 10 30]
  [P,Q,info] = cp_policy('taylor', pp, 0); [sp,sx,L] = vol(P,Q,ax);
  printf('%-12.2f %8.2f %8.2f %12.3f\n', pp, sp, sx, L);
end
[P,Q] = cp_policy('disc');   [sp,sx,L] = vol(P,Q,ax); printf('%-12s %8.2f %8.2f %12.3f\n','Discretion', sp, sx, L);
[P,Q] = cp_policy('commit'); [sp,sx,L] = vol(P,Q,ax); printf('%-12s %8.2f %8.2f %12.3f\n','Commitment', sp, sx, L);
```

Output (GNU Octave):

```text
phi_pi         sd(pi)    sd(x)  loss/period
1.05             1.66     1.83        1.433
1.50             1.36     2.72        1.032
2.00             1.13     3.40        0.806
3.00             0.85     4.23        0.615
5.00             0.56     5.07        0.526
10.00            0.31     5.82        0.532
30.00            0.11     6.41        0.593
Discretion       0.75     4.51        0.574
Commitment       0.51     4.21        0.383
```

The loss falls from 1.433 at \(\phi_\pi=1.05\) to a minimum of 0.526 at \(\phi_\pi=5\) on this grid, then rises. The best Taylor rule beats discretion (0.574) but stays far from commitment (0.383). These agree with the lecture's table to within 0.01.
</details>

### Lab 11.2 — Forward guidance as a rate peg

*Software:* Octave or MATLAB, no toolboxes. The model is solved as one large linear system over 120 quarters with zero terminal values (a perfect-foresight solution).

1. Hold the nominal rate at \(-0.0025\) for \(H\) quarters and let the Taylor rule take over afterwards.
2. Report the output gap on impact for \(H=1,2,4,8,12,16,20\) and for the Euler multiplier \(m\in\{1,0.85,0.7,0.5\}\).

*Starter*

```matlab
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; phip=1.5; phix=0.125; T=120;
% unknowns: pi_1..pi_T, x_1..x_T  (stack them in one vector z)
% rows: Phillips curve  pi_t - beta*pi_{t+1} - kappa*x_t = 0
%       IS curve        x_t - m*x_{t+1} + i_t - pi_{t+1} = 0, with i_t = -0.0025 (t<=H) or the Taylor rule (t>H)
% TODO: build M and rhs, solve z = M\rhs, report 100*x_1
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab11_peg.m`*

```matlab
% Lab 11b: forward guidance as a rate peg. Perfect-foresight solution of a stacked linear system.
% pi_t = beta*pi_{t+1} + kappa*x_t ;  x_t = m*x_{t+1} - (i_t - pi_{t+1}) ;  i_t = -0.0025 for t<=H, Taylor rule afterwards.
beta=0.99; kappa=0.25*(1-0.99*0.75)/0.75*2; phip=1.5; phix=0.125; T=120;
function g = impact_gap(H, m, beta, kappa, phip, phix, T)
  n = 2*T; M = zeros(n); rhs = zeros(n,1);        % unknowns: pi_1..pi_T, x_1..x_T
  ip = @(t) t; ix = @(t) T+t;
  for t = 1:T
    r = 2*t-1;                                     % Phillips curve
    M(r,ip(t)) = 1; M(r,ix(t)) = -kappa; if t < T, M(r,ip(t+1)) = -beta; end
    r = 2*t;                                       % IS curve:  x_t - m x_{t+1} + i_t - pi_{t+1} = 0
    M(r,ix(t)) = 1; if t < T, M(r,ix(t+1)) = -m; M(r,ip(t+1)) = -1; end
    if t <= H, rhs(r) = 0.0025;                    % peg:  i_t = -0.0025  -> x - m x' - pi' = +0.0025
    else, M(r,ip(t)) = M(r,ip(t)) + phip; M(r,ix(t)) = M(r,ix(t)) + phix; end
  end
  z = M \ rhs; g = 100*z(ix(1));
end
Hs = [1 2 4 8 12 16 20];
printf('%-26s','Output gap on impact (%)'); printf('  H=%-5d', Hs); printf('\n');
for m = [1 0.85 0.7 0.5]
  printf('%-26s', sprintf('Euler multiplier m = %.2f', m));
  for H = Hs, printf('  %7.2f', impact_gap(H, m, beta, kappa, phip, phix, T)); end
  printf('\n');
end
```

Output (GNU Octave):

```text
Output gap on impact (%)    H=1      H=2      H=4      H=8      H=12     H=16     H=20   
Euler multiplier m = 1.00      0.25     0.54     1.47     7.84    40.11   204.73  1044.75
Euler multiplier m = 0.85      0.25     0.51     1.20     5.06    20.55    83.24   336.95
Euler multiplier m = 0.70      0.25     0.47     0.98     3.34    11.03    36.39   119.93
Euler multiplier m = 0.50      0.25     0.42     0.75     2.00     5.28    13.89    36.46
```

The \(m=1\) row is the lecture's "Standard Euler equation" row: the response grows by a factor of about five for every four extra quarters, the forward-guidance puzzle. Discounting tames it. The answer is a perfect-foresight result for a fully credible promise, which is the assumption the puzzle questions. The Dynare version of the same experiment is `peg_template.mod`.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 11, *The Policy Frontier and Forward Guidance*, in *From Decision to Dynamics* (PDF, page 65)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=65) · [Part III, The New Keynesian Core](../../../dsge-book/index.html#part-III)

**Dynare models:** [`cp_taylor.mod`](../code/dynare/cp_taylor.mod) · [`fg_base.mod`](../code/dynare/fg_base.mod) · [`peg_template.mod`](../code/dynare/peg_template.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab11_frontier.m`](../code/labs/lab11_frontier.m) · [`lab11_peg.m`](../code/labs/lab11_peg.m) · [`cp_policy.m`](../code/labs/cp_policy.m) · [`solve_lre.m`](../code/labs/solve_lre.m) · [`lre_add.m`](../code/labs/lre_add.m)

**DSGE Guide:** [Optimal Monetary Policy](../../../dsge-guide/optimal.html), the same model as a step-by-step workflow

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-fg_base">Forward guidance with news shocks</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=nk">Build your own: basic New Keynesian</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/07-monetary-policy.html">Advanced Macroeconomics, Lecture 7: Monetary Policy: Rules, Commitment, and the Effective Lower Bound</a> · <a href="../../monetary-economics/lectures/10-zlb-unconventional-policy.html">Monetary Economics, Lecture 10: The Zero Lower Bound and Unconventional Policy</a></p></div>

<!--/course-links-->

## Further reading
- Del Negro, M., M. Giannoni and C. Patterson (2015), "The Forward Guidance Puzzle," Federal Reserve Bank of New York Staff Report 574.
- McKay, A., E. Nakamura and J. Steinsson (2016), "The Power of Forward Guidance Revisited," *American Economic Review*.
- Gabaix, X. (2020), "A Behavioral New Keynesian Model," *American Economic Review*.
- Eggertsson, G. and M. Woodford (2003), "The Zero Bound on Interest Rates and Optimal Monetary Policy," *Brookings Papers on Economic Activity*.
