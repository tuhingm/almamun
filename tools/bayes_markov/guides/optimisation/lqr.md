title: Linear-quadratic regulator: optimal interest-rate feedback
short: Linear-quadratic regulator
when: The best feedback rule for a linear model
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_lqr
lead: The best feedback rule for a linear model. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** What is the best possible way to set the rate from everything we observe today?

**Why we optimise.** A two-coefficient rule ignores part of the information. When the economy is linear and the loss quadratic, the regulator gives the best feedback from all the state variables, and is the benchmark for judging simple rules.

## The question and the model

The central bank wants the best possible feedback from the state of the economy to the interest rate.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The Riccati equation gives the best linear rule in the state of the economy.

<div class="read" markdown="1">
**What you will learn**

1. write a model in state-space form
2. solve the Riccati equation
3. compare the optimal rule with an optimised simple rule
</div>

## The method

The value function is quadratic, \(s'Ps\). Iterate the Riccati equation
\[
P=R_s+\beta A'PA-\beta^2A'PB\,(R_i+\beta B'PB)^{-1}B'PA,
\]
then \(i_t=-Fs_t\) with \(F=\beta(R_i+\beta B'PB)^{-1}B'PA\). The same rule is optimal with or without shocks (certainty equivalence).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

State \(s_t=(\pi_t,y_t)'\) follows \(s_{t+1}=As_t+Bi_t+\varepsilon_{t+1}\), a small two-equation model:
\[
A=\begin{pmatrix}0.9&0.15\\0.2&0.7\end{pmatrix},\quad B=\begin{pmatrix}0\\-0.2\end{pmatrix}.
\]
The period loss is \(\pi^2+0.5y^2+0.1i^2\), discounted at 0.99.

```python
import numpy as np
A = np.array([[0.9, 0.15], [0.2, 0.7]]); B = np.array([[0.0], [-0.2]])
def lqr(beta=0.99, lam=0.5, mu=0.1):
    Rs = np.diag([1.0, lam]); P = Rs.copy()
    for it in range(10000):
        F = beta*np.linalg.solve(mu + beta*B.T @ P @ B, B.T @ P @ A)
        Pn = Rs + beta*A.T @ P @ A - beta*A.T @ P @ B @ F
        if np.max(np.abs(Pn - P)) < 1e-10: break
        P = Pn
    return F, P, it
F, P, it = lqr()
print(f"rule: i = {-F[0,0]:.3f} * inflation + {-F[0,1]:.3f} * output gap  ({it} iterations)")
print("closed-loop eigenvalue moduli", np.abs(np.linalg.eigvals(A - B @ F)).round(3))
```

**What the small example says for policy.** The Riccati solution is the benchmark: no other linear rule in these states does better. It differs a little from the rule of the Newton guide because it discounts the future; with a discount factor of 1 the two coincide (Exercise 1).

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_lqr.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_lqr", open("opt_lqr.csv").read(), oes_spec)
assert "error" not in res_oes, res_oes.get("error")
def show(step, limit=14):
    for t in res_oes["tables"]:
        if t["title"].startswith(f"Step {step},"):
            print(t["title"].split(": ", 1)[1])
            out = pd.DataFrame(t["rows"], columns=t["columns"])
            print(out.head(limit).to_string(index=False))
            if t.get("note"): print("Note:", t["note"])
            print()
show(1); show(2)
for note in res_oes["notes"]: print("Note:", note)
```

## The answer

```python
import textwrap
for label, text in res_oes["explain"][2:]:
    print(textwrap.fill(f"{label}: {text}", 100))
```

## The solution

```python
show(3)
def draw(ch):
    fig, ax = plt.subplots()
    xv = ch["x"]
    for n_, sr in enumerate(ch["series"]):
        yv = [float("nan") if v is None else v for v in sr["y"]]
        if ch["kind"] == "bar":
            ax.bar([i + 0.38 * n_ for i in range(len(xv))], yv, 0.38, label=sr["name"]); ax.set_xticks([i + 0.19 for i in range(len(xv))], xv)
        else:
            ax.plot(xv, yv, label=sr["name"])
    ax.set_title(ch["title"]); ax.set_xlabel(ch["xlabel"]); ax.set_ylabel(ch["ylabel"]); ax.legend()
draw(res_oes["charts"][0])
```


## Is it really the optimum?

A solver can stop at a point that is not the best one. These checks test the optimality conditions and the constraints.

```python
show(4)
```

## Robustness

The answer is solved again under other assumptions. A recommendation that changes a lot here should be stated with that range.

```python
show(5)
```

## Write the paper

The code below writes a first draft of the results paragraph from the numbers above. Edit it in your own words.

```python
values = [row[1] for row in res_oes["tables"][-1]["rows"] if row[1] is not None]
found = "; ".join(f"{s['label'].lower()} = {s['value']}" for s in res_oes["summary"])
import textwrap
print(textwrap.fill(f"We solve the problem (linear-quadratic regulator: optimal interest-rate feedback) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The rule is optimal only for this linear model and this quadratic loss.

## Exercises and solutions

The exercises use the small example above.

1. Set the discount factor to 1 and compare with the rule from Newton's method.
2. What does a very large interest rate penalty (\(\mu=10\)) do?

Try them before reading the code.

```python
F1, _, _ = lqr(beta=1.0); print("beta=1:", (-F1[0]).round(3))
F2, _, _ = lqr(mu=10); print("mu=10:", (-F2[0]).round(3), "moduli", np.abs(np.linalg.eigvals(A - B @ F2)).round(3))
```

**Reading.** Ljungqvist, L. and Sargent, T. J. *Recursive Macroeconomic Theory*.
