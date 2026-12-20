"""Replication script: Oil-market SVAR workflow (supply, demand and risk shocks; sign and elasticity restrictions).
Open Econometric Systems engine 1.19.0. Put oil_market.csv next to this file and run: python oil_svar_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/oil-market-svar.html
"""
import json, oes_engine as oes
data = open("oil_market.csv").read()
spec = {"production": "us_crude_kbd", "activity": "global_activity", "price": "oil_price", "deflator": "us_cpi", "risk": "gpr", "time": "month", "lags": 12, "horizon": 24, "draws": 300, "elasticity": 0.0258}
r = oes.run("oil_svar", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("oil_svar_results.json", "w"), indent=1)
