"""Replication script: Term premium workflow (Adrian-Crump-Moench affine model).
Open Econometric Systems engine 1.18.0. Put irates.csv next to this file and run: python acm_tp_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/finance-guide/term-premium.html
"""
import json, oes_engine as oes
data = open("irates.csv").read()
spec = {"yields": ["r1", "r2", "r3", "r5", "r6", "r11", "r12", "r36", "r60", "r120"], "time": "month", "factors": 5}
r = oes.run("acm_tp", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("acm_tp_results.json", "w"), indent=1)
