"""Replication script: Conformal prediction workflow (split conformal, conformalized quantile regression, jackknife+, CV+).
Open Econometric Systems engine 1.22.0. Put hprice2.csv next to this file and run: python conformal_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/ml-guide/conformal-prediction.html
"""
import json, oes_engine as oes
data = open("hprice2.csv").read()
spec = {"y": "lprice", "x": ["lnox", "rooms", "dist", "radial", "proptax", "stratio", "lowstat", "lcrime"], "squares": ["rooms", "lowstat"], "alpha": 0.1, "test_share": 0.25, "reps": 50}
r = oes.run("conformal", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("conformal_results.json", "w"), indent=1)
