title: Optimal control: the best disinflation path (maximum principle)
short: Optimal control
when: A best path over a finite horizon
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_control
lead: A best path over a finite horizon. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** Inflation starts high. What path should the interest rate follow to bring it down?

**Why we optimize.** A good first move depends on what will be done later. Optimal control chooses the whole path at once, so early tightening is balanced against the output lost along the way.

## The question and the model

A government wants to bring debt down over 10 years. Fast consolidation hurts the economy; slow consolidation leaves debt high.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. Starting from high inflation, the whole interest rate path is chosen at once and checked against the maximum principle.

<div class="read" markdown="1">
**What you will learn**

1. write a Hamiltonian
2. derive the state and costate equations
3. solve the two-point boundary problem
</div>

## The method

The current-value Hamiltonian is \(H=\tfrac12(0.01x^2+u^2)+p(0.02x-u)\). Then \(u=p\), \(\dot x=0.02x-p\), \(\dot p=(0.03-0.02)p-0.01x\), with \(p(10)=0.2x(10)\).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Let \(x\) be debt above target (percentage points of GDP) and \(u\) the consolidation per year. \(\dot x=0.02x-u\), \(x(0)=30\). Minimize
\[
\int_0^{10}e^{-0.03t}\,\tfrac12\left(0.01x^2+u^2\right)dt+\tfrac12\,0.2\,e^{-0.3}x(10)^2 .
\]

```python
import numpy as np
from scipy.integrate import solve_bvp
def solve(cost_x=0.01, final=0.2, x0=30.0):
    f = lambda t, z: np.vstack([0.02*z[0] - z[1], 0.01*z[1] - cost_x*z[0]])
    bc = lambda za, zb: np.array([za[0] - x0, zb[1] - final*zb[0]])
    t = np.linspace(0, 10, 50)
    s = solve_bvp(f, bc, t, np.zeros((2, t.size)), tol=1e-8)
    assert s.success
    return s.sol
sol = solve()
for t in (0, 2.5, 5, 10):
    x, u = sol(t)
    print(f"year {t:4}: excess debt {x:6.2f}, consolidation {u:5.2f}")
```

**What the small example says for policy.** The costate is the marginal cost of one more point of debt, and consolidation equals it. The path starts strong and eases as debt falls.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_control.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual', 'mu': 0.5}
res_oes = oes.run("opt_control", open("opt_control.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (optimal control: the best disinflation path (maximum principle)) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The path assumes no further shocks.

## Exercises and solutions

The exercises use the small example above.

1. Raise the terminal weight to 1.
2. Raise the running debt cost to 0.05.

Try them before reading the code.

```python
for label, kw in (("final=1", dict(final=1.0)), ("cost_x=0.05", dict(cost_x=0.05))):
    s = solve(**kw); print(f"{label}: first-year consolidation {s(0)[1]:.2f}, debt at year 10 {s(10)[0]:.2f}")
```

**Reading.** Kamien, M. I. and Schwartz, N. L. *Dynamic Optimization*.
