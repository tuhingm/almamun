# Lecture 01 — What Is a DSGE Model

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Say what the words *dynamic, stochastic, general* and *equilibrium* each add to a model, and name the object a DSGE model delivers that a reduced form does not.
- Decide when a question calls for a DSGE model and when a VAR or a single regression is the better tool.
- Apply the three principles of the course: one decision at a time, count the equations, and check every result against something you can compute by hand.

<div class="remark" markdown="1">

**Story: 2:07 a.m.**

It is 2:07 in the morning, and Ayesha has been staring at the same sentence for forty minutes.

Her supervisor’s email, sent at 6 p.m., reads: *“The ministry wants to know what happens to the island’s output and inflation if the central bank raises its interest rate by one percentage point and keeps the new rule for ten years. Can you have something by Friday?”*

Ayesha has a laptop, a decade of tidy data, and a vector autoregression that fits it beautifully. She also has a quiet, growing dread. Her VAR can tell her what happened *in the past* when rates rose. It cannot tell her what happens when the *rule itself* changes. She reads the sentence again, and her tea goes cold.

She does not yet know it, but this exact worry has a name, a famous paper and a whole research programme behind it. By the end of this lecture she will know all three.

</div>



## The question that data alone cannot answer

Suppose the island’s central bank has, for years, raised rates a little whenever prices climbed. Households and firms have learned this habit and plan around it. Now suppose the bank announces a *new* habit. If people are sensible, they will change their behaviour in response, and the old statistical relationships, estimated under the old habit, will quietly stop holding.

This is the point made by Robert Lucas in 1976, and it is usually called the **Lucas critique**. It is not a technicality. It says that when the question is “what if the *rules* were different?”, patterns in past data are the wrong tool, because the patterns themselves depend on the rules.

The way out is to model the *reasons* behind behaviour, not just its footprints. If we know what households want and what limits them, we can ask how their choices would change under a different policy. That is exactly what a DSGE model does.

## Reading the name one word at a time

**DSGE** stands for *Dynamic Stochastic General Equilibrium*. Each word carries a promise.

| **Word**        | Plain meaning                                                       | What it looks like in the model                                            |
|:----------------|:--------------------------------------------------------------------|:---------------------------------------------------------------------------|
| **Dynamic**     | People plan across time; today’s choice changes tomorrow’s options. | Savings become capital; capital carries into the next period.              |
| **Stochastic**  | The future is uncertain; luck arrives in the form of shocks.        | A productivity or policy shock \(\varepsilon_t\) appears in the equations. |
| **General**     | Everyone’s choices are linked through markets.                      | Prices and market-clearing conditions tie households to firms.             |
| **Equilibrium** | At those prices, everyone’s plan can be carried out at once.        | Supply equals demand; the budget constraint of the whole economy holds.    |

A useful picture: a DSGE model is a *small, honest simulated economy*. Every character in it has a problem written down in full. Nothing happens by magic. If output rises, you can trace which decision, by which character, caused it.

## When a DSGE model is the right tool, and when it is not

A DSGE model is demanding. It takes assumptions, calibration, time and care. It is worth that effort when the question has certain features.

| Reach for a DSGE model when…                                                  | Reach for a VAR or reduced form when…                                   |
|:------------------------------------------------------------------------------|:------------------------------------------------------------------------|
| The question is about a *change of policy rule* (the Lucas critique applies). | The question is about short-run forecasting or describing correlations. |
| You need a *counterfactual* that never happened in the data.                  | You want evidence with minimal theoretical assumptions.                 |
| You want to compare policies by *welfare*, not only by output.                | You have little time and a clean forecasting target.                    |
| You need to understand the *mechanism*: why did this happen?                  | You do not trust any single theory enough to build on it.               |

Neither column is superior. Good applied work often uses both: a VAR to discipline the facts, a DSGE model to explain them.



<div class="remark" markdown="1">

**Read this first**

**Honesty about limits.** A DSGE model answers questions *inside its own world*. If the world it describes is badly wrong (for example, if it ignores a banking sector that mattered), its policy advice can be badly wrong too. Throughout this course, each model is introduced with its *blind spots* listed beside its strengths. A researcher who can name a model’s blind spots is far more trusted than one who cannot.

</div>



## Three principles that run through the course

1.  **Every equation has an owner.** For each equation in a model, you should be able to say which character it describes and what that character wants. If an equation has no owner, ask why it is there.

2.  **Count before you code.** A model is ready to solve only when the number of equations equals the number of unknowns. Lecture 2 turns this into a habit.

3.  **A result you cannot explain in a sentence is not yet a result.** After every simulation, you will practise saying, in plain words, *why* the lines moved the way they did.

## How each chapter is built

Every method chapter follows the same rhythm, so that you always know where you are.

1.  **The story.** A small human scene that sets up the question.

2.  **The characters and their problems.** Each decision-maker’s goal and limits, in words first.

3.  **The first-order conditions.** The math, read back as sentences.

4.  **The connection.** Prices and market clearing tie the characters together.

5.  **The count.** Equations against unknowns.

6.  **The code and output.** A Dynare file, and the numbers it should produce.

7.  **How to read it.** What the output means.

8.  **How to write it.** A paragraph for the paper, with numbers taken from the output.

9.  **Why did it break?** Real mistakes, real error messages, real fixes.

10. **Level-up.** One step toward the next lecture.



<div class="remark" markdown="1">

**Story: Friday, 9:40 a.m.**

Ayesha did not finish the full model by Friday. She finished something smaller and truer: a one-page note explaining *why* the ministry’s question needed a model built on decisions, and a promise to build one together with a short list of what it could and could not say.

Her supervisor read it twice, nodded slowly, and said, “Good. That is the first thing a modeller learns: how to ask the question properly.” She saw the faintest smile at the corner of his mouth, the first she had seen from him in weeks, and felt her throat tighten with relief. She walked out into the corridor and realised her hands had stopped shaking.

</div>





<div class="remark" markdown="1">

**Level up**

Before turning the page, try this in your own words, in two sentences: *Why can’t a VAR fitted to past data tell us what happens under a brand-new interest-rate rule?* If your answer mentions that behaviour depends on the rule, you are ready for Lecture 2.

</div>

## Problem set
1. A central bank asks: "What happens to inflation if we raise the policy rate by one point *and* announce that we will respond twice as strongly to inflation from now on?" Explain why a VAR estimated on past data cannot answer the second half, and name the principle involved.
2. For each question, say whether you would reach for a DSGE model or a reduced-form tool, and give one reason: (a) forecast next quarter's GDP; (b) compare two policy rules by welfare; (c) describe the correlation between credit growth and house prices; (d) understand why a currency fall hurt firms with dollar debt.
3. In the structure \(\pi_t=\beta\mathbb{E}_t\pi_{t+1}+\kappa x_t\) with \(x_t=\rho x_{t-1}+\varepsilon_t\), solve for \(\pi_t\) as a function of \(x_t\) by guessing \(\pi_t=\gamma x_t\). Show that a regression of \(\pi_t\) on \(x_t\) estimates \(\gamma=\kappa/(1-\beta\rho)\), not \(\kappa\).
4. Write the four words of "DSGE" as four questions you would ask of any model on your desk. Apply them to a model you know.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** A VAR's coefficients summarise how the *old* rule and the old shocks generated the data. Changing the response to inflation changes how expectations are formed and therefore changes the coefficients themselves. This is the Lucas critique: reduced-form parameters are not invariant to the policy regime. A DSGE model keeps preferences, technology and constraints fixed and lets the decision rules change with the policy rule.

**2.** (a) Reduced form: the target is short-run prediction and no counterfactual is needed. (b) DSGE: welfare comparison needs preferences and a model that is invariant to the rule. (c) Reduced form: you describe a correlation and need no mechanism. (d) DSGE: the question is about a mechanism (balance sheets) and a counterfactual in which the debt is in a different currency.

**3.** Substitute the guess: \(\gamma x_t=\beta\gamma\rho x_t+\kappa x_t\), because \(\mathbb{E}_t x_{t+1}=\rho x_t\). Hence \(\gamma(1-\beta\rho)=\kappa\). The OLS slope converges to \(\gamma\), which depends on the persistence \(\rho\) of the driving process. If a new policy changes \(\rho\), the slope changes while \(\kappa\) does not. Lab 1.1 shows this in a simulation.

**4.** *Dynamic*: which choices link today to tomorrow, and what is the state? *Stochastic*: which shocks, how persistent? *General*: which prices connect the agents, and which market-clearing conditions close the model? *Equilibrium*: does everybody's plan hold at the same time, and is the equilibrium unique? Any sensible answer that names the state, the shocks, the prices and the uniqueness check earns full marks.
</details>

## Computational lab

### Lab 1.1 — A reduced-form slope is not a structural parameter

*Data:* simulated. *Software:* Octave or MATLAB, no toolboxes.

1. Simulate \(x_t=\rho x_{t-1}+\varepsilon_t\) for \(\rho=0.5\) and \(\rho=0.9\), 20,000 periods each.
2. Generate \(\pi_t=\kappa x_t/(1-\beta\rho)\) with \(\beta=0.99\), \(\kappa=0.1717\) and regress \(\pi_t\) on \(x_t\).
3. Compare the OLS slope with \(\kappa\) and with \(\kappa/(1-\beta\rho)\).

*Starter*

```matlab
beta = 0.99; kappa = 0.1717; T = 20000;
for rho = [0.5 0.9]
  % TODO: simulate x, build pi from the rational-expectations solution,
  %       regress pi on x, print the slope next to kappa and kappa/(1-beta*rho)
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab01_lucas.m`*

```matlab
% Lab 1: a reduced-form slope is not a structural parameter (Lucas critique, toy example)
% Structure: pi_t = beta*E_t pi_{t+1} + kappa*x_t, with x_t an AR(1) driven by policy-dependent persistence rho.
rand('seed',1); randn('seed',1);
beta = 0.99; kappa = 0.1717; T = 20000;
for rho = [0.5 0.9]
  e = randn(T,1); x = zeros(T,1);
  for t = 2:T, x(t) = rho*x(t-1) + e(t); end
  pi_ = kappa*x/(1-beta*rho);           % the rational-expectations solution
  X = [ones(T,1) x]; b = X\pi_;
  printf('rho = %.1f: OLS slope of pi on x = %.4f  (theory kappa/(1-beta*rho) = %.4f; structural kappa = %.4f)\n', rho, b(2), kappa/(1-beta*rho), kappa);
end
```

Output (GNU Octave, from running the file above):

```text
rho = 0.5: OLS slope of pi on x = 0.3400  (theory kappa/(1-beta*rho) = 0.3400; structural kappa = 0.1717)
rho = 0.9: OLS slope of pi on x = 1.5752  (theory kappa/(1-beta*rho) = 1.5752; structural kappa = 0.1717)
```

The structural parameter \(\kappa\) is identical in both runs, but the regression slope moves from 0.34 to 1.58 when the persistence of the driver moves from 0.5 to 0.9. A policy that changes persistence would change the "estimated relationship" without changing anything that people care about. This is the reason the course writes models in terms of preferences and technology.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 1, *What Is a DSGE Model*, in *From Decision to Dynamics* (PDF, page 14)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=14) · [Part I, Foundations](../../../dsge-book/index.html#part-I)

**Lab files:** [`lab01_lucas.m`](../code/labs/lab01_lucas.m)

</div>

## Further reading
- Lucas, R. E. (1976), "Econometric Policy Evaluation: A Critique," *Carnegie-Rochester Conference Series on Public Policy*.
- Kydland, F. and E. Prescott (1982), "Time to Build and Aggregate Fluctuations," *Econometrica*.
- Smets, F. and R. Wouters (2007), "Shocks and Frictions in US Business Cycles," *American Economic Review*.
- Galí, J. (2015), *Monetary Policy, Inflation, and the Business Cycle*, ch. 1.
