"""Replication script: IV quantile regression workflow (Chernozhukov-Hansen inverse QR, complier quantile effects).
Open Econometric Systems engine 1.21.0. Put pension_401k.csv next to this file and run: python ivqr_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/causal-inference-guide/iv-quantile.html
"""
import json, oes_engine as oes
data = open("pension_401k.csv").read()
spec = {"y": "net_tfa", "treatment": "p401", "instrument": "e401", "x": ["inc", "age", "fsize", "educ", "marr", "twoearn", "db", "pira", "hown"], "scale": 1000, "taus": "0.1,0.25,0.5,0.75,0.9", "boot": 100}
r = oes.run("ivqr", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("ivqr_results.json", "w"), indent=1)
