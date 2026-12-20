"""Replication script: GARCH-MIDAS workflow: macro drivers of long-run volatility.
Open Econometric Systems engine 1.18.0. Put crsp_macro_daily.csv next to this file and run: python garch_midas_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/garch-midas.html
"""
import json, oes_engine as oes
data = open("crsp_macro_daily.csv").read()
spec = {"y": "ret", "x": ["ip_growth", "inflation_change"], "time": "date", "k": 12, "test_months": 24}
r = oes.run("garch_midas", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("garch_midas_results.json", "w"), indent=1)
