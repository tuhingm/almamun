title: Duality and shadow prices: which limit to relax
short: Duality
when: Decide which limit is worth relaxing
data: An illustrative disaster-relief table (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_dual
lead: Decide which limit is worth relaxing. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** We can raise one limit. Should it be money or storage space, and what is it worth?

**Why we optimize.** Every constrained problem has a partner, the dual, whose solution is a price for each limit. These shadow prices say which limit holds the programme back and the most you should pay to relax it.

## The question and the model

The relief agency in our disaster-relief example can rent more trucks or raise more money. Which is worth more?

In OES the same table gives the shadow price of each resource, checked by solving the problem again with one more unit.

<div class="read" markdown="1">
**What you will learn**

1. write the dual of a linear programme
2. interpret shadow prices
3. decide which limit to relax first
</div>

## The method

Strong duality: the primal and dual optimal values are equal. Each dual variable is the gain from one more unit of that resource, valid while the same constraints stay binding.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

The dual problem chooses a price \(p_1\) for money and \(p_2\) for space:
\[
\min\ 12000p_1+400p_2\quad\text{s.t.}\quad 20p_1+p_2\ge3,\ \ 50p_1+p_2\ge5,\ \ p_1,p_2\ge0 .
\]
The medical minimum is slack, so it has price zero and is left out.

```python
from scipy.optimize import linprog
d = linprog([12000, 400], A_ub=[[-20, -1], [-50, -1]], b_ub=[-3, -5], method="highs")
print(f"price of money {d.x[0]:.4f} people per unit, price of space {d.x[1]:.4f} people per unit")
print(f"dual value {d.fun:.0f}")
```

**What the small example says for policy.** If a unit of space costs less than its shadow price (converted to money), rent it. The shadow price of space divided by that of money is the most you should pay for one unit of space.

## Load the data

An illustrative disaster-relief table (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_dual.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'name': 'item', 'benefit': 'people_helped', 'resources': ['money', 'space'], 'limits': '12000, 400', 'minimum': 'minimum'}
res_oes = oes.run("opt_dual", open("opt_dual.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (duality and shadow prices: which limit to relax) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The example numbers are made up. A shadow price holds only while the same limits bind.

## Exercises and solutions

The exercises use the small example above.

1. What is the most the agency should pay for one extra unit of space?
2. Predict the gain from 1,000 extra money, then check by solving the primal.

Try them before reading the code.

```python
print(f"at most {d.x[1]/d.x[0]:.1f} money units per unit of space")
v = lambda money: -linprog([-3,-5], A_ub=[[20,50],[1,1]], b_ub=[money,400], bounds=[(0,None),(100,None)], method="highs").fun
print(f"predicted {1000*d.x[0]:.1f}, solved {v(13000)-v(12000):.1f}")
```

**Reading.** Bertsimas, D. and Tsitsiklis, J. N. *Introduction to Linear Optimization*.
