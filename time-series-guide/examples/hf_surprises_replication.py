"""Replication script: High-frequency monetary policy surprises workflow (policy factor, information effects, sign-restricted split).
Open Econometric Systems engine 1.19.0. Put fomc_surprises.csv next to this file and run: python hf_surprises_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/monetary-surprises.html
"""
import json, oes_engine as oes
data = open("fomc_surprises.csv").read()
spec = {"time": "datetime", "rates": ["MP1", "FF4", "ED2", "ED3", "ED4"], "stock": "SP500", "outcomes": ["TFUT02", "TFUT05", "TFUT10", "TFUT30", "EUR"], "predictors": ["ip_growth_12m", "cpi_infl_12m", "spread_chg_3m"], "scheduled": "scheduled"}
r = oes.run("hf_surprises", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("hf_surprises_results.json", "w"), indent=1)
