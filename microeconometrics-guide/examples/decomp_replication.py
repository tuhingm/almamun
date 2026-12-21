"""Replication script: Gap decomposition workflow (Oaxaca-Blinder, reweighting, RIF quantile decomposition).
Open Econometric Systems engine 1.21.0. Put cps1988_wages.csv next to this file and run: python decomp_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/microeconometrics-guide/wage-decomposition.html
"""
import json, oes_engine as oes
data = open("cps1988_wages.csv").read()
spec = {"y": "log_wage", "group": "afam", "x": ["education", "experience", "experience_sq", "smsa", "parttime"], "categorical": ["region"], "taus": "0.1,0.25,0.5,0.75,0.9", "boot": 100}
r = oes.run("decomp", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("decomp_results.json", "w"), indent=1)
