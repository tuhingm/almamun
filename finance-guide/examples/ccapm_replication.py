"""Replication script: Consumption CAPM workflow (Hansen-Singleton GMM, S-sets, linear SDF, Hansen-Jagannathan bound and distance).
Open Econometric Systems engine 1.22.0. Put us_portfolios_macro.csv next to this file and run: python ccapm_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/consumption-capm.html
"""
import json, oes_engine as oes
data = open("us_portfolios_macro.csv").read()
spec = {"time": "month", "assets": ["S1V1", "S1V3", "S1V5", "S3V1", "S3V3", "S3V5", "S5V1", "S5V3", "S5V5"], "rf": "RF", "market": "MktRF", "consumption": "cons_growth", "inflation": "inflation", "lags": 3}
r = oes.run("ccapm", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("ccapm_results.json", "w"), indent=1)
