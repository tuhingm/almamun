"""Replication script: Latent class count workflow (finite mixture of negative binomial regressions, Deb-Trivedi).
Open Econometric Systems engine 1.22.0. Put nmes1988_visits.csv next to this file and run: python fmm_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/microeconometrics-guide/latent-class-counts.html
"""
import json, oes_engine as oes
data = open("nmes1988_visits.csv").read()
spec = {"y": "visits", "x": ["chronic", "health_poor", "health_excellent", "adl_limited", "age", "afam", "male", "married", "school", "income", "employed", "insurance", "medicaid"], "categorical": ["region"], "classes": 3, "starts": 5}
r = oes.run("fmm", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("fmm_results.json", "w"), indent=1)
