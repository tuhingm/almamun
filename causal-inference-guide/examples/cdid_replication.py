"""Replication script: DiD with a non-binary treatment workflow (de Chaisemartin-D'Haultfoeuille DID(l), two-way FE weights).
Open Econometric Systems engine 1.20.0. Put bank_deregulation.csv next to this file and run: python cdid_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/continuous-did.html
"""
import json, oes_engine as oes
data = open("bank_deregulation.csv").read()
spec = {"y": "loan_growth", "treatment": "deregulation", "unit": "county", "time": "year", "weight": "weight", "cluster": "state", "outcome2": "hpi_growth", "effects": 5, "placebos": 3, "boot": 200}
r = oes.run("cdid", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("cdid_results.json", "w"), indent=1)
