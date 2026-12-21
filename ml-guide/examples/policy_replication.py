"""Replication script: Policy learning workflow (doubly robust scores, shallow treatment rules, cross-validated policy value).
Open Econometric Systems engine 1.22.0. Put nsw_experiment.csv next to this file and run: python policy_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/ml-guide/policy-learning.html
"""
import json, oes_engine as oes
data = open("nsw_experiment.csv").read()
spec = {"y": "re78", "treatment": "treat", "x": ["age", "educ", "black", "hisp", "marr", "nodegree", "re74", "re75"], "policy_x": ["age", "educ", "re74", "re75"], "propensity": 0.41573, "cost": 0, "folds": 5}
r = oes.run("policy", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("policy_results.json", "w"), indent=1)
