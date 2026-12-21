"""Replication script: Plausibly exogenous IV and omitted-variable sensitivity workflow (Conley-Hansen-Rossi, Oster, Cinelli-Hazlett).
Open Econometric Systems engine 1.21.0. Put pension_401k.csv next to this file and run: python pexo_iv_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/plausibly-exogenous.html
"""
import json, oes_engine as oes
data = open("pension_401k.csv").read()
spec = {"y": "net_tfa", "treatment": "p401", "instrument": "e401", "x": ["inc", "age", "fsize", "educ", "marr", "twoearn", "db", "pira", "hown"], "benchmark": "inc", "scale": 1000, "rmax_factor": 1.3}
r = oes.run("pexo_iv", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("pexo_iv_results.json", "w"), indent=1)
