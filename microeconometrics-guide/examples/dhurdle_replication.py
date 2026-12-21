"""Replication script: Double-hurdle workflow (tobit, Cragg hurdles, independent and dependent double hurdles).
Open Econometric Systems engine 1.21.0. Put interview_expenditure.csv next to this file and run: python dhurdle_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/microeconometrics-guide/double-hurdle.html
"""
import json, oes_engine as oes
data = open("interview_expenditure.csv").read()
spec = {"y": "alcohol", "participation": ["linc", "size", "educ", "age", "smsa", "female", "white", "hispanic"], "amount": ["linc", "size", "age", "smsa", "female"]}
r = oes.run("dhurdle", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("dhurdle_results.json", "w"), indent=1)
