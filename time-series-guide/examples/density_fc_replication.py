"""Replication script: Density forecast evaluation workflow (log score, CRPS, PIT, pooling).
Open Econometric Systems engine 1.18.0. Put us_quarterly_growth.csv next to this file and run: python density_fc_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/density-forecasts.html
"""
import json, oes_engine as oes
data = open("us_quarterly_growth.csv").read()
spec = {"y": "inflation", "time": "date", "lags": 2, "rw_window": 20}
r = oes.run("density_fc", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("density_fc_results.json", "w"), indent=1)
