# Lecture 08 — The Three-Equation New Keynesian Model

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Assemble the three-equation New Keynesian model from the Bakers' pricing, Ayesha's Euler equation and a Taylor rule, and count eight equations against eight unknowns.
- Define the natural rate and the output gap, and say why the natural rate falls after a positive technology shock.
- Compute the impact responses to a monetary and a technology shock, and explain why hours fall after a technology improvement under this rule.
- Verify the closed-form solution for an AR(1) policy shock against a numerical solution.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How do output, inflation and the interest rate respond to a monetary policy shock and to a technology shock when prices are sticky?\
**Model:** Log-linear New Keynesian model with Calvo price setting, a Taylor rule and an AR(1) technology shock.\
**Data:** None needed to solve it; the parameters are calibrated.\
**Software:** Dynare (file `nk3.mod`).

</div>





<div class="remark" markdown="1">

**Story: The price board**

Hamid’s price board is a small tragedy of caution. Repainting it costs him little. What costs him is what the new price says to his customers: *I am the one who raised it*.

So he waits, uneasy, afraid of the customer’s face as much as of the flour bill. Some mornings a customer tells him the bread is cheap. Some mornings his supplier tells him the flour is dear. And once in a while, perhaps one season in four, a quiet moment comes in which he finally picks up the brush.

Ayesha writes in her notebook: *not every baker changes his price at the same time. Most of the time, most of them cannot.* It is, she realises, the simplest idea in the whole chapter, and the one with the most consequences.

</div>



## Step 1: Meet the characters

-   **Ayesha, the household.** As in Part II she eats and works, but now she holds a bond that pays the nominal interest rate \(i_t\).

-   **The Bakers.** Many bakers, each selling a slightly different loaf, so each has some power to set a price. Like Hamid, each can change the price only occasionally.

-   **The Calvo fairy.** Each quarter, a baker is allowed to reset the price with probability \(1-\theta\), and otherwise is stuck. This is a device (Calvo, 1983), not a theory of why prices stick, but it gives a tractable model. With \(\theta=0.75\) a price lasts, on average, \(1/(1-\theta)=4\) quarters.

-   **The Governor, the central bank.** She sets the nominal interest rate by a rule.

-   **Luck.** Technology \(a_t\) follows an AR(1) process, and a separate shock \(v_t\) moves the policy rate.

## Step 2: Ayesha’s problem becomes the IS curve

Ayesha maximizes \(\mathbb{E}_0\sum\beta^t\big[\tfrac{C_t^{1-\sigma}}{1-\sigma}-\tfrac{N_t^{1+\varphi}}{1+\varphi}\big]\) subject to a budget constraint in which she can save in a nominal bond. Her saving first-order condition is the Euler equation again: give up a loaf today, earn the *real* return, eat more tomorrow. Log-linearised, and written in terms of the **output gap** \(x_t\) (the difference between output and the output that would prevail if all prices were flexible), it becomes 

\[\boxed{\;x_t = \mathbb{E}_t x_{t+1}-\frac{1}{\sigma}\Big(i_t-\mathbb{E}_t\pi_{t+1}-r^{n}_t\Big)\;}\]





<div class="remark" markdown="1">

**Read this first**

**Read it as a sentence.** “If the real interest rate \(i_t-\mathbb{E}_t\pi_{t+1}\) is above the *natural* rate \(r^n_t\) (the real rate that would prevail with flexible prices), saving is more attractive than usual, so Ayesha spends less today and the output gap falls. If it is below, she spends more.”

</div>



Here \(\sigma\) governs how strongly she wants to smooth consumption. The **natural rate** responds to technology: a persistent boost to productivity makes the economy want to consume today, in anticipation of higher output tomorrow, and the natural rate is 

\[r^n_t=\sigma\psi(\rho_a-1)a_t,\qquad \psi=\frac{1+\varphi}{\sigma+\varphi},\]

 where \(\psi\) is the response of flexible-price output to technology: \(y^n_t=\psi a_t\).

## Step 3: The Bakers’ problem becomes the Phillips curve

A baker’s loaf faces a demand \(Y_t(j)=\big(P_t(j)/P_t\big)^{-\varepsilon}Y_t\), where \(\varepsilon\) measures how easily customers switch to another baker. If prices were flexible, the baker would charge a markup \(\varepsilon/(\varepsilon-1)\) over marginal cost. The Calvo fairy makes this impossible. When a baker *does* get to reset, he knows the price may stay for several quarters, so he picks a price that balances his *future* marginal costs, not only today’s.

In words: *the reset price is a weighted average of current and expected future costs, the weights falling at the rate \(\beta\theta\).* Aggregating over all bakers, and log-linearising, gives 

\[\boxed{\;\pi_t=\beta\,\mathbb{E}_t\pi_{t+1}+\kappa\,x_t,\qquad \kappa=\lambda(\sigma+\varphi),\qquad \lambda=\frac{(1-\theta)(1-\beta\theta)}{\theta}\;}\]





<div class="remark" markdown="1">

**Read this first**

**Read it as a sentence.** “Inflation today is what bakers expect inflation to be tomorrow, plus a push when demand is strong.” When the output gap is positive, labour is dear, bakers’ marginal costs are above normal, and those who can reset raise their prices. The slope \(\kappa\) tells you how strongly: with \(\theta=0.75\) and the other values below, \(\lambda=0.0858\) and \(\kappa=0.1717\). **A higher \(\theta\) (stickier prices) means a flatter Phillips curve.**

</div>



(Marginal cost follows the output gap because, with labour as the only input, the real wage rises with output, \(w_t-p_t=\sigma y_t+\varphi n_t\), and productivity enters one-for-one. The full derivation appears in Galí, 2015.)

## Step 4: The Governor’s rule



\[i_t=\phi_\pi\,\pi_t+\phi_x\,x_t+v_t .\]

 Read it as: *“I raise the interest rate when inflation or the output gap is above normal, and \(v_t\) is my occasional surprise.”* This is a **Taylor rule** (Taylor, 1993). Lecture 9 studies which values of \(\phi_\pi\) and \(\phi_x\) make the model well behaved.

## Step 5: Connect and count

| \#  | Equation                                                                    | Owner                      |
|:---:|:----------------------------------------------------------------------------|:---------------------------|
|  1  | \(\pi_t=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t\)                             | Bakers (pricing)           |
|  2  | \(x_t=\mathbb{E}_t x_{t+1}-\tfrac1\sigma(i_t-\mathbb{E}_t\pi_{t+1}-r^n_t)\) | Ayesha (saving)            |
|  3  | \(i_t=\phi_\pi\pi_t+\phi_x x_t+v_t\)                                        | the Governor               |
|  4  | \(r^n_t=\sigma\psi(\rho_a-1)a_t\)                                           | the flexible-price economy |
|  5  | \(y_t=x_t+\psi a_t\)                                                        | definition of output       |
|  6  | \(n_t=y_t-a_t\)                                                             | production (\(y=a+n\))     |
|  7  | \(a_t=\rho_a a_{t-1}+\varepsilon^a_t\)                                      | Luck (technology)          |
|  8  | \(v_t=\rho_v v_{t-1}+\varepsilon^v_t\)                                      | Luck (policy shock)        |

Eight unknowns (\(\pi,x,i,y,n,a,v,r^n\)), eight equations. A useful observation for later: *without the Governor’s rule there would be seven equations for eight unknowns.* The central bank’s rule is what closes the model.

## Step 6: Calibrate

|          Parameter          | Value             | Meaning                                             |
|:---------------------------:|:------------------|:----------------------------------------------------|
|          \(\beta\)          | 0.99              | quarterly discount factor                           |
|         \(\sigma\)          | 1                 | curvature of utility (log utility)                  |
|         \(\varphi\)         | 1                 | inverse Frisch elasticity                           |
|         \(\theta\)          | 0.75              | Calvo stickiness: prices last 4 quarters on average |
|        \(\phi_\pi\)         | 1.5               | policy response to inflation                        |
|         \(\phi_x\)          | 0.125             | policy response to the output gap (\(=0.5/4\))      |
|         \(\rho_a\)          | 0.9               | persistence of technology                           |
|         \(\rho_v\)          | 0.5               | persistence of the policy shock                     |
| \(\lambda,\ \kappa,\ \psi\) | 0.0858, 0.1717, 1 | derived from the values above                       |

These are illustrative values in the spirit of the textbook calibration; they are not estimates from any data set. The \(\phi_x=0.125\) is Taylor’s \(0.5\) on the (annualised) gap, divided by four to match a quarterly rate. Lecture 7’s calibration advice applies again: for your own country, calibrate \(\theta\) from micro price-setting evidence or report results for a range.

## Step 7: The Dynare file

```matlab
// nk3.mod -- the three-equation New Keynesian model (log-linear)
var pi x i y n a v rn;
varexo e_a e_v;
parameters beta sigma phi theta lambda kappa psi phi_pi phi_x rho_a rho_v;

beta   = 0.99;    // discount factor
sigma  = 1;       // curvature of utility (log utility)
phi    = 1;       // inverse Frisch elasticity
theta  = 0.75;    // Calvo: probability a price stays fixed (4 quarters on average)
lambda = (1-theta)*(1-beta*theta)/theta;   // price-adjustment speed
kappa  = lambda*(sigma+phi);               // slope of the Phillips curve
psi    = (1+phi)/(sigma+phi);              // response of natural output to technology
phi_pi = 1.5;     // Taylor rule: response to inflation
phi_x  = 0.125;   // Taylor rule: response to the output gap
rho_a  = 0.9;     // persistence of technology
rho_v  = 0.5;     // persistence of the monetary shock

model(linear);
  pi = beta*pi(+1) + kappa*x;                  // Phillips curve (Bakery's pricing)
  x  = x(+1) - (1/sigma)*(i - pi(+1) - rn);    // IS curve (Ayesha's Euler equation)
  i  = phi_pi*pi + phi_x*x + v;                // Taylor rule (the central bank)
  rn = sigma*psi*(rho_a-1)*a;                  // natural rate of interest
  y  = x + psi*a;                              // output = gap + natural output
  n  = y - a;                                  // hours: y = a + n
  a  = rho_a*a(-1) + e_a;                      // technology
  v  = rho_v*v(-1) + e_v;                      // monetary policy shock
end;

shocks;
  var e_a; stderr 0.01;
  var e_v; stderr 0.0025;
end;

check;
stoch_simul(order=1, irf=40, nograph) pi x i y n;
```

Two new features. First, `model(linear)` tells Dynare that the equations are already linear in deviations from steady state, so every variable has steady state zero and no `initval` block is needed. Second, the shocks are given in quarterly units: \(\varepsilon^v\) has standard deviation \(0.0025\), a one-percentage-point (annualised) policy surprise, chosen so the plots are readable.

```text
EIGENVALUES:
         Modulus             Real        Imaginary
             0.5              0.5                0
             0.9              0.9                0
           1.182            1.154           0.2533
           1.182            1.154          -0.2533

There are 2 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition is verified.
```

Two eigenvalues outside the unit circle for two forward-looking variables (\(\pi\) and \(x\)): the Blanchard–Kahn condition holds, and the model has a unique stable solution.

## Step 8: Reading the output

![Top row: responses to a monetary policy shock (a surprise of one annualised percentage point in the policy-rate rule). Bottom row: responses to a 1% technology shock; the dashed line is the output that would prevail with flexible prices. Inflation and interest rates are annualised (Dynare 6.0, `nk3.mod`).](../figs/ch08_nk3_irf.png)

| Impact response           | Monetary shock | Technology shock (1%) |
|:--------------------------|---------------:|----------------------:|
| Output                    |    \(-0.26\%\) |           \(+0.91\%\) |
| Output gap                |    \(-0.26\%\) |           \(-0.09\%\) |
| Hours                     |    \(-0.26\%\) |           \(-0.09\%\) |
| Inflation (annualised)    |   \(-0.35\) pp |          \(-0.54\) pp |
| Nominal rate (annualised) |   \(+0.34\) pp |          \(-0.85\) pp |



<div class="remark" markdown="1">

**Read this first**

**Monetary tightening.** The shock shifts the Governor’s rule by one point (annualised), but the policy rate rises by only 0.34 points, because inflation and the output gap fall and the rule responds to both. Because bakers cannot lower prices at once, inflation expectations fall only a little, and the *real* rate rises by about 0.52 points. That is the sticky-price mechanism: a nominal move becomes a real move. Ayesha postpones spending, the output gap falls by 0.26%, and hours fall with it. Inflation falls because the weaker economy lowers bakers’ costs.

**Technology boom.** Flexible-price output would rise by the full 1%. Actual output rises by only 0.91%, so the gap is negative (about \(-0.09\%\)) and hours *fall*, since \(n=y-a\). Compare Lecture 5, where hours *rose* after a technology shock: there, prices adjusted, and Ayesha worked more because the wage was high. Here the Governor does not cut the rate enough to let demand keep up with the extra supply, so firms need less labour. The fall in hours after a technology improvement is a well-known prediction of sticky-price models, and its empirical status has been debated since Galí (1999).

**Who drives what.** Dynare’s variance decomposition:

</div>



```text
VARIANCE DECOMPOSITION (in percent)
         e_a     e_v
pi     90.22    9.78
x      30.05   69.95
i      96.06    3.94
y      98.01    1.99
n      30.05   69.95
```



<div class="remark" markdown="1">

**Read this first**

Technology explains almost all the variation in inflation, the interest rate and output (90–98%), while the monetary shock explains about 70% of the output gap and hours. Notice that this depends on the *relative sizes* I gave the two shocks (1% against a quarter of a percent), not on any estimate.

</div>





<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “A contractionary monetary policy shock that raises the annualised policy rate by 0.34 percentage points lowers the output gap by 0.26 percent and inflation by 0.35 percentage points (annualised) on impact. The effect operates through the real rate, which rises by about half a point because prices are sticky. In response to a one-percent technology shock, output rises by 0.91 percent, less than the 1 percent of flexible-price output, so the gap and hours fall slightly.”

*Always state the units: quarterly or annualised, percent or percentage points.*

</div>





<div class="remark" markdown="1">

**Read this first**

**Blind spots of the three-equation model.** There is no capital, so investment, the main amplifier in Lecture 5, is missing. There is no unemployment, no financial sector and no government. Prices are sticky by assumption. The Taylor rule, rather than the central bank’s actual goals, drives policy. And the model is a linear approximation around zero inflation, which is poor for large shocks or high inflation. Part V adds many of these missing pieces.

</div>





<div class="remark" markdown="1">

**What breaks silently: Three mistakes, three different symptoms**

Each of the following is a real run of `nk3.mod` with one deliberate change.

**1. A sign slip in the IS curve.** Writing \(+\) instead of \(-\) before the real-rate term gives:

``` {style="output"}
There are 1 eigenvalue(s) larger than 1 in modulus
for 2 forward-looking variable(s)
The rank condition ISN'T verified!
Blanchard & Kahn conditions are not satisfied: indeterminacy.
```

The message talks about *indeterminacy*, but the cause is a sign error, not a weak policy rule. This is why it pays to compare your equations with the story before blaming the economics.

**2. Mixing units (a silent error).** Suppose the interest rate is annualised but inflation is quarterly, so the IS curve reads `4*i - pi(+1)`. Dynare reports that the rank condition is verified. But the output-gap response to the policy shock is \(-0.349\%\) instead of \(-0.259\%\) (35% larger), and inflation falls by \(0.47\) instead of \(0.35\) points. Nothing warns you.

**3. Using \(\lambda\) instead of \(\kappa\) (also silent).** Typing the slope of the Phillips curve as `lambda` rather than `kappa` omits the factor \((\sigma+\varphi)\). The model solves; the output gap falls by \(0.315\%\) (21% more) and inflation by only \(0.21\) points (39% less).

**The defence is the same as in Lecture 5:** read every equation against its story, and check one response against a hand calculation. Here, with \(\rho_v=0.5\) and the policy rule, the sign of every impact response is predictable in advance.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Why \(\theta=0.75\)? Micro evidence suggests that prices change more often than every four quarters for many goods. How sensitive are the results?

2.  Calvo pricing is not a theory of price stickiness. What if the true friction is information, or menu costs?

3.  The slope \(\kappa\) of the Phillips curve is notoriously hard to estimate. What value did you use, and what would a flatter or steeper curve do?

4.  Your Taylor rule responds to the output gap, which is unobservable. Would a rule on output growth or on the unemployment rate change the results?

5.  In the data, hours may rise after technology improvements. How does your model address that?

</div>





<div class="remark" markdown="1">

**Story: A different kind of quiet**

The model runs. She watches the monetary shock appear on the screen: the Governor raises the rate, the real rate rises further, demand dips, and prices, slowly, follow.

She thinks of Hamid on his stool. The model does not know his name, but it is built from his hesitation. What a wage-setter fears, what a baker waits for, the quiet moment before the brush: all of it is in that single parameter, \(\theta\). She had thought of economics as something done to people. She is beginning to see it can also be something drawn from them.

</div>





<div class="remark" markdown="1">

**Level up**

Everything here depends on the Governor’s rule. Try changing \(\phi_\pi\) in `nk3.mod` from \(1.5\) to \(0.9\) and run it. Before you do, predict: will the model still have a unique solution? Lecture 9 explains what you will see, and why.

</div>

## Problem set
1. Starting from \(\pi_t=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t\), \(x_t=\mathbb{E}_tx_{t+1}-\sigma^{-1}(i_t-\mathbb{E}_t\pi_{t+1}-r^n_t)\) and \(i_t=\phi_\pi\pi_t+\phi_xx_t+v_t\), guess \(x_t=\gamma_xv_t\), \(\pi_t=\gamma_\pi v_t\) with \(v_t=\rho_vv_{t-1}+\varepsilon^v_t\) and find \(\gamma_x,\gamma_\pi\).
2. With \(\sigma=1,\varphi=1,\theta=0.75,\beta=0.99\) compute \(\lambda=(1-\theta)(1-\beta\theta)/\theta\) and \(\kappa=\lambda(\sigma+\varphi)\).
3. Derive the natural rate \(r^n_t=\sigma\psi(\rho_a-1)a_t\) and explain its sign after a positive technology shock.
4. Explain why hours fall after a technology shock in this model although they rose in Lecture 5.
5. Compute the impact responses with Lab 8.1 and check the closed form for the policy shock.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** Substituting the guesses, \(\mathbb{E}_t\pi_{t+1}=\rho_v\gamma_\pi v_t\) and \(\mathbb{E}_tx_{t+1}=\rho_v\gamma_xv_t\). The Phillips curve gives \(\gamma_\pi(1-\beta\rho_v)=\kappa\gamma_x\). The IS curve gives \(\gamma_x(1-\rho_v)=-\sigma^{-1}\left(\phi_\pi\gamma_\pi+\phi_x\gamma_x+1-\rho_v\gamma_\pi\right)\). Hence \(\gamma_x=-(1-\beta\rho_v)\Lambda_v\) and \(\gamma_\pi=-\kappa\Lambda_v\), with \(\Lambda_v=1/[(1-\beta\rho_v)(\sigma(1-\rho_v)+\phi_x)+\kappa(\phi_\pi-\rho_v)]\). With \(\rho_v=0.5\), \(\beta=0.99\), \(\kappa=0.1717\), \(\phi_\pi=1.5\), \(\phi_x=0.125\) and a shock of 0.25 this gives a gap of \(-0.2591\%\) and quarterly inflation of \(-0.0881\%\), which is \(-0.35\) pp annualised.

**2.** \(\lambda=0.25\times(1-0.7425)/0.75=0.0858\) and \(\kappa=2\lambda=0.1717\).

**3.** The natural rate is the real rate of the flexible-price economy. With technology \(a_t\), natural output is \(y^n_t=\psi a_t\), \(\psi=(1+\varphi)/(\sigma+\varphi)\); the Euler equation then gives \(r^n_t=\sigma(\mathbb{E}_ty^n_{t+1}-y^n_t)=\sigma\psi(\rho_a-1)a_t\). It is negative after a positive shock because natural output is above trend and expected to decline: households need a low real rate to be willing to consume the extra output now.

**4.** Here the rule does not cut the rate by enough: the rate falls by 0.85 pp (annualised), less than the natural rate, so demand rises by less than potential output and the gap is negative (about \(-0.09\%\)). Hours are \(n=y-a\), so they fall with the gap. In the RBC model prices adjust and the real wage rises, drawing out labour.

**5.** The lab reproduces the lecture's table; the closed-form values are the numbers in Problem 1.
</details>

## Computational lab

### Lab 8.1 — The three-equation model without Dynare

*Data:* simulated. *Software:* Octave or MATLAB. Files `nk_model.m`, `lre_add.m`, `solve_lre.m`.

1. Open `nk_model.m` and match each of its eight rows to an equation in the lecture's count table.
2. Solve the model with \(\phi_\pi=1.5,\ \phi_x=0.125\) and print the impact responses to a 1% technology shock and a 25 bp policy shock.
3. Compare the output gap and inflation after the policy shock with the closed form.

*Starter*

```matlab
[P,Q,info,nm,par] = nk_model(1.5, 0.125);
tech = Q(:,1)*0.01; mon = Q(:,2)*0.0025;   % columns of Q: technology shock, policy shock
% TODO: print output, gap, hours (x100, in %) and inflation, rate (x400, annualised, in pp)
% TODO: closed form: Lam = 1/((1-beta*rho_v)*(sigma*(1-rho_v)+phi_x)+kappa*(phi_pi-rho_v))
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab08_nk.m`*

```matlab
% Lab 8: impact responses of the three-equation model (technology 1%, monetary 25 bp)
[P,Q,info,nm,par] = nk_model(1.5, 0.125);
printf('kappa = %.4f, info = %d\n', par.kappa, info);
tech = Q(:,1)*0.01; mon = Q(:,2)*0.0025;     % shock sizes: 1%% technology, 0.25 (quarterly, in %% points /100) policy shock
printf('%-26s %14s %16s\n','Impact response','monetary shock','technology shock');
printf('%-26s %+13.2f%% %+15.2f%%\n','Output', 100*mon(4), 100*tech(4));
printf('%-26s %+13.2f%% %+15.2f%%\n','Output gap', 100*mon(2), 100*tech(2));
printf('%-26s %+13.2f%% %+15.2f%%\n','Hours', 100*mon(5), 100*tech(5));
printf('%-26s %+11.2f pp %+13.2f pp\n','Inflation (annualised)', 400*mon(1), 400*tech(1));
printf('%-26s %+11.2f pp %+13.2f pp\n','Nominal rate (annualised)', 400*mon(3), 400*tech(3));
% closed form for the policy shock: x = -(1-beta*rho_v)*Lam*v, pi = -kappa*Lam*v
beta=0.99; rv=0.5; k=par.kappa; Lam = 1/((1-beta*rv)*(1*(1-rv)+0.125)+k*(1.5-rv));
printf('closed form: gap = %.4f%%, pi = %.4f%% per quarter\n', -100*(1-beta*rv)*Lam*0.0025, -100*k*Lam*0.0025);
```

Output (GNU Octave):

```text
kappa = 0.1717, info = 0
Impact response            monetary shock technology shock
Output                             -0.26%           +0.91%
Output gap                         -0.26%           -0.09%
Hours                              -0.26%           -0.09%
Inflation (annualised)           -0.35 pp         -0.54 pp
Nominal rate (annualised)        +0.34 pp         -0.85 pp
closed form: gap = -0.2591%, pi = -0.0881% per quarter
```

The responses agree with the Dynare output of `nk3.mod` in this lecture, and the closed form agrees with the numerical solution: output gap \(-0.26\%\), annualised inflation \(-0.35\) pp (that is \(-0.0881\%\) per quarter). Output after the technology shock is 0.91% (Dynare's value is \(0.9145\%\)).
</details>

### Lab 8.2 — The model in Dynare

Run `nk3.mod` with `dynare nk3 noclearall`. Check that `check;` reports the right number of eigenvalues outside the unit circle (two forward-looking variables), and that the impulse responses agree with Lab 8.1 to two decimals.

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 8, *The Three-Equation New Keynesian Model*, in *From Decision to Dynamics* (PDF, page 49)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=49) · [Part III, The New Keynesian Core](../../../dsge-book/index.html#part-III)

**Dynare models:** [`nk3.mod`](../code/dynare/nk3.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab08_nk.m`](../code/labs/lab08_nk.m) · [`nk_model.m`](../code/labs/nk_model.m) · [`lre_add.m`](../code/labs/lre_add.m) · [`solve_lre.m`](../code/labs/solve_lre.m)

**DSGE Guide:** [Three-Equation New Keynesian Model](../../../dsge-guide/nk.html), the same model as a step-by-step workflow

**Try it in OES:** [DSGE Lab: run a Dynare model online](../../../oes/dsge/index.html)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-nk3">Three-equation New Keynesian model</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=nk">Build your own: basic New Keynesian</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/05-nominal-rigidities.html">Advanced Macroeconomics, Lecture 5: Nominal Rigidities, Calvo Pricing, and the New Keynesian Phillips Curve</a> · <a href="../../advanced-macroeconomics/lectures/06-three-equation-nk.html">Advanced Macroeconomics, Lecture 6: The Three-Equation New Keynesian Model</a> · <a href="../../monetary-economics/lectures/04-price-wage-setting.html">Monetary Economics, Lecture 4: Price and Wage Setting</a> · <a href="../../monetary-economics/lectures/05-basic-new-keynesian.html">Monetary Economics, Lecture 5: The Basic New Keynesian Model</a></p></div>

<!--/course-links-->

## Further reading
- Galí, J. (2015), *Monetary Policy, Inflation, and the Business Cycle*, ch. 3.
- Clarida, R., J. Galí and M. Gertler (1999), "The Science of Monetary Policy: A New Keynesian Perspective," *Journal of Economic Literature*.
- Woodford, M. (2003), *Interest and Prices*, ch. 3–4.
- Galí, J. (1999), "Technology, Employment, and the Business Cycle: Do Technology Shocks Explain Aggregate Fluctuations?," *American Economic Review*.
