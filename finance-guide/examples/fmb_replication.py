"""Replication script: Fama-MacBeth workflow (two-pass risk premia, Shanken standard errors, pricing-error tests).
Open Econometric Systems engine 1.22.0. Put us_portfolios_macro.csv next to this file and run: python fmb_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/fama-macbeth.html
"""
import json, oes_engine as oes
data = open("us_portfolios_macro.csv").read()
spec = {"time": "month", "assets": ["S1V1", "S1V3", "S1V5", "S3V1", "S3V3", "S3V5", "S5V1", "S5V3", "S5V5", "S1M1", "S1M3", "S1M5", "S3M1", "S3M3", "S3M5", "S5M1", "S5M3", "S5M5", "NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq", "Telcm", "Utils", "Shops", "Hlth", "Money", "Other"], "rf": "RF", "factors": ["MktRF", "SMB", "HML", "Mom"], "rolling": 60}
r = oes.run("fmb", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("fmb_results.json", "w"), indent=1)
