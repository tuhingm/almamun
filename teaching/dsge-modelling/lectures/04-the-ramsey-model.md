# Lecture 04 — The Ramsey Model

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- State the Ramsey planner's problem, derive the Euler equation and read it as a sentence.
- Compute the steady state by hand and verify it against Dynare.
- Describe the saddle-path logic: why consumption must jump on impact and why the response of capital is humped and slow.
- Compute a nonlinear impulse response by shooting and compare it with the first-order Dynare response.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How does an economy respond to a temporary productivity boost when people save optimally?\
**Model:** Ramsey–Cass–Koopmans growth with a stochastic productivity shock (a stripped-down real business cycle model with fixed labour).\
**Data:** None needed; the parameters are calibrated.\
**Software:** Dynare.

</div>





<div class="remark" markdown="1">

**Story: The island**

Before Ayesha can build the ministry’s model, her supervisor gives her a smaller task. “Build the simplest economy that has a future,” he says, and for once there is a warmth in his voice, as if he were handing her something he loved. “One island. One household. Grain that can be eaten or planted. If you can’t explain this, you can’t explain anything bigger.”

So she draws it. Ayesha, the household, owns the land and the seed. She wakes each morning to a harvest. She can eat some of it today, or plant some for tomorrow. Eat too much, and next year’s harvest is thin. Plant too much, and she goes hungry now. Somewhere between starving today and starving tomorrow lies the best plan.

She looks at the drawing a long time. It is the first thing in months that does not frighten her. It is just a woman deciding how much grain to save.

</div>



## Step 1: Meet the character and state her problem in words

The household lives forever, in the sense that she cares about her descendants as if they were herself. Each period she receives output, eats part of it (\(c_t\)), and plants the rest as seed (\(k_{t+1}\)). She prefers more consumption but gets less extra happiness from each additional unit, which is why her utility is a logarithm. She is also impatient: a loaf tomorrow is worth \(\beta < 1\) loaves today.

## Step 2: The problem and its first-order condition

Output is produced from last period’s seed and today’s productivity: \(y_t = A_t k_{t-1}^{\alpha}\). Seed depreciates at rate \(\delta\). The resource constraint says that every unit of output is eaten, planted or lost to depreciation. Together, the household’s problem is 

\[\max_{\{c_t,\,k_t\}} \; \mathbb{E}_0 \sum_{t=0}^{\infty} \beta^t \ln c_t
\quad \text{subject to} \quad
c_t + k_t = A_t k_{t-1}^{\alpha} + (1-\delta)k_{t-1}.\]



**The first-order condition (the Euler equation).** Suppose she eats one loaf less today and plants it. Today she loses \(1/c_t\) units of happiness. Tomorrow that seed yields the marginal product of capital plus the undepreciated seed itself, \(\alpha A_{t+1}k_t^{\alpha-1} + 1 - \delta\) loaves, each worth \(\beta/c_{t+1}\) in discounted happiness. At her best plan, she is indifferent: 

\[\boxed{\;\frac{1}{c_t} \;=\; \beta\,\mathbb{E}_t\!\left[\frac{1}{c_{t+1}}\Big(\alpha A_{t+1}\,k_t^{\alpha-1} + 1-\delta\Big)\right]\;}\]





<div class="remark" markdown="1">

**Read this first**

**Read it as a sentence.** “The happiness I give up by eating one loaf less today equals the discounted happiness I gain by eating the extra grain it grows into tomorrow.” When these two are equal, she has no reason to change her plan. That is what a first-order condition *is*.

</div>



## Step 3: Connect the pieces

There is only one character, so “connecting” means making sure the island’s accounts balance. The full model has three equations:



\[\begin{aligned}
\frac{1}{c_t} &= \beta\,\mathbb{E}_t\!\left[\frac{1}{c_{t+1}}\Big(\alpha\, e^{a_{t+1}} k_t^{\alpha-1} + 1-\delta\Big)\right] && \text{(Euler equation)}\\
k_t &= e^{a_t} k_{t-1}^{\alpha} + (1-\delta)k_{t-1} - c_t && \text{(resource constraint)}\\
a_t &= \rho\, a_{t-1} + \varepsilon_t && \text{(luck follows a pattern)}
\end{aligned}\]

 where \(A_t = e^{a_t}\).

## Step 4: Count

Unknowns (endogenous variables): \(c\), \(k\), \(a\). That is **three**. Equations: the Euler equation, the resource constraint and the productivity process. That is **three**. The count matches, so the model can be solved.

## Step 5: The steady state, by hand

With \(a=0\) and no time subscripts, the Euler equation gives \(1 = \beta(\alpha k^{\alpha-1} + 1 - \delta)\), so 

\[k = \left(\frac{\alpha}{1/\beta - 1 + \delta}\right)^{\frac{1}{1-\alpha}}, \qquad
y = k^{\alpha}, \qquad
c = y - \delta k .\]

 With the calibration \(\beta = 0.99\), \(\alpha = 0.33\), \(\delta = 0.025\) (quarterly), \(\rho = 0.95\) and a shock standard deviation of \(0.01\), the steady state is:

| Variable         | Value | Meaning                                 |
|:-----------------|------:|:----------------------------------------|
| \(k\)            | 28.35 | capital stock                           |
| \(y\)            | 3.015 | output                                  |
| \(c\)            | 2.307 | consumption                             |
| \(i = \delta k\) | 0.709 | investment                              |
| \(k/y\)          |  9.40 | capital–output ratio (quarterly output) |
| \(c/y\)          | 0.765 | consumption share                       |
| \(i/y\)          | 0.235 | investment share                        |

These are plausible magnitudes: about three-quarters of output is eaten, about a quarter planted. A capital–output ratio of roughly 9.4 on a quarterly basis corresponds to about 2.35 years of output, which is the ordinary order of magnitude in growth models. If your own steady state shows negative consumption, you have a typo.

## Step 6: The Dynare file

    // ramsey.mod  --  the island economy
    var c k a;
    varexo e;
    parameters beta alpha delta rho;

    beta  = 0.99;
    alpha = 0.33;
    delta = 0.025;
    rho   = 0.95;

    model;
      // Euler equation: give up a loaf today vs. gain tomorrow
      1/c = beta * (1/c(+1)) * (alpha*exp(a(+1))*k^(alpha-1) + 1 - delta);
      // Resource constraint: capital used today is k(-1)
      k = exp(a)*k(-1)^alpha + (1-delta)*k(-1) - c;
      // Luck
      a = rho*a(-1) + e;
    end;

    initval;
      k = ((alpha)/(1/beta - 1 + delta))^(1/(1-alpha));
      c = k^alpha - delta*k;
      a = 0;
      e = 0;
    end;

    shocks;
      var e; stderr 0.01;
    end;

    steady;
    check;
    stoch_simul(order=1, irf=120) c k a;

**The story-to-code table.** Every line of code maps back to a sentence of the story.

| Story sentence                                  | Equation            | Where in the file     |
|:------------------------------------------------|:--------------------|:----------------------|
| “I am indifferent between eating and planting.” | Euler equation      | first line of `model` |
| “Everything is eaten, planted or lost.”         | Resource constraint | second line           |
| “Luck has an echo.”                             | AR(1) shock         | third line            |
| “Which seed made today’s harvest?”              | `k(-1)`             | timing in line two    |

## Step 7: What Dynare should tell you

**The `check` output.** Running `ramsey.mod` in Dynare 6.0 prints:

``` {style="output"}
EIGENVALUES:
         Modulus             Real        Imaginary
            0.95             0.95                0
          0.9621           0.9621                0
            1.05             1.05                0
             Inf              Inf                0

There are 2 eigenvalue(s) larger than 1 in modulus
for 2 forward-looking variable(s)
The rank condition is verified.
```

Read this line by line. Dynare finds **two** forward-looking variables, not one: consumption, because \(c_{t+1}\) appears in the Euler equation, and also the productivity variable \(a\), because \(a_{t+1}\) appears there too. It also finds two eigenvalues outside the unit circle (\(1.05\) and \(\infty\)). Two explosive roots for two forward-looking variables is exactly the Blanchard–Kahn condition, so the rank condition is verified. The two stable roots are \(0.95\) (the persistence \(\rho\) of luck) and \(0.9621\) (how slowly capital returns to its steady state). The “\(\infty\)” is not an error: it arises because one equation has no lagged value to pair with, and Dynare reports it that way.

**A lesson in counting.** Beginners often count only consumption as “the” jump variable and then worry that Dynare disagrees. Dynare counts every variable that appears with a lead, including exogenous processes. If your own count differs by one, look for such a variable.

**The impulse response.** Dynare’s response to a one-standard-deviation (1%) productivity shock, expressed as a percentage deviation from steady state, is:

| Variable                          |    Response | When                               |
|:----------------------------------|------------:|:-----------------------------------|
| Consumption, on impact            | \(+0.32\%\) | quarter 1 (the shock quarter)      |
| Consumption, peak                 | \(+0.53\%\) | quarter 17, about four years later |
| Capital, on impact                | \(+0.08\%\) | quarter 1                          |
| Capital, peak                     | \(+0.69\%\) | quarter 22, about five years later |
| Capital falls below half its peak |             | quarter 61, about fifteen years    |

*These come from running the file above in Dynare 6.0 (with `irf=120`). Yours should match to the digits shown; a different sign or shape means a typo.*



<div class="remark" markdown="1">

**Read this first**

**Reading the picture.**

-   **Consumption jumps on impact** and then keeps rising. Ayesha is wealthier today, but she also knows the good luck will fade, so she smooths: she spends a little more now and saves much of the windfall.

-   **Capital climbs slowly**, because building seed takes many periods. This is the *dynamic* in DSGE: today’s saving becomes tomorrow’s capital.

-   **Everything returns to the steady state** because \(\rho<1\) and the Blanchard–Kahn condition holds. The ball goes back to the bowl.

-   **Why consumption keeps rising after the shock has faded:** extra capital raises output for many years, and she consumes some of that gain, slowly.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “Following a one-percent productivity shock, consumption rises by about 0.3 percent on impact and peaks at roughly 0.5 percent after four years, while capital builds up slowly and peaks at about 0.7 percent after more than five years. The responses are hump-shaped and return to the steady state, consistent with households smoothing the windfall by saving part of it.”

*Always write numbers that came from your own output. Replace those above with your run if they differ.*

</div>





<div class="remark" markdown="1">

**What breaks silently: Consumption jumps and then explodes**

**What you see:** The impulse responses shoot off the page, or Dynare says no stable equilibrium.

**Most likely cause:** The resource constraint was written with `k` where it should be `k(-1)`, so the model treats today’s capital as if it already produced today’s output. In story terms: Ayesha is eating grain from a field she has not yet planted.

**How to confirm:** Re-run `check;`. If the eigenvalue count has changed, timing is the problem.

**Second most likely cause:** A sign slip in the Euler equation, such as \(-\delta\) instead of \(1-\delta\).

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Why log utility? How would the response change with a different curvature of utility?

2.  Is the productivity process calibrated or estimated? What are \(\rho\) and \(\sigma\) based on?

3.  Labour is fixed here. How does the answer change when hours can respond? (This is the next step in Part II.)

4.  The model has no money, no prices, no government. What question can it *not* answer?

</div>





<div class="remark" markdown="1">

**Story: The ending of the first part**

Ayesha prints the figure. She holds it up to the window. A line rising, a line following, both bending gently back to nothing.

She thinks of the night with the cold tea and the unanswered email. The problem is not solved. The ministry’s question still waits, much bigger than an island with one woman and some grain. But she knows now what a model is made of: a person who wants something, a rule that limits her, and a condition that says when she stops improving her plan.

She opens a new file and types, slowly: `// chapter 5: add labour`.

</div>





<div class="remark" markdown="1">

**Level up**

Ayesha works no hours in this model, because labour is fixed. In Part II she will let her choose how much to work, and the story changes: the shock now makes work more rewarding, so she works more and the economy booms. That one extra choice turns the growth model into a **real business cycle** model. Before you turn the page, predict: will hours *rise* or *fall* after a positive productivity shock, and why?

</div>

## Problem set
1. Derive the Euler equation of the stochastic Ramsey model from the Lagrangian with \(u(c)=\ln c\), \(k_t=A_tk_{t-1}^{\alpha}+(1-\delta)k_{t-1}-c_t\).
2. Show that at the steady state the marginal product of capital equals \(1/\beta-1+\delta\), and compute \(k/y\) and \(i/y\) for \(\beta=0.99,\alpha=0.33,\delta=0.025\).
3. Linearise the Euler equation and the resource constraint around the steady state and show that the system in \((\hat k_{t-1},\hat c_t)\) has one stable and one unstable root.
4. After a 1% technology shock with \(\rho=0.95\), consumption jumps by 0.32% and peaks at 0.53% in quarter 17, while capital peaks at 0.69% in quarter 22. Explain the order of the peaks.
5. Run Lab 4.1 and compare the nonlinear response with the first-order Dynare numbers.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The Lagrangian is \(\mathbb{E}_0\sum\beta^t\{\ln c_t+\lambda_t[A_tk_{t-1}^{\alpha}+(1-\delta)k_{t-1}-c_t-k_t]\}\). The condition for \(c_t\) is \(\lambda_t=1/c_t\); for \(k_t\) it is \(\lambda_t=\beta\mathbb{E}_t\lambda_{t+1}(\alpha A_{t+1}k_t^{\alpha-1}+1-\delta)\). Combining gives the Euler equation \(1/c_t=\beta\mathbb{E}_t[(\alpha A_{t+1}k_t^{\alpha-1}+1-\delta)/c_{t+1}]\): "give up one loaf today and plant it; it is worth what it grows into tomorrow."

**2.** Set \(c_{t+1}=c_t\) and \(A=1\): \(1=\beta(\alpha k^{\alpha-1}+1-\delta)\), hence \(\alpha k^{\alpha-1}=1/\beta-1+\delta\). Then \(k=28.35\), \(y=3.015\), so \(k/y=9.40\). Investment is \(\delta k=0.709\), so \(i/y=0.235\) and \(c/y=0.765\).

**3.** Linearising gives a two-dimensional system in \((\hat k_{t-1},\hat c_t)\). At the steady state the product of its two roots equals \(1/\beta>1\) (the determinant of the transition matrix), and the trace condition puts one root inside and one outside the unit circle: a saddle. There is one jump variable, so exactly one explosive root is required, and it is there.

**4.** Consumption is a forward-looking choice and jumps with the present value of the extra income; capital is a stock that keeps accumulating for as long as investment exceeds depreciation. Capital therefore peaks later than any flow variable: it is the integral of past saving. The numbers are the ones Dynare reports; the order of the peaks (consumption in quarter 17, capital in quarter 22) is the point of the question, and a good answer says why a stock peaks after the flow that feeds it.

**5.** The lab's nonlinear response agrees with the first-order response to two decimals at the reported points, so the tangent is a good approximation for a 1% shock.
</details>

## Computational lab

### Lab 4.1 — The Ramsey impulse response by shooting

*Data:* simulated. *Software:* Octave or MATLAB, no Dynare needed.

1. Compute the steady state from the formulas of Lecture 2.
2. Hit the economy with a 1% technology shock in period 1. Guess consumption \(c_1\), iterate the Euler equation and the resource constraint forward, and bisect on \(c_1\) so that capital neither collapses nor explodes.
3. Report the impact and peak responses of consumption and capital in percent, and compare with the first-order Dynare numbers of Lecture 4.

*Starter*

```matlab
beta=0.99; alpha=0.33; delta=0.025; rho=0.95; T=400;
kss = 0; css = 0;     % TODO: steady state
a = zeros(T+1,1); a(1) = 0.01;   % TODO: AR(1) path of the shock
lo = 0.5*css; hi = 1.5*css;
for it = 1:200
  % TODO: mid = (lo+hi)/2; iterate forward; if k collapses, hi = mid; if k explodes, lo = mid
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab04_shoot.m`*

```matlab
% Lab 4: nonlinear impulse response of the Ramsey model by shooting
beta=0.99; alpha=0.33; delta=0.025; rho=0.95; T=400;
kss = (alpha/(1/beta-1+delta))^(1/(1-alpha)); css = kss^alpha - delta*kss;
a = zeros(T+1,1); a(1) = 0.01; for t = 2:T+1, a(t) = rho*a(t-1); end
function [c,k,ok] = path(c1,a,kss,beta,alpha,delta,T)
  c = zeros(T,1); k = zeros(T,1); k0 = kss;
  c(1) = c1; k(1) = exp(a(1))*k0^alpha + (1-delta)*k0 - c(1); ok = 0;
  for t = 1:T-1
    c(t+1) = beta*c(t)*(alpha*exp(a(t+1))*k(t)^(alpha-1)+1-delta);
    k(t+1) = exp(a(t+1))*k(t)^alpha + (1-delta)*k(t) - c(t+1);
    if k(t+1) < 0 || c(t+1) <= 0, ok = -1; return; end    % c1 too high
    if k(t+1) > 1.5*kss, ok = 1; return; end              % c1 too low
  end
end
lo = 0.5*css; hi = 1.5*css;
for it = 1:200
  mid = (lo+hi)/2; [c,k,ok] = path(mid,a,kss,beta,alpha,delta,T);
  if ok == -1, hi = mid; else lo = mid; end
end
[c,k,ok] = path(mid,a,kss,beta,alpha,delta,T);
H = 60; cd_ = 100*(c(1:H)/css-1); kd = 100*(k(1:H)/kss-1);   % first 60 quarters, before the knife-edge path peels off
[cp,qc] = max(cd_); [kp,qk] = max(kd);
printf('steady state: k = %.2f, c = %.3f, k/y = %.2f\n', kss, css, kss/kss^alpha);
printf('consumption: impact %.2f%%, peak %.2f%% in quarter %d\n', cd_(1), cp, qc);
printf('capital:     impact %.2f%%, peak %.2f%% in quarter %d\n', kd(1), kp, qk);
```

Output (GNU Octave):

```text
steady state: k = 28.35, c = 2.307, k/y = 9.40
consumption: impact 0.32%, peak 0.53% in quarter 17
capital:     impact 0.08%, peak 0.69% in quarter 22
```

These agree with the Dynare first-order responses in this lecture (consumption \(+0.32\%\) on impact, peak \(+0.53\%\) in quarter 17; capital \(+0.08\%\) on impact, peak \(+0.69\%\) in quarter 22). A solver that uses the full nonlinear equations and one that uses the tangent give the same answer to two decimals for a 1% shock; Lecture 22 asks when this stops being true. The code only reports the first 60 quarters because a shooting path peels off the saddle path numerically at long horizons.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 4, *The Ramsey Model*, in *From Decision to Dynamics* (PDF, page 24)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=24) · [Part I, Foundations](../../../dsge-book/index.html#part-I)

**Dynare models:** [`ramsey.mod`](../code/dynare/ramsey.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab04_shoot.m`](../code/labs/lab04_shoot.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-ramsey">Ramsey growth model</a> (DSGE Lab)</p><p><strong>Lectures:</strong> <a href="../../calculus/lectures/13-differential-equations-dynamics.html">Calculus, Lecture 13: Differential Equations and Continuous-Time Dynamics</a> · <a href="../../advanced-macroeconomics/lectures/01-dynamic-household.html">Advanced Macroeconomics, Lecture 1: The Dynamic Household: Intertemporal Choice and Euler Equations</a> · <a href="../../advanced-macroeconomics/lectures/03-solow-ramsey.html">Advanced Macroeconomics, Lecture 3: Solow and Ramsey Growth: Steady States and Transitional Dynamics</a></p></div>

<!--/course-links-->

## Further reading
- Ramsey, F. (1928), "A Mathematical Theory of Saving," *Economic Journal*.
- Cass, D. (1965), "Optimum Growth in an Aggregative Model of Capital Accumulation," *Review of Economic Studies*.
- Koopmans, T. (1965), "On the Concept of Optimal Economic Growth," in *The Econometric Approach to Development Planning*.
- Romer, D. (2019), *Advanced Macroeconomics*, 5th ed., ch. 2.
