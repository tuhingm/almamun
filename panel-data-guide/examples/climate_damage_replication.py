"""Replication script: Climate damage function workflow (weather and growth, optimum temperature, growth versus level effects).
Open Econometric Systems engine 1.20.0. Put climate_growth.csv next to this file and run: python climate_damage_replication.py
Install the engine: pip install -e oes-engine from https://github.com/tuhingm/open-econometric-systems
Guide: https://tuhingm.github.io/almamun/panel-data-guide/climate-damage.html
"""
import json, oes_engine as oes
data = open("climate_growth.csv").read()
spec = {"y": "growth", "temp": "temp", "precip": "precip", "unit": "iso3", "time": "year", "trend_order": 2, "lags": 5, "warming": 2, "boot": 200}
r = oes.run("climate_damage", data, spec)
oes.summary(r)
oes.show(r)   # every table, stage by stage
json.dump(r, open("climate_damage_results.json", "w"), indent=1)
