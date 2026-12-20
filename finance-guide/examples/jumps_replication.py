"""Replication script: Jump detection workflow (Barndorff-Nielsen-Shephard, Lee-Mykland).
Open Econometric Systems engine 1.18.0. Put spy_realized.csv next to this file and run: python jumps_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/jumps.html
"""
import json, oes_engine as oes
data = open("spy_realized.csv").read()
spec = {"rv": "rv5", "bpv": "bpv5", "iq": "medrq5", "price": "close", "medrv": "medrv5", "time": "date", "m": 78, "alpha": 0.001, "k": 16, "window": 750}
r = oes.run("jumps", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("jumps_results.json", "w"), indent=1)
