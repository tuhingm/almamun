"""Replication script: Panel VECM workflow (panel unit roots, Larsson-Lyhagen-Lothgren rank test, Breitung two-step long run).
Open Econometric Systems engine 1.20.0. Put saving_investment_oecd.csv next to this file and run: python pvecm_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/panel-data-guide/panel-vecm.html
"""
import json, oes_engine as oes
data = open("saving_investment_oecd.csv").read()
spec = {"y": "investment", "x": ["saving"], "unit": "country", "time": "year", "max_lag": 3}
r = oes.run("pvecm", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("pvecm_results.json", "w"), indent=1)
