"""Replication script: Systemic risk workflow (CoVaR and Delta-CoVaR by quantile regression, marginal expected shortfall).
Open Econometric Systems engine 1.22.0. Put us_portfolios_macro.csv next to this file and run: python sysrisk_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/systemic-risk.html
"""
import json, oes_engine as oes
data = open("us_portfolios_macro.csv").read()
spec = {"time": "month", "market": "MktRF", "institutions": ["NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq", "Telcm", "Utils", "Shops", "Hlth", "Money", "Other"], "rf": "RF", "states": ["tbill", "term", "aaa_ff"], "focus": "Money", "q": 0.05, "boot": 100}
r = oes.run("sysrisk", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("sysrisk_results.json", "w"), indent=1)
