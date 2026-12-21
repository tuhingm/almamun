"""Replication script: Entropic tilting workflow (density forecasts tilted to factor-model moments, log score and CRPS tests).
Open Econometric Systems engine 1.22.0. Put fred_md_subset.csv next to this file and run: python etilt_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/time-series-guide/entropic-tilting.html
"""
import json, oes_engine as oes
data = open("fred_md_subset.csv").read()
spec = {"time": "date", "target": "CPIAUCSL", "transform": "dlog12", "level_vars": ["UNRATE", "FEDFUNDS", "GS10", "TB3MS", "GS1", "GS5", "AAAFFM", "T10YFFM", "CUMFNS", "AWHMAN"], "horizon": 1, "p_max": 12, "r_max": 8, "draws": 2000, "start": "1990-01", "window": "expanding"}
r = oes.run("etilt", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("etilt_results.json", "w"), indent=1)
