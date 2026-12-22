title: Second-order conditions and convexity of the policy problem
short: Second-order conditions
when: You need to know whether a solution is really a minimum
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_soc
lead: You need to know whether a solution is really a minimum. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** We found a rule where the slope of the loss is zero. Is it really the best rule?

**Why we optimize.** A zero slope also occurs at a worst point or a saddle. The second-order condition checks that the loss curves upwards, so that moving away in any direction makes things worse. Do this before you recommend any optimum.

## The question and the model

A finance ministry chooses a consumption tax and a fuel tax. A solver reports a point where both derivatives are zero. Is it really the best policy?

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The model optimizes the rule from several starting points and checks the Hessian over a grid.

<div class="read" markdown="1">
**What you will learn**

1. distinguish a maximum, a minimum and a saddle point
2. use the Hessian matrix
3. know when a local optimum is also global
</div>

## The method

Set the gradient to zero, then look at the Hessian \(H\). If all eigenvalues of \(H\) are negative, the point is a maximum; all positive, a minimum; mixed signs, a saddle. If \(H\) is negative definite everywhere, \(W\) is strictly concave and the maximum is global.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Welfare from the two tax rates \(t_1,t_2\) (in units of 10 percentage points) is
\[
W(t_1,t_2)=4t_1+3t_2-t_1^2-t_2^2-0.8\,t_1t_2 .
\]

```python
import numpy as np
H = np.array([[-2, -0.8], [-0.8, -2]])
g0 = np.array([4, 3])
t = np.linalg.solve(H, -g0)
W = lambda t: g0 @ t + 0.5 * t @ H @ t
print("stationary point", t.round(3), " welfare", round(W(t), 3))
print("Hessian eigenvalues", np.linalg.eigvalsh(H).round(3))
```

**What the small example says for policy.** Both eigenvalues are negative, so this is the single best tax pair. When welfare is not concave, a solver can stop at a saddle or a local peak, so start it from several places.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_soc.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_soc", open("opt_soc.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (second-order conditions and convexity of the policy problem) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** Convexity is checked on a grid around the solution, not everywhere.

## Exercises and solutions

The exercises use the small example above.

1. Replace the cross term by \(-3t_1t_2\). Classify the stationary point.
2. For which values of \(c\) in \(-c\,t_1t_2\), with \(c\ge 0\), is welfare strictly concave?

Try them before reading the code.

```python
H2 = np.array([[-2, -3], [-3, -2]])
t2 = np.linalg.solve(H2, -g0)
print("point", t2.round(3), "eigenvalues", np.linalg.eigvalsh(H2).round(3), "-> saddle")
print("concave when c < 2, because the eigenvalues are -2-c and -2+c")
```

**Reading.** Simon, C. P. and Blume, L. *Mathematics for Economists*.
