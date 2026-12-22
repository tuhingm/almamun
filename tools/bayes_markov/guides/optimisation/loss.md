title: Unconstrained optimisation: the central bank's loss function
short: Loss function
when: One policy instrument and a loss to minimise
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_loss
lead: One policy instrument and a loss to minimise. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** Inflation is away from target today. By how much should the policy rate change?

**Why we optimise.** Every rate change has a benefit (inflation closer to target) and a cost (output and rate movements). Optimisation finds the change where the last bit of benefit equals the last bit of cost. The loss is smooth and has no limits, so setting its slope to zero solves it exactly.

## The question and the model

Inflation is 5% and the target is 2%. The central bank can raise its policy rate. A higher rate lowers inflation but also lowers output. How far should it go?

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. This model picks a single sustained rate change that brings inflation and the gap closest to target after a chosen horizon.

<div class="read" markdown="1">
**What you will learn**

1. turn a policy goal into an objective function
2. solve a one-instrument problem with the first-order condition
3. check the answer numerically
</div>

## The method

At an interior minimum the derivative is zero:
\[
L'(x)=-1.6\,(3-0.8x)-\lambda\,(1-0.5x)=0\quad\Rightarrow\quad x^*=\frac{4.8+\lambda}{1.28+0.5\lambda}.
\]

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Let \(x\) be the rate increase in percentage points. Inflation is \(\pi(x)=5-0.8x\) and the output gap is \(y(x)=1-0.5x\). The loss is
\[
L(x)=(\pi(x)-2)^2+\lambda\,y(x)^2,
\]
where \(\lambda\) is the weight on output.

```python
from scipy.optimize import minimize_scalar
def loss(x, lam=1.0):
    return (5 - 0.8*x - 2)**2 + lam*(1 - 0.5*x)**2
res = minimize_scalar(loss)
x = res.x
print(f"rate increase {x:.3f}, formula {(4.8+1)/(1.28+0.5):.3f}")
print(f"inflation {5-0.8*x:.3f}, output gap {1-0.5*x:.3f}, loss {res.fun:.3f}")
```

**What the small example says for policy.** The bank does not push inflation all the way to 2%, because the last steps cost too much output. A larger weight on output means a smaller rate increase. Reporting the answer for several weights shows the committee what its preferences imply.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_loss.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_loss", open("opt_loss.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (unconstrained optimisation: the central bank's loss function) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** It takes the latest observation as the start and ignores future shocks.

## Exercises and solutions

The exercises use the small example above.

1. Solve for \(\lambda=0\). What happens to inflation and why?
2. Solve for \(\lambda=4\) and compare with the example.
3. Add a cost of changing the rate, \(0.2x^2\), with \(\lambda=1\).

Try them before reading the code.

```python
for lam in (0, 4):
    r = minimize_scalar(loss, args=(lam,))
    print(f"lambda={lam}: x={r.x:.3f}, inflation={5-0.8*r.x:.3f}, output gap={1-0.5*r.x:.3f}")
r = minimize_scalar(lambda x: loss(x) + 0.2*x**2)
print(f"with rate-change cost: x={r.x:.3f}")
```

**Reading.** Chiang, A. C. and Wainwright, K. *Fundamental Methods of Mathematical Economics*.
