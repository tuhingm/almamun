"""Replication script: Seasonal unit roots and seasonal cointegration workflow (HEGY, Canova-Hansen, EGHL).
Open Econometric Systems engine 1.18.0. Put uk_consumption_income.csv next to this file and run: python seasonal_coint_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/seasonal-unit-roots.html
"""
import json, oes_engine as oes
data = open("uk_consumption_income.csv").read()
spec = {"y": "log_consumption", "x": "log_income", "time": "date", "deterministics": "cst", "max_lags": 6, "sims": 3000, "seed": 1990}
r = oes.run("seasonal_coint", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("seasonal_coint_results.json", "w"), indent=1)
