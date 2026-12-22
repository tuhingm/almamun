title: Newton's method: optimal Taylor-rule coefficients
short: Newton's method
when: Fast, accurate solution of a smooth problem
data: A simulated quarterly economy: output gap, inflation and policy rate (not real data)
tools: Python · numpy · scipy · OES engine
oes: opt_newton
lead: Fast, accurate solution of a smooth problem. This guide explains the method on a small example, then runs it in Open Econometric Systems with data checks, the solution, optimality conditions, robustness checks and draft text for a paper.
---

## Why do we optimize here?

**The question.** How strongly should the policy rate react to inflation and to the output gap?

**Why we optimize.** A central bank that reacts too little lets inflation drift; one that reacts too much makes output and interest rates swing. The right strength of reaction cannot be read from a regression, because the regression describes what the bank did, not what it should do. Newton's method uses the curvature of the loss as well as its slope, so it reaches the best rule in a few steps where gradient descent needs many.

## The question and the model

The same central bank wants the optimal rule quickly and to high accuracy.

In OES the same problem is solved on data. Two equations are estimated: a demand equation for the output gap \(x_t\) (the output_gap column in the example data) and a Phillips curve for four-quarter inflation \(\pi_t\):
\[
x_t=a_0+a_1x_{t-1}+a_2x_{t-2}-b\,(i_{t-1}-\pi_{t-1})+e_t,\qquad \pi_t=c_0+c\,\pi_{t-1}+k\,x_{t-1}+u_t .
\]
The policymaker weighs inflation, the gap and the interest rate: \(\operatorname{Var}(\pi)+\lambda\operatorname{Var}(x)+\mu\operatorname{Var}(i)\), with \(\lambda=0.5\) and \(\mu=0.1\).

The example data are simulated with known coefficients, so you can see that the method works. On real data, check the sign of \(b\) first: central banks raise rates when demand is strong, so a regression often cannot identify it. OES then warns you and uses the value you set. The two rule coefficients are optimized by Newton's method, with the Hessian adjusted when it is not positive definite.

<div class="read" markdown="1">
**What you will learn**

1. derive Newton's step from a quadratic approximation
2. compare its speed with gradient descent
3. protect it when the Hessian is not positive definite
</div>

## The method

Newton's step solves \(H(\phi_k)\,d_k=-\nabla L(\phi_k)\) and sets \(\phi_{k+1}=\phi_k+s_kd_k\). Near the optimum it converges quadratically. Far away \(H\) may not be positive definite; then add a multiple of the identity until it is.

## A small example you can check by hand

These numbers are made up to show the method. The next steps use the dataset.

Output and inflation (deviations from steady state) follow
\[
y_{t+1}=0.7y_t-0.2\,(i_t-\pi_t)+e_{t+1},\qquad \pi_{t+1}=0.9\pi_t+0.15y_t+u_{t+1},
\]
with the rule \(i_t=\phi_\pi\pi_t+\phi_y y_t\). The loss is \(\operatorname{Var}(\pi)+0.5\operatorname{Var}(y)+0.1\operatorname{Var}(i)\). This is a small backward-looking model, so it has no expectations channel.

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
def grad(f, x, h=1e-5):
    return np.array([(f(x+h*e) - f(x-h*e))/(2*h) for e in np.eye(len(x))])
def hess(f, x, h=1e-4):
    H = np.array([(grad(f, x+h*e) - grad(f, x-h*e))/(2*h) for e in np.eye(len(x))]); return (H+H.T)/2
def newton(f, x, verbose=False):
    x = np.array(x, float)
    for it in range(50):
        g = grad(f, x)
        if np.linalg.norm(g) < 1e-6: break
        H = hess(f, x); tau = 0
        while np.min(np.linalg.eigvalsh(H + tau*np.eye(len(x)))) <= 1e-8: tau = max(2*tau, 0.1)
        d = -np.linalg.solve(H + tau*np.eye(len(x)), g); s = 1.0
        while f(x + s*d) > f(x) + 1e-4*s*(g @ d) and s > 1e-8: s /= 2
        x = x + s*d
        if verbose: print(f"iteration {it+1}: phi={x.round(4)}, loss={f(x):.6f}")
    return x, it
phi, it = newton(loss, [1.5, 0.5], verbose=True)
```

**What the small example says for policy.** Few iterations are needed because Newton uses curvature. The Hessian at the optimum also shows which coefficient matters more: a small eigenvalue marks a direction in which the loss is nearly flat.

## Load the data

A simulated quarterly economy: output gap, inflation and policy rate (not real data). In OES, choose this model and press **Load example**, or upload your own file with the same kind of columns.

```python
import sys, io
import pandas as pd
import matplotlib.pyplot as plt
sys.path.insert(0, "../../oes/engine")
import oes_engine as oes
oes_frame = pd.read_csv("opt_newton.csv")
print(oes_frame.head().to_string(index=False))
print(f"\n{len(oes_frame)} rows")
```

## Checks and specification

This runs the same model as the OES page. The first two stages check the data and set up the problem.

```python
oes_spec = {'unemp': 'output_gap', 'inflation': 'inflation', 'rate': 'policy_rate', 'time': 'date', 'activity': 'gap', 'infl': 'annual'}
res_oes = oes.run("opt_newton", open("opt_newton.csv").read(), oes_spec)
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
print(textwrap.fill(f"We solve the problem (newton's method: optimal taylor-rule coefficients) using {res_oes['nobs']} observations. The solution gives {found}. "
      f"Across {len(values)} variants, the reported robustness estimate ranges from {min(values):.3g} to {max(values):.3g}.", 100))
```

**State this limitation.** A rule optimized on an estimated model assumes the model does not change with the rule (the Lucas critique).

## Exercises and solutions

The exercises use the small example above.

1. Print the eigenvalues of the Hessian at the optimum.
2. Set the output weight to 2 and re-optimize.

Try them before reading the code.

```python
print("eigenvalues", np.linalg.eigvalsh(hess(loss, phi)).round(3))
p2, n2 = newton(lambda f: loss(f, lam=2.0), [1.5, 0.5]); print("lambda=2:", p2.round(3))
```

**Reading.** Nocedal, J. and Wright, S. J. *Numerical Optimization*.
