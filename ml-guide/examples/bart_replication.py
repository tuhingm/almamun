"""Replication script: BART workflow (Bayesian additive regression trees, causal BART and ps-BART treatment effects).
Open Econometric Systems engine 1.22.0. Put lalonde_psid.csv next to this file and run: python bart_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/ml-guide/bart.html
"""
import json, oes_engine as oes
data = open("lalonde_psid.csv").read()
spec = {"y": "re78", "treatment": "treat", "x": ["age", "educ", "black", "hispan", "married", "nodegree", "re74", "re75"], "trees": 100, "burn": 500, "draws": 250, "chains": 4, "benchmark": 1794.34}
r = oes.run("bart", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("bart_results.json", "w"), indent=1)
