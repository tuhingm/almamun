title: Penalty and interior-point methods: spending under a debt ceiling
short: Penalty and barrier
when: A constraint that must hold along a path
data: An illustrative ten-year spending plan (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_barrier
lead: A constraint that must hold along a path. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** The government wants to spend early, but debt must never pass a ceiling. What is the best spending plan?

**Why we optimize.** The limit applies in every year, and spending today adds to debt in all later years. A barrier method adds a cost that grows steeply near the ceiling, solves the smooth problem, then shrinks that cost. The answer approaches the true optimum from inside the limit.

## The question and the model

A government wants to front-load spending over five years, but debt must not pass 60% of GDP.

In OES you upload one row per year with the value weight of spending and expected revenue, and set the starting debt and ceiling.

<div class="read" markdown="1">
**What you will learn**

1. replace a constraint by a penalty or a barrier
2. see how solutions approach the true optimum
3. plan spending under a debt limit
</div>

## The method

A barrier method maximizes \(\text{benefit}+\tau\sum\ln(60-d_t)\) from inside the feasible set and lets \(\tau\to0\). A penalty method subtracts \(\rho\sum\max(0,d_t-60)^2\) and lets \(\rho\to\infty\), approaching from outside.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Spending \(g_t\) (per cent of GDP) gives benefit \(\sum 0.95^{t}w_t\ln g_t\) with \(w=(30,28,24,20,20)\). Debt is \(d_{t+1}=1.02d_t+g_t-20\), where 20 is revenue, \(d_0=55\), and \(d_t\le60\).

```python
import numpy as np
from scipy.optimize import minimize
w = np.array([30, 28, 24, 20, 20]) * 0.95**np.arange(5)
def debt(g, d0=55):
    d = [d0]
    for x in g: d.append(1.02*d[-1] + x - 20)
    return np.array(d[1:])
def barrier(tau, start, cap=60):
    def f(g):
        s = cap - debt(g)
        if np.any(s <= 0) or np.any(g <= 0): return 1e10
        return -(w @ np.log(g) + tau*np.sum(np.log(s)))
    return minimize(f, start, method="Nelder-Mead", options={"xatol": 1e-8, "fatol": 1e-10, "maxiter": 40000, "maxfev": 40000}).x
g = np.full(5, 18.0)
for tau in (10, 1, 0.1, 0.01, 0.001):
    g = barrier(tau, g)
    print(f"tau={tau:<6} spending {g.round(2)}  peak debt {debt(g).max():.3f}")
exact = minimize(lambda g: -w @ np.log(g), np.full(5, 18.0), method="SLSQP", bounds=[(1, 40)]*5,
                 constraints={"type": "ineq", "fun": lambda g: 60 - debt(g)}, options={"ftol": 1e-12}).x
print("constrained solver:", exact.round(2))
```

**What the small example says for policy.** The barrier solution stays strictly under the ceiling, which suits limits that must never be broken. The penalty form suits soft targets. Compare the plan with and without the ceiling to show what the rule costs.

## Load the data

An illustrative ten-year spending plan (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_barrier.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'weight': 'weight', 'revenue': 'revenue', 'time': 'year'}
res_oes = oes.run("opt_barrier", open("opt_barrier.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (penalty and interior-point methods: spending under a debt ceiling) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The example numbers are made up, and revenue does not respond to spending.

## Exercises and solutions

The exercises use the small example above.

1. Solve with a ceiling of 65.
2. Use the penalty method with \(\rho=1,10,1000\) and report peak debt.

Try them before reading the code.

```python
e2 = minimize(lambda g: -w @ np.log(g), np.full(5, 18.0), method="SLSQP", bounds=[(1, 40)]*5,
              constraints={"type": "ineq", "fun": lambda g: 65 - debt(g)}, options={"ftol": 1e-12}).x
print("ceiling 65:", e2.round(2))
for rho in (1, 10, 1000):
    r = minimize(lambda g: -w @ np.log(np.maximum(g, 1e-6)) + rho*np.sum(np.maximum(0, debt(g)-60)**2), np.full(5, 18.0), method="BFGS")
    print(f"rho={rho}: peak debt {debt(r.x).max():.3f}")
```

**Reading.** Boyd, S. and Vandenberghe, L. *Convex Optimization*.
