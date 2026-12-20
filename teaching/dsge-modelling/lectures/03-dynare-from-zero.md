# Lecture 03 — Dynare from Zero

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Name the five blocks of a Dynare `.mod` file and say what each declares.
- Apply Dynare's timing convention: a variable chosen at \(t-1\) that enters production at \(t\) is written with `(-1)`.
- Run a model through `steady; check; stoch_simul` and read the three outputs in that order.
- Follow a debugging workflow that separates syntax errors, steady-state errors and Blanchard–Kahn errors.

<div class="remark" markdown="1">

**Story: The first run**

The code looks like a different language. Ayesha types it carefully, line by line, copying a colleague’s example, and presses “run.”

The screen fills with text she does not understand, and then a single red line: an error. She feels her chest tighten. For a moment she thinks, *maybe I am simply not built for this.*

Rafi looks over her shoulder and cannot hide his delight. “Congratulations,” he says, grinning. “That’s your first real Dynare error. I got eleven on my first day. Read it out loud.”

She reads it aloud. It says she forgot a semicolon.

</div>



## What Dynare does

Dynare is a program that reads a text file describing a model, finds the steady state, linearises (or approximates to higher order), solves the system under rational expectations, and produces impulse responses, simulations and estimates. You describe the economy; Dynare does the algebra.

You write one file, with the extension `.mod`. It always has the same five blocks, in this order:

| Block                              | What it declares                                                                              |
|:-----------------------------------|:----------------------------------------------------------------------------------------------|
| `var`                              | The endogenous variables: the ones the model must solve for.                                  |
| `varexo`                           | The exogenous shocks: the surprises.                                                          |
| `parameters`                       | The fixed numbers, such as \(\beta\) and \(\alpha\), with their values.                       |
| `model; … end;`                    | The equations, one for each endogenous variable.                                              |
| `initval`, `shocks`, `stoch_simul` | Starting values for the steady state, the shock sizes, and the command to run the simulation. |

## The timing convention that trips up everyone

In Dynare, a variable with no suffix means *this period*. A suffix `(-1)` means last period, and `(+1)` means next period.

    c        // consumption today
    c(-1)    // consumption last period
    c(+1)    // consumption next period (an expectation)

The one rule that matters most for capital: **Dynare dates a stock variable by when it is *decided***. If capital is chosen in period \(t\) and used in production in period \(t+1\), then in the model block the capital used in today’s production is written `k(-1)`, and the capital chosen today is `k`. Getting this wrong is the single most common beginner mistake. If the model solves but the numbers look odd, check the timing of capital first.

## Reading the anatomy: a tiny example

Below is a skeleton with every block labelled. Do not worry about what it computes; Lecture 4 builds a full model. Just see where each part lives.

    // 1. Declare endogenous variables
    var c k a;

    // 2. Declare shocks
    varexo e;

    // 3. Declare parameters and give them values
    parameters beta alpha delta rho;
    beta  = 0.99;
    alpha = 0.33;
    delta = 0.025;
    rho   = 0.95;

    // 4. Write the equations (one per endogenous variable)
    model;
      // ... equations go here ...
    end;

    // 5. Starting values, shocks, and the run command
    initval;
      // ... steady-state guesses ...
    end;

    shocks;
      var e; stderr 0.01;
    end;

    steady;
    check;
    stoch_simul(order=1, irf=40) c k a;

Three commands deserve a plain-English gloss:

-   `steady;` asks Dynare to compute the steady state from your starting values.

-   `check;` runs the Blanchard–Kahn test and prints the eigenvalues.

-   `stoch_simul(order=1, irf=40)` solves the model to first order and plots 40 periods of impulse responses.

## A workflow that prevents panic

1.  Write the model on paper first, with the equation count.

2.  Type the `.mod` file.

3.  Run `steady;` *before* anything else. If the steady state fails, nothing else will work.

4.  Run `check;`. Confirm the eigenvalue count matches your jump variables.

5.  Only then run `stoch_simul`.

6.  Change one thing at a time. If you change three, you will not know which one fixed it.



<div class="remark" markdown="1">

**What breaks silently: The four errors you will meet in your first week**

**1. A missing semicolon or unbalanced `end`.** *Symptom:* a parser error pointing to a line number. *Fix:* read the line number, then check the line *above* it too. Every statement needs a semicolon.

**2. The steady state cannot be found.** *Symptom:* Dynare reports it could not compute the steady state. *Meaning:* your starting values in `initval` are far from the true steady state, or the steady-state equations contradict each other. *Fix:* solve the steady state by hand and enter exact values.

**3. “Blanchard–Kahn conditions are not satisfied: no stable equilibrium.”** *Meaning:* too many explosive roots. *Fix:* check the timing of capital and every lead/lag, and check the sign of every coefficient you typed.

**4. “Indeterminacy.”** *Meaning:* too few explosive roots. *Fix:* in policy models, strengthen the interest-rate response to inflation (Lecture 9 explains why).

*Exact message wording varies slightly between Dynare versions. The meanings above do not.*

</div>





<div class="remark" markdown="1">

**Read this first**

When Dynare prints a result, three things matter before you trust it: the steady state looks economically sensible (positive consumption, plausible ratios), `check` says the eigenvalue count matches, and the impulse responses go back to zero. If any one fails, stop and fix it before interpreting anything.

</div>





<div class="remark" markdown="1">

**Story: The semicolon**

Ayesha fixes the missing semicolon. The program runs. Nothing explodes. A small window opens, and a line, her line, starts at zero, jumps, and slowly curves back.

She does not understand it yet. It does not matter. She leans back in her chair and lets out a long breath she did not know she was holding. For the first time, the model is doing something, and she made it happen.

</div>





<div class="remark" markdown="1">

**Level up**

Take the skeleton above and deliberately break it: remove one semicolon, then change `k(-1)` to `k`. Read each error message. Learning to *read errors calmly* is a bigger skill than learning to avoid them.

</div>

## Problem set
1. List the five blocks of a `.mod` file in the order Dynare reads them and say what each declares.
2. A model has capital chosen at the end of period \(t-1\) and used in production in period \(t\). Write the production function in Dynare syntax with `y`, `a`, `k`, `n`, parameter `alpha`, and explain why `k(-1)` appears rather than `k`.
3. Dynare reports "the Blanchard–Kahn conditions are not satisfied: there are 3 eigenvalue(s) larger than 1 in modulus for 2 forward-looking variable(s)". Give two likely causes and the first thing you check.
4. You change a parameter and `steady;` stops with "the steadystate residuals are large". Explain what the message tells you and list, in order, the checks you make.
5. Write the Dynare file for the model of Lecture 4 in your own words, then compare with Lab 3.1.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** (1) `var`, `varexo`, `parameters` declarations; (2) parameter values; (3) `model; … end;` with one equation per endogenous variable; (4) `initval` (or a `steady_state_model` block) and `shocks`; (5) commands: `steady; check; stoch_simul(...)`.

**2.** `y = exp(a)*k(-1)^alpha*n^(1-alpha);`. Dynare dates a variable by the period in which it is *decided*. Capital decided at the end of \(t-1\) is the variable `k` at time \(t-1\), so production at \(t\) uses `k(-1)`. Writing `k` instead would use capital that is not chosen until later in the same period, and the model would solve but describe a different economy.

**3.** Too many explosive roots usually means a model or timing mistake: a sign error in a first-order condition, a timing slip such as `k` where `k(-1)` is needed, or a missing equation. The first check is the equation count: one equation per `var`, no more and no fewer.

**4.** Large residuals mean the starting values in `initval` did not allow the solver to find a point where all equations hold. In order: the number of equations equals the number of unknowns; the steady-state algebra is right, using it in a `steady_state_model` block when it is known; the parameter values make the steady state exist (for example \(\beta<1\)); the starting values are close to the solution.

**5.** See Lab 3.1: the file has three equations (Euler, resource constraint, shock process), the steady state in `initval`, and the three commands.
</details>

## Computational lab

### Lab 3.1 — Your first working `.mod` file

*Data:* simulated. *Software:* MATLAB or Octave with Dynare 6.

1. Starting from the skeleton in this lecture, write `ramsey.mod`: variables `c k a`, shock `e`, parameters \(\beta=0.99,\ \alpha=0.33,\ \delta=0.025,\ \rho=0.95\), Euler equation, resource constraint and the AR(1).
2. Provide the steady state in `initval` using the formulas of Lecture 2, run `dynare ramsey noclearall`, and predict before you run it how many eigenvalues `check;` should report outside the unit circle (count the forward-looking variables first).
3. Report the steady state and the impact response of consumption.

*Starter*

```matlab
var c k a;
varexo e;
parameters beta alpha delta rho;
// TODO: parameter values
model;
  // TODO: Euler equation, resource constraint, AR(1) for a
end;
initval;
  // TODO: steady-state values of k, c, a
end;
shocks; var e; stderr 0.01; end;
steady; check;
stoch_simul(order=1, irf=40, nograph) c k a;
```

<details class="solution" markdown="1"><summary>Solution and expected results</summary>

*File `ramsey.mod`* (also in `code/dynare/`)

```matlab
var c k a;
varexo e;
parameters beta alpha delta rho;
beta  = 0.99;
alpha = 0.33;
delta = 0.025;
rho   = 0.95;
model;
  1/c = beta * (1/c(+1)) * (alpha*exp(a(+1))*k^(alpha-1) + 1 - delta);
  k = exp(a)*k(-1)^alpha + (1-delta)*k(-1) - c;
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
stoch_simul(order=1, irf=120, nograph) c k a;
```

There is one forward-looking variable (\(c\)), so Dynare must report one eigenvalue outside the unit circle: the model has the saddle-path structure of Lecture 2. The steady state is \(k=28.35,\ c=2.307,\ y=3.015\), and the first-order response of consumption to a 1% technology shock is \(+0.32\%\) on impact and \(+0.53\%\) at the peak in quarter 17 (Lecture 4). These values come from the Dynare run reported in the book; Lab 4.1 reproduces them without Dynare.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 3, *Dynare from Zero*, in *From Decision to Dynamics* (PDF, page 21)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=21) · [Part I, Foundations](../../../dsge-book/index.html#part-I)

**Dynare models:** [`ramsey.mod`](../code/dynare/ramsey.mod) · [all models by lecture](../index.html#dynare-models)

**Try it in OES:** [DSGE Lab: run a Dynare model online](../../../oes/dsge/index.html)

</div>

<!--course-links-->

<div class="remark"><p><strong>Related lectures in other courses</strong></p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/10-dsge-solution-methods.html">Advanced Macroeconomics, Lecture 10: DSGE Solution Methods: Linearization, Perturbation, and QZ</a> · <a href="../../monetary-economics/lectures/03-classical-monetary-model.html">Monetary Economics, Lecture 3: The Classical Monetary Model</a></p></div>

<!--/course-links-->

## Further reading
- Adjemian, S., H. Bastani, M. Juillard, F. Karamé, F. Mihoubi, W. Mutschler, J. Pfeifer, M. Ratto, N. Rion and S. Villemot, *Dynare: Reference Manual* (current version), `stoch_simul`, `steady_state_model`, `check`.
- Griffoli, T. M. (2007), *Dynare User Guide: An Introduction to the Solution and Estimation of DSGE Models*.
- Villemot, S. (2011), "Solving Rational Expectations Models at First Order: What Dynare Does," Dynare Working Paper 2.
