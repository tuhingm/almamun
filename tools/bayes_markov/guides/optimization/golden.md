title: Line search: golden-section choice of one policy coefficient
short: Line search
when: One number to choose
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_golden
lead: One number to choose. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** Only one coefficient of the rule is open: how strongly to react to inflation. What value is best?

**Why we optimize.** A central bank that reacts too little lets inflation drift; one that reacts too much makes output and interest rates swing. The right strength of reaction cannot be read from a regression, because the regression describes what the bank did, not what it should do. With one unknown, golden-section search narrows the interval that holds the best value, using only the loss itself and no derivatives.

## The question and the model

A city wants to set a congestion charge. Too low and roads stay jammed; too high and useful trips are lost.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The response to the gap is held fixed and the response to inflation is found by grid and golden-section search.

<div class="read" markdown="1">
**What you will learn**

1. use a grid and golden-section search
2. know the difference between them
3. choose a congestion charge
</div>

## The method

A grid evaluates many points. Golden-section search keeps a bracket around the peak and shrinks it by the same factor each step, so it needs far fewer evaluations when there is a single peak.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

With charge \(t\), trips are \(q=100-4t\). Each trip is worth \(25-0.25q\) at the margin, costs \(5\) in private cost, and total delay cost is \(0.0015q^3\). Welfare is \(25q-0.125q^2-5q-0.0015q^3\).

```python
import numpy as np
def welfare(t):
    q = 100 - 4*t; return 25*q - 0.125*q**2 - 5*q - 0.0015*q**3
def golden(f, lo, hi, tol=1e-6):
    r = (5**0.5 - 1)/2; n = 0
    while hi - lo > tol:
        x1, x2 = hi - r*(hi-lo), lo + r*(hi-lo); n += 2
        if f(x1) < f(x2): lo = x1
        else: hi = x2
    return (lo+hi)/2, n
grid = np.linspace(0, 25, 251)
print(f"grid: charge {grid[np.argmax(welfare(grid))]:.1f} with {len(grid)} evaluations")
t, n = golden(welfare, 0, 25)
print(f"golden section: charge {t:.4f} with {n} evaluations, trips {100-4*t:.1f}, welfare {welfare(t):.1f}")
```

**What the small example says for policy.** Before rounding the charge to a number that is easy to explain, check what rounding costs. Exercise 1 shows that rounding down to 10 gives up a noticeable share of welfare.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_golden.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_golden", open("opt_golden.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (line search: golden-section choice of one policy coefficient) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** Only one coefficient is optimized.

## Exercises and solutions

The exercises use the small example above.

1. How much welfare is lost by rounding the charge to 10?
2. Delay costs double (0.003). Find the new charge.

Try them before reading the code.

```python
print(f"loss from rounding: {welfare(t) - welfare(10):.2f}")
w2 = lambda t: 25*(100-4*t) - 0.125*(100-4*t)**2 - 5*(100-4*t) - 0.003*(100-4*t)**3
print(f"new charge {golden(w2, 0, 25)[0]:.3f}")
```

**Reading.** Nocedal, J. and Wright, S. J. *Numerical Optimization*.
