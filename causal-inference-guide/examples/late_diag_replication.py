"""Replication script: LATE diagnostics workflow (IV validity test, strata, compliers, kappa weights).
Open Econometric Systems engine 1.20.0. Put fertility_samesex.csv next to this file and run: python late_diag_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/late-diagnostics.html
"""
import json, oes_engine as oes
data = open("fertility_samesex.csv").read()
spec = {"y": "weeks_worked", "treatment": "morekids", "instrument": "samesex", "x": ["age", "afam", "hispanic", "other", "boy1"], "outcome2": "worked", "alt_instruments": ["twoboys", "twogirls"], "bins": 10, "boot": 300}
r = oes.run("late_diag", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("late_diag_results.json", "w"), indent=1)
