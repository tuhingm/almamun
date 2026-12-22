title: Quasi-Newton (BFGS): a rule with interest-rate smoothing
short: BFGS
when: More parameters, no second derivatives
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_bfgs
lead: More parameters, no second derivatives. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** Should the bank also move its rate gradually, keeping part of last quarter's rate?

**Why we optimize.** Sudden rate changes unsettle markets. Adding last quarter's rate gives a third coefficient. BFGS gets most of Newton's speed without computing second derivatives, which matters as the number of coefficients grows.

## The question and the model

The bank asks whether its rule should also respond to last quarter's interest rate, that is, whether to smooth the rate.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The rule is extended with last quarter's rate, \(i_t=\rho i_{t-1}+\phi_\pi\pi_t+\phi_xx_t\), and rate changes are penalised.

<div class="read" markdown="1">
**What you will learn**

1. explain how BFGS builds curvature information
2. use it on a three-coefficient rule
3. measure the value of a more complex rule
</div>

## The method

BFGS starts with a simple guess of the inverse Hessian and improves it using the change in the gradient at each step. It needs no second derivatives.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Output and inflation (deviations from steady state) follow
\[
y_{t+1}=0.7y_t-0.2\,(i_t-\pi_t)+e_{t+1},\qquad \pi_{t+1}=0.9\pi_t+0.15y_t+u_{t+1},
\]
with the rule \(i_t=\phi_\pi\pi_t+\phi_y y_t\). The loss is \(\operatorname{Var}(\pi)+0.5\operatorname{Var}(y)+0.1\operatorname{Var}(i)\). This is a small backward-looking model, so it has no expectations channel. The extended rule is \(i_t=\rho i_{t-1}+\phi_\pi\pi_t+\phi_yy_t\), and the loss adds \(0.5\operatorname{Var}(\Delta i)\).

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
from scipy.optimize import minimize
def loss3(f, nu=0.5):
    fp, fy, rho = f
    # state (inflation, output gap, lagged rate); i = fp*pi + fy*y + rho*i_lag
    r = np.array([fp, fy, rho])
    A = np.array([[c, k, 0.0], [b, a, 0.0], [0, 0, 0]]); A[1] -= b*r; A[2] = r
    if max(abs(np.linalg.eigvals(A))) >= 0.999: return 1e6
    S = solve_discrete_lyapunov(A, np.diag([Q[0,0], Q[1,1], 0]))
    d = r - np.array([0, 0, 1])
    return S[0,0] + 0.5*S[1,1] + 0.1*(r @ S @ r) + nu*(d @ S @ d)
two = minimize(lambda f: loss3([f[0], f[1], 0]), [1.5, 0.5], method="BFGS")
three = minimize(loss3, [1.5, 0.5, 0.0], method="BFGS")
print(f"two coefficients: {two.x.round(3)}, loss {two.fun:.4f}")
print(f"with smoothing:  {three.x.round(3)}, loss {three.fun:.4f}, {three.nit} iterations")
```

**What the small example says for policy.** Compare the improvement with the cost of a harder rule to communicate. Smoothing matters more when the bank dislikes rate changes.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_bfgs.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_bfgs", open("opt_bfgs.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (quasi-newton (bfgs): a rule with interest-rate smoothing) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** A rule optimized on an estimated model assumes the model does not change with the rule (the Lucas critique).

## Exercises and solutions

The exercises use the small example above.

1. Set the smoothing penalty to zero. What happens to \(\rho\) and the gain?
2. Restart BFGS from \((2,1,0.5)\) to check the solution.

Try them before reading the code.

```python
r0 = minimize(loss3, [1.5, 0.5, 0.0], args=(0.0,), method="BFGS"); print("nu=0:", r0.x.round(3), round(r0.fun, 4))
r1 = minimize(loss3, [2, 1, 0.5], method="BFGS"); print("restart:", r1.x.round(3), round(r1.fun, 4))
```

**Reading.** Nocedal, J. and Wright, S. J. *Numerical Optimization*.
