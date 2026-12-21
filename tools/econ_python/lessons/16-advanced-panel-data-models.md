# Lecture 16 — Advanced Panel Data Models

## Learning objectives
By the end of this lecture you should be able to:

1. estimate two-way fixed effects;
2. explain Nickell bias;
3. estimate a dynamic panel by instrumenting differences;
4. cluster inference by unit.

## 1. Two-way effects
\(y_{it}=\beta x_{it}+a_i+\lambda_t+u_{it}\). In a balanced panel, subtract unit means and time means and add back the overall mean.

## 2. Dynamic panels
In \(y_{it}=\rho y_{i,t-1}+\beta x_{it}+a_i+u_{it}\) the within transformation correlates the lag with the error. The bias is of order \(1/T\).

## 3. Anderson–Hsiao
Difference the model and use \(y_{i,t-2}\) as an instrument for \(\Delta y_{i,t-1}\). It is valid if \(u_{it}\) is serially uncorrelated. Arellano–Bond uses all available lags by GMM.

```data
N, T, burn = 1000, 7, 30
a = rng.normal(0, 1, N)
y = a / 0.5 + rng.normal(0, 1, N)
rows = []
for t in range(burn + T):
    x = 0.5 * a + rng.normal(0, 1, N)
    y = 0.5 * y + 1.0 * x + a + rng.normal(0, 1, N)
    if t >= burn:
        rows.append(pd.DataFrame({"id": np.arange(N), "t": t - burn, "x": x, "y": y}))
df = pd.concat(rows).sort_values(["id", "t"])
```

```lab
df["ly"] = df.groupby("id")["y"].shift(1)
df["ly2"] = df.groupby("id")["y"].shift(2)
d = df.dropna(subset=["ly"]).copy()

def twoway(z):
    return z - z.groupby(d["id"]).transform("mean") - z.groupby(d["t"]).transform("mean") + z.mean()

w = twoway(d[["y", "ly", "x"]])
pooled = smf.ols("y ~ ly + x", d).fit()
fe = smf.ols("y ~ ly + x - 1", w).fit(cov_type="cluster", cov_kwds={"groups": d["id"]})

diff = df.groupby("id")[["y", "ly", "x"]].diff()
ah = df[["id", "t", "ly2"]].join(diff).dropna()
X = np.column_stack([ah["ly"], ah["x"]])
Z = np.column_stack([ah["ly2"], ah["x"]])
b = np.linalg.solve(Z.T @ X, Z.T @ ah["y"].to_numpy())
print(pd.DataFrame({"pooled": pooled.params[["ly", "x"]], "two-way FE": fe.params,
                    "Anderson-Hsiao": b}, index=["ly", "x"]).round(3))
print("truth: rho = 0.5, beta = 1.0")
```

<!--LAB-->

**Reading the output.** Pooled OLS overstates persistence and the within estimator understates it. The instrumented difference is close to the truth.

## Problem set
1. Derive the sign of the Nickell bias.
2. List the Arellano–Bond instruments available at \(t=5\).
3. Vary \(T\) from 4 to 30 and plot the FE estimate of \(\rho\).

<details class="solution" markdown="1"><summary>Solution guide</summary>

1. The demeaned lag contains future shocks with a negative sign, so the bias is negative for positive \(\rho\).
2. \(y_{i1},y_{i2},y_{i3}\), if time starts at 1.
3. The bias shrinks roughly in proportion to \(1/T\).

</details>

## Reading
- Nickell (1981), *Econometrica* 49, 1417–1426.
- Arellano and Bond (1991), *Review of Economic Studies* 58, 277–297.
