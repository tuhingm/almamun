"""Replication script: Dose-response with the generalized propensity score workflow (Hirano-Imbens, stabilised IPW, subclassification).
Open Econometric Systems engine 1.21.0. Put nmes_smoking.csv next to this file and run: python dose_gps_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/dose-response.html
"""
import json, oes_engine as oes
data = open("nmes_smoking.csv").read()
spec = {"y": "medical_exp", "treatment": "packyears", "x": ["age", "age_start", "male"], "categorical": ["race", "beltuse", "educ", "marital", "region", "poverty"], "transform_y": "log", "transform_t": "log", "boot": 100}
r = oes.run("dose_gps", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("dose_gps_results.json", "w"), indent=1)
