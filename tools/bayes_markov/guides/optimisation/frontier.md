title: Multi-objective optimisation: the inflation-output frontier
short: Multi-objective
when: Show a trade-off instead of one answer
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_frontier
lead: Show a trade-off instead of one answer. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** How much output stability must we give up to get more stable inflation?

**Why we optimise.** There is no single best rule when people weigh the goals differently. Solving for many weights gives the frontier: every rule on it is efficient, and the choice between them is a political one.

## The question and the model

Committee members disagree about how much output stability matters. Instead of picking one weight, show them the whole trade-off.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The rule is optimised for several values of \(\lambda\), which traces the frontier between inflation and output variance.

<div class="read" markdown="1">
**What you will learn**

1. define Pareto-efficient policy
2. trace a frontier by changing weights
3. present trade-offs to decision makers
</div>

## The method

Holding the small interest rate penalty aside, a policy is efficient if no other policy lowers inflation variance without raising output variance. Minimising the weighted sum for many weights traces the efficient frontier (the Taylor curve).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

We use a small two-equation model with known coefficients. Each weight \(\lambda\) on output variance gives one optimal rule.

```python
import numpy as np
from scipy.linalg import solve_discrete_lyapunov
from scipy.optimize import minimize
def variances(f):
    A = np.array([[0.9, 0.15], [-0.2*(f[0]-1), 0.7 - 0.2*f[1]]])
    if max(abs(np.linalg.eigvals(A))) >= 0.999: return np.array([1e6, 1e6, 1e6])
    S = solve_discrete_lyapunov(A, np.diag([0.25, 0.49]))
    return np.array([S[0,0], S[1,1], np.array(f) @ S @ np.array(f)])
def best(lam):
    r = minimize(lambda f: variances(f) @ [1, lam, 0.1], [1.5, 0.5], method="BFGS")
    return r.x, variances(r.x)
print("lambda  phi_pi  phi_y  var(infl)  var(output)")
for lam in (0.1, 0.5, 1, 2, 5):
    f, v = best(lam)
    print(f"{lam:6.1f} {f[0]:7.3f} {f[1]:6.3f} {v[0]:9.3f} {v[1]:11.3f}")
```

**What the small example says for policy.** Moving along the frontier, lower output variance is bought with higher inflation variance. A current rule that lies above the frontier can be improved for every member, whatever their weight.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_frontier.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_frontier", open("opt_frontier.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (multi-objective optimisation: the inflation-output frontier) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The frontier depends on the estimated model.

## Exercises and solutions

The exercises use the small example above.

1. Is the rule \((1.5,0.5)\) on the frontier? Find a weight whose rule beats it on both variances, if one exists.
2. Why can a weighted sum miss points on a non-convex frontier?

Try them before reading the code.

```python
cur = variances([1.5, 0.5])
print(f"current rule: var(infl) {cur[0]:.3f}, var(output) {cur[1]:.3f}")
better = [l for l in np.linspace(0.05, 5, 100) if np.all(best(l)[1][:2] < cur[:2])]
print(f"weights that beat it on both: {len(better)} of 100 tried, from {min(better):.2f} to {max(better):.2f}" if better else "none")
print("a weighted sum only finds points touched by a straight line; use an output-variance cap instead")
```

**Reading.** Miettinen, K. *Nonlinear Multiobjective Optimization*.
