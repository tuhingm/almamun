title: Gradient descent: optimising a policy rule
short: Gradient descent
when: A smooth objective with several parameters
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_gd
lead: A smooth objective with several parameters. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimise here?

**The question.** How strongly should the policy rate react to inflation and to the output gap?

**Why we optimise.** A central bank that reacts too little lets inflation drift; one that reacts too much makes output and interest rates swing. The right strength of reaction cannot be read from a regression, because the regression describes what the bank did, not what it should do. The loss has no formula you can solve by hand, so gradient descent starts from a guess and steps downhill until the slope is flat. It is the basic method behind most numerical optimisation.

## The question and the model

A central bank has data on output, inflation and interest rates. It wants to estimate how the economy responds and then improve its interest rate rule.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The two rule coefficients are optimised by gradient descent with a backtracking step.

<div class="read" markdown="1">
**What you will learn**

1. estimate model coefficients from data
2. code gradient descent with a step-size rule
3. optimise a two-coefficient policy rule
</div>

## The method

Move against the gradient: \(\phi_{k+1}=\phi_k-s_k\nabla L(\phi_k)\). Choose the step \(s_k\) by halving until the loss falls enough (Armijo rule).

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Output and inflation (deviations from steady state) follow
\[
y_{t+1}=0.7y_t-0.2\,(i_t-\pi_t)+e_{t+1},\qquad \pi_{t+1}=0.9\pi_t+0.15y_t+u_{t+1},
\]
with the rule \(i_t=\phi_\pi\pi_t+\phi_y y_t\). The loss is \(\operatorname{Var}(\pi)+0.5\operatorname{Var}(y)+0.1\operatorname{Var}(i)\). This is a small backward-looking model, so it has no expectations channel. First we simulate 400 quarters and estimate the coefficients, as you would with real data.

```python
import numpy as np
from scipy.linalg import solve_discrete_lyapunov
a, b, c, k = 0.7, 0.2, 0.9, 0.15
Q = np.diag([0.5**2, 0.7**2])                      # variances of inflation and output shocks
def moments(phi):
    fp, fy = phi
    A = np.array([[c, k], [-b*(fp - 1), a - b*fy]])      # state (inflation, output gap)
    if max(abs(np.linalg.eigvals(A))) >= 0.999: return None
    return A, solve_discrete_lyapunov(A, Q)
def loss(phi, lam=0.5, mu=0.1):
    m = moments(phi)
    if m is None: return 1e6
    S = m[1]; f = np.array(phi)
    return S[0, 0] + lam*S[1, 1] + mu*(f @ S @ f)
rng = np.random.default_rng(1)
T = 400; y = np.zeros(T); p = np.zeros(T); i = np.zeros(T)
for t in range(T-1):
    i[t] = 1.5*p[t] + 0.5*y[t] + rng.normal(0, 0.5)      # historical rule plus surprises
    y[t+1] = 0.7*y[t] - 0.2*(i[t]-p[t]) + rng.normal(0, 0.7)
    p[t+1] = 0.9*p[t] + 0.15*y[t] + rng.normal(0, 0.5)
ay = np.linalg.lstsq(np.c_[y[:-1], i[:-1]-p[:-1]], y[1:], rcond=None)[0]
ap = np.linalg.lstsq(np.c_[p[:-1], y[:-1]], p[1:], rcond=None)[0]
a, b, c, k = ay[0], -ay[1], ap[0], ap[1]
print(f"estimates a={a:.3f} b={b:.3f} c={c:.3f} k={k:.3f}")
def grad(f, x, h=1e-5):
    return np.array([(f(x+h*e) - f(x-h*e))/(2*h) for e in np.eye(len(x))])
def descend(f, x, tol=1e-5, maxit=5000):
    x = np.array(x, float)
    for it in range(maxit):
        g = grad(f, x)
        if np.linalg.norm(g) < tol: break
        s = 1.0
        while f(x - s*g) > f(x) - 1e-4*s*(g @ g) and s > 1e-10: s /= 2
        x = x - s*g
    return x, it
phi, it = descend(loss, [1.5, 0.5])
print(f"historical rule loss {loss([1.5, 0.5]):.3f}")
print(f"optimised: phi_pi={phi[0]:.3f}, phi_y={phi[1]:.3f}, loss {loss(phi):.3f}, {it} iterations")
```

**What the small example says for policy.** The gain over the historical rule is the case for change. Because the coefficients are estimates, repeat the optimisation for other plausible values before recommending a rule. The estimated model is assumed not to change when the rule changes; the Lucas critique says it may.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_gd.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_gd", open("opt_gd.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (gradient descent: optimising a policy rule) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** A rule optimised on an estimated model assumes the model does not change with the rule (the Lucas critique).

## Exercises and solutions

The exercises use the small example above.

1. Start from \((3,2)\). Do you reach the same point?
2. Raise the weight on the interest rate to 0.5. How do the coefficients change?

Try them before reading the code.

```python
p2, _ = descend(loss, [3, 2]); print("from (3,2):", p2.round(3))
p3, _ = descend(lambda f: loss(f, mu=0.5), [1.5, 0.5]); print("mu=0.5:", p3.round(3))
```

**Reading.** Nocedal, J. and Wright, S. J. *Numerical Optimization*.
