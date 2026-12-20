"""Replication script: Fuzzy DiD and changes-in-changes workflow (Wald-DiD, Athey-Imbens CiC, quantile effects).
Open Econometric Systems engine 1.20.0. Put injury_benefits.csv next to this file and run: python fuzzy_did_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/fuzzy-did-cic.html
"""
import json, oes_engine as oes
data = open("injury_benefits.csv").read()
spec = {"y": "ldurat", "group": "highearn", "post": "afchnge", "treatment": "log_benefit", "x": ["male", "married", "age", "hosp", "manuf", "construc"], "subset_col": "ky", "subset_val": 1, "boot": 300}
r = oes.run("fuzzy_did", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("fuzzy_did_results.json", "w"), indent=1)
