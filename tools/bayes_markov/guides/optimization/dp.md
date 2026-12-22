title: Dynamic programming: a harvest rule for a renewable resource
short: Dynamic programming
when: A decision repeated every year with a state that carries over
data: A simulated fishery: stock and catch for 40 years (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_dp
lead: A decision repeated every year with a state that carries over. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** How much fish should be caught each year, given that today's catch changes tomorrow's stock?

**Why we optimize.** Catching everything now pays this year and ruins later years. Dynamic programming weighs today's catch against the value of the stock left behind and gives a rule for any stock level.

## The question and the model

A fisheries agency sets the yearly catch. Fishing more today leaves a smaller stock to reproduce.

In OES a logistic growth curve is fitted to stock and catch data, and value function iteration gives the harvest control rule.

<div class="read" markdown="1">
**What you will learn**

1. write a Bellman equation
2. solve it by value function iteration
3. read the policy function as a rule
</div>

## The method

Start with a guess of V, apply the right-hand side on a grid, and repeat until V stops changing. Discounting makes this a contraction, so it converges.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Stock \(s\) (share of capacity) and catch \(h\le s\). The remaining stock grows to \(s'=x+0.8x(1-x)\) with \(x=s-h\). Yearly value is \(\sqrt h\), discounted by 0.95.
\[
V(s)=\max_{0\le h\le s}\left\{\sqrt h+0.95\,V(s')\right\}.
\]

```python
import numpy as np
S = np.linspace(0.001, 1, 400); X = np.linspace(0, 1, 800)
def solve(beta=0.95, growth=0.8, tol=1e-6):
    nxt = X + growth*X*(1-X)
    h = S[:, None] - X[None, :]
    u = np.where(h >= 0, np.sqrt(np.maximum(h, 0)), -np.inf)
    V = np.zeros(len(S))
    for it in range(2000):
        Vn = (u + beta*np.interp(nxt, S, V)[None, :]).max(1)
        done = np.max(np.abs(Vn - V)) < tol; V = Vn
        if done: break
    choice = (u + beta*np.interp(nxt, S, V)[None, :]).argmax(1)
    return S - X[choice], it
def steady(h, growth=0.8, s=1.0):
    for _ in range(300):
        x = s - np.interp(s, S, h); s = x + growth*x*(1-x)
    return s, np.interp(s, S, h)
h, it = solve()
print(f"converged after {it} iterations")
for s in (0.2, 0.5, 0.8):
    print(f"stock {s:.1f}: catch {np.interp(s, S, h):.3f}")
s_, h_ = steady(h); print(f"long-run stock {s_:.3f}, yearly catch {h_:.3f}")
```

**What the small example says for policy.** The policy function is a harvest control rule: it says how much to catch at every stock level, so the quota adjusts automatically after a bad year.

## Load the data

A simulated fishery: stock and catch for 40 years (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_dp.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'stock': 'stock', 'catch': 'catch', 'time': 'year'}
res_oes = oes.run("opt_dp", open("opt_dp.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (dynamic programming: a harvest rule for a renewable resource) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** The example data are simulated. Real stocks are measured with error.

## Exercises and solutions

The exercises use the small example above.

1. The discount factor falls to 0.80. What happens to the long-run stock?
2. Growth falls to 0.4 (warmer seas), discount 0.95.

Try them before reading the code.

```python
h2, _ = solve(beta=0.80); print("beta 0.80: long-run stock %.3f, catch %.3f" % steady(h2))
h3, _ = solve(growth=0.4); print("growth 0.4: long-run stock %.3f, catch %.3f" % steady(h3, growth=0.4))
```

**Reading.** Stokey, N. L. and Lucas, R. E. *Recursive Methods in Economic Dynamics*.
