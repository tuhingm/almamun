"""Replication script: Fiscal reaction function and debt sustainability workflow (Bohn test, fiscal fatigue, fiscal space).
Open Econometric Systems engine 1.19.0. Put us_fiscal_cbo.csv next to this file and run: python fiscal_react_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/fiscal-sustainability.html
"""
import json, oes_engine as oes
data = open("us_fiscal_cbo.csv").read()
spec = {"primary_balance": "primary_balance", "debt": "debt", "interest": "eff_interest_rate", "growth": "nominal_growth", "gap": "output_gap", "gvar": "temp_spending", "revenue": "revenue", "outlays": "outlays", "time": "fiscal_year", "horizon": 10, "sims": 2000, "boot": 499, "hac": 2}
r = oes.run("fiscal_react", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("fiscal_react_results.json", "w"), indent=1)
