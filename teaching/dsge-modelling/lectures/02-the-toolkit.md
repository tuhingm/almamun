# Lecture 02 — The Toolkit

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Compute a steady state by dropping time subscripts and solving the resulting algebra, and explain why every later approximation depends on it.
- Log-linearise a nonlinear equation around its steady state and read the coefficients as elasticities.
- State the Blanchard–Kahn condition and use an eigenvalue count to say whether a linear rational-expectations model is determinate, indeterminate or has no stable solution.
- Count equations against unknowns before writing any code.

<div class="remark" markdown="1">

**Story: The fear of the red text**

Ayesha has been told that the next step is “just algebra.” She has learned to be suspicious of that word.

Her friend Rafi, two years ahead of her in the programme, finds her in the library. “Everyone’s scared of this lecture,” he says, with the gentleness of someone who remembers being scared himself. “But there are really only four ideas, and I’ll draw them on a napkin.”

He draws a ball at rest in a bowl. “Steady state: where nothing wants to move.” He nudges the ball. “Shock: someone pushes it.” He draws the path the ball takes while it rolls back. “Dynamics: how it returns.” Then he writes a small cross next to the bowl. “And the test is: does it come back at all, or does it fly out of the bowl? That’s the whole subject. Everything else is bookkeeping.”

Ayesha laughs, relieved, and copies the napkin into her notebook.

</div>



## Idea one: the steady state

A **steady state** is a situation in which, if there were no shocks, nothing would change from one period to the next. Consumption, capital and output sit at constant levels, and every character is content with their plan.

To find it, take each equation of the model and drop the time subscripts: \(x_t = x_{t+1} = x\). The dynamic problem collapses into a set of ordinary algebraic equations. In small models you can solve them by hand; in larger ones you let Dynare solve them numerically.

Why we start here: every approximation in this course is built *around* the steady state. If the steady state is wrong, everything that follows is wrong in a way the software will not warn you about. A calm, careful steady-state calculation is the cheapest insurance in the subject.

## Idea two: the shock

A **shock** is a surprise: a sudden change in technology, in the policy rate, in preferences. Mathematically, it is a random variable \(\varepsilon_t\) with mean zero that arrives unannounced. Economists usually give shocks **persistence**, so that today’s surprise leaves an echo: 

\[\log A_t = \rho \log A_{t-1} + \varepsilon_t, \qquad 0 \le \rho < 1 .\]

 Read it as a sentence: *“Productivity today is mostly last period’s productivity, shrunk a little toward normal, plus fresh luck.”* The closer \(\rho\) is to one, the longer the echo lasts.

## Idea three: expectations

Households do not know the future, but they are not foolish. The standard assumption is **rational expectations**: people’s forecasts are, on average, correct *given the model*. When a household decides how much to save, it uses \(\mathbb{E}_t[\cdot]\), the conditional expectation given everything known at time \(t\).

Two things make this tolerable. First, at first order, uncertainty about the future does not change today’s decision rule (a property called *certainty equivalence*), so we can often compute expectations simply by replacing future shocks with their mean, zero. Second, Dynare handles the expectation operator for you, provided you write the model with correct timing.



<div class="remark" markdown="1">

**Read this first**

**Expectations are the reason models can “jump”.** If tomorrow looks good, households may raise consumption *today*, before anything has changed. Variables that can respond instantly to news like this are called **jump** (or forward-looking) variables. Variables inherited from the past, like the capital stock, are **predetermined**. Keeping these two groups straight is the key to Idea four.

</div>



## Idea four: will it come back to the bowl? (Blanchard–Kahn)

Near the steady state, a model can be written as a linear system. Some of its dynamics pull variables back to the steady state; some push them away. The ball-in-the-bowl image gets a precise form:



<div class="remark" markdown="1">

**When this lecture applies**

A linear rational-expectations model has a *unique, stable* solution if and only if the number of eigenvalues of the system lying **outside the unit circle** equals the number of **forward-looking (jump) variables**.

</div>



In words: you need exactly as many “explosive directions” as you have jump variables, because the jump variables can land on the one path that avoids the explosion. (In Dynare’s count, a “forward-looking variable” is any variable that appears with a lead such as `(+1)`, which includes persistent exogenous shocks that enter next period’s expectations.) The outcomes are:

| Count                    | Meaning                                                                                                       |
|:-------------------------|:--------------------------------------------------------------------------------------------------------------|
| Equal                    | Unique stable solution. The model is ready to use.                                                            |
| Too few explosive roots  | Many solutions (*indeterminacy*). The model does not pin down behaviour; typically a policy rule is too weak. |
| Too many explosive roots | No stable solution. Typically a model or timing mistake.                                                      |

You will rarely compute this by hand. Dynare reports it. What matters is that you know what the message *means* when it appears.

## Making a nonlinear model linear: log-linearisation

Most DSGE equations are curved (they contain powers, products and ratios). Near the steady state, a curve looks like a straight line, and a straight line is easy to solve. The standard trick is to write each variable as a **percentage deviation** from its steady state: 

\[\hat{x}_t \equiv \ln x_t - \ln x \approx \frac{x_t - x}{x}.\]

 Reading: \(\hat{c}_t = 0.02\) means “consumption is two percent above steady state.”

**A recipe that works every time:**

1.  Take logs of both sides of the equation.

2.  Replace each \(\ln x_t\) by \(\ln x + \hat{x}_t\).

3.  Cancel the steady-state terms, which balance on both sides.

4.  What remains is linear in the \(\hat{x}\)’s.

**Worked example: Cobb–Douglas production.** Start from \(Y_t = A_t K_t^{\alpha} N_t^{1-\alpha}\). Taking logs, \(\ln Y_t = \ln A_t + \alpha \ln K_t + (1-\alpha)\ln N_t\). Subtracting the same equation at steady state gives 

\[\hat{y}_t = \hat{a}_t + \alpha \hat{k}_t + (1-\alpha)\hat{n}_t .\]

 Read it as a sentence: *“If productivity is one percent higher, output is one percent higher; if capital is one percent higher, output rises by \(\alpha\) percent.”* The exponents become the weights, which is why the share parameters carry economic meaning.

In practice, Dynare linearises for you. But doing it by hand once, slowly, is how you stop fearing it.

## The habit that saves hours: the six-step story method

Every model in this course is built in the same six moves.

1.  **Meet the character.** Who decides, and what do they want?

2.  **State the problem in words.** Goal, limits, what they know.

3.  **Write the problem, then take the first-order condition.**

4.  **Read each FOC as a sentence.** “At the best choice, the gain from one more unit equals its cost.”

5.  **Connect the characters.** Prices and market-clearing conditions tie their decisions together.

6.  **Count.** Equations against unknowns.

Step 4 deserves emphasis. A first-order condition is the statement that, at the optimum, a small change in the choice makes no difference to the objective. There is nothing mystical in it. If you are baking and can add one more loaf, you add it if the extra revenue exceeds the extra cost, and stop when they are equal. The FOC is that “stop” sentence, written in symbols.



<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “The household chooses consumption, hours and capital to maximise expected discounted utility subject to its budget constraint; the first-order conditions are standard and are reported in Appendix A. The model is closed by the firm’s cost-minimisation conditions, a resource constraint and an exogenous process for productivity.”

</div>





<div class="remark" markdown="1">

**What breaks silently: The equation count is off by one**

**What you see:** Dynare stops with a message that the number of equations differs from the number of endogenous variables.

**What it means:** You declared more (or fewer) variables in `var` than you wrote equations in `model`. In the story language, a character has an unfinished decision, or you invented a variable that nobody controls.

**The fix:** List every endogenous variable. Next to each, write the equation that determines it. The variable with no partner is the culprit. Either write its equation or delete the variable.

</div>





<div class="remark" markdown="1">

**Story: A small victory**

That evening, Ayesha writes a single line on the first page of her notebook, underlined twice: *“Count before you code.”*

It is not much. But for the first time since the supervisor’s email, the problem has a shape, and a shape is something you can work on. She smiles at the page, tired and a little proud, and turns off the lamp.

</div>





<div class="remark" markdown="1">

**Level up**

Choose any equation from a paper you have struggled with. Take logs, subtract the steady state, and write the log-linear version. If you can do this for one equation, you can do it for all of them: the rest is repetition.

</div>

## Problem set
1. Find the steady state of the Ramsey model with \(1/c_t=\beta\mathbb{E}_t[(\alpha A_{t+1}k_t^{\alpha-1}+1-\delta)/c_{t+1}]\) and \(k_t=A_tk_{t-1}^{\alpha}+(1-\delta)k_{t-1}-c_t\), with \(A=1\). With \(\beta=0.99,\ \alpha=0.33,\ \delta=0.025\), compute \(k\), \(c\), \(k/y\).
2. Log-linearise \(y_t=A_tk_{t-1}^{\alpha}n_t^{1-\alpha}\) around a steady state and interpret each coefficient.
3. A model has two forward-looking variables. In three versions the number of eigenvalues outside the unit circle is 1, 2 and 3. For each, say whether the solution is unique, indeterminate or non-existent, and name a likely cause.
4. Count equations and unknowns for the model in Problem 1 with the shock process added. Which are states and which are jumps?
5. Use Lab 2.1 to count the roots of the three-equation model for \(\phi_\pi=0.9\) and \(1.5\), and say what each verdict implies.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** The Euler equation at the steady state gives \(1=\beta(\alpha k^{\alpha-1}+1-\delta)\), so \(k=\left(\alpha/(1/\beta-1+\delta)\right)^{1/(1-\alpha)}\). The resource constraint gives \(c=k^{\alpha}-\delta k\). Numerically \(k=28.35\), \(c=2.307\), \(y=k^{\alpha}=3.015\), \(k/y=9.40\) (a quarterly capital–output ratio, about 2.35 annual).

**2.** Take logs and differentiate: \(\hat y_t=\hat A_t+\alpha\hat k_{t-1}+(1-\alpha)\hat n_t\). The coefficients are the elasticities of output with respect to technology (1), capital (\(\alpha\)) and hours (\(1-\alpha\)); they sum to one on the inputs because of constant returns.

**3.** One explosive root against two forward-looking variables: too few, so there are many stable solutions (indeterminacy), typically a policy rule that is too weak. Two: unique. Three: too many, so no stable solution, typically a timing or sign error in the model.

**4.** Unknowns \(c,k,A\); equations: Euler, resource constraint, the AR(1) for \(A\). Three and three. \(k\) and \(A\) are predetermined (states); \(c\) is a jump variable, so we need exactly one explosive root.

**5.** The lab prints moduli 0.931 and 1.252 for \(\phi_\pi=0.9\), one outside the circle, so the equilibrium is indeterminate: with two jump variables we need two. For \(\phi_\pi=1.5\) both roots have modulus 1.127, so it is unique.
</details>

## Computational lab

### Lab 2.1 — Counting explosive roots

*Data:* simulated. *Software:* Octave or MATLAB.

1. Write the three-equation model with the rule \(i_t=\phi_\pi\pi_t\) as \([\mathbb{E}_t\pi_{t+1};\mathbb{E}_t x_{t+1}]=M[\pi_t;x_t]\).
2. For \(\phi_\pi=0.9\) and \(1.5\), compute the eigenvalue moduli of \(M\) and count those above one.

*Starter*

```matlab
beta = 0.99; kappa = 0.1717;
for phi = [0.9 1.5]
  M = zeros(2);   % TODO: fill in M from  pi = beta*E pi' + kappa*x  and  x = E x' - (phi*pi - E pi')
  % TODO: print sorted |eig(M)| and the count outside the unit circle
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab02_bk.m`*

```matlab
% Lab 2: Blanchard-Kahn count for the three-equation model with i = phi_pi*pi
beta = 0.99; kappa = 0.1717;
for phi = [0.9 1.5]
  M = [1/beta, -kappa/beta; phi-1/beta, 1+kappa/beta];   % [E pi'; E x'] = M [pi; x]
  ev = sort(abs(eig(M)));
  printf('phi_pi = %.1f: |eigenvalues| = %.3f, %.3f -> %d of 2 outside the unit circle\n', phi, ev(1), ev(2), sum(ev>1));
end
```

Output (GNU Octave):

```text
phi_pi = 0.9: |eigenvalues| = 0.931, 1.252 -> 1 of 2 outside the unit circle
phi_pi = 1.5: |eigenvalues| = 1.127, 1.127 -> 2 of 2 outside the unit circle
```

These are the same moduli that Dynare reports in Lecture 9 for these two rules. Matching a number you computed by hand against Dynare's `check;` output is the cheapest test that a model is typed correctly.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 2, *The Toolkit*, in *From Decision to Dynamics* (PDF, page 17)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=17) · [Part I, Foundations](../../../dsge-book/index.html#part-I)

**Lab files:** [`lab02_bk.m`](../code/labs/lab02_bk.m)

</div>

## Further reading
- Blanchard, O. and C. Kahn (1980), "The Solution of Linear Difference Models under Rational Expectations," *Econometrica*.
- Uhlig, H. (1999), "A Toolkit for Analysing Nonlinear Dynamic Stochastic Models Easily," in Marimon and Scott (eds.), *Computational Methods for the Study of Dynamic Economies*.
- King, R. and S. Rebelo (1999), "Resuscitating Real Business Cycles," *Handbook of Macroeconomics*.
- Galí, J. (2015), *Monetary Policy, Inflation, and the Business Cycle*, appendix.
