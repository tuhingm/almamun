# Lecture 36 — Writing It Up

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- Read a policy question in its own words and list the distinct readings a model gives it.
- Produce a table that answers the question for several persistences, in stated units, and say which readings the model does not answer.
- Write a one-page report to the ministry with what can be said, what cannot and what is recommended.
- Assemble a replication package and state honestly what it does not contain.

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** How does one turn a model, its checks and its failures into a paper and a replication package that a stranger can trust, and what, finally, is the answer to the ministry’s question from Lecture 1?\
**Model:** the small New Keynesian model of Part III with a persistent rule shock (and an interest-rate smoothing coefficient of 0.7, as in Part VII).\
**Software:** Dynare 6.0 (first-order impulse responses) and the same model solved by my own code.\
**Verified in this lecture:** three checks (below); four mistakes (one loud, three silent).

</div>





<div class="remark" markdown="1">

**Story: The night before the report**

It is late again, and the lab smells of cold tea again. Ayesha reads the ministry’s email from months ago, the one that began everything: raise the rate by one percentage point and keep the new rule for ten years. Her stomach knots. She has a hundred checks and no single number, and she knows that the ministry will want exactly one.

Rafi calls. She does not pick up. She stares at the sentence until it blurs, and then, because she is frightened and stubborn in equal parts, she opens a blank file and writes: *“The question has more than one answer, and here is why.”*

</div>



## The question, read carefully

The email says: *raise the interest rate by one percentage point and keep the new rule for ten years*. In a model, that sentence has at least three readings.

1.  A **surprise tightening of the rule** of one percentage point (annualised; 0.25 in quarterly terms) that dies out at some speed \(\rho_m\) per quarter.

2.  A **peg**: the rate is held one point above normal for forty quarters, whatever happens to inflation and output (Lecture 11).

3.  A **permanent change in the rule’s intercept**, which would change the long-run inflation rate; I did not solve this case.

I answer the first with the model, say what Lecture 11 and Lecture 33 imply about the second, and say that I leave the third unanswered.

## Writing the paper

A paper built from this course has the following skeleton. The brackets say where in the course the material comes from.

1.  **The question, in the reader’s words**, and the answer in one paragraph with its caveats (Lecture 1; this lecture).

2.  **The model**: equations written out, one sentence for each saying whose decision it is (Parts I–III).

3.  **Calibration or estimation**, with a table that says which values are chosen and which are estimated, and which data (Parts III and VII).

4.  **Results**, each with its units. Say “annualised” every time it applies.

5.  **Checks**: at least two independent routes to each result, each with its number (every chapter’s “How we know” section).

6.  **Failures**: the specifications that failed, and what you learned from them. A referee who finds a failure you did not mention stops trusting the rest.

7.  **Limits**: what the model leaves out, one sentence each, and which of your conclusions depend on them.

8.  **A replication package** (next section).

## The replication package

For this course the package is one directory. At the time of writing it holds 60 Dynare files, 43 Python scripts, 65 Octave scripts, 39 tables and 34 figures. Every number printed in the course comes from a macro defined in one of 22 small files written by the analysis scripts, which read the output of a model run, so changing a parameter and re-running changes the text. The run order is always the same: run the models, analyse the results, compile. The scripts write the logs, including every error message printed in the course, to a folder of their own.

What the package does *not* contain, and a referee should be told: any real data (none was used); a record of random seeds beyond those fixed in the scripts; and a record of the versions of every library (Dynare 6.0 on Octave was used throughout; the Python versions are those of the machine on which the course was built).

## The model for the ministry’s question



<div class="remark" markdown="1">

**Read this first**

**Blind spots.** Representative household, sticky prices, and one policy shock. The values are illustrative: \(\beta=0.99\), \(\kappa=0.17\), \(\phi_\pi=1.5\), \(\phi_x=0.125\), interest-rate smoothing 0.7. They are not estimated from the island’s data, because no real data was used anywhere in this course. The answer below is therefore an answer about the *model*, not about the island.

</div>



## How we know the numbers are right

1.  Dynare 6.0 and my own solver give the same impulse responses for \(\rho_m=0.9\); the largest difference over all variables and forty quarters is 2e-10.

2.  The impulse response satisfies the three model equations along its own path to 5e-16 (forward-looking equations checked with the next period’s values).

3.  The Blanchard–Kahn conditions hold at the calibration (the solver would otherwise stop; see the loud error below).

## Reading the output

| Persistence \(\rho_m\) of the rule shock | Output gap, impact (pp) | Inflation, impact (pp, annualised) | Policy rate, impact (pp, annualised) | Sum of output gap, 40 quarters |
|:-----------------------------------------|------------------------:|-----------------------------------:|-------------------------------------:|-------------------------------:|
| 0                                        |                   -0.45 |                              -0.57 |                                 0.68 |                           -0.8 |
| 0.5                                      |                   -0.74 |                              -1.26 |                                 0.32 |                           -1.9 |
| 0.8                                      |                   -1.23 |                              -3.00 |                                -0.53 |                           -4.6 |
| 0.9                                      |                   -1.57 |                              -4.76 |                                -1.38 |                           -7.4 |
| 0.95                                     |                   -1.82 |                              -6.40 |                                -2.15 |                           -9.7 |

![Responses to a rule shock of 1 percentage point (annualised) for five values of its persistence.](../figs/ch36_final_fig.png)

Three things stand out. First, **the answer depends very strongly on persistence**: the impact on output goes from \(-0.45\) percentage points when the shock lasts a quarter to \(-1.82\) when it has a half-life of about fourteen quarters. A ten-year policy is closer to the right-hand end of the table than to the left. Second, **the policy rate does not necessarily rise**: with a persistent shock, inflation falls so much that the rule lowers the rate. For \(\rho_m=0.9\) the rate falls by \(-1.38\) percentage points on impact (annualised) when the shock is a one-point tightening. A one-point tightening of the *rule* and a one-point increase of the *rate* are different experiments. Third, **the numbers become large**. An annualised inflation response of \(-6.40\) points to a one-point shock should make us doubt the model’s use at that persistence, not report it.

If instead we ask for the shock that raises the rate itself by one point (annualised) on impact, it exists only for the low-persistence cases: a shock 1.48 times as large for \(\rho_m=0\) (output \(-0.66\) points), and 3.09 times as large for \(\rho_m=0.5\) (output \(-2.30\)).

## Ayesha’s report



<div class="remark" markdown="1">

**How to write it**

**To the ministry. Subject: your question from the first day.**

You asked what happens to output and inflation if the central bank raises its rate by one percentage point and keeps the new rule for ten years. I cannot give one number, and I want to say why.

*What I can say.* In my model, a surprise one-point (annualised) tightening of the rule lowers the output gap on impact by \(-0.45\) points if it fades within a quarter, and by \(-1.57\) points if it has a persistence of 0.9 per quarter; annualised inflation falls by \(-0.57\) to \(-4.76\) points. These are model results with illustrative parameters. I checked them by solving the model two ways, which agree to 2e-10.

*What I cannot say.* A rate held one point above normal for ten years whatever happens is, in this model class, not a credible experiment: the long-horizon responses are explosive or enormous (Lecture 11). A model with households of different wealth (Lecture 33) does not tame this in its simplest version: it made a long peg’s effect larger, not smaller. I did not test other versions. Estimation on your data I have not done, and the estimator I tested (Part VII) was tested only on simulated data, where its reported uncertainty was too small (Lecture 34).

*What I recommend.* Use the results as the sign and order of magnitude of a short, one-point tightening, not as a forecast. If the ten-year horizon matters, I need to know what the central bank would do about inflation during those years, and I need your data to estimate the model. Both are things I can do next.

</div>



## Why did it break?

### Loud errors {#loud-errors .unnumbered}

A Taylor-rule coefficient below one violates the Blanchard–Kahn conditions; my own solver stops:

```text
RuntimeError: Blanchard-Kahn fails in own solver: 5 non-explosive roots for 4 variables
```

### Silent errors {#silent-errors .unnumbered}



<div class="remark" markdown="1">

**What breaks silently: Three mistakes that return an answer**

**1. Forgetting to annualise.** The model’s inflation is quarterly. For \(\rho_m=0\) the impact is \(-0.14\) per quarter and \(-0.57\) annualised; reporting the first figure under an annualised interest rate makes the inflation response look four times smaller.

**2. Reading the shock as the rate.** A one-point shock to the rule moved the rate by 0.68 points when \(\rho_m=0\), and by \(-1.38\) when \(\rho_m=0.9\). Writing “a one-point rate rise” for either would be wrong.

**3. Reporting one persistence.** The impact on output ranges from \(-0.45\) to \(-1.82\) across the table. A single figure hides a factor of about four.

</div>



## Questions a referee will ask



<div class="remark" markdown="1">

**Questions a referee will ask**

1.  *“Where do the parameters come from?”* They are illustrative. No real data was used.

2.  *“Why not the permanent-intercept reading?”* I did not solve it; it changes the long-run inflation rate and needs a different calculation than the one in this course.

3.  *“Do the heterogeneous-agent and regime results change the answer?”* Not in a way I measured for this question. Lecture 33’s finding is for a peg of the Lecture 11 kind, and Lecture 34’s for estimation.

4.  *“Is the package reproducible by someone else?”* I have run it only on one machine.

</div>





<div class="remark" markdown="1">

**Story: Sent**

Ayesha reads the report once more, her heart pounding, and presses send before she can lose her nerve. Then she sits very still, because the silence afterwards is enormous, and she is suddenly, absurdly afraid that she has said too little, or too much.

Her phone rings. It is Rafi, again. This time she answers, and he laughs when he hears her voice shake. “Was it true?” he asks. “Every word,” she says, and the relief is so large that she is crying and laughing together, alone in the lab, with the cold tea and the sunrise.

</div>





<div class="remark" markdown="1">

**Level up**

**Where to go next.** Estimate the model on real data, with the checks of Part VII; replace the representative household with one that has a liquid and an illiquid asset (Kaplan, Moll and Violante 2018); solve the intercept reading of the ministry’s question. **Predict, and then test it yourself:** which of the three limits in Ayesha’s report would you remove first if you had one more month, and what would you expect the answer to be before you ran it?

</div>

## Problem set
1. The ministry asks to "raise the rate by one percentage point and keep the new rule for ten years". List three readings and say which this course answers.
2. In the table, a one-point rule shock with \(\rho_m=0.9\) has a policy-rate impact of \(-1.38\) pp. Explain why the rate falls after a tightening of the rule.
3. Convert the \(\rho_m=0\) inflation impact from the quarterly figure \(-0.14\) to annualised units, and say what happens to a report that mixes the two.
4. The impact on output ranges from \(-0.45\) to \(-1.82\) across \(\rho_m\). Why is a single number misleading, and what additional information would the ministry have to supply to choose among them?
5. Run Lab 36.1 and reproduce the table. Then change \(\phi_\pi\) to 2.5 and report how the answer for \(\rho_m=0.9\) changes.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** (a) A surprise tightening of the rule of one point that fades at speed \(\rho_m\); (b) a peg, the rate held one point above normal for 40 quarters whatever happens; (c) a permanent change in the rule's intercept, which changes long-run inflation. The course answers (a) with the model, says what Lectures 11 and 33 imply about (b), and leaves (c) unanswered.

**2.** A shock to the rule is not a shock to the rate. With a persistent shock, inflation and the gap fall a lot, and the rule responds to them by cutting the rate; with \(\rho_m=0.9\) the response of the rule to falling inflation outweighs the one-point shock, and the rate falls by 1.38 pp on impact. Writing "a one-point rate rise" would be wrong for \(\rho_m\ge0.8\).

**3.** \(4\times(-0.14)=-0.56\), about the \(-0.57\) of the table (the quarterly figure is rounded). Reporting the quarterly figure next to an annualised interest rate makes the inflation response look four times smaller.

**4.** The answer depends on how long households expect the tightening to last, and the question does not say. The ministry would have to supply what the central bank will do about inflation during the ten years (the persistence and the reaction) and, for any estimate, its own data.

**5.** The lab prints the table of the lecture, row by row (\(-0.45/-0.57/0.68/-0.8\) for \(\rho_m=0\) to \(-1.82/-6.40/-2.15/-9.7\) for \(\rho_m=0.95\)). Changing `fp` to 2.5 in the file and rerunning gives the answer for the stronger rule; read the numbers from the run and do not assume the direction.
</details>

## Computational lab

### Lab 36.1 — The ministry's table

*Data:* none (illustrative calibration). *Software:* Python with numpy; one second. Files `own_solver.py`, `lab36_final.py`.

1. Read `irf` and match each row to an equation of the model.
2. Run the lab and compare with the lecture's table.
3. Add a column for the shock that raises the rate by exactly one point on impact (scale the shock by the ratio) and report the output response for \(\rho_m=0\) and 0.5.

*Starter*

```python
import numpy as np
from own_solver import solve
# TODO: build A0, A1, A2, B for pi, x, i, v; solve; impulse responses to a 0.25 shock to the rule
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

```text
rho_m   output gap   inflation (annualised)   policy rate (annualised)   sum of output gap, 40 quarters
 0.00        -0.45                   -0.57                       0.68                             -0.8
 0.50        -0.74                   -1.26                       0.32                             -1.9
 0.80        -1.23                   -3.00                      -0.53                             -4.6
 0.90        -1.57                   -4.76                      -1.38                             -7.4
 0.95        -1.82                   -6.40                      -2.15                             -9.7
```

The table equals the lecture's. For the scaled shock the lecture reports factors of 1.48 (\(\rho_m=0\)) and 3.09 (\(\rho_m=0.5\)) with output responses of \(-0.66\) and \(-2.30\); these follow by multiplying the output column by the ratio of one to the rate column (\(1/0.68\) and \(1/0.32\) for the rounded rates). The replication package described in the lecture is the folders `code/dynare`, `code/scripts`, `code/labs` and `code/data`; the lectures' numbers come from the book's runs on one machine.
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 36, *Writing It Up*, in *From Decision to Dynamics* (PDF, page 216)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=216) · [Part VIII, Beyond the Basic Model](../../../dsge-book/index.html#part-VIII)

**Lab files:** [`lab36_final.py`](../code/labs/lab36_final.py) · [`own_solver.py`](../code/labs/own_solver.py)

**Run scripts:** [`an_ch36.py`](../code/scripts/an_ch36.py) · [`run_ch36.m`](../code/scripts/run_ch36.m)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/model-maker.html#preset=medium">Build your own: medium-scale New Keynesian</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../advanced-macroeconomics/lectures/14-empirical-policy.html">Advanced Macroeconomics, Lecture 14: Quantitative Macro Policy Analysis, Validation, and Replication</a></p></div>

<!--/course-links-->

## Further reading
- Kaplan, G., B. Moll and G. Violante (2018), "Monetary Policy According to HANK," *American Economic Review*.
- Christiano, L., M. Eichenbaum and C. Evans (1999), "Monetary Policy Shocks: What Have We Learned and to What Effect?" *Handbook of Macroeconomics*.
- Galí, J. (2015), *Monetary Policy, Inflation, and the Business Cycle*, 2nd ed., Princeton University Press.
- Fernández-Villaverde, J. and J. Rubio-Ramírez (2007), "Estimating Macroeconomic Models: A Likelihood Approach," *Review of Economic Studies*.
