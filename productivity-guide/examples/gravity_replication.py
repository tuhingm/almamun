"""Replication script: Structural gravity workflow (PPML with exporter-year, importer-year and pair fixed effects).
Open Econometric Systems engine 1.21.0. Put gravity_agtpa.csv next to this file and run: python gravity_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/productivity-guide/structural-gravity.html
"""
import json, oes_engine as oes
data = open("gravity_agtpa.csv").read()
spec = {"exporter": "exporter", "importer": "importer", "time": "year", "trade": "trade", "distance": "dist", "gravity": ["cntg", "lang", "clny"], "policy": "rta", "leads": ["rta_lead4"], "lags": ["rta_lag4", "rta_lag8", "rta_lag12"]}
r = oes.run("gravity", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("gravity_results.json", "w"), indent=1)
