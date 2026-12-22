title: Lagrange multipliers: allocating a public investment budget
short: Lagrange method
when: A fixed budget must be split between uses
data: US state public and private capital, employment and output, 1970–1986 (Munnell)
tools: Python · numpy · scipy · OES engine
oes: opt_lagrange
lead: A fixed budget must be split between uses. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** The investment budget is fixed. How much should each type of public capital get?

**Why we optimize.** Giving more to one type means giving less to another. The Lagrange method finds the split where one more unit of money raises output by the same proportion everywhere. If it did not, moving money would raise output.

## The question and the model

A government has 100 billion to divide between health and education. Each gives diminishing returns. How should it split the money?

In OES a Cobb-Douglas production function \(\ln y=\alpha+\sum_j\beta_j\ln k_j+\gamma'\ln z+e\) is estimated, and a capital budget is allocated to maximize predicted output. The Lagrange conditions give shares proportional to the elasticities.

<div class="read" markdown="1">
**What you will learn**

1. set up a Lagrangian
2. interpret the multiplier
3. allocate a fixed budget
</div>

## The method

Form \(\mathcal L=60\ln h+40\ln e+\mu\,(100-h-e)\). The conditions \(60/h=\mu\), \(40/e=\mu\) and \(h+e=100\) say that the last unit of money must do equal good in both uses.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Social benefit is \(B=60\ln h+40\ln e\) with \(h+e=100\).

```python
import numpy as np
from scipy.optimize import minimize
def solve(budget, a=60, b=40):
    r = minimize(lambda v: -(a*np.log(v[0]) + b*np.log(v[1])), [budget/2, budget/2], method="SLSQP",
                 bounds=[(1e-6, None)]*2, constraints={"type": "eq", "fun": lambda v: budget - v.sum()}, options={"ftol": 1e-12})
    return r.x, -r.fun
x, B = solve(100)
print(f"health {x[0]:.2f}, education {x[1]:.2f}, multiplier {60/x[0]:.3f}")
print(f"gain from one extra billion: {solve(101)[1] - B:.3f}")
```

**What the small example says for policy.** The multiplier is the value of one more billion. Compare it with the cost of raising that billion: if the value is higher, a larger budget is worth it.

## Load the data

US state public and private capital, employment and output, 1970–1986 (Munnell). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_lagrange.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'y': 'gsp', 'public': ['hwy', 'water', 'util'], 'controls': ['pc', 'emp'], 'unit': 'state'}
res_oes = oes.run("opt_lagrange", open("opt_lagrange.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (lagrange multipliers: allocating a public investment budget) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The elasticities are associations. Public capital and output affect each other, and fixed effects change the answer a great deal (see the robustness step).

## Exercises and solutions

The exercises use the small example above.

1. The budget rises to 120. Find the new split and multiplier.
2. The health weight rises to 70 (education stays 40), budget 100. What is the new split?

Try them before reading the code.

```python
x, _ = solve(120); print(f"health {x[0]:.2f}, education {x[1]:.2f}, multiplier {60/x[0]:.3f}")
x, _ = solve(100, a=70); print(f"health {x[0]:.2f}, education {x[1]:.2f}")
```

**Reading.** Simon, C. P. and Blume, L. *Mathematics for Economists*.
