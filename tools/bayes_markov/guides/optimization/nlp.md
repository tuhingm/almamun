title: Nonlinear programming: energy policy with a cap on fuel
short: Nonlinear programming
when: A cost-minimizing choice with a cap
data: Costs and input prices of US electric utilities, 1970 (Christensen and Greene)
tools: Python · numpy · scipy · OES engine
oes: opt_nlp
lead: A cost-minimizing choice with a cap. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** Fuel use must fall by a set share while output is kept. What is the cheapest way, and what fuel tax would achieve it?

**Why we optimize.** Firms can replace fuel with labour and capital, but not one for one. The trade-off is curved, so linear methods give the wrong mix. Nonlinear programming finds the cheapest inputs, and its multiplier gives the tax that does the same job as the cap.

## The question and the model

A country must supply a given amount of electricity at least cost while keeping emissions under a cap. It can use coal or renewables.

In OES a Cobb-Douglas cost function is estimated from plant data. The implied technology is then used to find the cheapest inputs when fuel use must fall, and the fuel tax that would have the same effect.

<div class="read" markdown="1">
**What you will learn**

1. solve a problem with nonlinear constraints
2. find the implied carbon price
3. check feasibility
</div>

## The method

Sequential quadratic programming (SLSQP) solves a series of quadratic approximations. The carbon price is the fall in cost from relaxing the cap by one unit.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Output is \(E=(0.5c^{0.6}+0.5r^{0.6})^{1/0.6}=50\) (imperfect substitutes). Cost is \(2c+4r\); emissions are \(c\le \bar M\).

```python
import numpy as np
from scipy.optimize import minimize
E = lambda v: (0.5*v[0]**0.6 + 0.5*v[1]**0.6)**(1/0.6)
def solve(cap=None, price_r=4):
    r = minimize(lambda v: 2*v[0] + price_r*v[1], [50, 50], method="SLSQP", bounds=[(1e-6, cap), (1e-6, None)],
                 constraints={"type": "eq", "fun": lambda v: E(v) - 50}, options={"ftol": 1e-12, "maxiter": 500})
    assert r.success, r.message
    return r.x, r.fun
x0, c0 = solve(); x1, c1 = solve(cap=40)
print(f"no cap: coal {x0[0]:.2f}, renewables {x0[1]:.2f}, cost {c0:.2f}")
print(f"cap 40: coal {x1[0]:.2f}, renewables {x1[1]:.2f}, cost {c1:.2f}")
print(f"carbon price {solve(cap=39.5)[1] - solve(cap=40.5)[1]:.3f} per unit")
```

**What the small example says for policy.** The implied carbon price is the tax that would lead a cost-minimizing supplier to respect the cap on its own. It rises as the cap tightens.

## Load the data

Costs and input prices of US electric utilities, 1970 (Christensen and Greene). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_nlp.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'cost': 'cost', 'output': 'output', 'plabor': 'labor', 'pcapital': 'capital', 'pfuel': 'fuel'}
res_oes = oes.run("opt_nlp", open("opt_nlp.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (nonlinear programming: energy policy with a cap on fuel) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** A Cobb-Douglas technology fixes the elasticity of substitution at one, and fuel is only a stand-in for emissions.

## Exercises and solutions

The exercises use the small example above.

1. Tighten the cap to 25 and report the carbon price.
2. Renewables become cheaper (price 3). What happens to cost under the cap of 40?

Try them before reading the code.

```python
x, c = solve(cap=25); print(f"cap 25: renewables {x[1]:.2f}, cost {c:.2f}, carbon price {solve(cap=24.5)[1]-solve(cap=25.5)[1]:.3f}")
x, c = solve(cap=40, price_r=3); print(f"cheap renewables: coal {x[0]:.2f}, renewables {x[1]:.2f}, cost {c:.2f}")
```

**Reading.** Boyd, S. and Vandenberghe, L. *Convex Optimization*.
