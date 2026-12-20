"""Replication script: Hybrid New Keynesian Phillips curve workflow (GMM, weak identification, slope stability).
Open Econometric Systems engine 1.19.0. Put nkpc_us.csv next to this file and run: python nkpc_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/hybrid-nkpc.html
"""
import json, oes_engine as oes
data = open("nkpc_us.csv").read()
spec = {"inflation": "inflation", "driver": "labor_share", "instruments": ["wage_inflation", "spread"], "alt_drivers": ["output_gap"], "time": "date", "lags": 4, "hac": 4, "break_date": "1984Q1", "detrend": "auto"}
r = oes.run("nkpc", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("nkpc_results.json", "w"), indent=1)
