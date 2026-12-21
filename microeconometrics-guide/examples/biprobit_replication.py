"""Replication script: Recursive bivariate probit workflow (binary outcome, binary endogenous regressor).
Open Econometric Systems engine 1.21.0. Put fertility_samesex.csv next to this file and run: python biprobit_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/microeconometrics-guide/bivariate-probit.html
"""
import json, oes_engine as oes
data = open("fertility_samesex.csv").read()
spec = {"y": "worked", "treatment": "morekids", "instruments": ["samesex"], "x": ["age", "afam", "hispanic", "other", "boy1"], "alt_instruments": ["twoboys", "twogirls"]}
r = oes.run("biprobit", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("biprobit_results.json", "w"), indent=1)
