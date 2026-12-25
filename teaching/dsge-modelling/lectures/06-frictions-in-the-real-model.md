# Lecture 06 — Frictions in the Real Model

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Add indivisible labour, investment adjustment costs and variable capital utilisation to the baseline RBC model one at a time, and say what each changes.
- Define the price of installed capital \(q_t\) and explain why adjustment costs slow investment and raise the volatility of \(q_t\).
- Compare the four economies by impact responses and HP-filtered volatilities, and identify which friction repairs which failure of the baseline.
- Be honest about which parameter values are illustrative rather than estimated.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** Which realistic frictions change the way an RBC economy responds to shocks, and by how much?\
**Models:** Three extensions of Lecture 5, one friction at a time: investment adjustment costs, variable capital utilisation, and indivisible labour.\
**Software:** Dynare (`rbc_adj.mod`, `rbc_util.mod`, `rbc_indiv.mod`).

</div>





<div class="remark" markdown="1">

**Story: Three small troubles**

It is spring again. Ayesha is no longer a beginner. She has run her model so many times that the little impulse-response curves feel like faces of old friends.

And yet. Her supervisor has circled three things in red on the printed figure, and she can tell from the pressure of the pen how much he is enjoying himself. *“Investment is too free. Capital is always working at the same intensity. And hours can change by a few percent, smoothly, like water. Do any of these look like the real island to you?”*

She does not know yet. But she is no longer frightened by the question. She grins, because the answer is a method she knows: change one thing, run the model, read the difference.

</div>



## The rule of this lecture: one friction at a time

When a model with five new features disagrees with the data, you do not know which feature did it. So we add the three frictions *separately*, each time asking what changed and why. Each variant is tested against a baseline (Lecture 5) so every difference can be traced to a single decision.

## Friction 1: Indivisible labour

**The story.** In the real island, workers do not choose 33.3 percent of an hour more. They go to the mill or they do not. Hansen (1985) and Rogerson (1988) showed that if people choose between whole shifts, and if employment is determined by a lottery that insures them, then the *aggregate* economy behaves as if the household had utility that is linear in hours: 

\[\ln c_t - \chi\, n_t \qquad\text{(that is, } \varphi = 0\text{)}.\]

 The Frisch elasticity becomes infinite. In the labour supply condition, \(\hat{w}_t=\hat{c}_t\): the wage must move one-for-one with consumption.

**What to change in the code.** Only one line: `phi = 0;` (and \(\chi\), which the file recalculates, becomes 2.628).

## Friction 2: Investment adjustment costs

**The story.** Building a storehouse quickly is more expensive than building it slowly. Formally, turning investment \(i_t\) into capital wastes a fraction of it when \(i_t/k_{t-1}\) moves away from its normal level \(\delta\): 

\[k_t = (1-\delta)k_{t-1} + i_t - \frac{\kappa}{2}\left(\frac{i_t}{k_{t-1}}-\delta\right)^{2}k_{t-1}.\]



**The new character: \(q_t\), the price of installed capital.** With \(\mu_t\) the household’s value of one unit of installed capital and \(\lambda_t=1/c_t\) the value of one loaf, define \(q_t = \mu_t/\lambda_t\). The two first-order conditions (for \(i_t\) and for \(k_t\)) become: 

\[\begin{aligned}
q_t &= \frac{1}{1-\kappa\left(\frac{i_t}{k_{t-1}}-\delta\right)},\\[0.4em]
\frac{q_t}{c_t} &= \beta\,\mathbb{E}_t\!\left\{\frac{1}{c_{t+1}}\left[r_{t+1} + q_{t+1}\left(1-\delta-\frac{\kappa}{2}\Big(\frac{i_{t+1}}{k_t}-\delta\Big)^{2}+\kappa\Big(\frac{i_{t+1}}{k_t}-\delta\Big)\frac{i_{t+1}}{k_t}\right)\right]\right\}.
\end{aligned}\]

 Read the first as: *“Installing capital costs more, in loaves, the faster I try to do it, and \(q\) is that price.”* Read the second as the Euler equation again, but valuing capital at \(q\) instead of one. In steady state \(q=1\) and the costs vanish, so the steady state is the same as before.

**Count.** Nine unknowns (\(c,n,k,y,w,r,i,A,q\)) and nine equations: the definition of \(q\), the new Euler equation for capital, labour supply, labour demand, the rental rate, production, the (modified) capital-accumulation law, the resource constraint and the shock process. Dynare finds 4 eigenvalues outside the unit circle for 4 forward-looking variables (\(c\), \(r\), \(q\) and \(i\) appear with leads), so the counts agree.

## Friction 3: Variable capital utilisation

**The story.** Ayesha can run the mill harder, but it wears out faster. She chooses an intensity \(u_t\), with \(u=1\) normal. Effective capital is \(u_t k_{t-1}\), and depreciation rises with use: 

\[\delta(u) = \delta + \delta_1(u-1)+\frac{\delta_2}{2}(u-1)^2 .\]

 The condition for the best intensity is that the extra rent from running harder equals the extra wear it causes: 

\[r_t = \delta_1 + \delta_2(u_t-1) .\]

 Setting \(\delta_1 = r_{ss}\) makes \(u=1\) optimal in steady state, and we set \(\delta_2=\delta_1\). Dynare again finds four forward-looking variables (\(c\), \(r\), \(u\) and depreciation appear with leads) and four eigenvalues outside the unit circle. The new variables are \(u_t\) and \(\mathit{dep}_t\), so the model has ten unknowns and ten equations.

**A word of honesty.** The curvature parameters \(\kappa=10\) and \(\delta_2=\delta_1\) are illustrative values chosen to make the mechanisms visible, not estimates. Estimation of these parameters is the subject of Part VII.

## The same shock, four economies

![Responses of output, hours, investment and consumption to a 1% productivity shock in the baseline and the three variants (Dynare 6.0).](../figs/ch06_irf_compare.png)

|                                     |          |             |            |             |
|:------------------------------------|---------:|------------:|-----------:|------------:|
|                                     | Baseline | Indivisible | Adjustment | Utilisation |
|                                     |          |      labour |      costs |             |
| *Impact response to a 1% shock (%)* |          |             |            |             |
| Output                              |     1.31 |        2.01 |       1.12 |        1.70 |
| Consumption                         |     0.39 |        0.50 |       0.77 |        0.45 |
| Investment                          |     4.31 |        6.90 |       2.25 |        5.78 |
| Hours                               |     0.46 |        1.50 |       0.17 |        0.63 |
| *HP-filtered volatility*            |          |             |            |             |
| sd(output), %                       |     1.71 |        2.62 |       1.46 |        2.22 |
| sd(consumption)/sd(output)          |     0.34 |        0.30 |       0.69 |        0.28 |
| sd(investment)/sd(output)           |     3.29 |        3.43 |       2.02 |        3.41 |
| sd(hours)/sd(output)                |     0.35 |        0.75 |       0.16 |        0.37 |
| sd(wage)/sd(output)                 |     0.66 |        0.30 |       0.84 |        0.63 |



<div class="remark" markdown="1">

**Read this first**

**What each friction does, and why.**

-   **Indivisible labour amplifies hours.** The wage must now track consumption (both rise by 0.50% on impact), so hours do the adjusting: they jump by 1.50%, about three times the baseline, and hours volatility relative to output rises from 0.35 to 0.75. The price: wages become as smooth as consumption, and output is about one and a half times as volatile as in the baseline (2.62% against 1.71%).

-   **Adjustment costs dampen investment and flip consumption.** Rushing is expensive, so investment rises by 2.25% instead of 4.31%. Because Ayesha plants less, she eats more: consumption jumps by 0.77%, almost twice as much. With a smaller wage–consumption gap (\(0.94-0.77\)), hours barely move (+0.17%). Hours volatility falls from 0.35 to 0.16, which is a move *away* from the near-one ratio often reported for HP-filtered hours in advanced economies (check your own data in Lecture 7).

-   **Utilisation amplifies output.** Running the mill harder raises output by 1.70% on impact (against 1.31%), because effective capital can rise even though the stock cannot. Investment responds strongly too.

**Lesson:** frictions that help fit one feature of the data often damage another. A researcher needs to report *both*.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “Relative to the frictionless benchmark, investment adjustment costs reduce the impact response of investment from 4.3 to 2.3 percent and raise that of consumption from 0.4 to 0.8 percent, while the hours response falls from 0.5 to 0.2 percent. Indivisible labour has the opposite effect on hours, raising the impact response to 1.5 percent and the relative volatility of hours from 0.35 to 0.75.”

</div>





<div class="remark" markdown="1">

**What breaks silently: A model that solves but is wrong: the nesting test**

Lecture 5 showed that Dynare cannot tell you when a timing slip leaves the model solvable. A second line of defence is the **nesting test**: every extended model should reduce to the baseline when its extra friction is switched off.

Setting \(\kappa=0\) in `rbc_adj.mod`, and \(\delta_2=10^{6}\) in `rbc_util.mod` (utilisation fixed at one because it is prohibitively costly to change), the impulse responses match the baseline in every variable and every quarter, with a maximum difference of zero to the digits Dynare reports. If yours do not, there is an error in the extension.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Where do \(\kappa=10\) and \(\delta_2=\delta_1\) come from? Are the results robust to other values?

2.  Hansen–Rogerson labour is a statement about aggregates. Does it match the micro evidence on labour supply, which suggests small elasticities?

3.  Adjustment costs here are on the level of investment relative to capital. Would the results change if they were on the *change* in investment (a common alternative that produces hump-shaped responses)?

4.  Each friction improves some moment and worsens another. How do you decide which model is best? (Lecture 30.)

</div>





<div class="remark" markdown="1">

**Story: The comfort of method**

Ayesha pins the comparison figure above her desk. Four curves, four economies, one shock.

She used to think a model was something you believed in. She is beginning to think of it as something you *interrogate*: you change one thing and ask what moved. The answers are not always the ones she hoped for. But they are always honest, and honesty, she is starting to feel, is a kind of friend.

</div>





<div class="remark" markdown="1">

**Level up**

Pick one friction and one moment of your own data (for instance, the volatility of hours relative to output). Which version of the model gets closest, and is it for the right reason? Lecture 7 gives you the tools to find out.

</div>

## Problem set
1. Indivisible labour (Hansen–Rogerson) turns the aggregate labour supply into \(\varphi=0\). Show from \(\varphi\hat n_t=\hat w_t-\hat c_t\) why the response of hours to a given wage change becomes unbounded, and why the solution then uses the other equations to pin down hours.
2. With adjustment costs, \(q_t=1/[1-\kappa(i_t/k_{t-1}-\delta)]\). Show that \(q_t=1\) in the steady state and that \(q_t\) rises with investment relative to capital.
3. Explain, using the table of the four economies, why the adjustment-cost economy has the lowest investment volatility but the highest consumption volatility relative to output.
4. In which of the three frictions does the volatility of hours relative to output come closest to the data pattern (hours about as volatile as output)? State what you would need to check before claiming this fixes the model.
5. Reproduce the baseline and indivisible-labour columns with Lab 6.1.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** With \(\varphi=0\), \(\hat w_t=\hat c_t\): the wage must move one-for-one with consumption, and hours are determined by the other conditions, so the supply curve is flat. Labour demand \(\hat w_t=\hat y_t-\hat n_t\) then gives \(\hat n_t=\hat y_t-\hat c_t\). A small change in productivity generates a large change in hours: the lab's impact responses of hours are 0.46% with \(\varphi=1\) and 1.50% with \(\varphi=0\).

**2.** In the steady state \(i=\delta k\), so \(i/k-\delta=0\) and \(q=1\). Differentiating, \(\hat q_t=\kappa\delta\,(\hat\imath_t-\hat k_{t-1})\) (to first order, \(i/k=\delta\)): when investment rises relative to capital, installed capital is more expensive.

**3.** Adjustment costs make it expensive to change investment quickly, so investment responds less (impact 2.25% against 4.31%), which leaves more of the extra output to be eaten at once (consumption 0.77% against 0.39%). Investment volatility relative to output falls from 3.29 to 2.02, and consumption volatility relative to output rises from 0.34 to 0.69.

**4.** In the table, indivisible labour raises the volatility of hours relative to output from 0.35 to 0.75, which is the closest of the three. Before claiming a fix you would also check hours' correlation with output, the effect on the wage's cyclicality (it falls from 0.66 to 0.30 relative volatility) and whether the curvature values are estimated or illustrative: the lecture says the adjustment and utilisation parameters are illustrative.

**5.** Lab 6.1 prints output 1.31, consumption 0.39, investment 4.31, hours 0.46 for \(\varphi=1\), and 2.01, 0.50, 6.90, 1.50 for \(\varphi=0\).
</details>

## Computational lab

### Lab 6.1 — Indivisible labour

*Data:* simulated. *Software:* Octave or MATLAB. Files `rbc_model.m`, `lre_add.m`, `solve_lre.m`.

1. Call `rbc_model(phi)` for \(\varphi=1\) and \(\varphi=0\).
2. Print the impact responses to a 1% technology shock.
3. Explain the change in hours with the equation \(\hat n=(\hat y-\hat c)/(1+\varphi)\).

*Starter*

```matlab
for phi = [1 0]
  [P,Q,info] = rbc_model(phi);
  % TODO: impact response is 100*Q*0.01 (in %); print y, c, i, n
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab06_indiv.m`*

```matlab
% Lab 6: indivisible labour = a perfectly elastic labour supply, phi = 0
for phi = [1 0]
  [P,Q,info] = rbc_model(phi); s = 100*Q*0.01;
  printf('phi = %d: impact response to a 1%% technology shock (%%): output %.2f, consumption %.2f, investment %.2f, hours %.2f\n', phi, s(1), s(2), s(3), s(4));
end
```

Output (GNU Octave):

```text
phi = 1: impact response to a 1% technology shock (%): output 1.31, consumption 0.39, investment 4.31, hours 0.46
phi = 0: impact response to a 1% technology shock (%): output 2.01, consumption 0.50, investment 6.90, hours 1.50
```

These are the baseline and indivisible-labour columns of the lecture's table. With \(\varphi=0\), \(\hat n=\hat y-\hat c\): \(2.01-0.50=1.51\), which agrees with 1.50 up to rounding.
</details>

### Lab 6.2 — Adjustment costs in Dynare

*Software:* MATLAB or Octave with Dynare 6. File `rbc_adj.mod` in `code/dynare/`.

1. Starting from `rbc.mod`, add the variable `q`, the parameter `kappa = 10`, the definition of \(q_t\), the new Euler equation for capital and the capital accumulation equation with the adjustment cost.
2. Run `dynare rbc_adj noclearall` and report the impact responses and the HP-filtered volatilities.
3. Re-run with `kappa = 0` and show that the baseline numbers return.

*Starter*

```matlab
var c n k y w r i A q;
parameters beta alpha delta rho phi chi N_bar kn yn kappa;
% TODO: keep the baseline calibration and add kappa = 10;
model;
  q = 1/(1 - kappa*(i/k(-1) - delta));
  % TODO: Euler equation for capital with q, labour supply, labour demand, rental rate,
  %       production, capital accumulation with the adjustment cost, resource constraint, shock
end;
```

<details class="solution" markdown="1"><summary>Expected results</summary>

The complete file is `code/dynare/rbc_adj.mod`. The impact responses to a 1% technology shock in the Dynare run reported in Lecture 6 are: output 1.12%, consumption 0.77%, investment 2.25%, hours 0.17%. The HP-filtered volatilities are sd(output) 1.46%, and relative to output: consumption 0.69, investment 2.02, hours 0.16, wage 0.84. With `kappa = 0` the economy is the baseline of Lecture 5, so the baseline numbers (output 1.31%, consumption 0.39%, investment 4.31%, hours 0.46%) must come back; if they do not, there is a mistake in the new equations.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 6, *Frictions in the Real Model*, in *From Decision to Dynamics* (PDF, page 38)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=38) · [Part II, Real Business Cycles](../../../dsge-book/index.html#part-II)

**Dynare models:** [`rbc_adj.mod`](../code/dynare/rbc_adj.mod) · [`rbc_util.mod`](../code/dynare/rbc_util.mod) · [`rbc_indiv.mod`](../code/dynare/rbc_indiv.mod) · [`rbc.mod`](../code/dynare/rbc.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab06_indiv.m`](../code/labs/lab06_indiv.m) · [`rbc_model.m`](../code/labs/rbc_model.m) · [`lre_add.m`](../code/labs/lre_add.m) · [`solve_lre.m`](../code/labs/solve_lre.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-rbc_adj">RBC with investment adjustment costs</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-rbc_util">RBC with variable capital utilization</a> (DSGE Lab) · <a href="../../../oes/dsge/index.html#model=c-rbc_indiv">RBC with indivisible labor</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=rbc">Build your own: real business cycle</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/02-production-investment.html">Advanced Macroeconomics, Lecture 2: Firms, Capital Accumulation, and Investment</a></p></div>

<!--/course-links-->

## Further reading
- Hansen, G. (1985), "Indivisible Labor and the Business Cycle," *Journal of Monetary Economics*.
- Rogerson, R. (1988), "Indivisible Labor, Lotteries and Equilibrium," *Journal of Monetary Economics*.
- Christiano, L., M. Eichenbaum and C. Evans (2005), "Nominal Rigidities and the Dynamic Effects of a Shock to Monetary Policy," *Journal of Political Economy*.
- Greenwood, J., Z. Hercowitz and G. Huffman (1988), "Investment, Capacity Utilization, and the Real Business Cycle," *American Economic Review*.
