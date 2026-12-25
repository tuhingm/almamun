# Lecture 09 — Taylor Rules and Determinacy

**Level:** Graduate | **Field:** DSGE Modelling

## Learning objectives
- State the determinacy condition \(\kappa(\phi_\pi-1)+(1-\beta)\phi_x>0\) and explain the intuition: the nominal rate must eventually rise more than one-for-one with persistent inflation.
- Map the determinate and indeterminate regions in \((\phi_\pi,\phi_x)\) and read Dynare's eigenvalue counts against the map.
- Describe what indeterminacy means: sunspot fluctuations and expectations that are self-fulfilling.
- Say when the condition does not apply (for example, a negative response to the output gap).

<div class="remark" markdown="1">

**When this lecture applies**

**Question:** For which interest-rate rules does the economy have a unique, stable equilibrium, and what goes wrong otherwise?\
**Tools:** The Blanchard–Kahn condition, the Taylor principle, and a determinacy map.\
**Software:** Dynare (`nk3.mod` with different values of `phi_pi` and `phi_x`).

</div>





<div class="remark" markdown="1">

**Story: The rumour**

It starts with a rumour in the market. Someone says that flour will be scarce next month. Bakers raise their prices today, so as not to be caught short. Customers, seeing prices rise, rush to buy before they climb further. Demand soars. Flour does become scarce. Everyone says: *we told you so.*

Ayesha watches this happen on the island and feels something unsettling. The rumour was false when it began. It became true because everyone believed it. Nothing in the harvest, the weather or the soil caused the shortage; only expectations did.

She asks her supervisor: “Can a model do that? Can an economy be moved by a belief with nothing behind it?” Her voice is unsteady; the thought frightens her. He smiles, gently, to steady her. “Yes. And whether it can depends, more than anything, on how firmly the Governor leans against the wind.”

</div>



## The question: how firmly must the Governor lean?

Lecture 8 ended with the Governor’s rule, \(i_t=\phi_\pi\pi_t+\phi_x x_t\). If inflation rises and the Governor raises the nominal rate by *less* than the rise in inflation, the *real* rate falls. A lower real rate raises demand, which raises inflation further, which is what the original rise in expected inflation predicted. The belief is self-fulfilling.

If, instead, she raises the nominal rate by more than the rise in inflation, the real rate climbs, demand falls, and the belief is not validated. The economy settles back. This is the **Taylor principle**: *a central bank must raise the nominal rate by more than one-for-one in response to a sustained rise in inflation.*

## The condition, and the intuition for it

Set \(v_t=r^n_t=0\) and write the model as a two-equation system in the jump variables \((\pi_t,x_t)\). Both are forward-looking, so Blanchard–Kahn requires *two* eigenvalues outside the unit circle. For \(\phi_x\ge0\) this holds if and only if 

\[\boxed{\;\kappa(\phi_\pi-1)+(1-\beta)\,\phi_x>0\;}
\qquad\Longleftrightarrow\qquad
\phi_\pi+\frac{1-\beta}{\kappa}\,\phi_x>1 .\]

 (Woodford, 2003; Galí, 2015.) Read it as a sentence: *the long-run response of the interest rate to a permanent rise in inflation, counting the indirect response through the gap, must exceed one.* With \(\kappa=0.1717\) and \(\beta=0.99\), \((1-\beta)/\kappa=0.058\): the gap matters but little. A rule with \(\phi_\pi=0.9\) and no gap response violates the principle, but one with \(\phi_\pi=0.9\) and \(\phi_x>1.72\) satisfies it.

## The map

![Determinacy of the three-equation model for combinations of \(\phi_\pi\) and \(\phi_x\) (computed from the eigenvalues of the model’s transition matrix, with \(\beta=0.99\), \(\kappa=0.1717\)). Circles are rules that Dynare confirmed as determinate; crosses are rules that Dynare rejected.](../figs/ch09_determinacy.png)

## Checking with Dynare

I ran six rules through `nk3.mod`, changing only `phi_pi` and `phi_x`. The eigenvalues Dynare reports match those I computed by hand from the system matrix:

| \(\phi_\pi\) | \(\phi_x\) | Two eigenvalues that matter (modulus) | Outside unit circle |      Verdict       |
|-------------:|-----------:|:--------------------------------------|:-------------------:|:------------------:|
|          0.9 |          0 | 0.931,  1.252                         |       1 of 2        |   indeterminate    |
|          1.5 |          0 | 1.127,  1.127                         |       2 of 2        |       unique       |
|          0.9 |        2.5 | 1.003,  3.681                         |       2 of 2        |       unique       |
|          0.5 |          1 | 0.939,  2.245                         |       1 of 2        |   indeterminate    |
|          1.2 |   \(-0.5\) | 0.845,  0.845                         |       0 of 2        |   indeterminate    |
|          1.5 |      0.125 | 1.182,  1.182                         |       2 of 2        | unique (benchmark) |

When the number of explosive roots is too small, Dynare prints:

``` {style="output"}
There are 1 eigenvalue(s) larger than 1 in modulus
for 2 forward-looking variable(s)
The rank condition ISN'T verified!
Blanchard & Kahn conditions are not satisfied: indeterminacy.
```



<div class="remark" markdown="1">

**Read this first**

**What the table teaches.**

-   **The Taylor principle works as advertised.** At \(\phi_\pi=1.5\) the model is determinate; at \(0.9\) with no gap response it is not (the condition’s left side is \(-0.017<0\)).

-   **A strong gap response can compensate.** The rule \((0.9,\,2.5)\) is determinate because \(\kappa(\phi_\pi-1)+(1-\beta)\phi_x=0.0078>0\). But the smallest eigenvalue is \(1.003\), barely outside the circle, so the economy is close to the edge.

-   **The condition has fine print.** The rule \((1.2,\,-0.5)\) satisfies the formula (it equals \(0.029>0\)) yet has *no* explosive root. The condition is valid only for \(\phi_x\ge0\). A central bank that eases when the gap rises is a different animal. Always verify with `check;`, not with a memorised formula.

</div>



## What indeterminacy means

When Dynare says indeterminacy, it does not mean “the model has no solution.” It means the model has *too many*. Along with the fundamental solution, there are paths driven by nothing but beliefs: **sunspots**. If agents coordinate on the belief that inflation will rise, inflation rises, and the model is consistent with that. The economy can fluctuate without any shock to technology, preferences or policy.

This is not only a curiosity. Clarida, Galí and Gertler (2000) estimated a Fed reaction to inflation below one before 1979 and above one after, and argued that the instability of the 1970s may be a story of indeterminacy. The interpretation has been debated, but the lesson is clear: a policy rule is not just a way to respond to shocks. It is a way to anchor beliefs.



<div class="remark" markdown="1">

**How to write it**

**Wording for a paper.** “The model is solved by first-order perturbation. Under the baseline rule (\(\phi_\pi=1.5\), \(\phi_x=0.125\)) the Blanchard–Kahn conditions are satisfied: two eigenvalues lie outside the unit circle for two forward-looking variables, so the rational-expectations equilibrium is unique. Figure X shows that the equilibrium is determinate whenever \(\kappa(\phi_\pi-1)+(1-\beta)\phi_x>0\) for \(\phi_x\ge0\).”

</div>





<div class="remark" markdown="1">

**What breaks silently: Three situations that look like a bug**

**1. “Indeterminacy” appears after a small change.** Check your policy parameters first, then check the sign of every coefficient in the IS curve (Lecture 8 shows a sign slip that gives the same message).

**2. The model is determinate, but the eigenvalue is very close to one.** In the rule \((0.9,\,2.5)\) the smallest explosive root is \(1.003\). Impulse responses can look odd, and tiny changes in parameters can flip the verdict. Treat such a rule as a warning, not a success.

**3. You estimate a rule and it falls in the indeterminate region.** Estimation (Part VII) must either impose determinacy or allow for sunspots explicitly, and the likelihood differs in each case.

</div>





<div class="remark" markdown="1">

**Questions a referee will ask**

1.  Is your estimated or calibrated rule inside the determinate region with room to spare, or on its edge?

2.  Is the Taylor principle enough once there are other frictions (financial, open-economy)? Lectures 12–20 show cases where it is not.

3.  The model is linear. Could nonlinearities, such as the zero lower bound, create new indeterminacy? (Lecture 24.)

4.  How do you know the central bank follows the rule you assumed, and not a rule with a different response?

</div>





<div class="remark" markdown="1">

**Story: The firmness of a hand**

That evening, Ayesha sits at the window. Across the street, Hamid is locking up. She imagines the rumour from the morning as an ordinary day with a firm hand on the tiller, and as a day without one.

It is a strange thing to learn from a model: that a quiet economy and a frightened economy may differ by one coefficient, and that the coefficient is a promise, not a force of nature. She closes the notebook. She feels, for the first time, a little respect for the Governor, whose job she had always imagined as trivial.

</div>





<div class="remark" markdown="1">

**Level up**

Hold \(\phi_\pi=1.5\) and ask a different question: given that the economy is determinate, which rule is *best*? Lecture 10 compares a simple Taylor rule with the optimal policies a benevolent planner would choose, under discretion and under commitment.

</div>

## Problem set
1. Show that for \(\phi_x=0\) the system \([\mathbb{E}_t\pi_{t+1};\mathbb{E}_tx_{t+1}]=M[\pi_t;x_t]\) has determinant \((1+\kappa\phi_\pi)/\beta\) and trace \(1/\beta+1+\kappa/\beta\), and deduce that both roots are outside the unit circle when \(\phi_\pi>1\).
2. Explain, in words, what happens in an indeterminate equilibrium and why a central bank that "does nothing" in response to inflation invites it.
3. For \(\kappa=0.1717\) and \(\beta=0.99\), how large does \(\phi_x\) need to be for \(\phi_\pi=0.9\) to deliver determinacy? Check the answer against the table in the lecture.
4. The condition above was derived for \(\phi_x\ge0\). Using Lab 9.1, show a rule with a negative \(\phi_x\) that satisfies the inequality but is nevertheless indeterminate.
5. Reproduce the table of verdicts with Lab 9.1.

<details class="solution" markdown="1"><summary>Solutions</summary>

**1.** With \(M=\begin{pmatrix}1/\beta&-\kappa/\beta\\ \phi_\pi-1/\beta&1+\kappa/\beta\end{pmatrix}\), the determinant is \((1/\beta)(1+\kappa/\beta)+(\kappa/\beta)(\phi_\pi-1/\beta)=(1+\kappa\phi_\pi)/\beta\), and the trace is \(1/\beta+1+\kappa/\beta\). The characteristic polynomial is \(p(\lambda)=\lambda^2-T\lambda+\Delta\), with \(T\) the trace and \(\Delta\) the determinant. Then \(p(1)=\kappa(\phi_\pi-1)/\beta\), \(p(-1)=1+T+\Delta>0\) and \(\Delta>1\). For a quadratic, these three conditions (\(\Delta>1\), \(p(1)>0\), \(p(-1)>0\)) are exactly the Schur–Cohn conditions for both roots to lie outside the unit circle, and \(p(1)>0\) holds if and only if \(\phi_\pi>1\). The lab's moduli (1.127 and 1.127 for \(\phi_\pi=1.5\)) are an example with complex roots.

**2.** An indeterminate equilibrium has too few explosive roots, so there are many bounded paths: beliefs not tied to fundamentals can be self-fulfilling and add sunspot volatility. If the rate does not rise enough when inflation rises, the real rate falls, demand and inflation rise further, and the expectation that inflation will rise becomes true.

**3.** Solve \(\kappa(0.9-1)+(1-\beta)\phi_x>0\): \(\phi_x>0.1717\times0.1/0.01=1.717\). The lecture's table has \(\phi_x=2.5\) with \(\phi_\pi=0.9\) as unique and \(\phi_x=0\) as indeterminate, consistent with this threshold.

**4.** For \(\phi_\pi=1.2,\ \phi_x=-0.5\) the inequality holds (\(0.034-0.005>0\)) but the solver reports indeterminacy and both roots are inside the unit circle (modulus 0.845). The condition is necessary and sufficient only for \(\phi_x\ge0\); a strongly negative response to the gap creates a second problem.

**5.** The lab prints the six cases of the lecture's table (unique for \((1.5,0)\), \((0.9,2.5)\) and the benchmark; indeterminate for the other three) and finds agreement with the inequality at all 35 grid points where \(\phi_x\ge0\).
</details>

## Computational lab

### Lab 9.1 — A determinacy map

*Data:* simulated. *Software:* Octave or MATLAB. Files `nk_model.m`, `solve_lre.m`, `lre_add.m`.

1. For the six rules of the lecture's table, call `nk_model` and report whether `solve_lre` finds a unique solution (`info = 0`) or not.
2. On the grid \(\phi_\pi\in\{0.5,0.9,1,1.1,1.5,2,3\}\), \(\phi_x\in\{0,0.125,0.5,1,2.5\}\) compare the solver's verdict with the inequality.

*Starter*

```matlab
kappa = 0.1717; beta = 0.99;
cases = [0.9 0; 1.5 0; 0.9 2.5; 0.5 1; 1.2 -0.5; 1.5 0.125];
for r = 1:size(cases,1)
  [P,Q,info] = nk_model(cases(r,1), cases(r,2));
  % TODO: print phi_pi, phi_x, the verdict (info==0 means unique) and the value of the inequality
end
```

<details class="solution" markdown="1"><summary>Solution and output</summary>

*File `lab09_det.m`*

```matlab
% Lab 9: determinacy map. Dynare-style verdicts from the QZ solver vs the analytical condition
kappa = 0.1717; beta = 0.99;
cases = [0.9 0; 1.5 0; 0.9 2.5; 0.5 1; 1.2 -0.5; 1.5 0.125];
printf('%8s %8s %14s %10s\n','phi_pi','phi_x','solver','condition');
for r = 1:size(cases,1)
  [P,Q,info] = nk_model(cases(r,1), cases(r,2));
  cond = kappa*(cases(r,1)-1)+(1-beta)*cases(r,2) > 0;
  v = {'unique','no solution','','indeterminate'}; 
  printf('%8.2f %8.3f %14s %10d\n', cases(r,1), cases(r,2), v{(info==0)*1 + (info==3)*2 + (info==4)*4 + (info==0)*0}, cond);
end
% grid
agree = 0; tot = 0;
for pp = [0.5 0.9 1 1.1 1.5 2 3]
  for px = [0 0.125 0.5 1 2.5]
    [P,Q,info] = nk_model(pp, px); cond = kappa*(pp-1)+(1-beta)*px > 0;
    agree = agree + ((info==0) == cond); tot = tot + 1;
  end
end
printf('solver agrees with kappa*(phi_pi-1)+(1-beta)*phi_x>0 in %d of %d grid points\n', agree, tot);
```

Output (GNU Octave):

```text
phi_pi    phi_x         solver  condition
    0.90    0.000  indeterminate          0
    1.50    0.000         unique          1
    0.90    2.500         unique          1
    0.50    1.000  indeterminate          0
    1.20   -0.500  indeterminate          1
    1.50    0.125         unique          1
solver agrees with kappa*(phi_pi-1)+(1-beta)*phi_x>0 in 35 of 35 grid points
```

The solver and the inequality agree at every grid point, which includes the boundary case \(\phi_\pi=1\), \(\phi_x=0\). The case \((1.2,-0.5)\) shows the inequality failing as a test when \(\phi_x<0\), as in Problem 4. These verdicts match Dynare's `check;` output reported in the lecture (for example, moduli 0.931 and 1.252 for \(\phi_\pi=0.9,\phi_x=0\): one root outside, indeterminate).
</details>

<div class="remark" markdown="1">

**Connected resources**

**Book:** [Chapter 9, *Taylor Rules and Determinacy*, in *From Decision to Dynamics* (PDF, page 56)](../../../dsge-book/From_Decision_to_Dynamics.pdf#page=56) · [Part III, The New Keynesian Core](../../../dsge-book/index.html#part-III)

**Dynare models:** [`nk3.mod`](../code/dynare/nk3.mod) · [all models by lecture](../index.html#dynare-models)

**Lab files:** [`lab09_det.m`](../code/labs/lab09_det.m) · [`nk_model.m`](../code/labs/nk_model.m) · [`solve_lre.m`](../code/labs/solve_lre.m) · [`lre_add.m`](../code/labs/lre_add.m)

**DSGE Guide:** [Three-Equation New Keynesian Model](../../../dsge-guide/nk.html), the same model as a step-by-step workflow

**Try it in OES:** [DSGE Lab: run a Dynare model online](../../../oes/dsge/index.html)

</div>

<!--course-links-->

<div class="remark"><p><strong>Connected resources</strong></p><p><strong>Work with it online:</strong> <a href="../../../oes/model-maker.html#preset=nk">Build your own: basic New Keynesian</a> (Model Maker)</p><p><strong>Lectures:</strong> <a href="../../calculus/lectures/14-difference-equations-discrete-dynamics.html">Calculus, Lecture 14: Difference Equations and Discrete-Time Dynamics</a> · <a href="../../advanced-macroeconomics/lectures/06-three-equation-nk.html">Advanced Macroeconomics, Lecture 6: The Three-Equation New Keynesian Model</a> · <a href="../../monetary-economics/lectures/05-basic-new-keynesian.html">Monetary Economics, Lecture 5: The Basic New Keynesian Model</a> · <a href="../../monetary-economics/lectures/07-policy-rules-frameworks.html">Monetary Economics, Lecture 7: Policy Rules and Frameworks</a></p></div>

<!--/course-links-->

## Further reading
- Bullard, J. and K. Mitra (2002), "Learning about Monetary Policy Rules," *Journal of Monetary Economics*.
- Woodford, M. (2003), *Interest and Prices*, ch. 4.
- Clarida, R., J. Galí and M. Gertler (2000), "Monetary Policy Rules and Macroeconomic Stability: Evidence and Some Theory," *Quarterly Journal of Economics*.
- Lubik, T. and F. Schorfheide (2004), "Testing for Indeterminacy: An Application to U.S. Monetary Policy," *American Economic Review*.
