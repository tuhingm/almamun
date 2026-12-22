title: Linear programming: allocating limited resources
short: Linear programming
when: Allocate limited resources across activities
data: An illustrative disaster-relief table (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_lp
lead: Allocate limited resources across activities. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** Money and storage space are limited. How many of each relief item should be bought to help the most people?

**Why we optimise.** Buying the item that helps most per unit uses up one resource while another sits idle. Linear programming weighs all the limits at once and finds the mix that no other feasible mix can beat.

## The question and the model

After a flood, an agency sends food kits and medical kits. It has limited money and truck space. How many of each should it send?

In OES you upload a table with one row per activity: the benefit per unit, the resources each unit uses and any minimum quantity. Give the limits in the same order as the resource columns.

<div class="read" markdown="1">
**What you will learn**

1. write a problem as a linear programme
2. solve it with a solver
3. read which constraints bind
</div>

## The method

A linear programme has a linear objective and linear constraints. The optimum lies at a corner of the feasible set. `linprog` minimises, so the objective is multiplied by \(-1\).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

A food kit helps 3 people, costs 20 and takes 1 unit of space. A medical kit helps 5 people, costs 50 and takes 1 unit. Money is 12,000 and space is 400. At least 100 medical kits are required.
\[
\max\ 3f+5m\quad\text{s.t.}\quad 20f+50m\le 12000,\ \ f+m\le 400,\ \ m\ge 100 .
\]

```python
from scipy.optimize import linprog
def relief(money=12000, space=400, minmed=100):
    return linprog([-3, -5], A_ub=[[20, 50], [1, 1]], b_ub=[money, space], bounds=[(0, None), (minmed, None)], method="highs")
r = relief()
f, m = r.x
print(f"food kits {f:.1f}, medical kits {m:.1f}, people helped {-r.fun:.0f}")
print(f"money left {12000-20*f-50*m:.0f}, space left {400-f-m:.0f}")
```

**What the small example says for policy.** Both money and space are fully used, so both limit the relief effort. The medical minimum does not bind here: the optimum already sends more.

## Load the data

An illustrative disaster-relief table (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_lp.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'name': 'item', 'benefit': 'people_helped', 'resources': ['money', 'space'], 'limits': '12000, 400', 'minimum': 'minimum'}
res_oes = oes.run("opt_lp", open("opt_lp.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (linear programming: allocating limited resources) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The example numbers are made up. Benefits are assumed constant per unit.

## Exercises and solutions

The exercises use the small example above.

1. Space rises to 500. What changes?
2. The minimum number of medical kits rises to 200. What is the cost in people helped?

Try them before reading the code.

```python
r2 = relief(space=500); print(f"space 500: food {r2.x[0]:.1f}, medical {r2.x[1]:.1f}, helped {-r2.fun:.0f}")
r3 = relief(minmed=200); print(f"minimum 200: food {r3.x[0]:.1f}, medical {r3.x[1]:.1f}, helped {-r3.fun:.0f}, lost {-r.fun+r3.fun:.0f}")
```

**Reading.** Bertsimas, D. and Tsitsiklis, J. N. *Introduction to Linear Optimization*.
