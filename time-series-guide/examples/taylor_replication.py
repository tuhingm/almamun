"""Replication script: Taylor rule workflow (real-time data, interest smoothing, GMM, regimes).
Open Econometric Systems engine 1.19.0. Put taylor_rt.csv next to this file and run: python taylor_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/taylor-rule.html
"""
import json, oes_engine as oes
data = open("taylor_rt.csv").read()
spec = {"rate": "ffr", "inflation": "inflation", "gap": "output_gap", "gap_realtime": "gap_realtime", "time": "date", "zlb": 0.25, "lags": 4, "hac": 4, "break_date": "1979Q3", "seed": 2000}
r = oes.run("taylor", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("taylor_results.json", "w"), indent=1)
