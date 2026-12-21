"""Replication script: Return predictability workflow (Stambaugh bias, Amihud-Hurvich, IVX Wald, out-of-sample R2).
Open Econometric Systems engine 1.22.0. Put us_portfolios_macro.csv next to this file and run: python predret_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/return-predictability.html
"""
import json, oes_engine as oes
data = open("us_portfolios_macro.csv").read()
spec = {"time": "month", "returns": "MktRF", "predictors": ["tbill", "term", "aaa_ff", "inflation"], "oos_start": "1980-01", "gamma": 3}
r = oes.run("predret", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("predret_results.json", "w"), indent=1)
