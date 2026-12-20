"""Replication script: Cointegration with multiple structural breaks workflow (Maki, Kejriwal-Perron).
Open Econometric Systems engine 1.18.0. Put stock_dividends.csv next to this file and run: python coint_breaks_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/cointegration-breaks.html
"""
import json, oes_engine as oes
data = open("stock_dividends.csv").read()
spec = {"y": "log_real_price", "x": ["log_real_dividend"], "time": "year", "max_breaks": 3, "trim": 0.15, "lag_rule": "tsig", "max_lags": 8, "leads": 2, "model": "auto"}
r = oes.run("coint_breaks", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("coint_breaks_results.json", "w"), indent=1)
