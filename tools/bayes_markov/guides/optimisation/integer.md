title: Integer programming: choosing public projects
short: Integer programming
when: Yes-or-no choices under a budget
data: An illustrative list of city projects (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_integer
lead: Yes-or-no choices under a budget. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** Which projects should the city build with a fixed budget? A project is built fully or not at all.

**Why we optimise.** The common shortcut ranks projects by benefit per unit of cost and buys down the list. It can leave money unused that no remaining project fits. Integer programming compares whole combinations and finds the best set.

## The question and the model

A city has 100 million and six projects. A bridge cannot be half built. Which projects should it fund?

In OES you upload a list of projects with a benefit and a cost each, and set the budget.

<div class="read" markdown="1">
**What you will learn**

1. model yes-or-no decisions
2. solve a binary programme
3. see why ranking by benefit-cost ratio can fail
</div>

## The method

Branch and bound searches the yes/no combinations efficiently. SciPy's `milp` implements it.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Let \(x_j\in\{0,1\}\). Maximise \(\sum b_jx_j\) subject to \(\sum c_jx_j\le100\).

```python
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
names = ["bridge", "school", "clinic", "buses", "park", "drains"]
cost = np.array([55, 40, 35, 25, 15, 30]); ben = np.array([99, 68, 63, 40, 21, 48])
def choose(budget=100, extra=()):
    cons = [LinearConstraint(cost, -np.inf, budget), *extra]
    r = milp(-ben, constraints=cons, integrality=np.ones(6), bounds=Bounds(0, 1))
    x = r.x.round().astype(int)
    return [n for n, v in zip(names, x) if v], int(ben @ x), int(cost @ x)
print("optimal:", choose())
spent, picked = 0, []
for j in np.argsort(-ben/cost):
    if spent + cost[j] <= 100: picked.append(names[j]); spent += cost[j]
print("ratio ranking:", picked, int(sum(ben[names.index(n)] for n in picked)), spent)
```

**What the small example says for policy.** Ranking by ratio is quick but can leave money unused. The integer programme looks at combinations. Political rules such as 'at least one health project' are simply extra constraints.

## Load the data

An illustrative list of city projects (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_integer.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'name': 'project', 'benefit': 'benefit', 'cost': 'cost', 'budget': 100}
res_oes = oes.run("opt_integer", open("opt_integer.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (integer programming: choosing public projects) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The example numbers are made up, and benefits are assumed to add up across projects.

## Exercises and solutions

The exercises use the small example above.

1. The budget rises to 120.
2. The clinic and the school cannot both be funded (same site), budget 100.

Try them before reading the code.

```python
print(choose(120))
print(choose(100, extra=[LinearConstraint([0,1,1,0,0,0], -np.inf, 1)]))
```

**Reading.** Wolsey, L. A. *Integer Programming*.
