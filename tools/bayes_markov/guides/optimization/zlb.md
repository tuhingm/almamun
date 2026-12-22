title: Kuhn-Tucker conditions: the lower bound on interest rates
short: Kuhn-Tucker
when: A policy limit may bind
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_zlb
lead: A policy limit may bind. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** A recession calls for a large rate cut, but the rate cannot fall below a floor. What should the bank do, and what does the floor cost?

**Why we optimize.** The ordinary rule 'slope equals zero' fails when the best choice is out of reach. Kuhn-Tucker conditions handle limits that may or may not bind, and the multiplier prices the limit: it shows how much loss one point of extra room would remove.

## The question and the model

In a deep recession a central bank would like a negative interest rate, but it cannot go much below zero.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. A fall in demand is added to the latest observation, and the rate may not go below a floor.

<div class="read" markdown="1">
**What you will learn**

1. write Kuhn–Tucker conditions
2. tell a binding constraint from a slack one
3. measure the cost of a policy limit
</div>

## The method

With multiplier \(\mu\ge0\) for \(i\ge0\): \(L'(i)-\mu=0\), \(i\ge0\), \(\mu\,i=0\). Either the bound is slack and \(\mu=0\), or it binds, \(i=0\) and \(\mu=L'(0)>0\).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

The output gap is \(y=-4-1.0\,(i-2)\), where 2% is the neutral rate and \(i\) is the policy rate. Inflation is \(\pi=2+0.5y\). Minimize \((\pi-2)^2+y^2\) subject to \(i\ge 0\).

```python
from scipy.optimize import minimize_scalar
def outcome(i, shock=-4):
    y = shock - (i - 2); return y, 2 + 0.5*y
def loss(i, shock=-4):
    y, p = outcome(i, shock); return (p-2)**2 + y**2
free = minimize_scalar(loss).x
i = max(free, 0)
y, p = outcome(i)
mu = (loss(i+1e-6) - loss(i-1e-6)) / 2e-6
print(f"unconstrained rate {free:.2f}")
print(f"constrained rate {i:.2f}, output gap {y:.2f}, inflation {p:.2f}, multiplier {mu:.3f}")
```

**What the small example says for policy.** A positive multiplier means the limit is costly. It measures how much the loss would fall if the floor were lowered a little, and makes the case for other tools such as fiscal spending.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_zlb.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual', 'shock': 12}
res_oes = oes.run("opt_zlb", open("opt_zlb.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (kuhn-tucker conditions: the lower bound on interest rates) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The shock is chosen by you; it is a scenario, not a forecast.

## Exercises and solutions

The exercises use the small example above.

1. Set the shock to \(-1\). Does the bound bind?
2. With the shock at \(-4\) and the rate at zero, how much fiscal stimulus \(g\) (added to \(y\), cost \(0.25g^2\)) is optimal?

Try them before reading the code.

```python
free = minimize_scalar(loss, args=(-1,)).x
print(f"shock -1: rate {free:.2f}, so the bound is slack")
L2 = lambda g: 1.25*(-4 + 2 + g)**2 + 0.25*g**2
g = minimize_scalar(L2).x
print(f"optimal stimulus {g:.3f}, output gap {-2+g:.3f}")
```

**Reading.** Simon, C. P. and Blume, L. *Mathematics for Economists*.
