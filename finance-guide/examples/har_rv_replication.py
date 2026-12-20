"""Replication script: Realized volatility workflow (HAR, HAR-J/CJ, HARQ).
Open Econometric Systems engine 1.18.0. Put spy_realized.csv next to this file and run: python har_rv_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/har-realized-volatility.html
"""
import json, oes_engine as oes
data = open("spy_realized.csv").read()
spec = {"rv": "rv5", "price": "close", "bpv": "bpv5", "rq": "rq5", "time": "date", "horizon": 1, "window": 1000}
r = oes.run("har_rv", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("har_rv_results.json", "w"), indent=1)
