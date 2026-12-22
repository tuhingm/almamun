title: Quadratic programming: two instruments and two targets
short: Quadratic programming
when: Several instruments and several targets
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data), with government spending growth
tools: Python · numpy · scipy · OES engine
oes: opt_qp
lead: Several instruments and several targets. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** Inflation and output are both off target, and we have two instruments. How much should each one move?

**Why we optimize.** Each instrument affects both targets, so they cannot be set one at a time. A quadratic loss with a limit on spending gives one best mix, and shows when the limit stops you.

## The question and the model

A government wants higher output and lower inflation. It has two tools: the interest rate and public spending.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. Government spending growth is added to the demand equation as a second instrument. Both instruments work through demand, so they cannot steer inflation and the gap independently.

<div class="read" markdown="1">
**What you will learn**

1. combine several targets and instruments
2. solve a quadratic programme with bounds
3. see the role of the number of instruments
</div>

## The method

The objective is quadratic and the constraints linear, so the problem is convex and any local solution is global.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Changes from today are \(u=(\Delta i,\Delta g)\). Output gap \(y=-3-0.5\Delta i+1.0\Delta g\); inflation \(\pi=4-0.6\Delta i+0.3\Delta g\). Minimize \(y^2+(\pi-2)^2+0.1(\Delta i^2+\Delta g^2)\), with \(\Delta g\le 2\).

```python
import numpy as np
from scipy.optimize import minimize
A = np.array([[-0.5, 1.0], [-0.6, 0.3]]); base = np.array([-3.0, 2.0])   # gaps from target
def obj(u, w=0.1):
    e = base + A @ u; return e @ e + w * u @ u
def solve(w=0.1, gmax=2.0):
    r = minimize(obj, [0, 0], args=(w,), method="SLSQP", bounds=[(None, None), (None, gmax)], options={"ftol": 1e-12})
    return r.x, base + A @ r.x
u, e = solve()
print(f"rate change {u[0]:.3f}, spending change {u[1]:.3f}")
print(f"output gap {e[0]:.3f}, inflation {2+e[1]:.3f}")
```

**What the small example says for policy.** With two independent instruments and two targets both could be hit exactly (Tinbergen's rule) if instruments were free and unlimited. Instrument costs and bounds create the remaining gaps.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data), with government spending growth. In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_qp.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual', 'spending': 'spending_growth'}
res_oes = oes.run("opt_qp", open("opt_qp.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (quadratic programming: two instruments and two targets) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The effect of spending is hard to identify in a reduced-form equation.

## Exercises and solutions

The exercises use the small example above.

1. Remove instrument costs and the spending limit. Are both targets hit?
2. Tighten the spending limit to 1.

Try them before reading the code.

```python
u, e = solve(w=0, gmax=None); print("free:", u.round(3), "gaps", e.round(4))
u, e = solve(gmax=1.0); print("limit 1:", u.round(3), "gaps", e.round(3))
```

**Reading.** Boyd, S. and Vandenberghe, L. *Convex Optimization*.
