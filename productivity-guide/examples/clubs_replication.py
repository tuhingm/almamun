"""Replication script: Convergence clubs workflow (Phillips-Sul log t test, clustering and merging).
Open Econometric Systems engine 1.20.0. Put gdp_pc_152.csv next to this file and run: python clubs_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/productivity-guide/convergence-clubs.html
"""
import json, oes_engine as oes
data = open("gdp_pc_152.csv").read()
spec = {"y": "gdp_pc", "unit": "country", "time": "year", "log": "yes", "hp_lambda": 400, "trim": 0.3333, "cstar": 0}
r = oes.run("clubs", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("clubs_results.json", "w"), indent=1)
