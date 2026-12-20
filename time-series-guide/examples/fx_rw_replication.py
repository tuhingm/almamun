"""Replication script: Exchange-rate forecasting against the random walk workflow (Meese-Rogoff, Clark-West).
Open Econometric Systems engine 1.18.0. Put fx_forward.csv next to this file and run: python fx_rw_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/exchange-rate-forecasting.html
"""
import json, oes_engine as oes
data = open("fx_forward.csv").read()
spec = {"y": "log_usd_gbp", "x": "fwd_premium_gbp", "time": "date", "window": 120}
r = oes.run("fx_rw", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("fx_rw_results.json", "w"), indent=1)
