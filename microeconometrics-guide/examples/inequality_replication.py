"""Replication script: Inequality and poverty workflow (Gini, GE and Atkinson indices, FGT, decompositions, dominance).
Open Econometric Systems engine 1.21.0. Put ilocos_income.csv next to this file and run: python inequality_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/microeconometrics-guide/inequality-poverty.html
"""
import json, oes_engine as oes
data = open("ilocos_income.csv").read()
spec = {"income": "income", "size": "family_size", "group": "urbanity", "region": "province", "theta": 1, "line": "0.6", "person_weights": "yes", "boot": 200}
r = oes.run("inequality", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("inequality_results.json", "w"), indent=1)
