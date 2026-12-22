title: Nelder-Mead: policy with a floor on the interest rate (simulated loss)
short: Nelder-Mead
when: A simulated objective with kinks
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_nm
lead: A simulated objective with kinks. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** What rule is best when the rate cannot go below a floor in bad times?

**Why we optimize.** The floor puts a kink in the loss and the loss has to be simulated, so slopes are unreliable. Nelder-Mead compares the loss at a few points and moves away from the worst one. It needs no derivatives.

## The question and the model

Interest rates cannot fall below a floor. The loss must now be found by simulation, and it has kinks where the floor binds.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The rate cannot fall below a floor, so the loss is simulated and searched without derivatives. Inflation persistence is capped so that a binding floor does not start an endless deflation spiral.

<div class="read" markdown="1">
**What you will learn**

1. recognise objectives without usable derivatives
2. use Nelder–Mead
3. average over fixed random draws
</div>

## The method

Nelder–Mead moves a triangle of trial points by reflection, expansion and contraction. Use the same random draws for every candidate so that differences in loss come from the policy.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Output and inflation (deviations from steady state) follow
\[
y_{t+1}=0.7y_t-0.2\,(i_t-\pi_t)+e_{t+1},\qquad \pi_{t+1}=0.9\pi_t+0.15y_t+u_{t+1},
\]
with the rule \(i_t=\phi_\pi\pi_t+\phi_y y_t\). The loss is \(\operatorname{Var}(\pi)+0.5\operatorname{Var}(y)+0.1\operatorname{Var}(i)\). This is a small backward-looking model, so it has no expectations channel. The rate is now \(i_t=\max(-2,\ \phi_\pi\pi_t+\phi_yy_t)\), where \(-2\) is the floor measured from the steady-state rate.

```python
import numpy as np
from scipy.optimize import minimize
rng = np.random.default_rng(2)
shocks = rng.normal(0, 1, (400, 500, 2)) * [0.7, 0.5]
def loss(f, floor=-2.0):
    y = np.zeros(500); p = np.zeros(500); tot = 0.0
    for t in range(400):
        i = np.maximum(floor, f[0]*p + f[1]*y)
        if t >= 50: tot += np.mean(p**2 + 0.5*y**2 + 0.1*i**2)
        y, p = 0.7*y - 0.2*(i-p) + shocks[t,:,0], 0.9*p + 0.15*y + shocks[t,:,1]
        if not np.all(np.abs(p) < 1e3): return 1e6
    return tot/350
def solve(floor):
    return minimize(loss, [1.5, 0.5], args=(floor,), method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-6})
with_floor = solve(-2.0); without = solve(-1e9)
print(f"no floor: {without.x.round(3)}, loss {without.fun:.3f}")
print(f"floor:    {with_floor.x.round(3)}, loss {with_floor.fun:.3f}")
```

**What the small example says for policy.** Compare the two rules to see how the floor changes the best response, and the two losses to see what the floor costs. A simulated optimum has sampling error, so check it with another set of draws.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_nm.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual', 'floor': 3, 'persist': 0.9}
res_oes = oes.run("opt_nm", open("opt_nm.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (nelder-mead: policy with a floor on the interest rate (simulated loss)) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** A simulated loss carries sampling error.

## Exercises and solutions

The exercises use the small example above.

1. Raise the floor to \(-1\).
2. Change the random seed and re-optimize. How stable is the rule?

Try them before reading the code.

```python
r = solve(-1.0); print("floor -1:", r.x.round(3), round(r.fun, 3))
shocks = np.random.default_rng(3).normal(0, 1, (400, 500, 2)) * [0.7, 0.5]
r = solve(-2.0); print("new draws:", r.x.round(3), round(r.fun, 3))
```

**Reading.** Conn, A. R., Scheinberg, K. and Vicente, L. N. *Introduction to Derivative-Free Optimization*.
