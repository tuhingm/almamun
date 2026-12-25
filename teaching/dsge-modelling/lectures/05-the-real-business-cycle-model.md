# Lecture 05 — The Real Business Cycle Model

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Derive the household's and the firm's first-order conditions of the RBC model and read each as a sentence.
- Count eight unknowns against eight equations, calibrate \(\chi\) so that steady-state hours equal one third, and report the steady state.
- Log-linearise the model, solve it by the QZ method and reproduce the impact responses Dynare reports.
- Read the impulse responses and the HP-filtered moments, and say which moments the model gets right and which it misses.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How do output, hours, investment and wages respond to a productivity shock when households choose both how much to save and how much to work?\
**Model:** Real business cycle (RBC) model with a labour–leisure choice, Cobb–Douglas production and an AR(1) productivity shock.\
**Data:** None needed to solve it; Lecture 7 shows how to compare it with your data.\
**Software:** Dynare (file `rbc.mod`).

</div>





<div class="remark" markdown="1">

**Story: The year of the early rain**

The rains came three weeks early. By the second morning, Ayesha could see it in the field: heavier heads of grain than she had ever grown, and a market price that would pay well for every hour she spent cutting it.

She stood at the edge of the field at dusk, with the sickle in her hand, and the choice was not abstract. Her daughter was waiting at home; the light was fading; the grain would not wait. Every hour in the field was an hour not at home, but the wage for that hour was, this year, unusually good.

She stayed another two hours, torn, her heart pulling toward the house and her hands unable to stop. She also went home earlier the next week, when the rain had passed and the wage had fallen back. She did not think of it as an economic decision. But if you had asked her to draw it, she would have drawn a household that works more when work pays more, and less when it does not.

</div>



## Step 1: Meet the characters

Three characters live on the island now.

-   **Ayesha, the household.** She owns the land and the seed (capital). Each period she chooses how much to eat (\(c_t\)), how many hours to work (\(n_t\)), and how much to plant (\(i_t\)).

-   **The Bakery, the firm.** It does not own anything. It rents capital from Ayesha and hires her labour, and bakes output. It is competitive: it takes the wage \(w_t\) and the rental rate \(r_t\) as given.

-   **Luck.** A productivity shock \(A_t\) that makes baking easier or harder, and that is persistent.

## Step 2: Ayesha’s problem and her first-order conditions

Ayesha likes eating, dislikes working, and is patient but not infinitely so. Her lifetime happiness is 

\[\mathbb{E}_0\sum_{t=0}^{\infty}\beta^t\left[\ln c_t - \chi\,\frac{n_t^{1+\varphi}}{1+\varphi}\right],\]

 and she faces two constraints each period: what she earns must cover what she eats and plants, and seed accumulates: 

\[c_t + i_t = w_t n_t + r_t k_{t-1}, \qquad k_t = (1-\delta)k_{t-1} + i_t .\]

 The parameter \(\chi\) sets how much she dislikes work, and \(\varphi\) sets how fast the dislike grows with hours. (The elasticity of hours to the wage, holding wealth fixed, is \(1/\varphi\); this is the **Frisch elasticity**.)

**Her first-order conditions, each read as a sentence:**

| FOC                                                                                                | Read it as…                                                                                                 |
|:---------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------|
| \(\displaystyle \chi\, n_t^{\varphi}\, c_t = w_t\)                                                 | “I work until the pain of one more hour equals the loaves it earns, measured in happiness.”                 |
| \(\displaystyle \frac{1}{c_t}=\beta\,\mathbb{E}_t\!\left[\frac{r_{t+1}+1-\delta}{c_{t+1}}\right]\) | “Eating one loaf less today and planting it is worth exactly what it grows into tomorrow.” (Euler equation) |

The first line deserves a second look, because it holds the answer to the question we left at the end of Lecture 4. In log-deviations it reads 

\[\varphi\,\hat{n}_t = \hat{w}_t - \hat{c}_t .\]

 *Hours rise when the wage rises faster than consumption.* That is the whole mechanism of the business cycle in this model.

## Step 3: The Bakery’s problem

The Bakery picks hours and capital to maximize profit, \(A_t k_{t-1}^{\alpha}n_t^{1-\alpha} - w_t n_t - r_t k_{t-1}\). The first-order conditions are: 

\[w_t = (1-\alpha)\frac{y_t}{n_t}, \qquad r_t = \alpha\,\frac{y_t}{k_{t-1}} .\]

 Read them as: *“Hire until the wage equals what the last hour bakes; rent until the rent equals what the last field yields.”* With constant returns to scale, the Bakery pays out everything it earns: \(y_t = w_t n_t + r_t k_{t-1}\). Nobody keeps a profit, which is why Ayesha owns no shares in it.

## Step 4: Connect the characters

Ayesha and the Bakery never speak. They meet in two markets, and the prices \(w_t\) and \(r_t\) in Ayesha’s budget are the same prices in the Bakery’s conditions. Three promises close the model: *every hour Ayesha offers is an hour the Bakery hires*, *every unit of seed she lends is a unit the Bakery rents*, and *every loaf baked is eaten or planted*.

## Step 5: Count

| \#  | Equation                              | Owner                            |
|:---:|:--------------------------------------|:---------------------------------|
|  1  | Euler equation                        | Ayesha (saving)                  |
|  2  | \(\chi n^{\varphi}c = w\)             | Ayesha (hours)                   |
|  3  | \(w = (1-\alpha)y/n\)                 | Bakery (hires)                   |
|  4  | \(r = \alpha y/k_{-1}\)               | Bakery (rents)                   |
|  5  | \(y = A k_{-1}^{\alpha}n^{1-\alpha}\) | Bakery (production)              |
|  6  | \(k = (1-\delta)k_{-1}+i\)            | Ayesha (seed accumulates)        |
|  7  | \(y = c+i\)                           | the island (resource constraint) |
|  8  | \(A = A_{-1}^{\rho}e^{\varepsilon}\)  | Luck                             |

Eight unknowns (\(c,n,k,y,w,r,i,A\)), eight equations. The model is complete.

## Step 6: Calibrate and find the steady state

|       Parameter        | Value | Meaning                                           |
|:----------------------:|:------|:--------------------------------------------------|
|       \(\beta\)        | 0.99  | quarterly discount factor                         |
|       \(\alpha\)       | 0.33  | capital’s share of income                         |
|       \(\delta\)       | 0.025 | quarterly depreciation                            |
|        \(\rho\)        | 0.95  | persistence of luck                               |
| \(\sigma_\varepsilon\) | 0.01  | size of a typical shock (1%)                      |
|      \(\varphi\)       | 1     | inverse Frisch elasticity                         |
|       \(\bar n\)       | 1/3   | share of time worked in steady state              |
|        \(\chi\)        | 7.883 | chosen so that hours equal \(\bar n\) (see below) |

**Why \(\chi\) is calculated, not chosen.** Nobody knows \(\chi\) by introspection. Instead we ask: *what \(\chi\) makes the household willing to work one third of her time in steady state?* Setting \(n=\bar n\) in the labour supply condition gives \(\chi = w/(c\,\bar n^{\varphi})\), and since \(w\) and \(c\) follow from the steady-state of the other equations, \(\chi\) comes out as a number (7.883 here). This is calibration in action: we fix what we observe (a third of time at work) and let it pin down what we cannot observe.

Dynare’s steady state, and its check of the eigenvalues, are:

```text
STEADY-STATE RESULTS:

c 		 0.768872
n 		 0.333333
k 		 9.44947
y 		 1.00511
w 		 2.02027
r 		 0.035101
i 		 0.236237
A 		 1

EIGENVALUES:
         Modulus             Real        Imaginary
            0.95             0.95                0
          0.9531           0.9531                0
            1.06             1.06                0
       2.303e+18       -2.303e+18                0

There are 2 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)
The rank condition is verified.
```

The steady state is plausible: about 76.5 percent of output is eaten and about 23.5 percent planted (\(0.2362/1.0051\)), the same shares as in Lecture 4. The model now finds two eigenvalues outside the unit circle for two forward-looking variables (consumption and the Bakery’s expected rental rate \(r_{t+1}\)), so the rank condition holds. The very large number in the last row stands in for infinity and is not an error.

## Step 7: The Dynare file

```matlab
// rbc.mod -- the island economy with a labour choice
var c n k y w r i A;
varexo e;
parameters beta alpha delta rho phi chi N_bar kn yn;

beta  = 0.99;
alpha = 0.33;
delta = 0.025;
rho   = 0.95;
phi   = 1;      // 1/phi = Frisch elasticity of labour supply
N_bar = 1/3;     // target: one third of time spent working
kn    = (alpha/(1/beta-1+delta))^(1/(1-alpha));   // steady-state k/n
yn    = kn^alpha;                                  // steady-state y/n
chi   = (1-alpha)*yn/((yn-delta*kn)*N_bar^(1+phi)); // pins down n = 1/3

model;
  1/c = beta*(1/c(+1))*(r(+1) + 1 - delta);   // Euler equation
  chi*n^phi*c = w;                            // labour supply
  w = (1-alpha)*y/n;                          // labour demand
  r = alpha*y/k(-1);                          // capital demand
  y = A*k(-1)^alpha*n^(1-alpha);              // production
  k = (1-delta)*k(-1) + i;                    // capital accumulation
  y = c + i;                                  // resource constraint
  A = A(-1)^rho*exp(e);                       // luck (A = e^a)
end;

steady_state_model;
  A = 1;
  r = 1/beta - 1 + delta;
  n = N_bar;
  k = n*kn;
  y = k^alpha*n^(1-alpha);
  i = delta*k;
  c = y - i;
  w = (1-alpha)*y/n;
end;

shocks;
  var e; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, loglinear, irf=40, hp_filter=1600) y c i n w k;
```

Two features are new in this file. First, a `steady_state_model` block hands Dynare the exact steady state, which is faster and more reliable than asking it to search. Second, `loglinear` in the `stoch_simul` command asks Dynare to report everything in logs, so every response is a percentage deviation from steady state. That is why the productivity shock is written as \(A_t = A_{t-1}^{\rho}e^{\varepsilon_t}\) with steady state \(A=1\): logs require positive variables.

## Step 8: Reading the output

![Impulse responses to a 1% productivity shock in the RBC model of this lecture (Dynare 6.0, `rbc.mod`).](../figs/ch05_irf_rbc.png)

| Variable    |   On impact |        Peak | When the peak occurs |
|:------------|------------:|------------:|:---------------------|
| Output      | \(+1.31\%\) | \(+1.31\%\) | quarter 1            |
| Consumption | \(+0.39\%\) | \(+0.63\%\) | quarter 15           |
| Investment  | \(+4.31\%\) | \(+4.31\%\) | quarter 1            |
| Hours       | \(+0.46\%\) | \(+0.46\%\) | quarter 1            |
| Real wage   | \(+0.85\%\) | \(+0.85\%\) | quarter 1            |
| Capital     | \(+0.11\%\) | \(+0.84\%\) | quarter 20           |



<div class="remark" markdown="1">

**Read this first**

**The answer to the Level-up question.** Hours *rise*. A good shock raises the wage by 0.85% but consumption by only 0.39%, so \(\hat{w}-\hat{c}=0.46\), and with \(\varphi=1\) that gives hours \(+0.46\%\). Ayesha smooths her eating but chases the high wage. This is intertemporal substitution: work hard while the pay is good, rest when it is not.

**Where does output’s 1.31% come from?** Capital cannot change on impact (it was chosen last period), so output moves only through luck and hours: \(1 + (1-\alpha)\times 0.46 = 1.31\). One point comes straight from the shock, and 0.31 comes from the extra hours Ayesha chooses to work.

**Investment jumps by more than four percent**, many times the response of consumption. Ayesha plants the windfall rather than eating it, because the good luck will fade but seed lasts.

**Consumption keeps rising for about four years.** The capital she builds raises future output, and she spends part of that gain slowly.

</div>



The unconditional business-cycle moments the model implies (after HP filtering, quarterly \(\lambda=1600\); Lecture 7 explains the filter) are:

```text
THEORETICAL MOMENTS (HP filter, lambda = 1600)
VARIABLE         MEAN  STD. DEV.   VARIANCE
log(y)         0.0051     0.0171     0.0003
log(c)        -0.2628     0.0058     0.0000
log(i)        -1.4429     0.0563     0.0032
log(n)        -1.0986     0.0061     0.0000
log(w)         0.7032     0.0113     0.0001
log(k)         2.2460     0.0050     0.0000



MATRIX OF CORRELATIONS (HP filter, lambda = 1600)
Variables    log(y)  log(c)  log(i)  log(n)  log(w)  log(k)
log(y)       1.0000  0.9088  0.9902  0.9799  0.9942  0.3626
log(c)       0.9088  1.0000  0.8417  0.8074  0.9483  0.7183
log(i)       0.9902  0.8417  1.0000  0.9982  0.9695  0.2289
log(n)       0.9799  0.8074  0.9982  1.0000  0.9529  0.1694
log(w)       0.9942  0.9483  0.9695  0.9529  1.0000  0.4604
log(k)       0.3626  0.7183  0.2289  0.1694  0.4604  1.0000
```

| Variable    | Std. dev. (%) | Relative to output |
|:------------|--------------:|-------------------:|
| Output      |          1.71 |               1.00 |
| Consumption |          0.58 |               0.34 |
| Investment  |          5.63 |               3.29 |
| Hours       |          0.61 |               0.35 |
| Real wage   |          1.13 |               0.66 |

Notice three features of these moments, which we shall return to in Lecture 7. Investment is about three times as volatile as output, and consumption about a third as volatile. HP-filtered US data for 1966–2007 give 4.3 and 0.82, so the model gets the ranking right but makes consumption far too smooth (check your own data in Lecture 7). Hours are much smoother than output in this calibration. And all the correlations with output are very high (hours 0.98, wage 0.99), because a single shock drives everything.



<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “Following a one-percent technology shock, output rises by 1.3 percent on impact. Roughly one quarter of this rise reflects higher hours (+0.5 percent), which respond because the real wage rises by more than consumption; the remainder is the shock itself. Investment rises by 4.3 percent while consumption rises by 0.4 percent on impact and peaks after about four years at 0.6 percent. Capital peaks after five years.”

*Replace the numbers with those from your own run, and say which calibration you used.*

</div>





<div class="remark" markdown="1">

**Read this first**

**Blind spots of the basic RBC model.** It has no money, no unemployment (hours adjust smoothly), no rigid prices, and only one source of shocks. It cannot say anything about monetary policy. Its hours response depends heavily on \(\varphi\): a small Frisch elasticity would produce a much smaller response than the one above, and choosing \(\varphi\) is one of the most debated calibration choices in the field. Lecture 6 shows what happens when \(\varphi\) is pushed to the extreme.

</div>





<div class="remark" markdown="1">

**What breaks silently: Four mistakes, four real messages**

Each of the following is a real run of `rbc.mod` with one deliberate mistake. Dynare reports the name of the file you ran; here it was a copy of `rbc.mod`.

**1. A missing semicolon.**

```text
ERROR: b5.mod: line 22, col 3: syntax error, unexpected NAME
CAUGHT: Dynare: preprocessing failed
```

The error is reported on the line *after* the real mistake, because Dynare only notices when the next statement starts. Look at the line above the one it names.

**2. An equation is missing.** Deleting the production function gives:

``` {style="output"}
ERROR: There are 7 equations but 8 endogenous variables!
```

This is the equation count from Lecture 2 failing: some variable has no equation.

**3. The steady state does not satisfy your equations.** Changing \(\chi\) to 1 (the classic slip: forgetting to recompute it after changing \(\varphi\)) gives:

``` {style="output"}
Residuals of the static equations:
Equation number 2: 2 :      -1.763979
The steadystate file did not compute the steady state
```

Dynare tells you *which* equation fails at the steady state you gave it. Equation 2 is the labour supply condition, which is the only one that contains \(\chi\). A sign slip in the Euler equation (\(-1-\delta\) instead of \(+1-\delta\)) fails the same way, with a residual of 2.575 on equation 1.

**4. The silent error.** Now change the rental-rate equation to \(r = \alpha y/k\) instead of \(r = \alpha y/k_{-1}\), a timing slip. Dynare says nothing:

``` {style="output"}
There are 2 eigenvalue(s) larger than 1 in modulus
for 2 forward-looking variable(s)
The rank condition is verified.
```

The model solves and the steady state is unchanged. But the impulse responses are quietly wrong: consumption on impact is 0.403% instead of 0.387%, investment 4.224% instead of 4.311%, and the largest gap across all variables and quarters is 0.09 percentage points. **This is the most dangerous kind of error because nothing warns you.** The defence is to check every timing against the story (“rent is paid on the capital I actually brought into the period”) and to compare your results with a published or hand-derived result.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Why \(\varphi=1\)? The micro evidence on labour supply suggests smaller Frisch elasticities. How sensitive are the results?

2.  Real wages are almost perfectly procyclical here. Is that what the data show?

3.  The shock process is not estimated. What do \(\rho\) and \(\sigma\) rest on? (Lecture 7.)

4.  With one shock and five variables, the correlations are close to one. Is the model too restrictive to be taken to data?

5.  Technology shocks are measured by the Solow residual, which also moves with demand. How do you know the shock is “real”?

</div>





<div class="remark" markdown="1">

**Story: The empty chair**

The model runs. Ayesha watches her own decision appear on the screen: hours rising with the wage, falling as it fades. It is her at the edge of the field, three weeks into the early rain.

She thinks of her mother, and understands something she could not have said an hour ago. The model does not say that her mother was foolish to work so hard, or wise. It says that her mother’s choices, tiring as they were, were what an ordinary person facing those wages would do. It is an odd comfort, but it is a comfort.

</div>





<div class="remark" markdown="1">

**Level up**

In this economy, investing is free: planting a loaf of seed turns a loaf into capital one-for-one. In real life, building a new storehouse in a hurry costs more than building it slowly. Before turning the page, predict: if rushing investment is costly, will investment respond *more* or *less* to the shock, and what will that do to hours?

</div>

## Problem set
1. Derive the labour-supply condition \(\chi n_t^{\varphi}c_t=w_t\) and the Euler equation from Ayesha's problem. Show that the labour-supply condition in log-deviations is \(\varphi\hat n_t=\hat w_t-\hat c_t\).
2. Show that the steady-state interest rate satisfies \(\bar r=1/\beta-1+\delta\), that \(\bar k/\bar y=\alpha/\bar r\), and compute \(\bar i/\bar y\) and \(\bar c/\bar y\) for the calibration in the lecture.
3. Show that the log-linear Euler equation is \(\hat c_t=\mathbb{E}_t\hat c_{t+1}-\beta\bar r\,\mathbb{E}_t\hat r_{t+1}\).
4. Why does the real wage rise by less than output after a technology shock while hours rise by about a third as much? Answer using the two labour-market conditions.
5. Using the model's moments, explain why hours are so smooth relative to output and the wage so highly correlated with output, and say which feature of the data this contradicts.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The Lagrangian conditions are \(\chi n_t^{\varphi}=\lambda_tw_t\) and \(\lambda_t=1/c_t\), which give the labour-supply condition. The Euler equation follows from the condition for \(k_t\). In logs, \(\ln\chi+\varphi\hat n_t+\hat c_t=\hat w_t\) around the steady state, so \(\varphi\hat n_t=\hat w_t-\hat c_t\): hours rise when the wage rises faster than consumption.

**2.** In the steady state the Euler equation gives \(1=\beta(\bar r+1-\delta)\), so \(\bar r=1/\beta-1+\delta=0.0351\). Capital demand \(\bar r=\alpha\bar y/\bar k\) gives \(\bar k/\bar y=\alpha/\bar r=9.40\). Then \(\bar i/\bar y=\delta\bar k/\bar y=0.235\) and \(\bar c/\bar y=0.765\).

**3.** Differentiating \(1/c_t=\beta\mathbb{E}_t[(r_{t+1}+1-\delta)/c_{t+1}]\) around the steady state, with \(\beta(\bar r+1-\delta)=1\): \(-\hat c_t=-\mathbb{E}_t\hat c_{t+1}+\beta\bar r\,\mathbb{E}_t\hat r_{t+1}\).

**4.** Labour demand gives \(\hat w_t=\hat y_t-\hat n_t\), and labour supply gives \(\hat w_t=\hat c_t+\varphi\hat n_t\). Equating, \(\hat y_t-\hat c_t=(1+\varphi)\hat n_t\). Consumption moves little on impact (permanent income), so hours must absorb the gap; with \(\varphi=1\), \(\hat n=(\hat y-\hat c)/2\). The lab's numbers are consistent: \((1.31-0.39)/2=0.46\) and the wage is \(\hat w=\hat y-\hat n=0.85\).

**5.** Hours have a relative standard deviation of about 0.35 because labour supply is inelastic when \(\varphi=1\); the wage is nearly perfectly procyclical because it moves with productivity. In the data hours are about as volatile as output and the wage is only weakly procyclical. Lecture 6 asks which friction repairs this.
</details>

## Computational lab

### Lab 5.1 — Solve the RBC model without Dynare

*Data:* simulated. *Software:* Octave or MATLAB. Files `lre_add.m`, `solve_lre.m` in `code/labs/`.

1. Write the eight log-linear equations of the model in the form \(Ay_{t-1}+By_t+C\mathbb{E}_ty_{t+1}+De_t=0\) using `lre_add`.
2. Solve with `solve_lre` and confirm the solution is unique (`info = 0`).
3. Report the impact response to a 1% technology shock and the peak of consumption and capital.

*Starter*

```matlab
global A B C D
beta=0.99; alpha=0.33; delta=0.025; rho=0.95; phi=1;
rbar = 1/beta-1+delta; ky = alpha/rbar; iy = delta*ky; cy = 1-iy;
names = {'y','c','i','n','k','w','r','a'}; N = 8;
A = zeros(N); B = zeros(N); C = zeros(N); D = zeros(N,1);
% Equation 1 (Euler):  c = E c' - beta*rbar*E r'
lre_add(1,2,0,1); lre_add(1,2,+1,-1); lre_add(1,7,+1,beta*rbar);
% TODO: equations 2-8 (labour supply, labour demand, rental rate, production,
%       capital accumulation, resource constraint, technology)
[P,Q,info] = solve_lre(A,B,C,D);
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab05_rbc.m`*

```matlab
% Lab 5: log-linear RBC model solved with solve_lre (QZ); compare with the Dynare numbers in the lecture
global A B C D
beta=0.99; alpha=0.33; delta=0.025; rho=0.95; phi=1;
rbar = 1/beta-1+delta; ky = alpha/rbar; iy = delta*ky; cy = 1-iy;
names = {'y','c','i','n','k','w','r','a'}; N = 8;
A = zeros(N); B = zeros(N); C = zeros(N); D = zeros(N,1);
% 1 Euler: c = E c' - beta*rbar*E r'
lre_add(1,2,0,1); lre_add(1,2,+1,-1); lre_add(1,7,+1,beta*rbar);
% 2 labour supply: phi*n = w - c
lre_add(2,4,0,phi); lre_add(2,6,0,-1); lre_add(2,2,0,1);
% 3 labour demand: w = y - n
lre_add(3,6,0,1); lre_add(3,1,0,-1); lre_add(3,4,0,1);
% 4 rental rate: r = y - k(-1)
lre_add(4,7,0,1); lre_add(4,1,0,-1); lre_add(4,5,-1,1);
% 5 production: y = a + alpha*k(-1) + (1-alpha)*n
lre_add(5,1,0,1); lre_add(5,8,0,-1); lre_add(5,5,-1,-alpha); lre_add(5,4,0,-(1-alpha));
% 6 capital accumulation: k = (1-delta) k(-1) + delta*i
lre_add(6,5,0,1); lre_add(6,5,-1,-(1-delta)); lre_add(6,3,0,-delta);
% 7 resource constraint: y = cy*c + iy*i
lre_add(7,1,0,1); lre_add(7,2,0,-cy); lre_add(7,3,0,-iy);
% 8 technology: a = rho*a(-1) + e
lre_add(8,8,0,1); lre_add(8,8,-1,-rho); D(8) = -1;
[P,Q,info] = solve_lre(A,B,C,D);
printf('info = %d (0 = unique stable solution)\n', info);
s = zeros(N,1); s = Q*0.01;       % impact response to a 1%% technology shock (hat variables, in 1/100)
printf('Impact response to a 1%% technology shock (%%):\n');
for j = [1 2 3 4 6 5], printf('  %-12s %+6.2f\n', names{j}, 100*s(j)); end
% impulse response path
H = 80; z = zeros(N,H); z(:,1) = s; for t = 2:H, z(:,t) = P*z(:,t-1); end
[pk,qk] = max(100*z(2,:)); printf('consumption peaks at %.2f%% in quarter %d\n', pk, qk);
[pk,qk] = max(100*z(5,:)); printf('capital peaks at %.2f%% in quarter %d\n', pk, qk);
```

Output (GNU Octave):

```text
info = 0 (0 = unique stable solution)
Impact response to a 1% technology shock (%):
  y             +1.31
  c             +0.39
  i             +4.31
  n             +0.46
  w             +0.85
  k             +0.11
consumption peaks at 0.63% in quarter 15
capital peaks at 0.84% in quarter 20
```

The impact responses are the ones Dynare reports for `rbc.mod` (output \(+1.31\%\), consumption \(+0.39\%\), investment \(+4.31\%\), hours \(+0.46\%\), wage \(+0.85\%\), capital \(+0.11\%\)), and consumption and capital peak in quarters 15 and 20. Dynare and a hand-built QZ solver agree because they solve the same linear problem; the check protects against a typo in either.
</details>

### Lab 5.2 — The same model in Dynare

Run `rbc.mod` (in `code/dynare/`) with `dynare rbc noclearall`. Dynare should report a steady state with \(\bar n=1/3\) and \(\chi=7.883\) (Lecture 5). Before you run it, count the forward-looking variables to predict how many eigenvalues `check;` must find outside the unit circle. Compare its impulse responses with Lab 5.1. These are the numbers in the lecture, which were produced by Dynare 6.

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 5, *The Real Business Cycle Model*, in *From Decision to Dynamics* (PDF, page 31)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=31) · [Part II, Real Business Cycles](../../../dsge-book/index.html#part-II)

**Dynare models:** [`rbc.mod`](../code/dynare/rbc.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab05_rbc.m`](../code/labs/lab05_rbc.m) · [`lre_add.m`](../code/labs/lre_add.m) · [`solve_lre.m`](../code/labs/solve_lre.m)

**DSGE Guide:** [Real Business Cycle Model](../../../dsge-guide/rbc.html), the same model as a step-by-step workflow

**Try it in OES:** [DSGE Lab: run a Dynare model online](../../../oes/dsge/index.html)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/dsge/index.html#model=c-rbc">RBC model with labor choice</a> (DSGE Lab) · <a href="../../../oes/model-maker.html#preset=rbc">Build your own: real business cycle</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/04-rbc.html">Advanced Macroeconomics, Lecture 4: Real Business Cycle Models and Competitive Equilibrium</a></p></div>

<!--/course-links-->

## Further reading
- Kydland, F. and E. Prescott (1982), "Time to Build and Aggregate Fluctuations," *Econometrica*.
- King, R., C. Plosser and S. Rebelo (1988), "Production, Growth and Business Cycles I," *Journal of Monetary Economics*.
- Cooley, T. and E. Prescott (1995), "Economic Growth and Business Cycles," in Cooley (ed.), *Frontiers of Business Cycle Research*.
- Hansen, G. (1985), "Indivisible Labor and the Business Cycle," *Journal of Monetary Economics*.
