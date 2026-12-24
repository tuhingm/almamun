#!/usr/bin/env python3
"""Write oes/dsge/us-moments.json: business-cycle moments of the US data of the DSGE Guide, for the DSGE Lab.

    python3 tools/dsge_us_moments.py

Log output, consumption and investment (times 100), annualized inflation and the federal funds rate, 1966Q1-2007Q4, all HP-filtered
with lambda = 1600, like the model moments they are compared with."""
import json
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "dsge-guide/data"
lv, ob = pd.read_csv(D / "us_levels.csv"), pd.read_csv(D / "us_observables_dated.csv")
assert (lv.date == ob.date).all()
X = {"y": 100 * lv.log_y, "c": 100 * lv.log_c, "i": 100 * lv.log_i, "pi": ob.INFL, "R": ob.INT}


def cycle(x, lam=1600):
    n = len(x)
    K = np.diff(np.eye(n), 2, axis=0)
    return x - np.linalg.solve(np.eye(n) + lam * K.T @ K, x)


H = {k: cycle(v.to_numpy(float)) for k, v in X.items()}
out = {"source": "US data of the DSGE Guide", "first": lv.date.iloc[0], "last": lv.date.iloc[-1], "n": len(lv), "filter": "HP, lambda = 1600",
       "std": {k: round(float(v.std(ddof=1)), 4) for k, v in H.items()},
       "corr_y": {k: round(float(np.corrcoef(v, H["y"])[0, 1]), 4) for k, v in H.items()},
       "ac1": {k: round(float(np.corrcoef(v[1:], v[:-1])[0, 1]), 4) for k, v in H.items()}}
(ROOT / "oes/dsge/us-moments.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
