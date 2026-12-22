title: Envelope theorem: how the best loss changes with preferences
short: Envelope theorem
when: How the best outcome changes with a preference or parameter
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_envelope
lead: How the best outcome changes with a preference or parameter. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** Policymakers disagree on how much output matters. How much does that change the best attainable loss?

**Why we optimise.** Solving again for every opinion is slow. The envelope theorem says the best loss changes by the variance of the output gap for each unit of extra weight, without solving again. It tells you how sensitive a recommendation is to a value judgement.

## The question and the model

A regulator sets the amount of electricity from coal. The estimate of pollution damage is revised upward. How much welfare is lost, and how should output change?

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The model reports how the smallest attainable loss moves with \(\lambda\) and checks that its slope equals \(\operatorname{Var}(x)\).

<div class="read" markdown="1">
**What you will learn**

1. find how the best achievable outcome changes with a parameter
2. use the envelope theorem
3. predict the response of the optimal choice
</div>

## The method

The value function is \(V(d)=\max_q W(q;d)\). The envelope theorem says \(V'(d)=\partial W/\partial d\) at the optimum, here \(-q^*(d)\). The indirect effect through \(q^*\) vanishes because \(\partial W/\partial q=0\).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Welfare is \(W(q;d)=10q-\tfrac12 q^2-2q-d\,q\): benefit, private cost and pollution damage \(d\) per unit.

```python
from scipy.optimize import minimize_scalar
def solve(d):
    r = minimize_scalar(lambda q: -(10*q - 0.5*q**2 - 2*q - d*q)); return r.x, -r.fun
q, V = solve(3)
print(f"d=3: output {q:.3f}, welfare {V:.3f}")
print(f"numerical dV/dd {(solve(3.001)[1]-solve(2.999)[1])/0.002:.3f}, envelope theorem {-q:.3f}")
```

**What the small example says for policy.** To value a small change in the damage estimate you do not need to re-optimise: multiply the change by current output. For large changes, solve the problem again. A tax equal to \(d\) per unit makes private producers choose the same output.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_envelope.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_envelope", open("opt_envelope.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (envelope theorem: how the best loss changes with preferences) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The envelope result is a local approximation.

## Exercises and solutions

The exercises use the small example above.

1. Damage rises from 3 to 4. Compare the envelope approximation with the exact welfare change.
2. At what damage level should output be zero?

Try them before reading the code.

```python
exact = solve(4)[1] - V
print(f"approximation {-q*1:.3f}, exact {exact:.3f}")
print("output is zero when d >= 8, because q* = 8 - d")
```

**Reading.** Chiang, A. C. and Wainwright, K. *Fundamental Methods of Mathematical Economics*.
