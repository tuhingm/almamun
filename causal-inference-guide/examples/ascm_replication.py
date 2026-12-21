"""Replication script: Augmented synthetic control with staggered adoption workflow (partial pooling, ridge augmentation, jackknife).
Open Econometric Systems engine 1.21.0. Put divorce_suicide.csv next to this file and run: python ascm_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/augmented-synthetic-control.html
"""
import json, oes_engine as oes
data = open("divorce_suicide.csv").read()
spec = {"y": "suicide_rate", "unit": "state", "time": "year", "treatment": "unilateral", "horizon": 10, "nu": "auto", "augment": "ridge"}
r = oes.run("ascm", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("ascm_results.json", "w"), indent=1)
