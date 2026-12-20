"""Replication script: Real-time data and revisions workflow (news vs noise, real-time forecasting).
Open Econometric Systems engine 1.18.0. Put realtime_gdp_us.csv next to this file and run: python realtime_rev_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/real-time-revisions.html
"""
import json, oes_engine as oes
data = open("realtime_gdp_us.csv").read()
spec = {"time": "date", "final": 12, "growth": "quarter", "lags": 2}
r = oes.run("realtime_rev", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("realtime_rev_results.json", "w"), indent=1)
