"""Replication script: Dynamic panel bias correction workflow (Nickell, bias-corrected LSDV, half-panel jackknife, GMM).
Open Econometric Systems engine 1.19.0. Put employment.csv next to this file and run: python dyn_bias_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/panel-data-guide/dynamic-panel-bias.html
"""
import json, oes_engine as oes
data = open("employment.csv").read()
spec = {"y": "log_emp", "x": ["log_wage", "log_capital", "log_output"], "unit": "firm", "time": "year", "time_effects": "yes", "gmm_lags": 4, "boot": 100}
r = oes.run("dyn_bias", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("dyn_bias_results.json", "w"), indent=1)
