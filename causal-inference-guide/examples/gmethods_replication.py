"""Replication script: G-methods workflow (IP-weighted marginal structural model, g-formula, g-estimation, AIPW).
Open Econometric Systems engine 1.20.0. Put nhefs.csv next to this file and run: python gmethods_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/g-methods.html
"""
import json, oes_engine as oes
data = open("nhefs.csv").read()
spec = {"y": "wt82_71", "treatment": "qsmk", "x": ["sex", "race", "age", "smokeintensity", "smokeyrs", "wt71"], "squares": ["age", "smokeintensity", "smokeyrs", "wt71"], "categorical": ["education", "exercise", "active"], "censored": "censored", "interact": ["smokeintensity"], "modifier": "sex", "boot": 200}
r = oes.run("gmethods", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("gmethods_results.json", "w"), indent=1)
