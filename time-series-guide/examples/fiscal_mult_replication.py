"""Replication script: Fiscal multipliers workflow (Blanchard-Perotti, anticipated shocks, state dependence).
Open Econometric Systems engine 1.19.0. Put fiscal_us.csv next to this file and run: python fiscal_mult_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/fiscal-multipliers.html
"""
import json, oes_engine as oes
data = open("fiscal_us.csv").read()
spec = {"gov": "log_gov", "gdp": "log_gdp", "tax": "log_tax", "shock": "gov_shock", "state": "gdp_growth_ma7", "time": "date", "lags": 4, "horizon": 20, "poly": 6, "gamma": 1.5, "hac": 8, "boot": 300}
r = oes.run("fiscal_mult", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("fiscal_mult_results.json", "w"), indent=1)
