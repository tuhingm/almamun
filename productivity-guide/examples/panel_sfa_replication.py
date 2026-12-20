"""Replication script: Panel stochastic frontier workflow (Pitt-Lee, Battese-Coelli 1992 and 1995, true fixed effects).
Open Econometric Systems engine 1.20.0. Put rice_farms.csv next to this file and run: python panel_sfa_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/productivity-guide/panel-frontier.html
"""
import json, oes_engine as oes
data = open("rice_farms.csv").read()
spec = {"y": "log_prod", "x": ["log_area", "log_labor", "log_npk"], "z": ["age", "edyrs", "hhsize", "banrat"], "unit": "farm", "time": "year", "form": "auto", "trend": "yes"}
r = oes.run("panel_sfa", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("panel_sfa_results.json", "w"), indent=1)
