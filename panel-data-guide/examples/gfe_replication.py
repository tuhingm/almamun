"""Replication script: Grouped fixed effects workflow (Bonhomme-Manresa latent groups).
Open Econometric Systems engine 1.19.0. Put democracy_income.csv next to this file and run: python gfe_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/panel-data-guide/grouped-fixed-effects.html
"""
import json, oes_engine as oes
data = open("democracy_income.csv").read()
spec = {"y": "democracy", "x": ["democracy_lag", "income_lag"], "unit": "country", "time": "year", "max_groups": 8, "starts": 100}
r = oes.run("gfe", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("gfe_results.json", "w"), indent=1)
