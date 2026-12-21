"""Replication script: Marginal treatment effects workflow (local IV, ATE/ATT/ATU, policy-relevant effects).
Open Econometric Systems engine 1.21.0. Put card_schooling.csv next to this file and run: python mte_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/marginal-treatment-effects.html
"""
import json, oes_engine as oes
data = open("card_schooling.csv").read()
spec = {"y": "lwage", "treatment": "educ", "threshold": 13, "instruments": ["nearc4", "nearc2"], "x": ["black", "smsa", "smsa66", "south66", "momdad14", "sinmom14", "age76"], "categorical": ["region66"], "degree": 2, "trim": 0.01, "shift": 0.05, "boot": 100}
r = oes.run("mte", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("mte_results.json", "w"), indent=1)
