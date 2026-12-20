"""Replication script: Growth and development accounting workflow (TFP, Hall-Jones levels, success measures).
Open Econometric Systems engine 1.19.0. Put pwt_growth.csv next to this file and run: python growth_acc_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/productivity-guide/growth-accounting.html
"""
import json, oes_engine as oes
data = open("pwt_growth.csv").read()
spec = {"unit": "country", "time": "year", "output": "rgdpna", "capital": "rnna", "labor": "emp", "human_capital": "hc", "labor_share": "labsh", "hours": "avh", "output_level": "cgdpo", "capital_level": "cn", "benchmark": "United States of America", "level_year": 2019, "tfp_check": "rtfpna"}
r = oes.run("growth_acc", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("growth_acc_results.json", "w"), indent=1)
